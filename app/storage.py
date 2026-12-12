"""Save, read and delete files under DATA_DIR/files/{doc_id}/."""

from __future__ import annotations

import io
import shutil
import zipfile
from pathlib import Path
from typing import BinaryIO, Union

from .config import get_settings

# Detected type -> (mime type, file extension)
SUPPORTED = {
    "pdf": ("application/pdf", "pdf"),
    "docx": ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", "docx"),
    "jpg": ("image/jpeg", "jpg"),
    "png": ("image/png", "png"),
}
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".jpg", ".jpeg", ".png"}
EXT_BY_MIME = {mime: ext for mime, ext in SUPPORTED.values()}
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


def doc_dir(doc_id: str) -> Path:
    return get_settings().files_dir / doc_id


def original_path(doc_id: str, mime_type: str) -> Path:
    return doc_dir(doc_id) / f"original.{EXT_BY_MIME[mime_type]}"


def view_path(doc_id: str) -> Path:
    return doc_dir(doc_id) / "view.pdf"


def save_original(doc_id: str, mime_type: str, source: Source) -> Path:
    path = original_path(doc_id, mime_type)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".part")
    f = as_stream(source)
    f.seek(0)
    with tmp.open("wb") as out:
        shutil.copyfileobj(f, out, CHUNK)
    tmp.replace(path)
    return path


def delete_files(doc_id: str) -> None:
    shutil.rmtree(doc_dir(doc_id), ignore_errors=True)
