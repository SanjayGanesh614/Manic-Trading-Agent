from __future__ import annotations

from typing import Dict, Any, List
import math

from .base import BaseAgent


class EvaluatorAgent(BaseAgent):
    def __init__(self, name, bus) -> None:
        super().__init__(name, bus)
        self.portfolio_values: List[float] = []
        self.trade_outcomes: List[float] = []
        self.last_portfolio = None
        self.turnover = 0.0

    def run(self, cycle: int, trace_id: str) -> Dict[str, Any]:
        start = self._start()
        msgs = self.bus.receive_all(self.name)
        reward_bonus = 0.0
        for m in msgs:
            if m.type != "execution_report":
                continue
            pv = float(m.payload["portfolio_value"])
            self.portfolio_values.append(pv)
            self.turnover += float(m.payload.get("units", 0.0))
            if self.last_portfolio is not None:
                diff = pv - self.last_portfolio
                self.trade_outcomes.append(diff)
                reward_bonus = 0.1 if diff > 0 else -0.1
            self.last_portfolio = pv

        self.send("trainer", "eval_signal", {"reward_bonus": reward_bonus}, cycle=cycle, trace_id=trace_id)
        self.send("orchestrator", "heartbeat", {"agent": self.name}, cycle=cycle, trace_id=trace_id)
        self._stop(start)
        return {"reward_bonus": reward_bonus}

    def summary(self) -> Dict[str, float]:
        if not self.portfolio_values:
            return {
                "net_return": 0.0,
                "max_drawdown": 0.0,
                "sharpe_like": 0.0,
                "win_rate": 0.0,
                "turnover": 0.0,
            }
        start = self.portfolio_values[0]
        end = self.portfolio_values[-1]
        net_return = (end - start) / start if start else 0.0

        peak = self.portfolio_values[0]
        max_dd = 0.0
        for v in self.portfolio_values:
            if v > peak:
                peak = v
            dd = (peak - v) / peak if peak else 0.0
            max_dd = max(max_dd, dd)

        if self.trade_outcomes:
            mean = sum(self.trade_outcomes) / len(self.trade_outcomes)
            var = sum((x - mean) ** 2 for x in self.trade_outcomes) / max(1, len(self.trade_outcomes) - 1)
            std = math.sqrt(var) if var > 0 else 1e-9
            sharpe_like = mean / std
            win_rate = sum(1 for x in self.trade_outcomes if x > 0) / len(self.trade_outcomes)
        else:
            sharpe_like = 0.0
            win_rate = 0.0

        return {
            "net_return": float(net_return),
            "max_drawdown": float(max_dd),
            "sharpe_like": float(sharpe_like),
            "win_rate": float(win_rate),
            "turnover": float(self.turnover),
        }

