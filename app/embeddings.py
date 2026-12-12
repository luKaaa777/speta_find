"""Local embedding model plus the in-memory vector matrix.

The matrix mirrors chunks.embedding. sync() keeps it in step with the database by
comparing max(id) and count(*), so chunks written by another process (the bulk
import command) or removed by a delete show up without a restart.
"""

from __future__ import annotations

import logging
import os
import threading
from typing import Protocol

import numpy as np

from .config import get_settings
from .db import get_conn

log = logging.getLogger(__name__)

DIM = 768

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")


class Embedder(Protocol):
    def embed_passages(self, texts: list[str]) -> np.ndarray: ...

    def embed_query(self, text: str) -> np.ndarray: ...


class E5Embedder:
    """intfloat/multilingual-e5-* expects 'passage: ' and 'query: ' prefixes."""

    def __init__(self, model_name: str):
        from sentence_transformers import SentenceTransformer

        try:
            # Prefer the local cache so a configured machine makes no network calls.
            self.model = SentenceTransformer(model_name, device="cpu", local_files_only=True)
        except Exception:
            log.info("Embedding model not cached yet; downloading %s", model_name)
            self.model = SentenceTransformer(model_name, device="cpu")
        self._lock = threading.Lock()

    def _encode(self, texts: list[str]) -> np.ndarray:
        with self._lock:
            vecs = self.model.encode(
                texts, batch_size=16, normalize_embeddings=True, show_progress_bar=False
            )
        return np.asarray(vecs, dtype=np.float32)

    def embed_passages(self, texts: list[str]) -> np.ndarray:
        if not texts:
            return np.zeros((0, DIM), dtype=np.float32)
        return self._encode([f"passage: {t}" for t in texts])

    def embed_query(self, text: str) -> np.ndarray:
        return self._encode([f"query: {text}"])[0]


_embedder: Embedder | None = None
_embedder_lock = threading.Lock()


def get_embedder() -> Embedder:
    global _embedder
    with _embedder_lock:
        if _embedder is None:
            _embedder = E5Embedder(get_settings().embedding_model)
        return _embedder


def set_embedder(embedder: Embedder | None) -> None:
    global _embedder
    _embedder = embedder


def to_blob(vec: np.ndarray) -> bytes:
    return np.asarray(vec, dtype=np.float32).tobytes()


class VectorIndex:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.chunk_ids = np.zeros(0, dtype=np.int64)
        self.matrix = np.zeros((0, DIM), dtype=np.float32)
        self._max_id = 0

    def _load(self, conn, where: str = "", params: tuple = ()) -> tuple[np.ndarray, np.ndarray]:
        rows = conn.execute(
            f"SELECT id, embedding FROM chunks {where} ORDER BY id", params
        ).fetchall()
        if not rows:
            return np.zeros(0, dtype=np.int64), np.zeros((0, DIM), dtype=np.float32)
        ids = np.fromiter((r[0] for r in rows), dtype=np.int64, count=len(rows))
        mat = np.frombuffer(b"".join(r[1] for r in rows), dtype=np.float32).reshape(len(rows), -1)
        return ids, mat

    def sync(self) -> None:
        with self._lock, get_conn() as conn:
            max_id, count = conn.execute("SELECT COALESCE(MAX(id), 0), COUNT(*) FROM chunks").fetchone()
            if max_id == self._max_id and count == len(self.chunk_ids):
                return
            if max_id > self._max_id:
                ids, mat = self._load(conn, "WHERE id > ?", (self._max_id,))
                self.chunk_ids = np.concatenate([self.chunk_ids, ids])
                self.matrix = np.vstack([self.matrix, mat]) if len(self.matrix) else mat
            if count != len(self.chunk_ids):
                # Something was deleted: rebuild from scratch (cheap at this scale).
                self.chunk_ids, self.matrix = self._load(conn)
            self._max_id = int(max_id)

    def search(self, query_vec: np.ndarray, k: int = 50) -> list[tuple[int, float]]:
        self.sync()
        with self._lock:
            if len(self.chunk_ids) == 0:
                return []
            scores = self.matrix @ query_vec.astype(np.float32)
            k = min(k, len(scores))
            top = np.argpartition(-scores, k - 1)[:k]
            top = top[np.argsort(-scores[top])]
            return [(int(self.chunk_ids[i]), float(scores[i])) for i in top]

    def __len__(self) -> int:
        return len(self.chunk_ids)


_index = VectorIndex()


def get_index() -> VectorIndex:
    return _index


def reset_index() -> None:
    global _index
    _index = VectorIndex()
