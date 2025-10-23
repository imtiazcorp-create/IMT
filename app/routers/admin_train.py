from __future__ import annotations

from fastapi import APIRouter

from app.services.train import train_pack

router = APIRouter(prefix="/admin/train", tags=["admin_train"])


@router.post("/pack")
async def train_pack_endpoint(pack_id: int) -> dict:
    result = await train_pack(pack_id)
    return result
