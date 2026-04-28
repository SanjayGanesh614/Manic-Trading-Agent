from __future__ import annotations

from typing import Dict, Any

from .base import BaseAgent


class RiskAgent(BaseAgent):
    def __init__(self, name, bus) -> None:
        super().__init__(name, bus)
        self.max_position_units = 25.0
        self.base_risk = 1.0

    def run(self, market_context: Dict[str, Any], position_units: float, cycle: int, trace_id: str) -> int:
        start = self._start()
        violations = 0
        msgs = self.bus.receive_all(self.name)
        for m in msgs:
            if m.type != "candidate_order":
                continue
            side = m.payload["side"]
            conf = m.payload["confidence"]
            vol = market_context["volatility"]
            desired_size = max(0.0, (1 - vol) * conf * self.base_risk)
            units = round(desired_size * 8.0, 3)

            allow = True
            reason = "ok"
            if side == "buy" and position_units + units > self.max_position_units:
                allow = False
                reason = "max_position_breach"
                violations += 1
            if side == "sell" and position_units - units < 0:
                allow = False
                reason = "no_inventory"
                violations += 1
            if units < 0.05 or side == "hold":
                allow = False
                reason = "below_threshold_or_hold"

            self.send(
                "executor",
                "risk_decision",
                {"allow": allow, "side": side, "units": units, "reason": reason},
                cycle=cycle,
                trace_id=trace_id,
            )

        self.send("orchestrator", "heartbeat", {"agent": self.name}, cycle=cycle, trace_id=trace_id)
        self._stop(start)
        return violations

