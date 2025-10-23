from __future__ import annotations

import hashlib
from typing import Any, Dict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Item
from app.services.validation import validate_item_payload


def compute_content_hash(payload: Dict[str, Any]) -> str:
    joined = "::".join(
        [
            payload.get("question", ""),
            str(payload.get("options")),
            str(payload.get("choices")),
            str(payload.get("left")),
            str(payload.get("right")),
            str(payload.get("answer")),
        ]
    )
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


async def is_duplicate(session: AsyncSession, org_id: int, content_hash: str) -> bool:
    query = select(Item.id).where(
        Item.org_id == org_id,
        Item.meta_json.isnot(None),
        Item.meta_json["content_hash"].astext == content_hash,
    )
    result = await session.execute(query)
    return result.scalar_one_or_none() is not None


async def create_item(
    session: AsyncSession,
    org_id: int,
    payload: Dict[str, Any],
) -> Item:
    item_type = payload["type"]
    validate_item_payload(item_type, payload)

    meta = payload.get("meta") or {}
    content_hash = compute_content_hash(payload)
    meta["content_hash"] = content_hash

    if await is_duplicate(session, org_id, content_hash):
        raise ValueError("Duplicate content")

    item = Item(
        org_id=org_id,
        pack_id=payload.get("pack_id"),
        chapter_id=payload.get("chapter_id"),
        subject_id=payload["subject_id"],
        grade=payload["grade"],
        lang=payload["lang"],
        type=item_type,
        bloom=payload.get("bloom"),
        difficulty=payload["difficulty"],
        status="pending",
        question=payload["question"],
        options_json=payload.get("options"),
        answer_json=payload.get("answer"),
        explanation=payload.get("explanation"),
        meta_json=meta,
    )
    session.add(item)
    await session.flush()
    return item
