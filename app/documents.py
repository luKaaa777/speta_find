"""Document operations shared by the API and the bulk import command."""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import uuid
from datetime import date
from typing import Any

from . import archive, storage
from .config import get_settings
from .db import fold, get_conn, now_iso, transaction

LIST_SORTS = {"title", "doc_type", "document_date", "uploaded_at", "status"}


class DocumentError(Exception):
    def __init__(self, code: str, message: str, status: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


# A document row, plus whether this computer has a job for it.
SELECT_DOCUMENT = (
    "SELECT documents.*, EXISTS (SELECT 1 FROM jobs WHERE jobs.document_id = documents.id"
    " AND jobs.state IN ('queued', 'running')) AS local_job FROM documents"
)


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    local_job = bool(d.pop("local_job", False))
    # Failed, or left half-done by another computer long ago (see retry_document).
    d["can_retry"] = d["status"] == "failed" or (not local_job and archive.is_stale(d))
    for key in ("parties", "addresses", "reference_numbers", "edited"):
        try:
            d[key] = json.loads(d[key]) if d.get(key) else []
        except json.JSONDecodeError:
            d[key] = []
    d["view_url"] = f"/files/{d['id']}/view"
    d["original_url"] = f"/files/{d['id']}/original"
    return d


ON_DUPLICATE = ("refuse", "keep", "replace")


def add_document(
    filename: str,
    source: storage.Source,
    on_duplicate: str = "refuse",
    replace_id: str | None = None,
    in_place: str | None = None,
) -> dict[str, Any]:
    """Put one file into the open archive folder and queue it for processing.

    `source` is the file's bytes or a seekable binary file. There is no size limit: the
    file is hashed and copied in chunks, so a large scan never has to fit in memory.
    `in_place` is the path of a file that is already in the archive folder (the import of a
    folder's existing files): it is registered where it is instead of being copied.

    on_duplicate, when the same file (same SHA-256) is already in the archive:
      refuse  - do not add it (the default; staff then choose what to do),
      keep    - add it anyway as a second copy,
      replace - add it, then delete the document `replace_id` (which must be that same file).

    Returns {id, filename, status[, replaced_id]} or {filename, error, message[, existing_id]}.
    """
    if on_duplicate not in ON_DUPLICATE:
        raise DocumentError("invalid_option", "Opțiune necunoscută pentru un fișier care există deja în arhivă.", 400)
    archive.current()  # fails clearly when no archive folder is available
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

    with archive.lock(), get_conn() as conn:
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
        rel = in_place or storage.save_original(filename, kind, stream)
        try:
            with transaction(conn):
                conn.execute(
                    "INSERT INTO documents (id, original_filename, mime_type, sha256, size_bytes,"
                    " status, uploaded_at, updated_at, file_path) VALUES (?, ?, ?, ?, ?, 'queued', ?, ?, ?)",
                    (doc_id, filename, mime, sha, size, ts, ts, rel),
                )
                conn.execute(
                    "INSERT INTO jobs (document_id, state, created_at) VALUES (?, 'queued', ?)",
                    (doc_id, ts),
                )
            archive.publish(doc_id)  # other computers see it at once, as being processed
        except BaseException:
            conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
            archive.remove_derived(doc_id)
            if not in_place:
                archive.current().original_path(rel).unlink(missing_ok=True)
            raise

    result: dict[str, Any] = {"id": doc_id, "filename": filename, "status": "queued", "file_path": rel}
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
        row = conn.execute(f"{SELECT_DOCUMENT} WHERE id = ?", (doc_id,)).fetchone()
    if row is None:
        raise DocumentError("not_found", "Acest document nu (mai) există.", 404)
    return _row_to_dict(row)


# What the search box of the documents list looks in.
SEARCH_FIELDS = ("title", "original_filename", "parties", "reference_numbers", "addresses", "file_path")


def list_documents(
    status: str | None = None,
    doc_type: str | None = None,
    page: int = 1,
    page_size: int = 50,
    sort: str = "document_date",
    order: str = "desc",
    q: str | None = None,
) -> dict[str, Any]:
    """One page of the documents list. `q` keeps the documents whose title, file name,
    parties, reference numbers or addresses contain every word of it, ignoring case and
    diacritics."""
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
    haystack = " || ' ' || ".join(f"coalesce({f}, '')" for f in SEARCH_FIELDS)
    for word in fold(q or "").split()[:10]:
        where.append(f"instr(fold({haystack}), ?) > 0")
        params.append(word)
    clause = f"WHERE {' AND '.join(where)}" if where else ""
    # Empty values always go last, whichever direction is chosen.
    order_by = f"({sort} IS NULL OR {sort} = '') ASC, {sort} COLLATE NOCASE {direction}, uploaded_at DESC"
    with get_conn() as conn:
        total = conn.execute(f"SELECT COUNT(*) FROM documents {clause}", params).fetchone()[0]
        rows = conn.execute(
            f"{SELECT_DOCUMENT} {clause} ORDER BY {order_by} LIMIT ? OFFSET ?",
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
    doc = get_document(doc_id)  # 404 if missing
    sets: list[str] = []
    params: list[Any] = []
    edited = set(doc["edited"])
    if "title" in changes and changes["title"] is not None:
        title = str(changes["title"]).strip()
        if not title:
            raise DocumentError("invalid_title", "Titlul nu poate fi gol.")
        sets.append("title = ?")
        params.append(title[:300])
        if title[:300] != doc["title"]:
            edited.add("title")
    if "doc_type" in changes and changes["doc_type"] is not None:
        if changes["doc_type"] not in settings.doc_types:
            raise DocumentError("invalid_type", "Vă rugăm să alegeți unul dintre tipurile de documente din listă.")
        sets.append("doc_type = ?")
        params.append(changes["doc_type"])
        if changes["doc_type"] != doc["doc_type"]:
            edited.add("doc_type")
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
    # Kept when the language model reads the document again (see redo_details).
    sets.append("edited = ?")
    params.append(json.dumps(sorted(edited)))
    sets.append("updated_at = ?")
    params.append(now_iso())
    with archive.lock():
        with get_conn() as conn:
            conn.execute(f"UPDATE documents SET {', '.join(sets)} WHERE id = ?", [*params, doc_id])
        archive.publish(doc_id)
    return get_document(doc_id)


def retry_document(doc_id: str) -> dict[str, Any]:
    """Process a failed document again; also one that another computer started long ago
    and never finished (it was switched off, say)."""
    if not get_document(doc_id)["can_retry"]:
        raise DocumentError("not_failed", "Doar documentele eșuate pot fi reîncercate.", 409)
    ts = now_iso()
    with archive.lock():
        with get_conn() as conn, transaction(conn):
            conn.execute(
                "UPDATE documents SET status = 'queued', error = NULL, updated_at = ? WHERE id = ?",
                (ts, doc_id),
            )
            conn.execute(
                "INSERT INTO jobs (document_id, state, created_at) VALUES (?, 'queued', ?)",
                (doc_id, ts),
            )
        archive.publish(doc_id)
    from .ingest.worker import notify_worker

    # Read before waking the worker: the answer is the state this call set ("queued"),
    # not whatever the worker has already moved it to.
    queued = get_document(doc_id)
    notify_worker()
    return queued


def retry_all_failed() -> dict[str, int]:
    """The "Reîncearcă erorile" button: files that failed are processed again, and files whose
    details the model did not give (its service overloaded, say) are read again."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT id, status FROM documents WHERE status IN ('failed', 'processing', 'queued') ORDER BY uploaded_at"
        ).fetchall()
    files = 0
    for row in rows:
        if row["status"] != "ready" and get_document(row["id"])["can_retry"]:
            retry_document(row["id"])
            files += 1
    return {"files": files, "details": retry_missing_details()}


def retry_missing_details() -> int:
    """Read again the documents whose details the model did not give (its service overloaded,
    Ollama not running...). Also done at every start. Returns how many were queued."""
    from .ingest.worker import notify_worker, queue_details
    from .llm import get_llm

    if get_llm().provider == "off":  # with no model there is nothing to read again
        return 0
    with get_conn() as conn:
        ids = [
            r[0]
            for r in conn.execute(
                "SELECT id FROM documents WHERE status = 'ready' AND error IS NOT NULL"
                " AND details IS NOT 'pending' ORDER BY uploaded_at"
            )
        ]
    count = queue_details(ids)
    notify_worker()
    return count


def _redo_error(doc: dict[str, Any]) -> str | None:
    """Why the language model cannot read this document again now, if it cannot."""
    if doc["status"] != "ready":
        return "Detaliile se pot recompleta doar pentru documentele gata de căutare."
    if doc.get("details") == "pending":
        return "Detaliile acestui document se completează deja."
    return None


def _llm_or_error() -> None:
    from .llm import get_llm

    if get_llm().provider == "off":
        raise DocumentError(
            "no_model",
            "Nu este ales niciun model de limbaj. Alegeți unul în Setări, apoi încercați din nou.",
            409,
        )


def redo_details(doc_id: str) -> dict[str, Any]:
    """Have the language model read a document again for its title, type, date and parties
    (after switching to a better model, say). What staff changed by hand stays as they set it."""
    _llm_or_error()
    if (reason := _redo_error(get_document(doc_id))) is not None:
        raise DocumentError("cannot_redo", reason, 409)
    from .ingest.worker import notify_worker, queue_details

    if not queue_details([doc_id]):
        raise DocumentError("cannot_redo", "Acest document nu mai poate fi citit din nou acum.", 409)
    queued = get_document(doc_id)
    notify_worker()
    return queued


def redo_all_details() -> dict[str, Any]:
    """redo_details for every document that is ready. Returns how many were queued."""
    _llm_or_error()
    from .ingest.worker import notify_worker, queue_details

    with get_conn() as conn:
        ids = [
            r[0]
            for r in conn.execute(
                "SELECT id FROM documents WHERE status = 'ready' AND details IS NOT 'pending' ORDER BY uploaded_at"
            )
        ]
    count = queue_details(ids)
    notify_worker()
    return {"queued": count}


def delete_document(doc_id: str) -> None:
    """Take a document out of the archive. Its file is moved to the folder's Șterse
    subfolder, so it can still be recovered by hand."""
    doc = get_document(doc_id)
    with archive.lock():
        archive.move_to_deleted(doc.get("file_path"))
        archive.remove_derived(doc_id)
        with get_conn() as conn:
            # Chunks, FTS rows (via triggers) and jobs go with it (ON DELETE CASCADE).
            conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
    from .embeddings import get_index

    get_index().sync()


def import_existing() -> dict[str, Any]:
    """Add the files already in the archive folder that are not in the archive yet (where
    they are: nothing is copied). Șterse/ and hidden folders are left out."""
    from pathlib import Path

    current = archive.current()
    with get_conn() as conn:
        known = {r[0] for r in conn.execute("SELECT file_path FROM documents WHERE file_path IS NOT NULL")}
    found: list[str] = []
    for dirpath, dirnames, filenames in os.walk(current.root):
        here = Path(dirpath).relative_to(current.root)
        dirnames[:] = sorted(
            d for d in dirnames if not d.startswith(".") and not (here == Path(".") and d == archive.DELETED_DIR)
        )
        for name in sorted(filenames):
            if name.startswith(".") or Path(name).suffix.lower() not in storage.SUPPORTED_EXTENSIONS:
                continue
            rel = (here / name).as_posix()
            if rel not in known:
                found.append(rel)
    added, duplicates, refused = 0, [], []
    for rel in found:
        try:
            with current.original_path(rel).open("rb") as fh:
                result = add_document(Path(rel).name, fh, in_place=rel)
        except OSError:
            refused.append({"file": rel, "message": "Fișierul nu a putut fi citit."})
            continue
        if "id" in result:
            added += 1
        elif result.get("error") == "duplicate":
            duplicates.append(rel)
        else:
            refused.append({"file": rel, "message": result.get("message", "")})
    return {"found": len(found), "added": added, "duplicates": duplicates, "refused": refused}
