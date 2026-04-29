from __future__ import annotations

from typing import Dict, Any

from .base import BaseAgent


class ExecutionSimulatorAgent(BaseAgent):
    def __init__(self, name, bus, initial_cash: float = 10000.0) -> None:
        super().__init__(name, bus)
        self.cash = initial_cash
        self.position_units = 0.0
        self.trades = []
        self.fee_rate = 0.0008
        self.slippage = 0.0007

    def run(self, market_context: Dict[str, Any], cycle: int, trace_id: str) -> Dict[str, Any]:
        start = self._start()
        price = market_context["price"]
        last_report = {"executed": False, "side": "hold", "units": 0.0, "price": price}

        msgs = self.bus.receive_all(self.name)
        for m in msgs:
            if m.type != "risk_decision":
                continue
            side = m.payload["side"]
            units = m.payload["units"]
            if not m.payload["allow"] or side == "hold":
                last_report = {
                    "executed": False,
                    "side": side,
                    "units": units,
                    "price": price,
                    "reason": m.payload["reason"],
                }
                continue

            fill_price = price * (1 + self.slippage if side == "buy" else 1 - self.slippage)
            notional = fill_price * units
            fee = notional * self.fee_rate
            executed = False
            if side == "buy" and self.cash >= (notional + fee):
                self.cash -= notional + fee
                self.position_units += units
                executed = True
            elif side == "sell" and self.position_units >= units:
                self.cash += notional - fee
                self.position_units -= units
                executed = True

            last_report = {
                "executed": executed,
                "side": side,
                "units": units,
                "price": round(fill_price, 4),
                "fee": round(fee, 4),
                "reason": "ok" if executed else "insufficient_balance_or_inventory",
            }
            self.trades.append(last_report)

        report = {
            **last_report,
            "portfolio_value": round(self.cash + self.position_units * price, 4),
            "cash": round(self.cash, 4),
            "position_units": round(self.position_units, 4),
        }
        self.send("trainer", "execution_report", report, cycle=cycle, trace_id=trace_id)
        self.send("evaluator", "execution_report", report, cycle=cycle, trace_id=trace_id)
        self.send("orchestrator", "execution_report", report, cycle=cycle, trace_id=trace_id)
        self.send("orchestrator", "heartbeat", {"agent": self.name}, cycle=cycle, trace_id=trace_id)
        self._stop(start)
        return report

