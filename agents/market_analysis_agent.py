from __future__ import annotations

import random
from typing import Dict, Any

from .base import BaseAgent


class MarketAnalysisAgent(BaseAgent):
    def run(self, market_context: Dict[str, Any], cycle: int, trace_id: str) -> None:
        start = self._start()
        ma_fast = market_context["ma_fast"]
        ma_slow = market_context["ma_slow"]
        momentum = market_context["momentum"]

        score = (0.8 if ma_fast > ma_slow else -0.8) + max(-1.0, min(1.0, momentum * 2.5))
        score += random.uniform(-0.1, 0.1)

        signal = "hold"
        if score > 0.2:
            signal = "buy"
        elif score < -0.2:
            signal = "sell"

        self.send(
            "strategy",
            "analysis_signal",
            {"signal": signal, "confidence": min(1.0, abs(score)), "score": score},
            cycle=cycle,
            trace_id=trace_id,
        )
        self.send("orchestrator", "heartbeat", {"agent": self.name}, cycle=cycle, trace_id=trace_id)
        self._stop(start)

