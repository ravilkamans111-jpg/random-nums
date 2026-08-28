from __future__ import annotations

from fastapi import APIRouter, status

from src.schemas.errors import ErrorResponse
from src.schemas.nums import GenerateRequest, GeneratedNumbers, HistoryResponse
from src.services.choice_service import generate_numbers
from src.services.history_service import history_store

router = APIRouter(prefix="/api/v1", tags=["random"])

_ERRORS = {
    422: {"model": ErrorResponse, "description": "Некорректные входные данные"},
    500: {"model": ErrorResponse, "description": "Внутренняя ошибка"},
}


@router.post("/generate", response_model=GeneratedNumbers, responses=_ERRORS)
async def generate(payload: GenerateRequest) -> dict:
    numbers = await generate_numbers(
        num_from=payload.num_from,
        num_to=payload.num_to,
        count=payload.count,
    )
    return history_store.add(
        {
            "numbers": numbers,
            "num_from": payload.num_from,
            "num_to": payload.num_to,
            "count": payload.count,
        }
    )


@router.get("/history", response_model=HistoryResponse)
async def get_history() -> dict:
    return {"items": history_store.list()}


@router.get(
    "/history/latest",
    response_model=GeneratedNumbers,
    responses={404: {"model": ErrorResponse}},
)
async def get_latest() -> dict:
    return history_store.latest()


@router.delete("/history", status_code=status.HTTP_204_NO_CONTENT)
async def clear_history() -> None:
    history_store.clear()
