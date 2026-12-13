"""Document operations shared by the API and the bulk import command."""

from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import uuid
from datetime import date
from typing import Any

from . import storage
from .config import get_settings
from .db import get_conn, now_iso, transaction

LIST_SORTS = {"title", "doc_type", "document_date", "uploaded_at", "status"}


class DocumentError(Exception):
    def __init__(self, code: str, message: str, status: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    for key in ("parties", "addresses", "reference_numbers"):
        try:
            d[key] = json.loads(d[key]) if d.get(key) else []
        except json.JSONDecodeError:
            d[key] = []
    d["view_url"] = f"/files/{d['id']}/view"
    d["original_url"] = f"/files/{d['id']}/original"
    return d


ON_DUPLICATE = ("refuse", "keep", "replace")


def add_document(
    filename: str, source: storage.Source, on_duplicate: str = "refuse", replace_id: str | None = None
) -> dict[str, Any]:
    """Store one uploaded file and queue it for ingestion.

    `source` is the file's bytes or a seekable binary file. There is no size limit: the
    file is hashed and copied in chunks, so a large scan never has to fit in memory.

    on_duplicate, when the same file (same SHA-256) is already in the archive:
      refuse  - do not add it (the default; staff then choose what to do),
      keep    - add it anyway as a second copy,
      replace - add it, then delete the document `replace_id` (which must be that same file).

    Returns {id, filename, status[, replaced_id]} or {filename, error, message[, existing_id]}.
    """
    if on_duplicate not in ON_DUPLICATE:
        raise DocumentError("invalid_option", "Opțiune necunoscută pentru un fișier care există deja în arhivă.", 400)
    stream = storage.as_stream(source)
    sha, size = _hash_and_size(stream)
    if size == 0:
        return {"filename": filename, "error": "empty", "message": "Acest fișier este gol."}
    kind = storage.detect_type(stream)
    if kind is None:
        return {
            "filename": filename,
            "error": "unsupported",
            "message": "Se pot adăuga doar fișiere PDF, Word (.docx), JPG și PNG.",
        }
    mime, _ext = storage.SUPPORTED[kind]
    doc_id = str(uuid.uuid4())
    ts = now_iso()

    with get_conn() as conn:
        existing = conn.execute(
            "SELECT id FROM documents WHERE sha256 = ? ORDER BY uploaded_at", (sha,)
        ).fetchone()
        if on_duplicate == "replace":
            target = conn.execute(
                "SELECT id FROM documents WHERE id = ? AND sha256 = ?", (replace_id or "", sha)
            ).fetchone()
            if not target:
                raise DocumentError(
                    "replace_mismatch",
                    "Documentul de înlocuit nu mai există sau nu este același fișier. Nu s-a modificat nimic.",
                    409,
                )
        elif existing and on_duplicate == "refuse":
            return _duplicate(filename, existing["id"])
        storage.save_original(doc_id, mime, stream)
        try:
            with transaction(conn):
                conn.execute(
                    "INSERT INTO documents (id, original_filename, mime_type, sha256, size_bytes,"
                    " status, uploaded_at, updated_at) VALUES (?, ?, ?, ?, ?, 'queued', ?, ?)",
                    (doc_id, filename, mime, sha, size, ts, ts),
                )
                conn.execute(
                    "INSERT INTO jobs (document_id, state, created_at) VALUES (?, 'queued', ?)",
                    (doc_id, ts),
                )
        except BaseException:
            storage.delete_files(doc_id)
            raise

    result: dict[str, Any] = {"id": doc_id, "filename": filename, "status": "queued"}
    if on_duplicate == "replace":
        # The new copy is safely stored first; only then does the old one go.
        delete_document(replace_id)
        result["replaced_id"] = replace_id

    from .ingest.worker import notify_worker

    notify_worker()
    return result


def _hash_and_size(stream) -> tuple[str, int]:
    digest = hashlib.sha256()
    size = 0
    stream.seek(0)
    while chunk := stream.read(storage.CHUNK):
        digest.update(chunk)
        size += len(chunk)
    stream.seek(0)
    return digest.hexdigest(), size


def _duplicate(filename: str, existing_id: str | None) -> dict[str, Any]:
    return {
        "filename": filename,
        "error": "duplicate",
        "existing_id": existing_id,
        "message": "Acest fișier există deja în arhivă.",
    }


def get_document(doc_id: str) -> dict[str, Any]:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
    if row is None:
        raise DocumentError("not_found", "Acest document nu (mai) există.", 404)
    return _row_to_dict(row)


def list_documents(
    status: str | None = None,
    doc_type: str | None = None,
    page: int = 1,
    page_size: int = 50,
    sort: str = "document_date",
    order: str = "desc",
) -> dict[str, Any]:
    page = max(1, page)
    page_size = min(max(1, page_size), 500)
    if sort not in LIST_SORTS:
        sort = "document_date"
    direction = "ASC" if order.lower() == "asc" else "DESC"
    where, params = [], []
    if status:
        where.append("status = ?")
        params.append(status)
    if doc_type:
        where.append("doc_type = ?")
        params.append(doc_type)
    clause = f"WHERE {' AND '.join(where)}" if where else ""
    # Empty values always go last, whichever direction is chosen.
    order_by = f"({sort} IS NULL OR {sort} = '') ASC, {sort} COLLATE NOCASE {direction}, uploaded_at DESC"
    with get_conn() as conn:
        total = conn.execute(f"SELECT COUNT(*) FROM documents {clause}", params).fetchone()[0]
        rows = conn.execute(
            f"SELECT * FROM documents {clause} ORDER BY {order_by} LIMIT ? OFFSET ?",
            [*params, page_size, (page - 1) * page_size],
        ).fetchall()
    return {
        "items": [_row_to_dict(r) for r in rows],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def update_document(doc_id: str, changes: dict[str, Any]) -> dict[str, Any]:
    settings = get_settings()
    get_document(doc_id)  # 404 if missing
    sets: list[str] = []
    params: list[Any] = []
    if "title" in changes and changes["title"] is not None:
        title = str(changes["title"]).strip()
        if not title:
            raise DocumentError("invalid_title", "Titlul nu poate fi gol.")
        sets.append("title = ?")
        params.append(title[:300])
    if "doc_type" in changes and changes["doc_type"] is not None:
        if changes["doc_type"] not in settings.doc_types:
            raise DocumentError("invalid_type", "Vă rugăm să alegeți unul dintre tipurile de documente din listă.")
        sets.append("doc_type = ?")
        params.append(changes["doc_type"])
    if "document_date" in changes:
        value = changes["document_date"]
        if value in (None, ""):
            sets.append("document_date = NULL")
        else:
            value = str(value)
            try:
                if not DATE_RE.match(value):
                    raise ValueError
                date.fromisoformat(value)
            except ValueError:
                raise DocumentError("invalid_date", "Vă rugăm să introduceți data ca zi, lună și an.")
            sets.append("document_date = ?")
            params.append(value)
        sets.append("date_source = 'manual'")
    if not sets:
        raise DocumentError("nothing_to_change", "Nu era nimic de modificat.")
    sets.append("updated_at = ?")
    params.append(now_iso())
    with get_conn() as conn:
        conn.execute(f"UPDATE documents SET {', '.join(sets)} WHERE id = ?", [*params, doc_id])
    return get_document(doc_id)


def retry_document(doc_id: str) -> dict[str, Any]:
    doc = get_document(doc_id)
    if doc["status"] != "failed":
        raise DocumentError("not_failed", "Doar documentele eșuate pot fi reîncercate.", 409)
    ts = now_iso()
    with get_conn() as conn, transaction(conn):
        conn.execute(
            "UPDATE documents SET status = 'queued', error = NULL, updated_at = ? WHERE id = ?",
            (ts, doc_id),
        )
        conn.execute(
            "INSERT INTO jobs (document_id, state, created_at) VALUES (?, 'queued', ?)",
            (doc_id, ts),
        )
    from .ingest.worker import notify_worker

    # Read before waking the worker: the answer is the state this call set ("queued"),
    # not whatever the worker has already moved it to.
    queued = get_document(doc_id)
    notify_worker()
    return queued


def delete_document(doc_id: str) -> None:
    get_document(doc_id)
    with get_conn() as conn:
        # Chunks, FTS rows (via triggers) and jobs go with it (ON DELETE CASCADE).
        conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
    storage.delete_files(doc_id)
    from .embeddings import get_index

    get_index().sync()
