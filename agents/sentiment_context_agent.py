from __future__ import annotations

import random
from typing import Dict, Any

from .base import BaseAgent


class SentimentContextAgent(BaseAgent):
    def run(self, market_context: Dict[str, Any], cycle: int, trace_id: str) -> None:
        start = self._start()
        sentiment = market_context["news_sentiment"] + random.uniform(-0.08, 0.08)
        sentiment = max(-1.0, min(1.0, sentiment))

        signal = "hold"
        if sentiment > 0.25:
            signal = "buy"
        elif sentiment < -0.25:
            signal = "sell"

        self.send(
            "strategy",
            "sentiment_signal",
            {"signal": signal, "confidence": abs(sentiment), "score": sentiment},
            cycle=cycle,
            trace_id=trace_id,
        )
        self.send("orchestrator", "heartbeat", {"agent": self.name}, cycle=cycle, trace_id=trace_id)
        self._stop(start)

