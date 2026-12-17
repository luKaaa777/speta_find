"""Job loop in a thread. Jobs live in the database, so they survive restarts."""

from __future__ import annotations

import json
import logging
import tempfile
import threading
import time
from pathlib import Path

from .. import archive, storage
from ..config import get_settings
from ..db import get_conn, now_iso, transaction
from ..embeddings import ModelUnavailable, get_embedder, get_index, to_blob
from . import IngestError
from .chunk import chunk_pages
from .convert import docx_text, make_view_pdf
from .extract import extract_pages, scanned_pages
from .metadata import extract_metadata
from .ocr import run_ocr

log = logging.getLogger(__name__)

_wake = threading.Event()


def notify_worker() -> None:
    _wake.set()


class DocumentGone(Exception):
    """The document was deleted while it was being processed."""


def ingest_document(doc_id: str) -> None:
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

    with tempfile.TemporaryDirectory(prefix="nf-ingest-") as tmp:
        view = Path(tmp) / "view.pdf"

        # 2. Viewable PDF
        make_view_pdf(original, doc["mime_type"], view)

        # 3. Text per page, OCR for scanned pages
        pages = extract_pages(view)
        if scanned := scanned_pages(pages):
            run_ocr(view, settings.ocr_langs, scanned)
            pages = extract_pages(view)
        if doc["mime_type"].endswith("wordprocessingml.document") and not "".join(pages).strip():
            pages = [docx_text(original)]  # python-docx fallback
        if not "".join(pages).strip():
            raise IngestError("Nu s-a găsit text lizibil în acest fișier, nici după recunoașterea textului.")

        # 4-5. Metadata with date fallback
        meta = extract_metadata(pages, doc["original_filename"], doc["uploaded_at"])
        if doc["date_source"] == "manual":  # keep a date staff already corrected
            meta.document_date, meta.date_source = doc["document_date"], "manual"

        # 6-7. Chunk and embed
        chunks = chunk_pages(pages)
        vectors = get_embedder().embed_passages([c.text for c in chunks])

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
                " status = 'ready', error = ?, updated_at = ? WHERE id = ?",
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
                    now_iso(),
                    doc_id,
                ),
            )
        archive.publish(doc_id, vectors)
    get_index().sync()


def claim_next_job() -> tuple[int, str] | None:
    with get_conn() as conn, transaction(conn):
        row = conn.execute(
            "SELECT id, document_id FROM jobs WHERE state = 'queued' ORDER BY id LIMIT 1"
        ).fetchone()
        if row is None:
            return None
        ts = now_iso()
        conn.execute(
            "UPDATE jobs SET state = 'running', attempts = attempts + 1, started_at = ? WHERE id = ?",
            (ts, row["id"]),
        )
        conn.execute(
            "UPDATE documents SET status = 'processing', error = NULL, updated_at = ? WHERE id = ?",
            (ts, row["document_id"]),
        )
        return row["id"], row["document_id"]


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
    job_id, doc_id = claimed
    try:
        archive.publish(doc_id)  # "processing", with a fresh time: not stale for other computers
        ingest_document(doc_id)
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


class Worker:
    def __init__(self) -> None:
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, name="ingest-worker", daemon=True)
        self._thread.start()

    def stop(self, timeout: float = 10) -> None:
        self._stop.set()
        _wake.set()
        if self._thread:
            self._thread.join(timeout)

    def _run(self) -> None:
        while not self._stop.is_set():
            try:
                busy = process_next_job()
            except Exception:
                log.exception("Worker loop error")
                busy = False
            if not busy:
                _wake.wait(timeout=2)
                _wake.clear()
