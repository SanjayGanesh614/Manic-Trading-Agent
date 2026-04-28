from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional


SIGNALS = ("buy", "sell", "hold")


@dataclass
class Message:
    sender: str
    recipient: str
    type: str
    payload: Dict
    ts: str = field(default_factory=lambda: datetime.utcnow().isoformat())


class MessageBus:
    def __init__(self) -> None:
        self._queues: Dict[str, List[Message]] = {}
        self.history: List[Message] = []

    def register(self, agent_name: str) -> None:
        self._queues.setdefault(agent_name, [])

    def send(self, message: Message) -> None:
        self._queues.setdefault(message.recipient, []).append(message)
        self.history.append(message)

    def recv_all(self, agent_name: str) -> List[Message]:
        queue = self._queues.setdefault(agent_name, [])
        out = list(queue)
        queue.clear()
        return out


class BaseAgent:
    def __init__(self, name: str, bus: MessageBus) -> None:
        self.name = name
        self.bus = bus
        self.bus.register(name)

    def send(self, recipient: str, msg_type: str, payload: Dict) -> None:
        self.bus.send(Message(self.name, recipient, msg_type, payload))

    def tick(self, market_context: Dict) -> None:
        raise NotImplementedError


class MarketAnalystAgent(BaseAgent):
    def tick(self, market_context: Dict) -> None:
        price = market_context["price"]
        ma_fast = market_context["ma_fast"]
        ma_slow = market_context["ma_slow"]
        momentum = market_context["momentum"]

        score = 0.0
        score += 0.9 if ma_fast > ma_slow else -0.9
        score += max(-1.0, min(1.0, momentum * 3))
        score += random.uniform(-0.15, 0.15)

        signal = "hold"
        if score > 0.35:
            signal = "buy"
        elif score < -0.35:
            signal = "sell"

        self.send(
            "strategy",
            "analysis_signal",
            {
                "signal": signal,
                "confidence": min(1.0, abs(score)),
                "features": {
                    "price": price,
                    "ma_fast": ma_fast,
                    "ma_slow": ma_slow,
                    "momentum": momentum,
                },
            },
        )


class SentimentAgent(BaseAgent):
    def tick(self, market_context: Dict) -> None:
        sentiment = market_context["news_sentiment"]
        score = max(-1.0, min(1.0, sentiment + random.uniform(-0.1, 0.1)))

        signal = "hold"
        if score > 0.3:
            signal = "buy"
        elif score < -0.3:
            signal = "sell"

        self.send(
            "strategy",
            "sentiment_signal",
            {"signal": signal, "confidence": abs(score), "raw_sentiment": sentiment},
        )


class RiskManagerAgent(BaseAgent):
    def tick(self, market_context: Dict) -> None:
        messages = self.bus.recv_all(self.name)
        for m in messages:
            if m.type != "candidate_order":
                continue
            side = m.payload["side"]
            confidence = m.payload["confidence"]
            volatility = market_context["volatility"]
            max_size = max(0.05, 1.0 - volatility * 1.8)
            size = round(max_size * confidence, 3)
            allow = size >= 0.08
            self.send(
                "executor",
                "risk_decision",
                {
                    "allow": allow,
                    "side": side,
                    "size": size,
                    "confidence": confidence,
                    "reason": "ok" if allow else "size below threshold",
                },
            )


