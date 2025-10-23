from __future__ import annotations

import io
import re

from pdfminer.high_level import extract_text_to_fp


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_pdf_text(file_bytes: bytes) -> str:
    output = io.StringIO()
    extract_text_to_fp(io.BytesIO(file_bytes), output)
    return clean_text(output.getvalue())
