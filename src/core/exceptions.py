"""Domain error hierarchy.

Every error the API deliberately produces derives from :class:`AppError`.
A single exception handler (see ``src/core/handlers.py``) turns any of these
into a consistent JSON body::

    {"error": {"code": "...", "message": "...", "detail": ...}}
"""

from __future__ import annotations

from typing import Any


class AppError(Exception):
    """Base class for expected, catchable application errors."""

    status_code: int = 400
    code: str = "app_error"
    message: str = "Application error"

    def __init__(self, message: str | None = None, *, detail: Any = None) -> None:
        self.message = message or self.message
        self.detail = detail
        super().__init__(self.message)


class InvalidRangeError(AppError):
    status_code = 422
    code = "invalid_range"
    message = "Диапазон должен быть задан от меньшего к большему"


class InvalidCountError(AppError):
    status_code = 422
    code = "invalid_count"
    message = "Некорректное количество запрошенных чисел"


class BoundOutOfLimitsError(AppError):
    status_code = 422
    code = "bound_out_of_limits"
    message = "Границы диапазона выходят за допустимые пределы"


class HistoryEmptyError(AppError):
    status_code = 404
    code = "history_empty"
    message = "История генераций пуста"
