"""The archive folder: the spețe themselves, plus everything computed from them.

Layout (FORMAT 1):

  <folder>/                              the files, under their own names (subfolders allowed)
  <folder>/Șterse/                       files deleted in the app: kept, ignored by the app
  <folder>/.arhiva/arhiva.json           {"format", "id", "created_at", "embedding_model"}
  <folder>/.arhiva/spete/<id>.json       one record per file: details, status, text chunks
  <folder>/.arhiva/vectori/<id>.npy      the chunks' vectors (float32, one row per chunk)
  <folder>/.arhiva/vizualizare/<id>.pdf  the PDF shown in the viewer (with the OCR text)

Whoever receives the folder opens it and works at once: nothing is recomputed.

The folder may sit on a NAS used by several computers at the same time. There is no shared
database (SQLite must not be shared over a network drive). Every computer keeps its own copy
of the index in its local database and reads new or changed records from the folder (sync).
Each record is written by replacing the whole file, so a reader sees the old or the new
version, never half of one; it is written last, after its vectors and viewer copy.

Everything read from a folder is treated as untrusted: ids must be UUIDs and file paths must
stay inside the folder, so a folder received from someone else cannot reach other files.
"""

from __future__ import annotations

import io
import json
import logging
import os
import re
import shutil
import socket
import sqlite3
import threading
import uuid
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path, PurePosixPath
from typing import Any, BinaryIO

import numpy as np

from . import __version__
from .config import get_settings
from .db import get_conn, now_iso, transaction

log = logging.getLogger(__name__)

FORMAT = 1
META_DIR = ".arhiva"
DELETED_DIR = "Șterse"
DEFAULT_NAME = "Arhiva Notarială"
SYNC_SECONDS = 60
# A record another computer left "queued" or "processing" this long ago may be taken over.
STALE_AFTER = timedelta(minutes=30)

UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
# Characters Windows and most NAS shares do not allow in names.
BAD_NAME_CHARS = re.compile(r'[\\/:*?"<>|\x00-\x1f]')
RESERVED_NAMES = {"con", "prn", "aux", "nul", *(f"com{i}" for i in range(1, 10)), *(f"lpt{i}" for i in range(1, 10))}

RECORD_FIELDS = (
    "id", "file_path", "original_filename", "mime_type", "sha256", "size_bytes", "page_count",
    "title", "doc_type", "document_date", "date_source", "parties", "addresses",
    "reference_numbers", "status", "error", "uploaded_at", "updated_at", "details", "edited",
)
EDITABLE = ("title", "doc_type")  # details staff can change by hand, besides the date
LIST_FIELDS = ("parties", "addresses", "reference_numbers")
STATUSES = ("queued", "processing", "ready", "failed")
DATE_SOURCES = ("llm", "regex", "upload", "manual")


class ArchiveError(Exception):
    def __init__(self, code: str, message: str, status: int = 400):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status = status


@dataclass(frozen=True)
class Archive:
    root: Path
    id: str

    @property
    def meta_dir(self) -> Path:
        return self.root / META_DIR

    @property
    def records_dir(self) -> Path:
        return self.meta_dir / "spete"

    @property
    def vectors_dir(self) -> Path:
        return self.meta_dir / "vectori"

    @property
    def views_dir(self) -> Path:
        return self.meta_dir / "vizualizare"

    def record_path(self, doc_id: str) -> Path:
        return self.records_dir / f"{_checked_id(doc_id)}.json"

    def vectors_path(self, doc_id: str) -> Path:
        return self.vectors_dir / f"{_checked_id(doc_id)}.npy"

    def view_path(self, doc_id: str) -> Path:
        return self.views_dir / f"{_checked_id(doc_id)}.pdf"

    def original_path(self, rel: str | None) -> Path:
        """A file of the archive from its path relative to the folder; never outside it."""
        if not rel:
            raise ArchiveError("missing", "Fișierul acestei spețe nu este cunoscut.", 404)
        parts = PurePosixPath(rel).parts
        if not parts or any(p in ("", ".", "..") for p in parts) or parts[0] == META_DIR or rel.startswith("/"):
            raise ArchiveError("bad_path", "Calea fișierului din arhivă nu este validă.", 400)
        path = self.root.joinpath(*parts)
        if not path.resolve().is_relative_to(self.root.resolve()):
            raise ArchiveError("bad_path", "Calea fișierului din arhivă nu este validă.", 400)
        return path


