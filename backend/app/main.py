from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import close_db, connect_db
from .routers import map_data, reports, submissions, telegram
from .services.seed_service import seed_mongodb_if_empty

logger = logging.getLogger("cmfb.api")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    settings = get_settings()
    if settings.mongodb_uri and "mongodb" in settings.mongodb_uri:
        try:
            db = await connect_db()
            seeded = await seed_mongodb_if_empty(db)
            logger.info("Connected to MongoDB (%s) — seeded: %s", settings.mongodb_db, seeded)
        except Exception as exc:
            logger.warning("MongoDB unavailable at startup (falling back to local JSON/memory): %s", exc)
    yield
    await close_db()


settings = get_settings()
app = FastAPI(
    title=settings.app_name,
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(telegram.router)
app.include_router(submissions.router)
app.include_router(reports.router)
app.include_router(map_data.router)


@app.get("/api/health")
async def health() -> dict:
    return {"status": "ok", "service": settings.app_name, "version": "2.0.0"}
