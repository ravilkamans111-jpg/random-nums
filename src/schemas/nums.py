from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class GenerateRequest(BaseModel):
    """Payload for POST /api/v1/generate.

    Only light structural checks live here; range/count business rules are
    enforced in the service so they raise catchable domain errors.
    """

    num_from: int = Field(description="Нижняя граница диапазона (включительно)")
    num_to: int = Field(description="Верхняя граница диапазона (включительно)")
    count: int = Field(default=1, description="Сколько чисел сгенерировать")

    model_config = {
        "json_schema_extra": {
            "examples": [{"num_from": 1, "num_to": 100, "count": 5}]
        }
    }


class GeneratedNumbers(BaseModel):
    id: str
    numbers: list[int]
    num_from: int
    num_to: int
    count: int
    generated_at: datetime


class HistoryResponse(BaseModel):
    items: list[GeneratedNumbers]
