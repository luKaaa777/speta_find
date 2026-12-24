"""Job loops in threads. Jobs live in the database, so they survive restarts.

A document is processed in two steps, each with its own queue:

- ingest: the viewing copy, OCR, the text and the vectors. The document is then ready:
  viewable and searchable, with quick details (the file name as title, a date found in
  the text).
- details: the language model reads the document for its title, type, date and parties.
  On a computer without a graphics card this takes most of the time, so it runs in its
  own thread while the next document's first step goes ahead. An online service answers
  several requests at once, so with one, more threads read details side by side.
"""

from __future__ import annotations

import json
import logging
import sys
import tempfile
import threading
import time
from pathlib import Path

from .. import archive, storage
from ..config import get_settings
from ..db import get_conn, now_iso, transaction
from ..embeddings import ModelUnavailable, get_embedder, get_index, to_blob
from ..llm import get_llm
from . import IngestError
from .chunk import CHUNK_OVERLAP, chunk_pages
from .convert import docx_text, make_view_pdf
from .extract import extract_pages, scanned_pages
from .metadata import document_text, metadata_from_text, quick_metadata
from .ocr import run_ocr

log = logging.getLogger(__name__)

_wake = threading.Event()  # ingest queue
_wake_details = threading.Event()


def notify_worker() -> None:
    _wake.set()
    _wake_details.set()


class DocumentGone(Exception):
    """The document was deleted while it was being processed."""


def ingest_document(doc_id: str, job_id: int | None = None) -> None:
    """Steps 2-8 of the ingestion pipeline (step 1, saving, happens at upload).

    The work happens in a temporary folder on this computer. Only the results go to the
    archive folder, which may be on a NAS: the viewer copy and the vectors first, the
    record last, so other computers never see a record whose files are not there yet."""
    settings = get_settings()
    current = archive.current()
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
    if row is None:
        raise DocumentGone(doc_id)
    doc = dict(row)
    original = storage.original_path(doc)
    if not original.exists():
        raise IngestError("Fișierul acestei spețe lipsește din folderul arhivei; poate a fost mutat sau redenumit.")

    started = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="nf-ingest-") as tmp:
        view = Path(tmp) / "view.pdf"

        # 2. Viewable PDF
        make_view_pdf(original, doc["mime_type"], view)
        viewed = time.perf_counter()

        # 3. Text per page, OCR for scanned pages
        pages = extract_pages(view)
        if scanned := scanned_pages(pages):
            run_ocr(view, settings.ocr_langs, scanned)
            pages = extract_pages(view)
        if doc["mime_type"].endswith("wordprocessingml.document") and not "".join(pages).strip():
            pages = [docx_text(original)]  # python-docx fallback
        if not "".join(pages).strip():
            raise IngestError("Nu s-a găsit text lizibil în acest fișier, nici după recunoașterea textului.")
        read = time.perf_counter()

        # 4-5. Metadata with date fallback. With a language model, its details come in a
        # second job (see the module docstring); without one, they are only the quick ones.
        text = document_text(pages)
        later = get_llm().provider != "off"
        if later:
            meta = quick_metadata(text, doc["original_filename"], doc["uploaded_at"])
        else:
            meta = metadata_from_text(text, doc["original_filename"], doc["uploaded_at"])
        if doc["date_source"] == "manual":  # keep a date staff already corrected
            meta.document_date, meta.date_source = doc["document_date"], "manual"

        # 6-7. Chunk and embed
        chunks = chunk_pages(pages)
        vectors = get_embedder().embed_passages([c.text for c in chunks])
        embedded = time.perf_counter()

        # 8. Publish to the folder and index here
        with view.open("rb") as f:
            archive.write_atomic(current.view_path(doc_id), f)

    with archive.lock():
        with get_conn() as conn, transaction(conn):
            if conn.execute("SELECT 1 FROM documents WHERE id = ?", (doc_id,)).fetchone() is None:
                raise DocumentGone(doc_id)
            conn.execute("DELETE FROM chunks WHERE document_id = ?", (doc_id,))
            conn.executemany(
                "INSERT INTO chunks (document_id, page, chunk_index, text, embedding) VALUES (?, ?, ?, ?, ?)",
                [(doc_id, c.page, c.index, c.text, to_blob(v)) for c, v in zip(chunks, vectors)],
            )
            conn.execute(
                "UPDATE documents SET page_count = ?, title = ?, doc_type = ?, document_date = ?,"
                " date_source = ?, parties = ?, addresses = ?, reference_numbers = ?,"
                " status = 'ready', error = ?, details = ?, updated_at = ? WHERE id = ?",
                (
                    len(pages),
                    meta.title,
                    meta.doc_type,
                    meta.document_date,
                    meta.date_source,
                    json.dumps(meta.parties, ensure_ascii=False),
                    json.dumps(meta.addresses, ensure_ascii=False),
                    json.dumps(meta.reference_numbers, ensure_ascii=False),
                    meta.warning,
                    "pending" if later else None,
                    now_iso(),
                    doc_id,
                ),
            )
            conn.execute("DELETE FROM jobs WHERE document_id = ? AND kind = 'details' AND state = 'queued'", (doc_id,))
            # Finished in the same write as the result: nothing sees the result with the job still running.
            conn.execute("UPDATE jobs SET state = 'done', finished_at = ? WHERE id = ?", (now_iso(), job_id))
            if later:
                conn.execute(
                    "INSERT INTO jobs (document_id, state, kind, payload, created_at) VALUES (?, 'queued', 'details', ?, ?)",
                    (doc_id, text, now_iso()),
                )
        archive.publish(doc_id, vectors)
    get_index().sync()
    log.info(
        "Document %s ready in %.1f s: viewing copy %.1f s, text %.1f s (OCR of %d page(s)), vectors %.1f s (%d chunks)",
        doc_id, time.perf_counter() - started, viewed - started, read - viewed, len(scanned), embedded - read, len(chunks),
    )
    if later:
        _wake_details.set()