class StrategyAgent(BaseAgent):
    def __init__(self, name: str, bus: MessageBus) -> None:
        super().__init__(name, bus)
        self.weights = {"analysis": 0.5, "sentiment": 0.5}

    def _signal_to_score(self, signal: str) -> float:
        return {"buy": 1.0, "sell": -1.0, "hold": 0.0}[signal]

    def tick(self, market_context: Dict) -> None:
        messages = self.bus.recv_all(self.name)
        analysis = None
        sentiment = None
        for m in messages:
            if m.type == "analysis_signal":
                analysis = m.payload
            elif m.type == "sentiment_signal":
                sentiment = m.payload

        if not analysis and not sentiment:
            return

        a_score = 0.0
        s_score = 0.0
        if analysis:
            a_score = self._signal_to_score(analysis["signal"]) * analysis["confidence"]
        if sentiment:
            s_score = self._signal_to_score(sentiment["signal"]) * sentiment["confidence"]

        combined = self.weights["analysis"] * a_score + self.weights["sentiment"] * s_score
        confidence = min(1.0, abs(combined))
        side = "hold"
        if combined > 0.22:
            side = "buy"
        elif combined < -0.22:
            side = "sell"

        self.send(
            "risk",
            "candidate_order",
            {
                "side": side,
                "confidence": confidence,
                "details": {
                    "analysis_score": a_score,
                    "sentiment_score": s_score,
                    "weights": dict(self.weights),
                },
            },
        )

    def update_weights(self, reward: float, latest_features: Dict) -> None:
        lr = 0.08
        bias_to_analysis = latest_features.get("analysis_strength", 0.0)
        bias_to_sentiment = latest_features.get("sentiment_strength", 0.0)
        self.weights["analysis"] += lr * reward * bias_to_analysis
        self.weights["sentiment"] += lr * reward * bias_to_sentiment

        self.weights["analysis"] = max(0.05, min(0.95, self.weights["analysis"]))
        self.weights["sentiment"] = max(0.05, min(0.95, self.weights["sentiment"]))
        total = self.weights["analysis"] + self.weights["sentiment"]
        self.weights["analysis"] /= total
        self.weights["sentiment"] /= total


class ExecutionAgent(BaseAgent):
    def __init__(self, name: str, bus: MessageBus) -> None:
        super().__init__(name, bus)
        self.position = 0.0
        self.cash = 10_000.0
        self.last_price = 100.0
        self.trade_log: List[Dict] = []

    def _mark_to_market(self, price: float) -> float:
        return self.cash + self.position * price

    def tick(self, market_context: Dict) -> None:
        self.last_price = market_context["price"]
        messages = self.bus.recv_all(self.name)
        for m in messages:
            if m.type != "risk_decision":
                continue
            payload = m.payload
            if not payload["allow"] or payload["side"] == "hold":
                self.trade_log.append(
                    {
                        "executed": False,
                        "side": payload["side"],
                        "size": payload["size"],
                        "price": self.last_price,
                        "reason": payload["reason"],
                    }
                )
                continue

            units = payload["size"] * 10
            if payload["side"] == "buy":
                cost = units * self.last_price
                if self.cash >= cost:
                    self.cash -= cost
                    self.position += units
                    executed = True
                else:
                    executed = False
            else:
                if self.position >= units:
                    self.cash += units * self.last_price
                    self.position -= units
                    executed = True
                else:
                    executed = False

            self.trade_log.append(
                {
                    "executed": executed,
                    "side": payload["side"],
                    "size": payload["size"],
                    "price": self.last_price,
                    "reason": "ok" if executed else "insufficient cash/position",
                }
            )

    def portfolio_value(self, price: Optional[float] = None) -> float:
        return round(self._mark_to_market(price or self.last_price), 2)


class TrainerAgent(BaseAgent):
    def __init__(self, name: str, bus: MessageBus, strategy: StrategyAgent) -> None:
        super().__init__(name, bus)
        self.strategy = strategy
        self.user_bias = 0.0

    def tick(self, market_context: Dict) -> None:
        _ = self.bus.recv_all(self.name)

    def train_from_user_feedback(self, user_text: str, market_context: Dict) -> None:
        text = user_text.lower()
        reward = 0.0
        if any(k in text for k in ["good", "great", "profit", "win", "nice"]):
            reward += 1.0
        if any(k in text for k in ["bad", "loss", "wrong", "terrible", "poor"]):
            reward -= 1.0
        if "risk" in text and any(k in text for k in ["less", "reduce", "lower"]):
            reward -= 0.3
        if "aggressive" in text or "more trades" in text:
            reward += 0.3

        trend_alignment = 1.0 if market_context["ma_fast"] > market_context["ma_slow"] else -1.0
        sentiment_alignment = math.copysign(1.0, market_context["news_sentiment"]) if market_context["news_sentiment"] != 0 else 0.0
        features = {
            "analysis_strength": 0.5 + 0.5 * trend_alignment,
            "sentiment_strength": 0.5 + 0.5 * sentiment_alignment,
        }
        self.strategy.update_weights(reward=reward + self.user_bias, latest_features=features)


