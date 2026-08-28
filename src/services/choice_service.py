from __future__ import annotations

from random import randint

from src.core.config import settings
from src.core.exceptions import (
    BoundOutOfLimitsError,
    InvalidCountError,
    InvalidRangeError,
)


def _validate(num_from: int, num_to: int, count: int) -> None:
    within_limits = (
        settings.min_bound <= num_from <= settings.max_bound
        and settings.min_bound <= num_to <= settings.max_bound
    )
    if not within_limits:
        raise BoundOutOfLimitsError(
            detail={"min_bound": settings.min_bound, "max_bound": settings.max_bound}
        )

    if num_to <= num_from:
        raise InvalidRangeError(detail={"num_from": num_from, "num_to": num_to})

    if count < 1 or count > settings.max_count:
        raise InvalidCountError(
            detail={"count": count, "max_count": settings.max_count}
        )


async def generate_numbers(num_from: int, num_to: int, count: int = 1) -> list[int]:
    """Return ``count`` random integers in the inclusive range ``[num_from, num_to]``.

    Raises :class:`~src.core.exceptions.AppError` subclasses for any invalid input.
    """

    _validate(num_from, num_to, count)
    return [randint(num_from, num_to) for _ in range(count)]
