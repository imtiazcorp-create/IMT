from __future__ import annotations

from sqlalchemy import Column, ForeignKey, Integer, String, Text

from .base import Base


class Section(Base):
    __tablename__ = "sections"

    id = Column(Integer, primary_key=True, index=True)
    pack_id = Column(Integer, ForeignKey("packs.id", ondelete="CASCADE"), nullable=False)
    chapter_id = Column(Integer, nullable=True)
    title = Column(String(length=255), nullable=False)
    content = Column(Text, nullable=False)
    lang = Column(String(length=2), nullable=False, index=True)
