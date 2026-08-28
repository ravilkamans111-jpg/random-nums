from __future__ import annotations

from collections import deque
from datetime import datetime, timezone
from threading import Lock
from typing import Any
from uuid import uuid4

from src.core.config import settings
from src.core.exceptions import HistoryEmptyError


class HistoryStore:
    """Thread-safe, in-memory ring buffer of the most recent generations.

    Data is intentionally ephemeral — it resets when the process restarts.
    """

    def __init__(self, maxlen: int) -> None:
        self._items: deque[dict[str, Any]] = deque(maxlen=maxlen)
        self._lock = Lock()

    def add(self, record: dict[str, Any]) -> dict[str, Any]:
        item = {
            "id": uuid4().hex,
            "generated_at": datetime.now(timezone.utc),
            **record,
        }
        with self._lock:
            self._items.appendleft(item)
        return item

    def list(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._items)

    def latest(self) -> dict[str, Any]:
        with self._lock:
            if not self._items:
                raise HistoryEmptyError()
            return self._items[0]

    def clear(self) -> None:
        with self._lock:
            self._items.clear()


history_store = HistoryStore(maxlen=settings.history_size)
