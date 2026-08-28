from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.api.meta import router as meta_router
from src.api.v1.routers import router as num_router
from src.core.config import settings
from src.core.handlers import register_exception_handlers
from src.core.ratelimit import RateLimitMiddleware

logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
)


def create_app() -> FastAPI:
    app = FastAPI(
        title=settings.title,
        version=settings.version,
        debug=settings.debug,
        # Served under /api/* so it stays reachable behind the nginx proxy.
        docs_url="/api/docs",
        redoc_url="/api/redoc",
        openapi_url="/api/openapi.json",
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    if settings.rate_limit_enabled:
        app.add_middleware(
            RateLimitMiddleware,
            limit_per_minute=settings.rate_limit_per_minute,
        )

    register_exception_handlers(app)
    app.include_router(meta_router)
    app.include_router(num_router)
    return app


app = create_app()
