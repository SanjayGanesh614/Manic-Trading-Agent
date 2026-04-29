from __future__ import annotations

from typing import Dict, Any

from .base import BaseAgent


class TrainerAgent(BaseAgent):
    def __init__(self, name, bus, strategy_agent, risk_agent) -> None:
        super().__init__(name, bus)
        self.strategy = strategy_agent
        self.risk = risk_agent

    @staticmethod
    def feedback_reward(text: str) -> float:
        t = (text or "").lower()
        reward = 0.0
        if any(k in t for k in ["good", "great", "nice", "profit", "well"]):
            reward += 0.7
        if any(k in t for k in ["bad", "wrong", "loss", "poor"]):
            reward -= 0.7
        if any(k in t for k in ["too risky", "reduce risk", "conservative"]):
            reward -= 0.4
        if any(k in t for k in ["more aggressive", "more trades"]):
            reward += 0.3
        return reward

    def run(self, feedback_text: str, cycle: int, trace_id: str) -> Dict[str, float]:
        start = self._start()
        eval_bonus = 0.0
        msgs = self.bus.receive_all(self.name)
        for m in msgs:
            if m.type == "eval_signal":
                eval_bonus += float(m.payload.get("reward_bonus", 0.0))
        reward = self.feedback_reward(feedback_text) + eval_bonus

        self.strategy.weights["analysis"] = max(
            0.1, min(0.9, self.strategy.weights["analysis"] + 0.06 * reward)
        )
        self.strategy.weights["sentiment"] = 1.0 - self.strategy.weights["analysis"]
        self.risk.base_risk = max(0.5, min(1.5, self.risk.base_risk - 0.05 * reward))

        self.send("orchestrator", "heartbeat", {"agent": self.name}, cycle=cycle, trace_id=trace_id)
        self._stop(start)
        return {
            "analysis_weight": round(self.strategy.weights["analysis"], 6),
            "sentiment_weight": round(self.strategy.weights["sentiment"], 6),
            "base_risk": round(self.risk.base_risk, 6),
        }

