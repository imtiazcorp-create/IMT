from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.models import Item

router = APIRouter(prefix="/bloom", tags=["bloom"])


class BloomLevelCount(BaseModel):
    level: str
    count: int


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    question: str
    difficulty: str
    lang: str
    bloom: str
    type: str
    answer_json: dict | list | str | None
    options_json: dict | list | None


@router.get("/levels", response_model=List[BloomLevelCount])
async def bloom_levels(session: AsyncSession = Depends(get_session)) -> List[BloomLevelCount]:
    query = (
        select(Item.bloom, func.count(Item.id))
        .where(Item.type == "bloom", Item.status == "approved")
        .group_by(Item.bloom)
    )
    result = await session.execute(query)
    return [BloomLevelCount(level=row[0], count=row[1]) for row in result.all() if row[0]]


@router.get("/items", response_model=List[ItemOut])
async def bloom_items(level: str, session: AsyncSession = Depends(get_session)) -> List[ItemOut]:
    query = select(Item).where(Item.type == "bloom", Item.status == "approved", Item.bloom == level)
    result = await session.execute(query)
    items = result.scalars().all()
    if not items:
        return []
    return [ItemOut.model_validate(item) for item in items]
