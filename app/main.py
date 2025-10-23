from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.database import engine
from app.core.redis import get_redis_client
from app.models import Base
from app.routers import admin_review, admin_train, bloom, generate, health, high_volume, ingest, items


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    get_redis_client()
    yield


app = FastAPI(title="EduApp Engine v2.5", lifespan=lifespan)

app.include_router(health.router)
app.include_router(ingest.router)
app.include_router(generate.router)
app.include_router(high_volume.router)
app.include_router(items.router)
app.include_router(bloom.router)
app.include_router(admin_review.router)
app.include_router(admin_train.router)
