from __future__ import annotations

from datetime import date
from typing import Dict

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from redis.asyncio import Redis
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.core.redis import get_redis_client
from app.core.settings import get_settings
from app.models.item import BLOOM_LEVELS
from app.services.generation import create_item
from app.services.llm_providers import llm_json
from app.services.prompts import build_prompt

router = APIRouter(prefix="/generate", tags=["generate"])

ITEM_TYPES = [
    "mcq",
    "tf",
    "hoq",
    "fiib",
    "fiib_drag",
    "match",
    "image_mcq",
    "diagram_q",
    "summary",
]


class GenerateCounts(BaseModel):
    mcq: int = 0
    tf: int = 0
    hoq: int = 0
    fiib: int = 0
    fiib_drag: int = 0
    match: int = 0
    image_mcq: int = 0
    diagram_q: int = 0
    summary: int = 0
    bloom_remember: int = 0
    bloom_understand: int = 0
    bloom_apply: int = 0
    bloom_analyze: int = 0
    bloom_evaluate: int = 0
    bloom_create: int = 0


class GenerateBatchRequest(BaseModel):
    org_id: int
    pack_id: int | None = None
    chapter_id: int | None = None
    subject_id: int
    grade: str
    lang: str
    difficulty: str
    counts: GenerateCounts = Field(default_factory=GenerateCounts)


class GenerateBatchResponse(BaseModel):
    created: Dict[str, int]


async def enforce_quota(
    redis: Redis,
    org_id: int,
    total: int,
    *,
    max_per_job: int,
    daily_cap: int,
    prefix: str,
) -> None:
    if total > max_per_job:
        raise HTTPException(status_code=400, detail="Job exceeds MAX_PER_JOB")
    key = f"{prefix}:{org_id}:{date.today().isoformat()}"
    usage = int(await redis.get(key) or 0)
    if usage + total > daily_cap:
        raise HTTPException(status_code=429, detail="Daily cap exceeded")
    await redis.incrby(key, total)
    await redis.expire(key, 86400)


async def generate_for_type(
    req: GenerateBatchRequest,
    item_type: str,
    count: int,
    session: AsyncSession,
) -> int:
    created = 0
    for idx in range(count):
        prompt = build_prompt({"type": item_type, "grade": req.grade, "subject_id": req.subject_id, "lang": req.lang, "difficulty": req.difficulty})
        _ = await llm_json(prompt)
        payload = {
            "type": item_type,
            "pack_id": req.pack_id,
            "chapter_id": req.chapter_id,
            "subject_id": req.subject_id,
            "grade": req.grade,
            "lang": req.lang,
            "difficulty": req.difficulty,
            "question": f"{item_type.upper()} question {idx+1}",
            "explanation": f"{item_type.upper()} explanation",
        }
        if item_type in {"mcq", "image_mcq", "bloom"}:
            options = [f"Option {i}" for i in range(1, 5)]
            payload["options"] = options
            payload["answer"] = options[0]
        elif item_type == "fiib":
            payload["answer"] = "Sample answer"
        elif item_type == "fiib_drag":
            choices = ["Choice A", "Choice B", "Choice C"]
            payload["choices"] = choices
            payload["options"] = choices
            payload["answer"] = choices[0]
        elif item_type == "match":
            left = ["L1", "L2"]
            right = ["R1", "R2"]
            payload["left"] = left
            payload["right"] = right
            payload["options"] = {"left": left, "right": right}
            payload["answer"] = [0, 1]
        else:
            payload["answer"] = "Sample answer"

        try:
            await create_item(session, req.org_id, payload)
            created += 1
        except ValueError:
            continue
    return created


async def generate_bloom_level(
    req: GenerateBatchRequest,
    level: str,
    count: int,
    session: AsyncSession,
) -> int:
    created = 0
    for idx in range(count):
        prompt = build_prompt(
            {
                "type": "bloom",
                "grade": req.grade,
                "subject_id": req.subject_id,
                "lang": req.lang,
                "difficulty": req.difficulty,
                "bloom": level,
            }
        )
        _ = await llm_json(prompt)
        payload = {
            "type": "bloom",
            "bloom": level,
            "pack_id": req.pack_id,
            "chapter_id": req.chapter_id,
            "subject_id": req.subject_id,
            "grade": req.grade,
            "lang": req.lang,
            "difficulty": req.difficulty,
            "question": f"BLOOM {level} question {idx+1}",
            "explanation": f"BLOOM {level} explanation",
            "options": [f"Option {i}" for i in range(1, 5)],
            "answer": "Option 1",
        }
        try:
            await create_item(session, req.org_id, payload)
            created += 1
        except ValueError:
            continue
    return created


@router.post("/batch", response_model=GenerateBatchResponse)
async def generate_batch(
    req: GenerateBatchRequest,
    session: AsyncSession = Depends(get_session),
) -> GenerateBatchResponse:
    redis = get_redis_client()
    total_requested = sum(req.counts.dict().values())
    if total_requested == 0:
        raise HTTPException(status_code=400, detail="No items requested")
    settings = get_settings()
    await enforce_quota(
        redis,
        req.org_id,
        total_requested,
        max_per_job=settings.max_per_job,
        daily_cap=settings.daily_cap,
        prefix="usage",
    )

    created_counts: Dict[str, int] = {}

    for item_type in ITEM_TYPES:
        count = getattr(req.counts, item_type)
        if count:
            created_counts[item_type] = await generate_for_type(req, item_type, count, session)

    bloom_counts = {}
    for level in BLOOM_LEVELS:
        count = getattr(req.counts, f"bloom_{level}")
        if count:
            bloom_counts[level] = await generate_bloom_level(req, level, count, session)
    created_counts.update({f"bloom_{k}": v for k, v in bloom_counts.items()})
    await session.commit()
    return GenerateBatchResponse(created=created_counts)
