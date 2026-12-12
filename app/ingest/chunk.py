"""Page-bound chunking: a chunk never crosses a page break."""

from __future__ import annotations

from dataclasses import dataclass

CHUNK_SIZE = 1500
CHUNK_OVERLAP = 200


@dataclass
class Chunk:
    page: int  # 1-based
    index: int  # position within the document
    text: str


def _last_space(text: str, lo: int, hi: int) -> int:
    return max(text.rfind(" ", lo, hi), text.rfind("\n", lo, hi))


def split_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    text = text.strip()
    if not text:
        return []
    if len(text) <= size:
        return [text]
    pieces: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            cut = _last_space(text, start + size - overlap, end)
            if cut > start:
                end = cut
        piece = text[start:end].strip()
        if piece:
            pieces.append(piece)
        if end >= len(text):
            break
        next_start = max(end - overlap, start + 1)
        # Begin the next chunk on a word boundary.
        boundary = max(text.find(" ", next_start, end), text.find("\n", next_start, end))
        if boundary != -1 and boundary - next_start < 60:
            next_start = boundary + 1
        start = next_start
    return pieces


def chunk_pages(pages: list[str]) -> list[Chunk]:
    chunks: list[Chunk] = []
    for page_no, page_text in enumerate(pages, start=1):
        for piece in split_text(page_text):
            chunks.append(Chunk(page=page_no, index=len(chunks), text=piece))
    return chunks
