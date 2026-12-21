"""Test setup: temporary DATA_DIR, a fast fake embedder and a deterministic fake LLM.

The real e5 model and a real LLM are exercised by tests/run_eval.py instead.
"""

from __future__ import annotations

import hashlib
import re
import shutil
import time
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from app import archive, embeddings
from app.config import Settings, set_settings
from app.ingest.metadata import find_date
from app.llm import LLMError, set_llm



def has_ocr() -> bool:
    return shutil.which("tesseract") is not None


def has_libreoffice() -> bool:
    return bool(shutil.which("soffice") or shutil.which("libreoffice"))


class FakeEmbedder:
    """Hashed bag of words: similar wording -> similar vectors. Fast and offline."""

    def _vec(self, text: str) -> np.ndarray:
        v = np.zeros(embeddings.DIM, dtype=np.float32)
        for word in re.findall(r"\w+", text.lower()):
            h = int(hashlib.md5(word.encode()).hexdigest(), 16)
            v[h % embeddings.DIM] += 1.0
        n = np.linalg.norm(v)
        return v / n if n else v

    def embed_passages(self, texts):
        return np.stack([self._vec(t) for t in texts]) if texts else np.zeros((0, embeddings.DIM), np.float32)

    def embed_query(self, text):
        return self._vec(text)


class FakeLLM:
    """Answers the three prompts (metadata, parse, judge) with simple rules."""

    provider = "fake"
    model = "fake"

    def __init__(self):
        self.calls = []

    def complete_json(self, system, user, schema):
        props = schema["properties"]
        self.calls.append(list(props))
        if "doc_type" in props:  # metadata
            text = user.split("<document>", 1)[1]
            first_line = next((line for line in text.splitlines() if line.strip()), "Untitled")
            return {
                "title": first_line.strip()[:80],
                "doc_type": "other",
                "document_date": find_date(text) or "",
                "parties": [],
                "addresses": [],
                "reference_numbers": [],
            }
        if "rewritten_query" in props:  # parse
            query = user.split("<request>", 1)[1].split("</request>", 1)[0].strip()
            words = [w for w in re.findall(r"\w+", query.lower()) if len(w) > 3]
            return {"rewritten_query": query, "keywords": words, "names": [], "addresses": [],
                    "doc_types": [], "date_from": "", "date_to": ""}
        if "results" in props:  # judge: match when a long query word appears in a snippet
            import json

            query = user.split("<request>", 1)[1].split("</request>", 1)[0].lower()
            words = [w for w in re.findall(r"\w+", query) if len(w) > 4]
            cands = json.loads(user.split("<candidates>", 1)[1].split("</candidates>", 1)[0])
            results = []
            for c in cands:
                text = " ".join(s["text"].lower() for s in c["snippets"])
                hit = any(w in text for w in words)
                page = c["snippets"][0]["page"] if c["snippets"] else 1
                results.append({"id": c["id"], "verdict": "match" if hit else "no", "page": page,
                                "reason": "Mentions the requested terms." if hit else "Unrelated."})
            return {"results": results}
        raise AssertionError(f"unexpected schema {props}")


class FailingLLM:
    provider = "fake"
    model = "failing"

    def complete_json(self, system, user, schema):
        raise LLMError("The language model is unavailable (test).")


@pytest.fixture(autouse=True)
def no_retry_waits(monkeypatch):
    """An overloaded online service is retried after a few seconds; tests do not wait."""
    from app.llm import online_llm

    monkeypatch.setattr(online_llm, "RETRY_WAITS", (0, 0))


@pytest.fixture
def settings(tmp_path):
    s = Settings(
        data_dir=tmp_path / "data",
        llm_provider="local",
        # TestClient sends "Host: testserver".
        allowed_hosts=["testserver", "127.0.0.1", "localhost", "::1"],
    )
    set_settings(s)
    archive.reset()
    embeddings.set_embedder(FakeEmbedder())
    embeddings.reset_index()
    set_llm(FakeLLM())
    yield s
    set_llm(None)
    embeddings.set_embedder(None)
    archive.reset()


@pytest.fixture
def client(settings, monkeypatch):
    from app import main

    # Saving online settings picks the service's model with real requests; tests stay offline.
    monkeypatch.setattr(main, "pick_model", lambda config: "picked-model")
    monkeypatch.setattr(main, "refresh_model", lambda: None)
    with TestClient(main.app) as client:
        yield client


def wait_done(client, doc_id, timeout=120):
    deadline = time.time() + timeout
    while time.time() < deadline:
        doc = client.get(f"/api/documents/{doc_id}").json()
        if doc["status"] == "failed" or (doc["status"] == "ready" and doc.get("details") != "pending"):
            return doc
        time.sleep(0.2)
    raise AssertionError(f"document {doc_id} not processed in time: {doc}")


def upload(client, *paths_or_tuples):
    files = []
    for item in paths_or_tuples:
        if isinstance(item, Path):
            files.append(("files[]", (item.name, item.read_bytes())))
        else:
            files.append(("files[]", item))
    r = client.post("/api/documents", files=files)
    assert r.status_code == 200, r.text
    return r.json()["results"]
