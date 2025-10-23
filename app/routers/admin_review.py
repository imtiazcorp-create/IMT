from __future__ import annotations

from datetime import datetime
from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.models import Item

router = APIRouter(prefix="/admin/review", tags=["admin_review"])


class ReviewItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    question: str
    status: str
    difficulty: str
    type: str
    bloom: str | None


class BulkApproveRequest(BaseModel):
    ids: List[int]


@router.get("/queue", response_model=List[ReviewItem])
async def review_queue(
    pack_id: int | None = None,
    status: str = "pending",
    session: AsyncSession = Depends(get_session),
) -> List[ReviewItem]:
    query = select(Item).where(Item.status == status)
    if pack_id is not None:
        query = query.where(Item.pack_id == pack_id)
    result = await session.execute(query)
    items = result.scalars().all()
    return [ReviewItem.model_validate(item) for item in items]


@router.post("/items/{item_id}/approve")
async def approve_item(item_id: int, reviewer_id: int | None = None, session: AsyncSession = Depends(get_session)) -> dict:
    item = await session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    item.status = "approved"
    item.reviewer_id = reviewer_id
    item.reviewed_at = datetime.utcnow()
    await session.commit()
    return {"status": "approved", "id": item_id}


@router.post("/items/{item_id}/reject")
async def reject_item(
    item_id: int,
    reason: str | None = None,
    reviewer_id: int | None = None,
    session: AsyncSession = Depends(get_session),
) -> dict:
    item = await session.get(Item, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    item.status = "rejected"
    item.reviewer_id = reviewer_id
    item.reviewed_at = datetime.utcnow()
    meta = item.meta_json or {}
    if reason:
        meta["reject_reason"] = reason
    item.meta_json = meta
    await session.commit()
    return {"status": "rejected", "id": item_id}


@router.post("/bulk-approve")
async def bulk_approve(req: BulkApproveRequest, reviewer_id: int | None = None, session: AsyncSession = Depends(get_session)) -> dict:
    updated = 0
    for item_id in req.ids:
        item = await session.get(Item, item_id)
        if item:
            item.status = "approved"
            item.reviewer_id = reviewer_id
            item.reviewed_at = datetime.utcnow()
            updated += 1
    await session.commit()
    return {"approved": updated}