class MultiAgentTradingSystem:
    def __init__(self, seed: int = 7) -> None:
        random.seed(seed)
        self.bus = MessageBus()
        self.market = MarketAnalystAgent("market", self.bus)
        self.sentiment = SentimentAgent("sentiment", self.bus)
        self.strategy = StrategyAgent("strategy", self.bus)
        self.risk = RiskManagerAgent("risk", self.bus)
        self.executor = ExecutionAgent("executor", self.bus)
        self.trainer = TrainerAgent("trainer", self.bus, self.strategy)

        self.price = 100.0
        self.last_prices = [100.0, 100.0, 100.0, 100.0, 100.0]

    def _market_step(self) -> Dict:
        drift = random.uniform(-1.5, 1.6)
        self.price = max(1.0, self.price + drift)
        self.last_prices.append(self.price)
        self.last_prices = self.last_prices[-20:]

        ma_fast = sum(self.last_prices[-3:]) / 3
        ma_slow = sum(self.last_prices[-8:]) / min(8, len(self.last_prices))
        momentum = (self.last_prices[-1] - self.last_prices[-4]) / self.last_prices[-4]
        returns = []
        for i in range(1, len(self.last_prices)):
            prev = self.last_prices[i - 1]
            curr = self.last_prices[i]
            returns.append((curr - prev) / prev)
        volatility = min(1.0, (sum(abs(r) for r in returns[-8:]) / max(1, len(returns[-8:]))) * 8)
        news_sentiment = random.uniform(-1.0, 1.0) * (1 - 0.5 * volatility)

        return {
            "price": round(self.price, 4),
            "ma_fast": round(ma_fast, 4),
            "ma_slow": round(ma_slow, 4),
            "momentum": round(momentum, 4),
            "volatility": round(volatility, 4),
            "news_sentiment": round(news_sentiment, 4),
        }

    def run_cycle(self, user_feedback: Optional[str] = None) -> Dict:
        market_context = self._market_step()
        self.market.tick(market_context)
        self.sentiment.tick(market_context)
        self.strategy.tick(market_context)
        self.risk.tick(market_context)
        self.executor.tick(market_context)
        if user_feedback:
            self.trainer.train_from_user_feedback(user_feedback, market_context)
        self.trainer.tick(market_context)

        latest_trade = self.executor.trade_log[-1] if self.executor.trade_log else {}
        return {
            "market": market_context,
            "trade": latest_trade,
            "weights": dict(self.strategy.weights),
            "portfolio_value": self.executor.portfolio_value(self.price),
            "position": round(self.executor.position, 3),
            "cash": round(self.executor.cash, 2),
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="Multi-agent trading system for Codex.")
    parser.add_argument("--cycles", type=int, default=10, help="Number of trading cycles.")
    parser.add_argument(
        "--feedback",
        type=str,
        default="",
        help="User feedback text used for online training. Example: 'good but lower risk'.",
    )
    args = parser.parse_args()

    system = MultiAgentTradingSystem()
    print("Starting multi-agent trading simulation...")
    for i in range(1, args.cycles + 1):
        result = system.run_cycle(user_feedback=args.feedback if i % 2 == 0 else None)
        print(
            json.dumps(
                {
                    "cycle": i,
                    "price": result["market"]["price"],
                    "trade": result["trade"],
                    "weights": result["weights"],
                    "portfolio_value": result["portfolio_value"],
                    "position": result["position"],
                    "cash": result["cash"],
                }
            )
        )

    print("Done.")


if __name__ == "__main__":
    main()
