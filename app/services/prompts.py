from __future__ import annotations

from typing import Any, Dict


def build_prompt(payload: Dict[str, Any]) -> str:
    base = {
        "type": payload["type"],
        "grade": payload["grade"],
        "subject_id": payload["subject_id"],
        "lang": payload["lang"],
        "difficulty": payload["difficulty"],
    }
    return str(base)
