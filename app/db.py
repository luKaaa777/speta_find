"""SQLite connection, schema, FTS5 triggers and the startup reset of jobs.

This database is this computer's working copy of the open archive folder (see archive.py):
it can always be rebuilt from the folder. It also keeps what belongs to this computer only:
the language model settings (with any API key), the search history and the job queue.
"""

from __future__ import annotations

import sqlite3
import unicodedata
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Iterator

from .config import get_settings

SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
  id                TEXT PRIMARY KEY,
  original_filename TEXT NOT NULL,
  mime_type         TEXT NOT NULL,
  sha256            TEXT NOT NULL,  -- not unique: staff may keep a second copy on purpose
  size_bytes        INTEGER NOT NULL,
  page_count        INTEGER,
  title             TEXT,
  doc_type          TEXT,
  document_date     TEXT,
  date_source       TEXT CHECK (date_source IN ('llm','regex','upload','manual')),
  parties           TEXT,
  addresses         TEXT,
  reference_numbers TEXT,
  status            TEXT NOT NULL CHECK (status IN ('queued','processing','ready','failed')),
  error             TEXT,
  uploaded_at       TEXT NOT NULL,
  updated_at        TEXT NOT NULL,
  file_path         TEXT,           -- the original, relative to the archive folder
  record_sig        TEXT,           -- size and time of the record in the folder last read
  details           TEXT,           -- 'pending' while the language model's details are still to come
  edited            TEXT            -- JSON list of the details staff changed by hand (title, doc_type)
);
CREATE INDEX IF NOT EXISTS idx_documents_date ON documents(document_date DESC);
CREATE INDEX IF NOT EXISTS idx_documents_sha ON documents(sha256);

CREATE TABLE IF NOT EXISTS chunks (
  id          INTEGER PRIMARY KEY,
  document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  page        INTEGER NOT NULL,
  chunk_index INTEGER NOT NULL,
  text        TEXT NOT NULL,
  embedding   BLOB NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_chunks_doc ON chunks(document_id);

CREATE VIRTUAL TABLE IF NOT EXISTS chunks_fts USING fts5(
  text, content='chunks', content_rowid='id',
  tokenize='unicode61 remove_diacritics 2'
);

CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN
  INSERT INTO chunks_fts(rowid, text) VALUES (new.id, new.text);
END;
CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN
  INSERT INTO chunks_fts(chunks_fts, rowid, text) VALUES ('delete', old.id, old.text);
END;
CREATE TRIGGER IF NOT EXISTS chunks_au AFTER UPDATE ON chunks BEGIN
  INSERT INTO chunks_fts(chunks_fts, rowid, text) VALUES ('delete', old.id, old.text);
  INSERT INTO chunks_fts(rowid, text) VALUES (new.id, new.text);
END;

CREATE TABLE IF NOT EXISTS jobs (
  id          INTEGER PRIMARY KEY,
  document_id TEXT NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
  state       TEXT NOT NULL CHECK (state IN ('queued','running','done','failed')),
  kind        TEXT NOT NULL DEFAULT 'ingest',  -- ingest: text and vectors; details: the model's details
  payload     TEXT,                            -- details: the text the model reads
  attempts    INTEGER NOT NULL DEFAULT 0,
  created_at  TEXT NOT NULL,
  started_at  TEXT,
  finished_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_jobs_state ON jobs(state);

-- Choices made in the Settings tab (JSON values). They override .env.
CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS search_log (
  id          INTEGER PRIMARY KEY,
  query       TEXT NOT NULL,
  parsed      TEXT,
  result_ids  TEXT,
  duration_ms INTEGER,
  created_at  TEXT NOT NULL
);
"""


def now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def connect() -> sqlite3.Connection:
    settings = get_settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.db_path, timeout=30, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("PRAGMA busy_timeout = 30000")
    conn.create_function("fold", 1, fold, deterministic=True)
    return conn


def fold(value: str | None) -> str:
    """Lower case without diacritics, so "Ștefan" is found by "stefan" (used in SQL as fold())."""
    if not value:
        return ""
    text = unicodedata.normalize("NFKD", str(value).casefold())
    return "".join(c for c in text if not unicodedata.combining(c))


@contextmanager
def get_conn() -> Iterator[sqlite3.Connection]:
    conn = connect()
    try:
        yield conn
    finally:
        conn.close()


@contextmanager
def transaction(conn: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    """Explicit write transaction (connections run in autocommit mode)."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    else:
        conn.execute("COMMIT")


def init_db() -> None:
    with get_conn() as conn:
        _drop_unique_sha256(conn)
        conn.executescript(SCHEMA)
        _add_columns(conn)


def _add_columns(conn: sqlite3.Connection) -> None:
    """Columns added after the first version."""
    have = {r["name"] for r in conn.execute("PRAGMA table_info('documents')")}
    for name in ("file_path", "record_sig", "details", "edited"):
        if name not in have:
            conn.execute(f"ALTER TABLE documents ADD COLUMN {name} TEXT")
    have = {r["name"] for r in conn.execute("PRAGMA table_info('jobs')")}
    if "kind" not in have:
        conn.execute("ALTER TABLE jobs ADD COLUMN kind TEXT NOT NULL DEFAULT 'ingest'")
    if "payload" not in have:
        conn.execute("ALTER TABLE jobs ADD COLUMN payload TEXT")


def _drop_unique_sha256(conn: sqlite3.Connection) -> None:
    """Databases made before duplicates could be kept have UNIQUE on documents.sha256.
    SQLite cannot drop a constraint, so the table is rebuilt once (data kept as is)."""
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='documents'").fetchone():
        return
    unique_sha = any(
        idx["unique"]
        and [c["name"] for c in conn.execute(f"PRAGMA index_info('{idx['name']}')")] == ["sha256"]
        for idx in conn.execute("PRAGMA index_list('documents')")
    )
    if not unique_sha:
        return
    create = SCHEMA[SCHEMA.index("CREATE TABLE IF NOT EXISTS documents") :]
    create = create[: create.index(");") + 2].replace(
        "CREATE TABLE IF NOT EXISTS documents", "CREATE TABLE documents_new"
    )
    columns = ", ".join(r["name"] for r in conn.execute("PRAGMA table_info('documents')"))
    conn.execute("PRAGMA foreign_keys = OFF")  # or dropping the old table would empty chunks/jobs
    try:
        with transaction(conn):
            conn.execute(create)
            conn.execute(f"INSERT INTO documents_new ({columns}) SELECT {columns} FROM documents")
            conn.execute("DROP TABLE documents")
            conn.execute("ALTER TABLE documents_new RENAME TO documents")
            problems = conn.execute("PRAGMA foreign_key_check").fetchall()
            if problems:
                raise RuntimeError("Database upgrade found broken references; nothing was changed.")
    finally:
        conn.execute("PRAGMA foreign_keys = ON")


def reset_running_jobs() -> int:
    """A crash mid-ingest leaves jobs in 'running'; put them back in the queue."""
    with get_conn() as conn, transaction(conn):
        cur = conn.execute("UPDATE jobs SET state = 'queued' WHERE state = 'running'")
        conn.execute(
            "UPDATE documents SET status = 'queued', updated_at = ? "
            "WHERE status = 'processing'",
            (now_iso(),),
        )
        return cur.rowcount