def _checked_id(doc_id: str) -> str:
    if not UUID_RE.match(doc_id or ""):
        raise ArchiveError("bad_id", "Identificator de document nevalid.", 400)
    return doc_id


# ---------------------------------------------------------------------------
# Files: whole-file replacement, so a reader on another computer never sees half a file

def write_atomic(path: Path, data: bytes | BinaryIO) -> None:
    tmp = path.with_name(f".{path.name}.{uuid.uuid4().hex[:8]}.part")
    try:
        with open(tmp, "wb") as out:
            if isinstance(data, (bytes, bytearray)):
                out.write(data)
            else:
                shutil.copyfileobj(data, out, 1024 * 1024)
            out.flush()
            os.fsync(out.fileno())
        os.replace(tmp, path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def _sig(stat: os.stat_result) -> str:
    return f"{stat.st_size}:{stat.st_mtime_ns}"


def safe_filename(filename: str, extensions: tuple[str, ...]) -> tuple[str, str]:
    """(stem, suffix) usable on Windows, macOS, Linux and NAS shares."""
    name = BAD_NAME_CHARS.sub("_", PurePosixPath(filename.replace("\\", "/")).name).strip(" .")
    stem, suffix = os.path.splitext(name)
    if suffix.lower() not in extensions:
        stem, suffix = name, extensions[0]
    stem = stem.strip(" .")[:150] or "fisier"
    if stem.lower() in RESERVED_NAMES:
        stem = f"_{stem}"
    return stem, suffix


def reserve_name(directory: Path, stem: str, suffix: str) -> Path:
    """Create an empty file with a free name: "nume.pdf", else "nume (2).pdf", …

    Exclusive creation works on network shares too, so two computers adding a file with the
    same name at the same moment get different names."""
    directory.mkdir(parents=True, exist_ok=True)
    for n in range(1, 10_000):
        path = directory / (f"{stem}{suffix}" if n == 1 else f"{stem} ({n}){suffix}")
        try:
            fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o664)
        except FileExistsError:
            continue
        os.close(fd)
        return path
    raise ArchiveError("no_name", "Nu s-a găsit un nume liber pentru fișier în folderul arhivei.", 500)


# ---------------------------------------------------------------------------
# Opening and creating archives

def _exists(path: Path) -> bool:
    """Path.exists(), but False where this user may not look (Python 3.12 raises there):
    a Windows share often holds folders the NAS user cannot open."""
    try:
        return path.exists()
    except OSError:
        return False


def _is_dir(path: Path) -> bool:
    try:
        return path.is_dir()
    except OSError:
        return False


def _is_archive(path: Path) -> bool:
    return _exists(path / META_DIR / "arhiva.json")


NOT_WRITABLE = "Aplicația nu poate scrie în acest folder. Dacă este pe NAS, verificați că utilizatorul NAS are drept de scriere."


def load_archive(path: Path, create: bool) -> Archive:
    meta_file = path / META_DIR / "arhiva.json"
    if not _is_dir(path):
        raise ArchiveError("unavailable", "Folderul arhivei nu poate fi accesat. Dacă este pe NAS, verificați conexiunea.", 503)
    if not _exists(meta_file):
        if not create:
            raise ArchiveError("not_archive", "Acest folder nu este o arhivă.", 400)
        meta = {
            "format": FORMAT,
            "id": str(uuid.uuid4()),
            "created_at": now_iso(),
            "app_version": __version__,
            "embedding_model": get_settings().embedding_model,
        }
        try:
            meta_file.parent.mkdir(exist_ok=True)
            # Exclusive: if another computer created it at the same moment, use theirs.
            with open(meta_file, "x", encoding="utf-8") as f:
                json.dump(meta, f, ensure_ascii=False, indent=2)
        except FileExistsError:
            pass
        except OSError as exc:
            raise ArchiveError("not_writable", NOT_WRITABLE, 403) from exc
    try:
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        archive_id = str(meta["id"])
        fmt = int(meta.get("format", 0))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ArchiveError("damaged", "Descrierea arhivei (.arhiva/arhiva.json) lipsește sau este deteriorată.", 400) from exc
    if fmt > FORMAT:
        raise ArchiveError(
            "too_new", "Această arhivă a fost creată de o versiune mai nouă a aplicației. Actualizați aplicația pentru a o deschide.", 400
        )
    archive = Archive(path, archive_id)
    try:
        for d in (archive.records_dir, archive.vectors_dir, archive.views_dir):
            d.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise ArchiveError("not_writable", NOT_WRITABLE, 403) from exc
    return archive


