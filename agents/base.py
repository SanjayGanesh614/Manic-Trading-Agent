from __future__ import annotations

import time
from typing import Dict, Any

from protocols import Message, MessageBus


class BaseAgent:
    def __init__(self, name: str, bus: MessageBus) -> None:
        self.name = name
        self.bus = bus
        self.bus.register(name)
        self.last_latency_ms = 0.0

    def _start(self) -> float:
        return time.perf_counter()

    def _stop(self, start: float) -> None:
        self.last_latency_ms = (time.perf_counter() - start) * 1000

    def send(
        self,
        recipient: str,
        msg_type: str,
        payload: Dict[str, Any],
        cycle: int,
        trace_id: str,
        request_id: str | None = None,
        response_to: str | None = None,
    ) -> None:
        self.bus.send(
            Message(
                sender=self.name,
                recipient=recipient,
                type=msg_type,
                payload=payload,
                trace_id=trace_id,
                request_id=request_id,
                response_to=response_to,
                cycle=cycle,
            )
        )

