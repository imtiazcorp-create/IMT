from __future__ import annotations

from typing import Any, Dict, List

from fastapi import HTTPException, status


class ValidationError(HTTPException):
    def __init__(self, detail: str) -> None:
        super().__init__(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=detail)


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise ValidationError(message)


def validate_item_payload(item_type: str, payload: Dict[str, Any]) -> None:
    if item_type in {"mcq", "bloom", "image_mcq"}:
        options: List[str] = payload.get("options") or []
        answer = payload.get("answer")
        _require(options, "Options required")
        _require(len(options) == len(set(options)), "Options must be unique")
        _require(answer in options, "Answer must be one of the options")
    elif item_type == "fiib":
        _require(payload.get("answer"), "Fill in the blank must have answer")
    elif item_type == "fiib_drag":
        choices: List[str] = payload.get("choices") or []
        answer = payload.get("answer")
        _require(choices, "Choices required")
        _require(answer in choices, "Answer must be one of the choices")
    elif item_type == "match":
        left: List[str] = payload.get("left") or []
        right: List[str] = payload.get("right") or []
        answers: List[int] = payload.get("answer") or []
        _require(len(left) == len(right), "Left/right columns must match length")
        _require(all(0 <= idx < len(right) for idx in answers), "Answer indexes out of range")
    else:
        _require(payload.get("answer") is not None, "Answer is required")

    difficulty = payload.get("difficulty")
    _require(difficulty in {"easy", "medium", "hard"}, "Invalid difficulty")