# Serialises sync with adds, edits and deletes in this process.
_lock = threading.RLock()
_current: Archive | None = None
_last_error: str | None = None
_last_sync: str | None = None


def reset() -> None:
    """Forget the open archive (tests, which switch DATA_DIR between runs)."""
    global _current, _last_error, _last_sync
    _current = _last_error = _last_sync = None


def lock() -> threading.RLock:
    return _lock


def current() -> Archive:
    if _current is None:
        raise ArchiveError("no_archive", _last_error or "Nu este deschisă nicio arhivă. Alegeți un folder în Setări.", 503)
    return _current


def is_open() -> bool:
    return _current is not None


def _setting(key: str) -> Any:
    with get_conn() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return json.loads(row["value"]) if row else None


def _save_setting(conn: sqlite3.Connection, key: str, value: Any) -> None:
    conn.execute(
        "INSERT INTO settings (key, value, updated_at) VALUES (?, ?, ?)"
        " ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
        (key, json.dumps(value, ensure_ascii=False), now_iso()),
    )


def startup() -> None:
    """Open the archive used last. On the very first start, create one in the first location
    (and move into it what an older version of the app kept in its data folder)."""
    global _last_error
    path = _setting("archive_path")
    if path is None:
        path = str(get_settings().default_archive or get_settings().roots()[0][1] / DEFAULT_NAME)
        Path(path).mkdir(parents=True, exist_ok=True)
    try:
        activate(Path(path))
    except ArchiveError as exc:
        _last_error = exc.message
        log.warning("Archive folder not available: %s", exc.message)


def reopen() -> None:
    """Try again to open the saved archive (e.g. once the NAS is reachable again)."""
    if _current is None and _setting("archive_path"):
        startup()


def activate(path: Path) -> Archive:
    """Make `path` the open archive. Another archive replaces this computer's index copy."""
    global _current, _last_error
    with _lock:
        archive = load_archive(path, create=True)
        if _current is None or _current.id != archive.id:
            with get_conn() as conn:
                saved_id = conn.execute("SELECT value FROM settings WHERE key = 'archive_id'").fetchone()
                saved_id = json.loads(saved_id["value"]) if saved_id else None
                busy = conn.execute(
                    "SELECT COUNT(*) FROM jobs WHERE state IN ('queued', 'running')"
                ).fetchone()[0]
            if saved_id != archive.id:
                if saved_id is None and _has_legacy_documents():
                    _current = archive
                    migrate_legacy(archive)
                else:
                    if busy and saved_id is not None:
                        raise ArchiveError(
                            "busy",
                            "Fișierele adăugate pe acest calculator se procesează încă. Așteptați să se termine, apoi schimbați arhiva.",
                            409,
                        )
                    _forget_local()
        with get_conn() as conn, transaction(conn):
            _save_setting(conn, "archive_id", archive.id)
            _save_setting(conn, "archive_path", str(path))
        _current = archive
        _last_error = None
        sync()
        return archive


def _forget_local() -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM documents")  # chunks, FTS rows and jobs follow
    from .embeddings import reset_index

    reset_index()


# ---------------------------------------------------------------------------
# Records

def record_from_row(row: dict[str, Any], chunks: list[dict[str, Any]]) -> dict[str, Any]:
    rec = {k: row.get(k) for k in RECORD_FIELDS}
    for key in (*LIST_FIELDS, "edited"):
        value = rec.get(key)
        if isinstance(value, str):
            try:
                value = json.loads(value)
            except json.JSONDecodeError:
                value = []
        rec[key] = value or []
    rec["format"] = FORMAT
    rec["embedding_model"] = get_settings().embedding_model
    rec["processed_by"] = socket.gethostname()
    rec["chunks"] = chunks
    return rec


def _read_record(path: Path) -> dict[str, Any] | None:
    try:
        rec = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None  # being replaced, or damaged: try again at the next sync
    return rec if isinstance(rec, dict) else None


