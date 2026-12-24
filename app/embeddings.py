"""Local embedding model plus the in-memory vector matrix.

The model runs on ONNX Runtime: the same network and weights as the sentence-transformers
build (identical vectors), without PyTorch. Its files are downloaded once from Hugging Face,
at a fixed revision checked against known SHA-256 sums, into MODELS_DIR (the Docker image
has them built in).

The matrix mirrors chunks.embedding. sync() keeps it in step with the database by
comparing max(id) and count(*), so chunks written by another process (the bulk
import command) or removed by a delete show up without a restart.
"""

from __future__ import annotations

import hashlib
import logging
import os
import threading
from pathlib import Path
from typing import Protocol

import numpy as np

from .config import get_settings
from .db import get_conn

log = logging.getLogger(__name__)

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")

DIM = 768
MAX_TOKENS = 512
BATCH = 16
FILES = ("model.onnx", "tokenizer.json")

# Models whose files are pinned: name -> (revision, {file: (path in the repository, sha256)}).
KNOWN_MODELS = {
    "intfloat/multilingual-e5-base": (
        "d128750597153bb5987e10b1c3493a34e5a4502a",
        {
            "model.onnx": ("onnx/model.onnx", "84a4d426f7e87a6bf5bf195f0bae2c4a7d15f675b23ca96f42fab8326d7a77aa"),
            "tokenizer.json": ("onnx/tokenizer.json", "62c24cdc13d4c9952d63718d6c9fa4c287974249e16b7ade6d5a85e7bbb75626"),
        },
    ),
}
HF_URL = "https://huggingface.co/{name}/resolve/{revision}/{path}"

NOT_AVAILABLE = (
    "Modelul de căutare nu a putut fi descărcat. Verificați conexiunea la internet; "
    "aplicația încearcă din nou la următorul document sau la următoarea pornire."
)


class ModelUnavailable(RuntimeError):
    def __init__(self, message: str = NOT_AVAILABLE):
        super().__init__(message)
        self.message = message


class Embedder(Protocol):
    def embed_passages(self, texts: list[str]) -> np.ndarray: ...

    def embed_query(self, text: str) -> np.ndarray: ...


# What the app shows while the model is fetched or loaded.
_status = {"state": "not_loaded", "done": 0, "total": 0}
_status_lock = threading.Lock()


def _set_status(**values) -> None:
    with _status_lock:
        _status.update(values)


def model_status() -> dict:
    with _status_lock:
        status = dict(_status)
    if _embedder is not None:
        status["state"] = "ready"
    return status


def model_dir(name: str) -> Path:
    return get_settings().models_dir / name.replace("/", "__")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def ensure_model_files(name: str) -> Path:
    """Return the folder with the model's files, downloading any that are missing."""
    folder = model_dir(name)
    if all((folder / f).is_file() for f in FILES):
        return folder
    if name in KNOWN_MODELS:
        revision, files = KNOWN_MODELS[name]
    else:  # another model with a published ONNX export, unpinned
        revision, files = "main", {f: (f"onnx/{f}", None) for f in FILES}

    import httpx

    folder.mkdir(parents=True, exist_ok=True)
    missing = [f for f in FILES if not (folder / f).is_file()]
    log.info("Downloading the embedding model %s (%s)", name, ", ".join(missing))
    _set_status(state="downloading", done=0, total=0)
    done = 0
    try:
        with httpx.Client(follow_redirects=True, timeout=httpx.Timeout(60, read=300)) as client:
            sizes = {}
            for f in missing:
                r = client.head(HF_URL.format(name=name, revision=revision, path=files[f][0]))
                r.raise_for_status()
                sizes[f] = int(r.headers.get("x-linked-size") or r.headers.get("content-length") or 0)
            _set_status(total=sum(sizes.values()))
            for f in missing:
                path, expected = files[f]
                part = folder / (f + ".part")
                h = hashlib.sha256()
                with client.stream("GET", HF_URL.format(name=name, revision=revision, path=path)) as r:
                    r.raise_for_status()
                    with part.open("wb") as out:
                        for block in r.iter_bytes(1 << 20):
                            out.write(block)
                            h.update(block)
                            done += len(block)
                            _set_status(done=done)
                if expected and h.hexdigest() != expected:
                    part.unlink(missing_ok=True)
                    raise ModelUnavailable("Fișierul descărcat pentru modelul de căutare este deteriorat. Încercați din nou.")
                part.replace(folder / f)
    except ModelUnavailable:
        _set_status(state="error")
        raise
    except (httpx.HTTPError, OSError) as exc:
        log.warning("Could not download the embedding model: %s", type(exc).__name__)
        _set_status(state="error")
        raise ModelUnavailable() from exc
    return folder


class E5Embedder:
    """intfloat/multilingual-e5-* on ONNX Runtime: mean pooling, L2-normalised.

    The model expects 'passage: ' and 'query: ' prefixes.
    """

    def __init__(self, model_name: str):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        folder = ensure_model_files(model_name)
        _set_status(state="loading")
        self.tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
        self.tokenizer.enable_truncation(MAX_TOKENS)
        pad_id = self.tokenizer.token_to_id("<pad>")
        self.tokenizer.enable_padding(pad_id=1 if pad_id is None else pad_id, pad_token="<pad>")
        options = ort.SessionOptions()
        options.log_severity_level = 3
        self.session = ort.InferenceSession(str(folder / "model.onnx"), options, providers=["CPUExecutionProvider"])
        self._inputs = {i.name for i in self.session.get_inputs()}
        self._lock = threading.Lock()
        _set_status(state="ready")

    def _batch(self, texts: list[str]) -> np.ndarray:
        enc = self.tokenizer.encode_batch(texts)
        ids = np.array([e.ids for e in enc], dtype=np.int64)
        mask = np.array([e.attention_mask for e in enc], dtype=np.int64)
        feeds = {"input_ids": ids, "attention_mask": mask}
        if "token_type_ids" in self._inputs:
            feeds["token_type_ids"] = np.zeros_like(ids)
        hidden = self.session.run(None, feeds)[0]
        m = mask[..., None].astype(np.float32)
        vecs = (hidden * m).sum(axis=1) / np.maximum(m.sum(axis=1), 1e-9)
        return vecs / np.maximum(np.linalg.norm(vecs, axis=1, keepdims=True), 1e-12)

    def _encode(self, texts: list[str]) -> np.ndarray:
        # Similar lengths share a batch, so little time goes on padding.
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        out = np.zeros((len(texts), DIM), dtype=np.float32)
        for start in range(0, len(order), BATCH):
            idx = order[start : start + BATCH]
            with self._lock:  # per batch: a search's query gets in between a long document's batches
                out[idx] = self._batch([texts[i] for i in idx])
        return out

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


def embedder_ready() -> bool:
    return _embedder is not None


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


if __name__ == "__main__":
    # python -m app.embeddings: fetch the model files now (used when building the image).
    logging.basicConfig(level=logging.INFO)
    print(ensure_model_files(get_settings().embedding_model))
