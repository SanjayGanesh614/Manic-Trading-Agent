from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Dict, Any, List

from protocols import MessageBus
from .market_analysis_agent import MarketAnalysisAgent
from .sentiment_context_agent import SentimentContextAgent
from .strategy_agent import StrategyAgent
from .risk_agent import RiskAgent
from .execution_simulator_agent import ExecutionSimulatorAgent
from .trainer_agent import TrainerAgent
from .evaluator_agent import EvaluatorAgent


class OrchestratorAgent:
    def __init__(self, bus: MessageBus, state_path: str = "state.json") -> None:
        self.bus = bus
        self.state_path = Path(state_path)
        self.market_agent = MarketAnalysisAgent("market", bus)
        self.sentiment_agent = SentimentContextAgent("sentiment", bus)
        self.strategy_agent = StrategyAgent("strategy", bus)
        self.risk_agent = RiskAgent("risk", bus)
        self.execution_agent = ExecutionSimulatorAgent("executor", bus)
        self.evaluator_agent = EvaluatorAgent("evaluator", bus)
        self.trainer_agent = TrainerAgent(
            "trainer", bus, strategy_agent=self.strategy_agent, risk_agent=self.risk_agent
        )
        self.bus.register("orchestrator")
        self._load_state()

    def _load_state(self) -> None:
        if not self.state_path.exists():
            return
        data = json.loads(self.state_path.read_text(encoding="utf-8"))
        self.strategy_agent.weights = data.get("strategy_weights", self.strategy_agent.weights)
        self.risk_agent.base_risk = data.get("risk_base", self.risk_agent.base_risk)

    def save_state(self) -> None:
        payload = {
            "strategy_weights": self.strategy_agent.weights,
            "risk_base": self.risk_agent.base_risk,
        }
        self.state_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def _drain_heartbeats(self, cycle: int) -> Dict[str, bool]:
        heartbeats = {k: False for k in ["market", "sentiment", "strategy", "risk", "executor", "trainer", "evaluator"]}
        messages = self.bus.receive_all("orchestrator")
        for m in messages:
            if m.type == "heartbeat":
                heartbeats[m.payload["agent"]] = True
        return heartbeats

    @staticmethod
    def _market_context(prices: List[float], idx: int, sentiment_seed: float) -> Dict[str, float]:
        price = prices[idx]
        p3 = prices[max(0, idx - 2) : idx + 1]
        p8 = prices[max(0, idx - 7) : idx + 1]
        ma_fast = sum(p3) / len(p3)
        ma_slow = sum(p8) / len(p8)
        momentum = (price - prices[max(0, idx - 3)]) / prices[max(0, idx - 3)] if idx >= 1 else 0.0
        rets = []
        for i in range(max(1, idx - 8), idx + 1):
            prev = prices[i - 1]
            cur = prices[i]
            rets.append((cur - prev) / prev)
        volatility = min(1.0, (sum(abs(x) for x in rets) / max(1, len(rets))) * 7)
        return {
            "price": float(price),
            "ma_fast": float(ma_fast),
            "ma_slow": float(ma_slow),
            "momentum": float(momentum),
            "volatility": float(volatility),
            "news_sentiment": float(sentiment_seed * (1 - 0.5 * volatility)),
        }

    def run_episode(
        self,
        prices: List[float],
        feedback_text: str,
        retry_limit: int = 1,
        inject_failure_rate: float = 0.0,
    ) -> Dict[str, Any]:
        cycle_logs = []
        violations_total = 0
        latencies = {k: [] for k in ["market", "sentiment", "strategy", "risk", "executor", "trainer", "evaluator"]}
        fallback_events = 0

        for cycle in range(len(prices)):
            trace_id = f"cycle-{cycle}"
            market_context = self._market_context(prices, cycle, sentiment_seed=random.uniform(-1, 1))

            for attempt in range(retry_limit + 1):
                skipped = random.random() < inject_failure_rate
                if not skipped:
                    self.market_agent.run(market_context, cycle=cycle, trace_id=trace_id)
                self.sentiment_agent.run(market_context, cycle=cycle, trace_id=trace_id)
                self.strategy_agent.run(cycle=cycle, trace_id=trace_id)
                violations_total += self.risk_agent.run(
                    market_context, self.execution_agent.position_units, cycle=cycle, trace_id=trace_id
                )
                exec_report = self.execution_agent.run(market_context, cycle=cycle, trace_id=trace_id)
                self.evaluator_agent.run(cycle=cycle, trace_id=trace_id)
                trainer_state = self.trainer_agent.run(feedback_text, cycle=cycle, trace_id=trace_id)
                heartbeats = self._drain_heartbeats(cycle)

                missing = [k for k, ok in heartbeats.items() if not ok]
                if missing and attempt < retry_limit:
                    continue
                if missing:
                    fallback_events += 1
                break

            latencies["market"].append(self.market_agent.last_latency_ms)
            latencies["sentiment"].append(self.sentiment_agent.last_latency_ms)
            latencies["strategy"].append(self.strategy_agent.last_latency_ms)
            latencies["risk"].append(self.risk_agent.last_latency_ms)
            latencies["executor"].append(self.execution_agent.last_latency_ms)
            latencies["trainer"].append(self.trainer_agent.last_latency_ms)
            latencies["evaluator"].append(self.evaluator_agent.last_latency_ms)

            cycle_logs.append(
                {
                    "cycle": cycle,
                    "trace_id": trace_id,
                    "market": market_context,
                    "execution": exec_report,
                    "trainer_state": trainer_state,
                    "pending_messages_after_cycle": self.bus.pending_count("orchestrator"),
                }
            )

        metrics = self.evaluator_agent.summary()
        throughput = len(self.bus.history) / max(1, len(prices))
        avg_latency = {
            k: (sum(v) / len(v) if v else 0.0)
            for k, v in latencies.items()
        }
        self.save_state()
        return {
            "metrics": metrics,
            "constraint_violations": violations_total,
            "message_throughput": throughput,
            "agent_latency_ms": avg_latency,
            "fallback_events": fallback_events,
            "cycle_logs": cycle_logs,
            "message_history_count": len(self.bus.history),
            "weights": dict(self.strategy_agent.weights),
            "risk_base": self.risk_agent.base_risk,
        }