def _clean_record(rec: dict[str, Any], doc_id: str) -> dict[str, Any] | None:
    """Only well-formed values from a folder get into the index."""
    if rec.get("id") != doc_id or rec.get("status") not in STATUSES:
        return None

    def text(key: str, limit: int = 1000) -> str | None:
        value = rec.get(key)
        return str(value)[:limit] if value not in (None, "") else None

    def strings(key: str) -> str:
        value = rec.get(key)
        items = [str(v)[:300] for v in value] if isinstance(value, list) else []
        return json.dumps(items[:50], ensure_ascii=False)

    date = text("document_date", 10)
    if date and not re.match(r"^\d{4}-\d{2}-\d{2}$", date):
        date = None
    chunks = []
    for c in rec.get("chunks") or []:
        if isinstance(c, dict) and isinstance(c.get("text"), str) and c["text"].strip():
            chunks.append({"page": max(1, int(c.get("page") or 1)), "index": len(chunks), "text": c["text"]})
    try:
        size = int(rec.get("size_bytes") or 0)
        pages = int(rec["page_count"]) if rec.get("page_count") is not None else None
    except (TypeError, ValueError):
        return None
    return {
        "id": doc_id,
        "file_path": text("file_path"),
        "original_filename": text("original_filename", 255) or "fisier",
        "mime_type": text("mime_type", 100) or "application/pdf",
        "sha256": text("sha256", 64) or "",
        "size_bytes": size,
        "page_count": pages,
        "title": text("title", 300),
        "doc_type": text("doc_type", 60),
        "document_date": date,
        "date_source": rec.get("date_source") if rec.get("date_source") in DATE_SOURCES else None,
        "parties": strings("parties"),
        "addresses": strings("addresses"),
        "reference_numbers": strings("reference_numbers"),
        "status": rec["status"],
        "error": text("error", 1000),
        "uploaded_at": text("uploaded_at", 40) or now_iso(),
        "updated_at": text("updated_at", 40) or now_iso(),
        "details": "pending" if rec.get("details") == "pending" else None,
        "edited": json.dumps([f for f in EDITABLE if f in (rec.get("edited") or [])]) if isinstance(rec.get("edited"), list) else None,
        "embedding_model": rec.get("embedding_model"),
        "chunks": chunks,
    }


def _vectors_bytes(vectors: np.ndarray) -> bytes:
    buf = io.BytesIO()
    np.save(buf, np.asarray(vectors, dtype=np.float32), allow_pickle=False)
    return buf.getvalue()


def _read_vectors(archive: Archive, doc_id: str, rows: int, model: str | None) -> np.ndarray | None:
    from .embeddings import DIM

    if model != get_settings().embedding_model:
        return None
    try:
        vectors = np.load(archive.vectors_path(doc_id), allow_pickle=False)
    except (OSError, ValueError):
        return None
    if vectors.dtype != np.float32 or vectors.shape != (rows, DIM):
        return None
    return vectors


def publish(doc_id: str, vectors: np.ndarray | None = None, changes: dict[str, Any] | None = None) -> None:
    """Write this computer's state of one document to the folder: the vectors (when given),
    then the record. `changes`: values about to be saved here, written to the record first."""
    with _lock:
        archive = current()
        with get_conn() as conn:
            row = conn.execute("SELECT * FROM documents WHERE id = ?", (doc_id,)).fetchone()
            if row is None:
                return
            chunks = [
                {"page": c["page"], "index": c["chunk_index"], "text": c["text"]}
                for c in conn.execute(
                    "SELECT page, chunk_index, text FROM chunks WHERE document_id = ? ORDER BY chunk_index", (doc_id,)
                )
            ]
        if vectors is not None:
            write_atomic(archive.vectors_path(doc_id), _vectors_bytes(vectors))
        path = archive.record_path(doc_id)
        data = json.dumps(record_from_row({**dict(row), **(changes or {})}, chunks), ensure_ascii=False, indent=1).encode("utf-8")
        write_atomic(path, data)
        sig = _sig(path.stat())
        with get_conn() as conn:
            conn.execute("UPDATE documents SET record_sig = ? WHERE id = ?", (sig, doc_id))


