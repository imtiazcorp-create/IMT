from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from prometheus_client import Counter
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.redis import get_redis_client
from app.core.settings import get_settings
from app.routers.generate import (
    BLOOM_LEVELS,
    GenerateBatchRequest,
    enforce_quota,
    generate_bloom_level,
    generate_for_type,
)

router = APIRouter(prefix="/high_volume", tags=["high_volume"])

hv_counter = Counter("eduapp_hv_items_total", "High volume items generated", ["type"])


class HighVolumeResponse(BaseModel):
    accepted_counts: dict[str, int]
    stream_id: str


@router.post("/batch", response_model=HighVolumeResponse)
async def high_volume_batch(
    req: GenerateBatchRequest,
    session: AsyncSession = Depends(get_session),
) -> HighVolumeResponse:
    redis = get_redis_client()
    settings = get_settings()
    total_requested = sum(req.counts.dict().values())
    if total_requested == 0:
        raise HTTPException(status_code=400, detail="No items requested")
    await enforce_quota(
        redis,
        req.org_id,
        total_requested,
        max_per_job=settings.hv_max_per_job,
        daily_cap=settings.hv_daily_cap,
        prefix="hv_usage",
    )

    counts: dict[str, int] = {}
    for item_type in [
        "mcq",
        "tf",
        "hoq",
        "fiib",
        "fiib_drag",
        "match",
        "image_mcq",
        "diagram_q",
        "summary",
    ]:
        requested = getattr(req.counts, item_type)
        if requested:
            created = await generate_for_type(req, item_type, requested, session)
            counts[item_type] = created
            hv_counter.labels(type=item_type).inc(created)

    for level in BLOOM_LEVELS:
        requested = getattr(req.counts, f"bloom_{level}")
        if requested:
            created = await generate_bloom_level(req, level, requested, session)
            counts[f"bloom_{level}"] = created
            hv_counter.labels(type=f"bloom_{level}").inc(created)

    await session.commit()
    return HighVolumeResponse(accepted_counts=counts, stream_id=f"hv-{uuid4()}")
