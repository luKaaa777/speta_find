"""Fetching the embedding model's files, and what the app does while it cannot."""

from __future__ import annotations

import functools
import hashlib

import httpx
import pytest

from app import embeddings
from app.db import get_conn
from app.ingest import worker
from tests.conftest import upload

MODEL = "test/tiny-model"
CONTENT = {"onnx/model.onnx": b"model bytes" * 100, "onnx/tokenizer.json": b'{"tokenizer": true}'}


def _serve(monkeypatch, handler):
    real = httpx.Client
    monkeypatch.setattr(httpx, "Client", functools.partial(real, transport=httpx.MockTransport(handler)))


def _pin(monkeypatch, sums=None):
    embeddings.set_embedder(None)  # the status reports the download, not the test's fake model
    sums = sums or {path: hashlib.sha256(data).hexdigest() for path, data in CONTENT.items()}
    files = {"model.onnx": ("onnx/model.onnx", sums["onnx/model.onnx"]),
             "tokenizer.json": ("onnx/tokenizer.json", sums["onnx/tokenizer.json"])}
    monkeypatch.setitem(embeddings.KNOWN_MODELS, MODEL, ("abc123", files))


def _files_handler(seen=None):
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path.startswith(f"/{MODEL}/resolve/abc123/")
        path = request.url.path.split("/abc123/", 1)[1]
        if seen is not None:
            seen.append((request.method, path))
        data = CONTENT[path]
        if request.method == "HEAD":
            return httpx.Response(200, headers={"content-length": str(len(data))})
        return httpx.Response(200, content=data)

    return handler


def test_model_files_are_downloaded_once_and_checked(settings, monkeypatch):
    _pin(monkeypatch)
    seen = []
    _serve(monkeypatch, _files_handler(seen))

    folder = embeddings.ensure_model_files(MODEL)
    assert folder == settings.data_dir / "modele" / "test__tiny-model"
    assert (folder / "model.onnx").read_bytes() == CONTENT["onnx/model.onnx"]
    assert (folder / "tokenizer.json").read_bytes() == CONTENT["onnx/tokenizer.json"]
    status = embeddings.model_status()
    assert status["done"] == status["total"] == sum(len(d) for d in CONTENT.values())

    seen.clear()
    embeddings.ensure_model_files(MODEL)
    assert seen == []  # already there: no network at all


def test_a_damaged_download_is_thrown_away(settings, monkeypatch):
    _pin(monkeypatch, {"onnx/model.onnx": "0" * 64, "onnx/tokenizer.json": "0" * 64})
    _serve(monkeypatch, _files_handler())

    with pytest.raises(embeddings.ModelUnavailable, match="deteriorat"):
        embeddings.ensure_model_files(MODEL)
    folder = embeddings.model_dir(MODEL)
    assert not any(folder.iterdir())  # neither the file nor a partial copy is kept
    assert embeddings.model_status()["state"] == "error"


def test_no_internet_gives_a_readable_message(settings, monkeypatch):
    _pin(monkeypatch)

    def offline(request):
        raise httpx.ConnectError("no network")

    _serve(monkeypatch, offline)
    with pytest.raises(embeddings.ModelUnavailable, match="conexiunea la internet"):
        embeddings.ensure_model_files(MODEL)


def test_models_folder_can_be_set(settings, tmp_path):
    settings.models_path = tmp_path / "elsewhere"
    assert embeddings.model_dir(MODEL) == tmp_path / "elsewhere" / "test__tiny-model"


class UnavailableEmbedder:
    def embed_passages(self, texts):
        raise AssertionError("not called")

    def embed_query(self, text):
        raise embeddings.ModelUnavailable()


def test_documents_wait_for_the_model_and_search_still_works(client, tmp_path, monkeypatch):
    from tests.test_ingest import make_pdf

    client.app.state.worker.stop()  # drive the queue by hand

    def unavailable():
        raise embeddings.ModelUnavailable()

    monkeypatch.setattr(worker, "get_embedder", unavailable)
    monkeypatch.setattr(worker, "_model_retry_at", 0.0)
    doc_id = upload(client, make_pdf(tmp_path, ["Contract de vânzare apartament Cluj"]))[0]["id"]

    assert worker.process_next_job() is False
    with get_conn() as conn:
        assert conn.execute("SELECT status FROM documents WHERE id = ?", (doc_id,)).fetchone()[0] == "queued"
        assert conn.execute("SELECT COUNT(*) FROM jobs WHERE state = 'queued'").fetchone()[0] == 1

    # Searching while the model is missing falls back to keywords instead of failing.
    embeddings.set_embedder(UnavailableEmbedder())
    r = client.post("/api/search", json={"query": "contract vânzare"})
    assert r.status_code == 200
