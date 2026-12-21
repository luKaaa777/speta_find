"""The diagnostic report staff copy from Settings and send to whoever helps them."""

from __future__ import annotations

import httpx
import pytest

from app import __version__, diagnostics
from app.llm import LLMError, set_llm
from app.llm.online_llm import OnlineLLM
from tests.conftest import FailingLLM, upload, wait_done
from tests.test_redo_and_list_search import make_pdf


def test_report_names_version_service_and_documents_with_errors(client, tmp_path):
    client.put("/api/settings", json={"provider": "online", "online_service": "gemini", "online_api_key": "secret-key"})
    set_llm(FailingLLM())
    doc = wait_done(client, upload(client, make_pdf(tmp_path, ["Procura. 01.02.2023"], "procura_test.pdf"))[0]["id"])
    assert doc["error"]

    r = client.get("/api/diagnostics")
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/plain")
    text = r.text
    assert f"Versiunea {__version__}" in text
    assert "online · Google Gemini · picked-model · cheie salvată" in text
    assert "procura_test.pdf" in text and doc["error"] in text
    assert "secret-key" not in text


def test_report_keeps_what_the_service_said(client, monkeypatch):
    request = httpx.Request("POST", "https://example.test/v1/chat/completions")
    body = [{"error": {"code": 503, "message": "The model is overloaded. Please try again later."}}]
    monkeypatch.setattr(httpx, "post", lambda *a, **k: httpx.Response(503, json=body, request=request))
    with pytest.raises(LLMError):
        OnlineLLM("https://example.test/v1", "key", "gemini-9-flash", label="Google Gemini").complete_json("s", "u", {})

    text = client.get("/api/diagnostics").text
    assert "Google Gemini  gemini-9-flash  503: The model is overloaded. Please try again later." in text


def test_report_comes_even_when_a_part_cannot_be_read(client, monkeypatch):
    def broken():
        raise RuntimeError("disc plin")

    monkeypatch.setattr(diagnostics, "_archive_lines", broken)
    text = client.get("/api/diagnostics").text
    assert "broken nu a putut fi citit: RuntimeError: disc plin" in text
    assert f"Versiunea {__version__}" in text
