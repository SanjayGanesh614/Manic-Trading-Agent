from __future__ import annotations

from typing import Dict, Any

from .base import BaseAgent


class StrategyAgent(BaseAgent):
    def __init__(self, name, bus) -> None:
        super().__init__(name, bus)
        self.weights = {"analysis": 0.55, "sentiment": 0.45}

    @staticmethod
    def _score(signal: str, confidence: float) -> float:
        mapping = {"buy": 1.0, "sell": -1.0, "hold": 0.0}
        return mapping[signal] * confidence

    def run(self, cycle: int, trace_id: str) -> None:
        start = self._start()
        msgs = self.bus.receive_all(self.name)
        analysis = None
        sentiment = None
        for m in msgs:
            if m.type == "analysis_signal":
                analysis = m.payload
            elif m.type == "sentiment_signal":
                sentiment = m.payload

        if analysis is None and sentiment is None:
            self._stop(start)
            return

        a_score = self._score(analysis["signal"], analysis["confidence"]) if analysis else 0.0
        s_score = self._score(sentiment["signal"], sentiment["confidence"]) if sentiment else 0.0
        combined = self.weights["analysis"] * a_score + self.weights["sentiment"] * s_score

        side = "hold"
        if combined > 0.18:
            side = "buy"
        elif combined < -0.18:
            side = "sell"

        self.send(
            "risk",
            "candidate_order",
            {
                "side": side,
                "confidence": min(1.0, abs(combined)),
                "combined_score": combined,
                "analysis_strength": abs(a_score),
                "sentiment_strength": abs(s_score),
            },
            cycle=cycle,
            trace_id=trace_id,
        )
        self.send("orchestrator", "heartbeat", {"agent": self.name}, cycle=cycle, trace_id=trace_id)
        self._stop(start)