def remove_derived(doc_id: str) -> None:
    """Remove the record, vectors and viewer copy of a document from the folder."""
    archive = current()
    for path in (archive.record_path(doc_id), archive.vectors_path(doc_id), archive.view_path(doc_id)):
        path.unlink(missing_ok=True)


def move_to_deleted(rel: str | None) -> str | None:
    """Move a deleted document's file into Șterse/, keeping its subfolder. Returns the new path."""
    archive = current()
    if not rel:
        return None
    src = archive.original_path(rel)
    if not _exists(src):
        return None
    parts = PurePosixPath(rel).parts
    stem, suffix = os.path.splitext(parts[-1])
    dest = reserve_name(archive.root / DELETED_DIR / Path(*parts[:-1]), stem, suffix)
    os.replace(src, dest)
    return dest.relative_to(archive.root).as_posix()


# ---------------------------------------------------------------------------
# Sync: this computer's index <- the folder

def sync() -> dict[str, int]:
    """Read new and changed records, and drop documents whose record is gone."""
    global _last_sync
    with _lock:
        archive = current()
        try:
            entries = {
                e.name[:-5]: _sig(e.stat())
                for e in os.scandir(archive.records_dir)
                if e.name.endswith(".json") and UUID_RE.match(e.name[:-5])
            }
        except OSError as exc:
            raise ArchiveError("unavailable", "Folderul arhivei nu poate fi citit. Dacă este pe NAS, verificați conexiunea.", 503) from exc
        with get_conn() as conn:
            local = {r["id"]: r["record_sig"] for r in conn.execute("SELECT id, record_sig FROM documents")}
            mine = {
                r["document_id"]
                for r in conn.execute("SELECT document_id FROM jobs WHERE state IN ('queued', 'running')")
            }
        counts = {"added": 0, "updated": 0, "removed": 0}
        for doc_id, sig in entries.items():
            if local.get(doc_id) == sig or doc_id in mine:
                continue  # unchanged, or being processed here: this computer's result wins
            rec = _read_record(archive.record_path(doc_id))
            clean = _clean_record(rec, doc_id) if rec else None
            if clean is None:
                continue
            _load(archive, clean, sig)
            counts["updated" if doc_id in local else "added"] += 1
        gone = [doc_id for doc_id in local if doc_id not in entries and doc_id not in mine]
        if gone:
            with get_conn() as conn, transaction(conn):
                conn.executemany("DELETE FROM documents WHERE id = ?", [(d,) for d in gone])
            counts["removed"] = len(gone)
        if any(counts.values()):
            from .embeddings import get_index

            get_index().sync()
        _last_sync = now_iso()
        return counts


def _load(archive: Archive, rec: dict[str, Any], sig: str) -> None:
    chunks = rec.pop("chunks")
    model = rec.pop("embedding_model")
    vectors = None
    if rec["status"] == "ready" and chunks:
        vectors = _read_vectors(archive, rec["id"], len(chunks), model)
        if vectors is None:
            # Vectors missing or made with another embedding model: only these are redone.
            from .embeddings import get_embedder

            vectors = get_embedder().embed_passages([c["text"] for c in chunks])
    columns = [*rec.keys(), "record_sig"]
    values = [*rec.values(), sig]
    updates = ", ".join(f"{c} = excluded.{c}" for c in columns if c != "id")
    from .embeddings import to_blob

    with get_conn() as conn, transaction(conn):
        conn.execute(
            f"INSERT INTO documents ({', '.join(columns)}) VALUES ({', '.join('?' * len(columns))})"
            f" ON CONFLICT(id) DO UPDATE SET {updates}",
            values,
        )
        conn.execute("DELETE FROM chunks WHERE document_id = ?", (rec["id"],))
        if vectors is not None:
            conn.executemany(
                "INSERT INTO chunks (document_id, page, chunk_index, text, embedding) VALUES (?, ?, ?, ?, ?)",
                [(rec["id"], c["page"], c["index"], c["text"], to_blob(v)) for c, v in zip(chunks, vectors)],
            )


def is_stale(doc: dict[str, Any]) -> bool:
    """A record another computer left half-done long ago (it was switched off, say)."""
    if doc["status"] not in ("queued", "processing"):
        return False
    try:
        updated = datetime.fromisoformat(doc["updated_at"])
    except (TypeError, ValueError):
        return True
    if updated.tzinfo is None:
        updated = updated.replace(tzinfo=timezone.utc)
    return datetime.now(timezone.utc) - updated > STALE_AFTER


