from enum import Enum, auto
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Any


class EventType(Enum):
    PIPELINE_STARTED = auto()
    PIPELINE_STEP_STARTED = auto()
    PIPELINE_STEP_COMPLETED = auto()
    PIPELINE_STEP_FAILED = auto()
    PIPELINE_COMPLETED = auto()
    PIPELINE_FAILED = auto()
    PIPELINE_CANCELLED = auto()

    DOCUMENT_RECEIVED = auto()
    DOCUMENT_PROCESSED = auto()
    DOCUMENT_FAILED = auto()

    PROGRESS_UPDATED = auto()

    STATUS_CHANGED = auto()
    LOG_ENTRY_ADDED = auto()
    RESULTS_READY = auto()
    STATS_UPDATED = auto()


@dataclass(frozen=True)
class Event:
    type: EventType
    data: Any
    timestamp: datetime
    source: str


Handler = Callable[[Event], None]


class EventBus:
    def __init__(self):
        self._handlers: dict[EventType, list[Handler]] = {}

    def subscribe(self, event_type: EventType, handler: Handler) -> None:
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)

    def unsubscribe(self, event_type: EventType, handler: Handler) -> None:
        if event_type in self._handlers:
            self._handlers[event_type] = [
                h for h in self._handlers[event_type] if h != handler
            ]

    def emit(
        self, event_type: EventType, data: Any = None, source: str = ""
    ) -> None:
        event = Event(
            type=event_type,
            data=data,
            timestamp=datetime.now(timezone.utc),
            source=source,
        )
        for handler in self._handlers.get(event_type, []):
            handler(event)

    def clear(self) -> None:
        self._handlers.clear()