def _join_overlapping(pieces: list[str]) -> str:
    """A page's text again from its chunks, which overlap (see chunk.split_text)."""
    text = ""
    for piece in pieces:
        overlap = next(
            (n for n in range(min(len(text), len(piece), CHUNK_OVERLAP + 60), 0, -1) if text.endswith(piece[:n])),
            0,
        )
        text = f"{text} {piece[overlap:]}" if text and not overlap else text + piece[overlap:]
    return text


def stored_text(doc_id: str) -> str:
    """What the language model reads, made again from the text kept for searching, so a
    document can be read again without its file being processed again."""
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT page, text FROM chunks WHERE document_id = ? ORDER BY chunk_index", (doc_id,)
        ).fetchall()
    by_page: dict[int, list[str]] = {}
    for row in rows:
        by_page.setdefault(row["page"], []).append(row["text"])
    if not by_page:
        return ""
    pages = [_join_overlapping(by_page.get(n, [])) for n in range(1, max(by_page) + 1)]
    return document_text(pages)


def queue_details(doc_ids: list[str]) -> int:
    """Queue the language model's reading of documents that are ready (again: after a
    better model was chosen, say). Each shows as "details pending" here and on the other
    computers until it is done. Returns how many were queued."""
    count = 0
    for doc_id in doc_ids:
        text = stored_text(doc_id)
        if not text.strip():
            continue
        with archive.lock():
            with get_conn() as conn, transaction(conn):
                changed = conn.execute(
                    "UPDATE documents SET details = 'pending', updated_at = ? WHERE id = ?"
                    " AND status = 'ready' AND details IS NOT 'pending'",
                    (now_iso(), doc_id),
                ).rowcount
                if changed:
                    conn.execute(
                        "INSERT INTO jobs (document_id, state, kind, payload, created_at) VALUES (?, 'queued', 'details', ?, ?)",
                        (doc_id, text, now_iso()),
                    )
            if changed:
                archive.publish(doc_id)
                count += 1
    return count


