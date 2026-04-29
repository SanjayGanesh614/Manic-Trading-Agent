from __future__ import annotations

import argparse
import json
import random
from pathlib import Path
from typing import Dict, Any, List

from protocols import MessageBus
from agents.orchestrator_agent import OrchestratorAgent
from benchmarks import generate_scenario, weighted_benchmark_score, mean_and_variance
from reports.writer import write_json_report, write_markdown_report


def _load_config(path: str | None) -> Dict[str, Any]:
    if not path:
        return {
            "variants": [
                {"name": "balanced", "analysis_weight": 0.55, "risk_base": 1.0},
                {"name": "conservative", "analysis_weight": 0.60, "risk_base": 0.8},
                {"name": "aggressive", "analysis_weight": 0.50, "risk_base": 1.2},
            ],
            "cycles": 120,
        }
    p = Path(path)
    return json.loads(p.read_text(encoding="utf-8"))


def _scenario_list(s: str) -> List[str]:
    if s == "all":
        return ["trending", "mean_reverting", "shock"]
    return [s]


def run_variant(
    variant: Dict[str, Any],
    scenario_names: List[str],
    seeds: int,
    feedback: str,
    csv_path: str | None,
) -> Dict[str, Any]:
    per_scenario = {}
    variant_scores = []

    for scenario in scenario_names:
        metric_runs: Dict[str, List[float]] = {
            "net_return": [],
            "max_drawdown": [],
            "sharpe_like": [],
            "win_rate": [],
            "turnover": [],
            "constraint_violations": [],
            "message_throughput": [],
        }
        latencies_runs: List[float] = []

        for seed in range(1, seeds + 1):
            random.seed(seed)
            prices = generate_scenario(scenario if scenario != "csv" else "csv", seed=seed, csv_path=csv_path)

            bus = MessageBus()
            orchestrator = OrchestratorAgent(bus, state_path=f"state_{variant['name']}.json")
            orchestrator.strategy_agent.weights["analysis"] = variant["analysis_weight"]
            orchestrator.strategy_agent.weights["sentiment"] = 1.0 - variant["analysis_weight"]
            orchestrator.risk_agent.base_risk = variant["risk_base"]

            result = orchestrator.run_episode(prices=prices, feedback_text=feedback)
            m = result["metrics"]
            metric_runs["net_return"].append(m["net_return"])
            metric_runs["max_drawdown"].append(m["max_drawdown"])
            metric_runs["sharpe_like"].append(m["sharpe_like"])
            metric_runs["win_rate"].append(m["win_rate"])
            metric_runs["turnover"].append(m["turnover"])
            metric_runs["constraint_violations"].append(float(result["constraint_violations"]))
            metric_runs["message_throughput"].append(float(result["message_throughput"]))
            latencies_runs.append(sum(result["agent_latency_ms"].values()) / len(result["agent_latency_ms"]))

            score = weighted_benchmark_score(
                net_return=m["net_return"],
                max_drawdown=m["max_drawdown"],
                sharpe_like=m["sharpe_like"],
                win_rate=m["win_rate"],
                turnover=m["turnover"],
                violations=float(result["constraint_violations"]),
            )
            variant_scores.append(score)

        per_scenario[scenario] = {
            "net_return": mean_and_variance(metric_runs["net_return"]),
            "max_drawdown": mean_and_variance(metric_runs["max_drawdown"]),
            "sharpe_like": mean_and_variance(metric_runs["sharpe_like"]),
            "win_rate": mean_and_variance(metric_runs["win_rate"]),
            "turnover": mean_and_variance(metric_runs["turnover"]),
            "constraint_violations": mean_and_variance(metric_runs["constraint_violations"]),
            "message_throughput": mean_and_variance(metric_runs["message_throughput"]),
            "agent_latency_ms": mean_and_variance(latencies_runs),
        }

    score_stats = mean_and_variance(variant_scores)
    return {
        "variant": variant["name"],
        "score_mean": score_stats["mean"],
        "score_variance": score_stats["variance"],
        "scenarios": per_scenario,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Codex-native multi-agent benchmark framework (simulation-only).")
    parser.add_argument("--scenario", type=str, default="all", choices=["all", "trending", "mean_reverting", "shock", "csv"])
    parser.add_argument("--seeds", type=int, default=5)
    parser.add_argument("--feedback", type=str, default="good trend follow but more conservative")
    parser.add_argument("--config", type=str, default="")
    parser.add_argument("--csv-path", type=str, default="")
    args = parser.parse_args()

    cfg = _load_config(args.config or None)
    scenario_names = _scenario_list(args.scenario)
    variants = cfg.get("variants", [])
    if not variants:
        raise ValueError("No variants found in config")

    variant_results = []
    for variant in variants:
        result = run_variant(
            variant=variant,
            scenario_names=scenario_names,
            seeds=args.seeds,
            feedback=args.feedback,
            csv_path=args.csv_path or None,
        )
        variant_results.append(result)

    leaderboard = sorted(
        [{"variant": v["variant"], "score_mean": v["score_mean"], "score_variance": v["score_variance"]} for v in variant_results],
        key=lambda x: x["score_mean"],
        reverse=True,
    )

    best_variant_name = leaderboard[0]["variant"]
    best = next(v for v in variant_results if v["variant"] == best_variant_name)

    payload = {
        "meta": {
            "scenario": args.scenario,
            "seeds": args.seeds,
            "feedback": args.feedback,
            "safety": "Simulation-only benchmark framework. No live trading guarantees.",
        },
        "leaderboard": leaderboard,
        "scenarios": best["scenarios"],
        "all_variant_results": variant_results,
    }

    write_json_report("reports/benchmark_report.json", payload)
    write_markdown_report("reports/benchmark_report.md", payload)
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()

