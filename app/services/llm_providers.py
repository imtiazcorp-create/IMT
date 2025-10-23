from __future__ import annotations

import json
import random
from typing import Any, Dict

from app.models.item import DIFFICULTIES, ITEM_TYPES


async def llm_json(prompt: str) -> Dict[str, Any]:
    # Deterministic stub based on prompt hash
    seed = abs(hash(prompt)) % (2**32)
    random.seed(seed)
    item_type = random.choice(ITEM_TYPES)
    difficulty = random.choice(DIFFICULTIES)
    options = [f"Option {i}" for i in range(1, 5)]
    answer = options[0]
    payload = {
        "type": item_type,
        "difficulty": difficulty,
        "question": "Sample question?",
        "options": options,
        "answer": answer,
        "explanation": "Sample explanation.",
    }
    return json.loads(json.dumps(payload))