def fill_details(doc_id: str, text: str, job_id: int | None = None) -> None:
    """The language model's details for a document that is already ready. Whatever staff
    changed by hand stays as they set it, and when the model gives no answer (a free
    plan's limit, say) the details the document has are kept."""
    with get_conn() as conn:
        row = conn.execute("SELECT original_filename, uploaded_at FROM documents WHERE id = ?", (doc_id,)).fetchone()
    if row is None:
        raise DocumentGone(doc_id)
    started = time.perf_counter()
    meta = metadata_from_text(text, row["original_filename"], row["uploaded_at"])
    with archive.lock():
        with get_conn() as conn:
            doc = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
        if doc is None:
            raise DocumentGone(doc_id)
        if doc["details"] != "pending":
            with get_conn() as conn:
                conn.execute("UPDATE jobs SET state = 'done', payload = NULL, finished_at = ? WHERE id = ?", (now_iso(), job_id))
            return
        try:
            edited = set(json.loads(doc["edited"] or "[]"))
        except (TypeError, ValueError):
            edited = set()
        if meta.warning:  # no answer from the model: keep what the document has
            changes = {"error": meta.warning, "details": None, "updated_at": now_iso()}
        else:
            date, source = meta.document_date, meta.date_source
            if doc["date_source"] == "manual":
                date, source = doc["document_date"], "manual"
            changes = {
                "title": doc["title"] if "title" in edited else meta.title,
                "doc_type": doc["doc_type"] if "doc_type" in edited else meta.doc_type,
                "document_date": date,
                "date_source": source,
                "parties": json.dumps(meta.parties, ensure_ascii=False),
                "addresses": json.dumps(meta.addresses, ensure_ascii=False),
                "reference_numbers": json.dumps(meta.reference_numbers, ensure_ascii=False),
                "error": None,
                "details": None,
                "updated_at": now_iso(),
            }
        # The folder's record first, then this computer's index together with the job: once
        # the document shows as done here, the folder has it and no job is left running.
        # Staff edits wait for the archive lock, so none can come in between.
        archive.publish(doc_id, changes=changes)
        with get_conn() as conn, transaction(conn):
            if conn.execute("SELECT 1 FROM documents WHERE id = ?", (doc_id,)).fetchone() is None:
                raise DocumentGone(doc_id)
            conn.execute(
                f"UPDATE documents SET {', '.join(f'{k} = ?' for k in changes)} WHERE id = ?",
                [*changes.values(), doc_id],
            )
            conn.execute(
                "UPDATE jobs SET state = 'done', payload = NULL, finished_at = ? WHERE id = ?", (now_iso(), job_id)
            )
    log.info("Details of document %s in %.1f s", doc_id, time.perf_counter() - started)


def claim_next_job(kind: str = "ingest") -> tuple[int, str, str | None] | None:
    with get_conn() as conn, transaction(conn):
        row = conn.execute(
            "SELECT id, document_id, payload FROM jobs WHERE state = 'queued' AND kind = ? ORDER BY id LIMIT 1",
            (kind,),
        ).fetchone()
        if row is None:
            return None
        ts = now_iso()
        conn.execute(
            "UPDATE jobs SET state = 'running', attempts = attempts + 1, started_at = ? WHERE id = ?",
            (ts, row["id"]),
        )
        if kind == "ingest":
            conn.execute(
                "UPDATE documents SET status = 'processing', error = NULL, updated_at = ? WHERE id = ?",
                (ts, row["document_id"]),
            )
        return row["id"], row["document_id"], row["payload"]


def _finish(job_id: int, doc_id: str, error: str | None) -> None:
    ts = now_iso()
    with get_conn() as conn, transaction(conn):
        conn.execute(
            "UPDATE jobs SET state = ?, finished_at = ? WHERE id = ?",
            ("failed" if error else "done", ts, job_id),
        )
        if error:
            conn.execute(
                "UPDATE documents SET status = 'failed', error = ?, updated_at = ? WHERE id = ?",
                (error, ts, doc_id),
            )
    if error:
        try:
            archive.publish(doc_id)  # other computers see the failure and its reason
        except (OSError, archive.ArchiveError) as exc:
            log.warning("Could not record the failure in the archive folder: %s", type(exc).__name__)


_model_retry_at = 0.0


