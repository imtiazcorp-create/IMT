from __future__ import annotations

from typing import Dict


async def train_pack(pack_id: int) -> Dict[str, str]:
    return {"status": "ok", "pack_id": str(pack_id)}
