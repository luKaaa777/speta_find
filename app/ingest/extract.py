"""Text per page with PDFium (pypdfium2), and the scanned-page check."""

from __future__ import annotations

import re
from pathlib import Path

import pypdfium2 as pdfium
import pypdfium2.raw as pdfium_c

from . import IngestError

SCANNED_THRESHOLD = 25  # a page with fewer characters than this counts as scanned


def _clean(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")  # PDFium ends lines with CRLF
    text = text.replace("\u00ad", "").replace("\ufffe", "")  # soft hyphens, PDFium's hyphen marker
    text = re.sub(r"[ \t\u00a0]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()


def extract_pages(pdf: Path) -> list[str]:
    try:
        doc = pdfium.PdfDocument(pdf)
    except pdfium.PdfiumError as exc:
        if exc.err_code == pdfium_c.FPDF_ERR_PASSWORD:
            raise IngestError("Acest PDF este protejat cu parolă. Eliminați parola și adăugați-l din nou.") from exc
        raise IngestError("Acest PDF nu a putut fi deschis; fișierul poate fi deteriorat.") from exc
    try:
        if len(doc) == 0:
            raise IngestError("Acest PDF nu are pagini.")
        return [_clean(_page_text(page)) for page in doc]
    finally:
        doc.close()


def _page_text(page: pdfium.PdfPage) -> str:
    textpage = page.get_textpage()
    try:
        return textpage.get_text_range()
    finally:
        textpage.close()
        page.close()


def scanned_pages(pages: list[str]) -> list[int]:
    """1-based numbers of pages that look like scans (almost no text layer)."""
    return [i + 1 for i, text in enumerate(pages) if len(text.strip()) < SCANNED_THRESHOLD]
