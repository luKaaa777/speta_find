"""File types, and where a document's files are in the open archive folder (see archive.py)."""

from __future__ import annotations

import io
import shutil
import zipfile
from pathlib import Path
from typing import BinaryIO, Union


# Detected type -> (mime type, file extension)
SUPPORTED = {
    "pdf": ("application/pdf", "pdf"),
    "docx": ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", "docx"),
    "jpg": ("image/jpeg", "jpg"),
    "png": ("image/png", "png"),
}
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".jpg", ".jpeg", ".png"}
EXT_BY_MIME = {mime: ext for mime, ext in SUPPORTED.values()}
# Accepted file name endings per type; the first is used when a name has none of them.
EXTENSIONS = {"pdf": (".pdf",), "docx": (".docx",), "jpg": (".jpg", ".jpeg"), "png": (".png",)}
EXTENSIONS_BY_MIME = {SUPPORTED[kind][0]: exts for kind, exts in EXTENSIONS.items()}
CHUNK = 1024 * 1024

# File contents: bytes, or a seekable binary file (an upload spooled to disk, an open file).
Source = Union[bytes, bytearray, BinaryIO]


def as_stream(source: Source) -> BinaryIO:
    if isinstance(source, (bytes, bytearray, memoryview)):
        return io.BytesIO(source)
    return source


def detect_type(source: Source) -> str | None:
    """Identify a file by its magic bytes. Returns a key of SUPPORTED or None."""
    f = as_stream(source)
    f.seek(0)
    first = f.read(1024)
    f.seek(0)
    head = first[:16]
    if head.startswith(b"%PDF-") or b"%PDF-" in first:
        return "pdf"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if head.startswith(b"PK\x03\x04"):
        try:
            with zipfile.ZipFile(f) as zf:
                names = set(zf.namelist())
            if "word/document.xml" in names and "[Content_Types].xml" in names:
                return "docx"
        except zipfile.BadZipFile:
            return None
        finally:
            f.seek(0)
    return None


def original_path(doc: dict) -> Path:
    """The document's file in the open archive folder."""
    from .archive import current

    return current().original_path(doc.get("file_path"))


def view_path(doc_id: str) -> Path:
    from .archive import current

    return current().view_path(doc_id)


def save_original(filename: str, kind: str, source: Source) -> str:
    """Copy a new file into the archive folder under its own name ("nume (2).pdf" if taken).
    Returns its path relative to the folder."""
    from .archive import current, reserve_name, safe_filename

    archive = current()
    stem, suffix = safe_filename(filename, EXTENSIONS[kind])
    path = reserve_name(archive.root, stem, suffix)
    f = as_stream(source)
    f.seek(0)
    try:
        with path.open("wb") as out:
            shutil.copyfileobj(f, out, CHUNK)
    except BaseException:
        path.unlink(missing_ok=True)
        raise
    return path.relative_to(archive.root).as_posix()
