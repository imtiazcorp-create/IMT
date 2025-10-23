from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_session
from app.models import Section
from app.services.pdf_ingest import extract_pdf_text

router = APIRouter(prefix="/upload", tags=["ingest"])


@router.post("/pdf")
async def upload_pdf(
    pack_id: int,
    chapter_id: int | None = None,
    lang: str = "en",
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
) -> dict[str, int]:
    if file.content_type not in {"application/pdf", "application/octet-stream"}:
        raise HTTPException(status_code=400, detail="Invalid file type")

    content_bytes = await file.read()
    text = extract_pdf_text(content_bytes)
    section = Section(pack_id=pack_id, chapter_id=chapter_id, title=file.filename, content=text, lang=lang)
    session.add(section)
    await session.commit()
    return {"section_id": section.id}
