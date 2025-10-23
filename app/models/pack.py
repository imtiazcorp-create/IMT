from __future__ import annotations

from sqlalchemy import Column, Integer, String

from .base import Base


class Pack(Base):
    __tablename__ = "packs"

    id = Column(Integer, primary_key=True, index=True)
    org_id = Column(Integer, nullable=False, index=True)
    title = Column(String(length=255), nullable=False)
    description = Column(String(length=1024), nullable=True)
