from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.models import Item

router = APIRouter(prefix="/items", tags=["items"])


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    org_id: int
    pack_id: int | None
    chapter_id: int | None
    subject_id: int
    grade: str
    lang: str
    type: str
    bloom: str | None
    difficulty: str
    question: str
    options_json: dict | list | None
    answer_json: dict | list | str | None
    explanation: str | None
    meta_json: dict | None


@router.get("", response_model=List[ItemOut])
async def list_items(
    qtype: Optional[str] = None,
    bloom: Optional[str] = None,
    lang: Optional[str] = None,
    difficulty: Optional[str] = None,
    session: AsyncSession = Depends(get_session),
) -> List[ItemOut]:
    query = select(Item).where(Item.status == "approved")
    if qtype:
        query = query.where(Item.type == qtype)
    if bloom:
        query = query.where(Item.bloom == bloom)
    if lang:
        query = query.where(Item.lang == lang)
    if difficulty:
        query = query.where(Item.difficulty == difficulty)
    result = await session.execute(query)
    items = result.scalars().all()
    return [ItemOut.model_validate(item) for item in items]
