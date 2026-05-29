from __future__ import annotations

from enum import Enum, auto
from typing import Any, Callable


class EventType(Enum):
    BAR = auto()
    ORDER = auto()
    FILL = auto()
    STOP = auto()


class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[EventType, list[Callable]] = {}

    def on(self, event_type: EventType, handler: Callable) -> None:
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)

    def off(self, event_type: EventType, handler: Callable) -> None:
        if event_type in self._handlers:
            self._handlers[event_type] = [
                h for h in self._handlers[event_type] if h is not handler
            ]

    def emit(self, event_type: EventType, data: Any = None) -> None:
        for handler in self._handlers.get(event_type, []):
            handler(data)