def _model_ready() -> bool:
    """Load the embedding model before taking a job. While it cannot be downloaded (no
    internet on first start) the jobs stay queued and it is tried again each minute."""
    global _model_retry_at
    if time.monotonic() < _model_retry_at:
        return False
    try:
        get_embedder()
        return True
    except ModelUnavailable:
        _model_retry_at = time.monotonic() + 60
        return False


def process_next_job() -> bool:
    """Run one queued job. Returns False when the queue is empty (or the archive folder or
    the embedding model is not available yet: the jobs wait until it is)."""
    if not archive.is_open() or not _model_ready():
        return False
    claimed = claim_next_job()
    if claimed is None:
        return False
    job_id, doc_id, _ = claimed
    try:
        archive.publish(doc_id)  # "processing", with a fresh time: not stale for other computers
        ingest_document(doc_id, job_id)
    except DocumentGone:
        # Deleted while being processed: drop what was written for it meanwhile.
        try:
            archive.remove_derived(doc_id)
        except (OSError, archive.ArchiveError):
            pass
        return True
    except IngestError as exc:
        log.info("Document %s failed: %s", doc_id, exc)
        _finish(job_id, doc_id, str(exc))
        return True
    except Exception as exc:  # anything unexpected still ends as a visible failure
        # Log the type only: exception messages can quote document content.
        log.error("Document %s failed unexpectedly: %s", doc_id, type(exc).__name__)
        _finish(job_id, doc_id, f"Processing failed unexpectedly ({type(exc).__name__}). Try again, or check the server log.")
        return True
    _finish(job_id, doc_id, None)
    return True


def _details_wait() -> bool:
    """Whether the details queue should wait: no archive folder, a search is using the
    model (staff wait for it; details do not), or the model is still being downloaded."""
    from ..search.pipeline import searches_running

    if not archive.is_open() or searches_running():
        return True
    main = sys.modules.get("app.main")
    try:
        return bool(main and main.pull_status().get("running"))
    except Exception:  # noqa: BLE001 - only a hint
        return False


DETAILS_THREADS_ONLINE = 3


def process_next_details_job(extra: bool = False) -> bool:
    """Ask the language model for one document's details. Returns False when there is
    nothing to do now. An extra thread only works with an online model: a local model
    answers one request at a time anyway."""
    if (extra and get_llm().provider != "online") or _details_wait():
        return False
    claimed = claim_next_job("details")
    if claimed is None:
        return False
    job_id, doc_id, text = claimed
    state = "done"
    try:
        fill_details(doc_id, text or "", job_id)
    except DocumentGone:
        return True  # its jobs went with it
    except Exception as exc:  # the document stays ready, with its quick details
        log.error("Details of document %s failed unexpectedly: %s", doc_id, type(exc).__name__)
        state = "failed"
        with archive.lock():
            with get_conn() as conn:
                conn.execute("UPDATE documents SET details = NULL WHERE id = ?", (doc_id,))
            try:
                archive.publish(doc_id)
            except (OSError, archive.ArchiveError):
                pass
    if state == "failed":
        with get_conn() as conn:
            conn.execute(
                "UPDATE jobs SET state = 'failed', payload = NULL, finished_at = ? WHERE id = ?", (now_iso(), job_id)
            )
    return True


class Worker:
    def __init__(self) -> None:
        self._stop = threading.Event()
        self._threads: list[threading.Thread] = []

    def start(self) -> None:
        loops = [("ingest-worker", process_next_job, _wake), ("details-worker", process_next_details_job, _wake_details)]
        for n in range(2, DETAILS_THREADS_ONLINE + 1):
            loops.append((f"details-worker-{n}", lambda: process_next_details_job(extra=True), _wake_details))
        for name, step, wake in loops:
            thread = threading.Thread(target=self._run, args=(step, wake), name=name, daemon=True)
            thread.start()
            self._threads.append(thread)

    def stop(self, timeout: float = 10) -> None:
        self._stop.set()
        _wake.set()
        _wake_details.set()
        for thread in self._threads:
            thread.join(timeout)

    def _run(self, step, wake: threading.Event) -> None:
        while not self._stop.is_set():
            try:
                busy = step()
            except Exception:
                log.exception("Worker loop error")
                busy = False
            if not busy:
                wake.wait(timeout=2)
                wake.clear()
