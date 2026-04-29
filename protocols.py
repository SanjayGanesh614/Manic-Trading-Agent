from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import uuid


@dataclass
class Message:
    sender: str
    recipient: str
    type: str
    payload: Dict[str, Any]
    trace_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    request_id: Optional[str] = None
    response_to: Optional[str] = None
    cycle: int = 0

class MessageBus:
    def __init__(self) -> None:
        self._queues: Dict[str, List[Message]] = {}
        self.history: List[Message] = []
        self._contract_map: Dict[str, List[str]] = {
            "analysis_signal": ["strategy"],
            "sentiment_signal": ["strategy"],
            "candidate_order": ["risk"],
            "risk_decision": ["executor"],
            "execution_report": ["trainer", "evaluator", "orchestrator"],
            "eval_signal": ["trainer"],
            "heartbeat": ["orchestrator"],
            # New feedback-oriented message types aligned with model evaluation demands
            "price_snapshot": ["analysis"],  # accurate cryptocurrency prices with clear sourcing
            "market_regime_feedback": ["analysis"],  # structured analysis of market regime
            "trade_execution_feedback": ["executor"],  # rationale for trade direction
            "position_history_feedback": ["risk", "strategy"],  # deeper analysis of positions
        }

    def register(self, agent_name: str) -> None:
        self._queues.setdefault(agent_name, [])

    def send(self, msg: Message) -> None:
        allowed = self._contract_map.get(msg.type)
        if allowed and msg.recipient not in allowed:
            raise ValueError(
                f"Contract violation: message type '{msg.type}' cannot be sent to '{msg.recipient}'"
            )
        self._queues.setdefault(msg.recipient, []).append(msg)
        self.history.append(msg)

    def receive_all(self, agent_name: str) -> List[Message]:
        queue = self._queues.setdefault(agent_name, [])
        out = list(queue)
        queue.clear()
        return out

    def pending_count(self, agent_name: str) -> int:
        return len(self._queues.setdefault(agent_name, []))
