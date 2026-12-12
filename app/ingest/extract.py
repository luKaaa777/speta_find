"""Text per page with PyMuPDF, and the scanned-page check."""

from __future__ import annotations

import re
from pathlib import Path

import pymupdf

from . import IngestError

SCANNED_THRESHOLD = 25  # a page with fewer characters than this counts as scanned


def _clean(text: str) -> str:
    text = text.replace("\u00ad", "")  # soft hyphens
    text = re.sub(r"[ \t\u00a0]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()


def extract_pages(pdf: Path) -> list[str]:
    try:
        doc = pymupdf.open(pdf)
    except Exception as exc:
        raise IngestError("Acest PDF nu a putut fi deschis; fișierul poate fi deteriorat.") from exc
    try:
        if doc.needs_pass:
            raise IngestError("Acest PDF este protejat cu parolă. Eliminați parola și adăugați-l din nou.")
        if doc.page_count == 0:
            raise IngestError("Acest PDF nu are pagini.")
        return [_clean(page.get_text("text", sort=True)) for page in doc]
    finally:
        doc.close()


def scanned_pages(pages: list[str]) -> list[int]:
    """1-based numbers of pages that look like scans (almost no text layer)."""
    return [i + 1 for i, text in enumerate(pages) if len(text.strip()) < SCANNED_THRESHOLD]