class SyncLoop:
    """Reads other computers' changes every SYNC_SECONDS."""

    def __init__(self) -> None:
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self._thread = threading.Thread(target=self._run, name="archive-sync", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(5)

    def _run(self) -> None:
        while not self._stop.wait(SYNC_SECONDS):
            try:
                if _current is None:
                    reopen()
                else:
                    sync()
            except ArchiveError as exc:
                log.warning("Archive sync: %s", exc.message)
            except Exception:
                log.exception("Archive sync failed")


# ---------------------------------------------------------------------------
# Locations and the folder chooser

LOCATIONS_KEY = "network_locations"
UNREACHABLE = (
    "Locația „{path}” nu poate fi accesată. Verificați adresa și că NAS-ul este pornit. Dacă "
    "NAS-ul cere utilizator și parolă, completați-le mai jos (sau deschideți adresa o dată în "
    "Explorer și bifați „Memorează acreditările”), apoi încercați din nou."
)


def _key(path: Path | str) -> str:
    """Compare locations the way Windows does: case-insensitive, no trailing separator."""
    return os.path.normcase(str(Path(path))).rstrip("\\/")


def _roots() -> list[tuple[str, Path]]:
    roots = list(get_settings().roots())
    if get_settings().desktop:
        known = {_key(base) for _, base in roots}
        for label, base in [(loc["label"], Path(loc["path"])) for loc in saved_locations()] + network_drives():
            if _key(base) not in known:
                known.add(_key(base))
                roots.append((label, base))
    return roots


def saved_locations() -> list[dict[str, str]]:
    return _setting(LOCATIONS_KEY) or []


def network_drives() -> list[tuple[str, Path]]:
    """Drive letters mapped to network shares on Windows (Z: -> \\nas\\share)."""
    if os.name != "nt":
        return []
    import ctypes

    kernel32, mpr = ctypes.windll.kernel32, ctypes.windll.mpr
    drives = []
    mask = kernel32.GetLogicalDrives()
    for i in range(26):
        if not mask & (1 << i):
            continue
        letter = f"{chr(65 + i)}:"
        if kernel32.GetDriveTypeW(letter + "\\") != 4:  # DRIVE_REMOTE
            continue
        buf = ctypes.create_unicode_buffer(1024)
        size = ctypes.c_ulong(len(buf))
        target = buf.value if mpr.WNetGetConnectionW(letter, buf, ctypes.byref(size)) == 0 else ""
        drives.append((f"{letter} {target}".strip(), Path(letter + "\\")))
    return drives


def normalize_location(raw: str) -> str:
    """\\\\nas\\share, //nas/share, smb://nas/share or Z:\\folder -> a Windows path."""
    text = (raw or "").strip().strip('"').strip()
    if text.lower().startswith("smb://"):
        text = "//" + text[6:]
    if text.startswith("//"):
        text = "\\\\" + text[2:].replace("/", "\\")
    return text.rstrip("\\/") if not re.fullmatch(r"[A-Za-z]:[\\/]?", text) else text[:2] + "\\"


def add_location(raw: str, label: str = "", username: str = "", password: str = "") -> dict[str, Any]:
    if not get_settings().desktop:
        raise ArchiveError("not_allowed", "Locațiile se configurează în fișierul de setări al acestei instalări.", 403)
    path = normalize_location(raw)
    is_unc = re.fullmatch(r"\\\\([^\\/:*?\"<>|]+)\\[^\\/:*?\"<>|]+(\\.*)?", path)
    is_drive = re.fullmatch(r"[A-Za-z]:\\.*", path)
    if len(path) > 400 or not (is_unc or is_drive or (os.name != "nt" and path.startswith("/"))):
        raise ArchiveError("bad_path", "Scrieți adresa folderului de rețea, de exemplu \\\\192.168.2.5\\Agnes.", 400)
    if username.strip() and is_unc:
        from . import wincred

        if wincred.available():
            try:
                wincred.save_server_login(is_unc.group(1), username.strip(), password)
            except OSError as exc:
                log.warning("Could not save the NAS login: %s", type(exc).__name__)
                raise ArchiveError("login_not_saved", "Utilizatorul și parola nu au putut fi salvate în Windows.", 500) from exc
    if not _is_dir(Path(path)):
        message = UNREACHABLE.format(path=path)
        if username.strip():
            message = (
                f"Locația „{path}” nu poate fi accesată cu acest utilizator și această parolă. "
                "Verificați-le (cele ale NAS-ului, nu ale calculatorului) și încercați din nou."
            )
        raise ArchiveError("unreachable", message, 503)
    for i, (_, base) in enumerate(_roots()):
        if _key(base) == _key(path):
            return browse(i, "")  # already there
    clean_label = BAD_NAME_CHARS.sub("", label or "").strip()[:60] or path
    with get_conn() as conn, transaction(conn):
        _save_setting(conn, LOCATIONS_KEY, [*saved_locations(), {"label": clean_label, "path": path}])
    index = next(i for i, (_, base) in enumerate(_roots()) if _key(base) == _key(path))
    return browse(index, "")


def remove_location(root_index: int) -> dict[str, Any]:
    roots = _roots()
    if not 0 <= root_index < len(roots):
        raise ArchiveError("bad_root", "Locația aleasă nu există.", 404)
    target = _key(roots[root_index][1])
    locations = saved_locations()
    remaining = [loc for loc in locations if _key(loc["path"]) != target]
    if len(remaining) == len(locations):
        raise ArchiveError("not_removable", "Această locație nu poate fi eliminată.", 400)
    with get_conn() as conn, transaction(conn):
        _save_setting(conn, LOCATIONS_KEY, remaining)
    return browse(0, "")


def locate(root_index: int, rel: str) -> Path:
    roots = _roots()
    if not 0 <= root_index < len(roots):
        raise ArchiveError("bad_root", "Locația aleasă nu există.", 404)
    base = roots[root_index][1]
    rel = (rel or "").strip().strip("/")
    parts = PurePosixPath(rel).parts if rel else ()
    if any(p in (".", "..") or p.startswith(".") for p in parts):
        raise ArchiveError("bad_path", "Acest folder nu poate fi deschis.", 400)
    path = base.joinpath(*parts)
    if not path.resolve().is_relative_to(base.resolve()):
        raise ArchiveError("bad_path", "Acest folder nu poate fi deschis.", 400)
    return path


def describe(path: Path | str | None) -> dict[str, Any] | None:
    """Where a folder is, in terms the app shows: location label and path inside it."""
    if path is None:
        return None
    path = Path(path)
    for i, (label, base) in enumerate(_roots()):
        try:
            rel = path.relative_to(base)
        except ValueError:
            continue
        parts = rel.parts
        return {
            "root": i,
            "label": label,
            "path": rel.as_posix() if parts else "",
            "name": parts[-1] if parts else label,
            "display": " › ".join([label, *parts]),
        }
    return {"root": None, "label": "", "path": "", "name": path.name, "display": str(path)}


def browse(root_index: int, rel: str) -> dict[str, Any]:
    path = locate(root_index, rel)
    saved = {_key(loc["path"]) for loc in saved_locations()}
    roots = [
        {"index": i, "label": label, "available": _is_dir(base), "removable": _key(base) in saved}
        for i, (label, base) in enumerate(_roots())
    ]
    if root_index == 0 and not _exists(path) and not rel:
        path.mkdir(parents=True, exist_ok=True)  # the default local location
    _check_folder(root_index, path)
    try:
        folders = sorted(
            (e.name for e in os.scandir(path) if _entry_is_dir(e) and not e.name.startswith(".") and e.name != DELETED_DIR),
            key=str.casefold,
        )
    except OSError as exc:
        raise ArchiveError("unavailable", "Acest folder nu poate fi citit.", 503) from exc
    rel = path.relative_to(_roots()[root_index][1]).as_posix() if path != _roots()[root_index][1] else ""
    return {
        "roots": roots,
        "root": root_index,
        "path": rel,
        "parent": None if not rel else ("" if str(PurePosixPath(rel).parent) == "." else str(PurePosixPath(rel).parent)),
        "location": describe(path),
        "is_archive": _is_archive(path),
        "is_current": _current is not None and _current.root == path,
        "folders": [{"name": n, "is_archive": _is_archive(path / n)} for n in folders],
    }


def _entry_is_dir(entry: os.DirEntry) -> bool:
    try:
        return entry.is_dir()
    except OSError:
        return False


def create_folder(root_index: int, rel: str, name: str) -> dict[str, Any]:
    parent = locate(root_index, rel)
    clean = BAD_NAME_CHARS.sub("", name or "").strip(" .")
    if not clean or clean.startswith(".") or clean == DELETED_DIR or len(clean) > 100 or clean.lower() in RESERVED_NAMES:
        raise ArchiveError("bad_name", "Alegeți alt nume pentru folder (fără caracterele \\ / : * ? \" < > |).", 400)
    try:
        (parent / clean).mkdir()
    except FileExistsError as exc:
        raise ArchiveError("exists", "Există deja un folder cu acest nume.", 409) from exc
    except OSError as exc:
        raise ArchiveError("unavailable", "Folderul nu a putut fi creat aici.", 503) from exc
    new_rel = f"{rel.strip('/')}/{clean}" if rel.strip("/") else clean
    return browse(root_index, new_rel)


def _check_folder(root_index: int, path: Path) -> None:
    if _is_dir(path):
        return
    if _is_dir(_roots()[root_index][1]):
        raise ArchiveError("not_found", "Acest folder nu (mai) există.", 404)
    raise ArchiveError("unavailable", "Această locație nu poate fi accesată. Dacă este pe NAS, verificați conexiunea.", 503)


def open_folder(root_index: int, rel: str) -> dict[str, Any]:
    path = locate(root_index, rel)
    _check_folder(root_index, path)
    activate(path)
    return status()


def status() -> dict[str, Any]:
    with get_conn() as conn:
        total, pending = conn.execute(
            "SELECT COUNT(*), COALESCE(SUM(status IN ('queued', 'processing')), 0) FROM documents"
        ).fetchone()
    saved = _setting("archive_path")
    return {
        "open": _current is not None,
        "error": _last_error,
        "location": describe(_current.root if _current else saved),
        "documents": total,
        "pending": pending,
        "last_sync": _last_sync,
        "roots": [label for label, _ in _roots()],
        "can_add_locations": get_settings().desktop,
    }


# ---------------------------------------------------------------------------
# Archives made by older versions: files in DATA_DIR/files/<id>/, index in app.db

def _has_legacy_documents() -> bool:
    with get_conn() as conn:
        n = conn.execute("SELECT COUNT(*) FROM documents WHERE file_path IS NULL").fetchone()[0]
    return n > 0 and get_settings().legacy_files_dir.is_dir()


def migrate_legacy(archive: Archive) -> None:
    """Move the old archive into the folder: files get their names, nothing is recomputed."""
    from .storage import EXTENSIONS_BY_MIME

    legacy = get_settings().legacy_files_dir
    with get_conn() as conn:
        rows = [dict(r) for r in conn.execute("SELECT * FROM documents WHERE file_path IS NULL")]
    moved = 0
    for row in rows:
        doc_id = row["id"]
        src_dir = legacy / doc_id
        exts = EXTENSIONS_BY_MIME.get(row["mime_type"], (".pdf",))
        src = src_dir / f"original{exts[0]}"
        if not UUID_RE.match(doc_id) or not src.exists():
            with get_conn() as conn:
                conn.execute("DELETE FROM documents WHERE id = ?", (doc_id,))
            continue
        stem, suffix = safe_filename(row["original_filename"], exts)
        dest = reserve_name(archive.root, stem, suffix)
        with src.open("rb") as f:
            write_atomic(dest, f)
        if (src_dir / "view.pdf").exists():
            with (src_dir / "view.pdf").open("rb") as f:
                write_atomic(archive.view_path(doc_id), f)
        rel = dest.relative_to(archive.root).as_posix()
        with get_conn() as conn:
            conn.execute("UPDATE documents SET file_path = ? WHERE id = ?", (rel, doc_id))
            blobs = [r["embedding"] for r in conn.execute(
                "SELECT embedding FROM chunks WHERE document_id = ? ORDER BY chunk_index", (doc_id,)
            )]
        vectors = np.frombuffer(b"".join(blobs), dtype=np.float32).reshape(len(blobs), -1) if blobs else None
        publish(doc_id, vectors)
        moved += 1
    log.info("Moved %d document(s) from %s into the archive folder; the old folder was left in place", moved, legacy)
