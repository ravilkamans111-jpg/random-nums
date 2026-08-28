from __future__ import annotations

from fastapi import APIRouter

from src.core.config import settings

router = APIRouter(tags=["meta"])


@router.get("/api/health")
async def health() -> dict:
    return {"status": "ok", "version": settings.version}
