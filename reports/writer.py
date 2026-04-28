from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict


def write_json_report(path: str, payload: Dict[str, Any]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2), encoding="utf-8")


def write_markdown_report(path: str, payload: Dict[str, Any]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Multi-Agent Benchmark Report",
        "",
        "Simulation-only benchmark framework. No live trading guarantees.",
        "",
        f"- Scenario selection: `{payload['meta']['scenario']}`",
        f"- Seeds per scenario: `{payload['meta']['seeds']}`",
        f"- Feedback: `{payload['meta']['feedback']}`",
        "",
        "## Leaderboard",
        "",
        "| Rank | Variant | Score |",
        "|---|---|---:|",
    ]
    for idx, row in enumerate(payload["leaderboard"], start=1):
        lines.append(f"| {idx} | {row['variant']} | {row['score_mean']:.6f} |")
    lines.append("")
    lines.append("## Scenario Metrics (Mean)")
    lines.append("")
    for scenario, item in payload["scenarios"].items():
        lines.append(f"### {scenario}")
        lines.append(f"- Net return: {item['net_return']['mean']:.6f}")
        lines.append(f"- Max drawdown: {item['max_drawdown']['mean']:.6f}")
        lines.append(f"- Sharpe-like: {item['sharpe_like']['mean']:.6f}")
        lines.append(f"- Win rate: {item['win_rate']['mean']:.6f}")
        lines.append(f"- Turnover: {item['turnover']['mean']:.6f}")
        lines.append(f"- Violations: {item['constraint_violations']['mean']:.6f}")
        lines.append("")
    p.write_text("\n".join(lines), encoding="utf-8")

