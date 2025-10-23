from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB

from .base import Base

LANGS = ("en", "si", "ta")
ITEM_TYPES = (
    "mcq",
    "tf",
    "hoq",
    "fiib",
    "fiib_drag",
    "match",
    "image_mcq",
    "diagram_q",
    "summary",
    "bloom",
)
BLOOM_LEVELS = ("remember", "understand", "apply", "analyze", "evaluate", "create")
DIFFICULTIES = ("easy", "medium", "hard")
STATUSES = ("pending", "approved", "rejected")


class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    org_id = Column(Integer, nullable=False, index=True)
    pack_id = Column(Integer, ForeignKey("packs.id", ondelete="SET NULL"), nullable=True, index=True)
    chapter_id = Column(Integer, nullable=True, index=True)
    subject_id = Column(Integer, nullable=False, index=True)
    grade = Column(String(length=32), nullable=False, index=True)
    lang = Column(String(length=2), nullable=False, index=True)
    type = Column(String(length=32), nullable=False, index=True)
    bloom = Column(String(length=16), nullable=True, index=True)
    difficulty = Column(String(length=16), nullable=False)
    status = Column(String(length=16), nullable=False, default="pending", index=True)
    reviewer_id = Column(Integer, nullable=True)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)
    question = Column(Text, nullable=False)
    options_json = Column(JSONB().with_variant(JSON, "sqlite"), nullable=True)
    answer_json = Column(JSONB().with_variant(JSON, "sqlite"), nullable=True)
    explanation = Column(Text, nullable=True)
    meta_json = Column(JSONB().with_variant(JSON, "sqlite"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
