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
