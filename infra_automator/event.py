from dataclasses import dataclass, field
from typing import Any, Dict
from datetime import datetime

@dataclass
class Event:
    type: str
    timestamp: str
    source: str
    payload: Dict[str, Any] = field(default_factory=dict)

    @staticmethod
    def now(event_type: str, source: str, payload: Dict[str, Any]) -> "Event":
        return Event(type=event_type, timestamp=datetime.utcnow().isoformat(), source=source, payload=payload)
