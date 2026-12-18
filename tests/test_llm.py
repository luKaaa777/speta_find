"""Language model adapters and the Settings API (no real model is called)."""

import httpx
import pytest

from app.llm import LLMError, get_llm, set_llm
from app.llm.online_llm import OnlineLLM

SCHEMA = {"type": "object", "properties": {"a": {"type": "string"}}, "required": ["a"], "additionalProperties": False}


def _reply(status, content='{"a": "ok"}'):
    request = httpx.Request("POST", "https://example.test/v1/chat/completions")
    body = {"choices": [{"message": {"content": content}, "finish_reason": "stop"}]} if status == 200 else {"error": {}}
    return httpx.Response(status, json=body, request=request)


def test_online_without_key_raises_llm_error():
    with pytest.raises(LLMError, match="cheie API"):
        OnlineLLM("https://example.test/v1", "", "m").complete_json("s", "u", SCHEMA)


def test_online_steps_down_when_schema_format_is_unsupported(monkeypatch):
    sent = []

    def fake_post(url, json, headers, timeout):
        sent.append(json.get("response_format", {}).get("type"))
        return _reply(400) if len(sent) == 1 else _reply(200, '```json\n{"a": "ok"}\n```')

    monkeypatch.setattr(httpx, "post", fake_post)
    llm = OnlineLLM("https://example.test/v1", "key", "m")
    assert llm.complete_json("s", "u", SCHEMA) == {"a": "ok"}
    assert sent == ["json_schema", "json_object"]
    # The working mode is remembered for the next call.
    assert llm.complete_json("s", "u", SCHEMA) == {"a": "ok"}
    assert sent[-1] == "json_object"


@pytest.mark.parametrize("status,message", [(401, "cheia API"), (429, "Limita gratuită"), (404, "nu oferă")])
def test_online_errors_are_readable(monkeypatch, status, message):
    monkeypatch.setattr(httpx, "post", lambda *a, **k: _reply(status))
    with pytest.raises(LLMError, match=message):
        OnlineLLM("https://example.test/v1", "key", "m").complete_json("s", "u", SCHEMA)


def test_local_server_down_raises_llm_error():
    from app.llm.ollama_llm import OllamaLLM

    with pytest.raises(LLMError, match="nu rulează"):
        OllamaLLM("http://127.0.0.1:9", "gemma3:4b").complete_json("s", "u", SCHEMA)


def test_settings_default_is_local_and_hides_key(client):
    data = client.get("/api/settings").json()
    assert data["llm"]["provider"] == "local"
    assert data["llm"]["local_model"] == "gemma3:4b"
    assert "online_api_key" not in data["llm"]
    assert "gemini" in data["online_services"]


def test_settings_save_online_keeps_key_secret_and_switches_model(client):
    r = client.put("/api/settings", json={"provider": "online", "online_service": "groq", "online_model": "m1"})
    assert r.status_code == 400 and "cheia API" in r.json()["error"]["message"]

    r = client.put(
        "/api/settings",
        json={"provider": "online", "online_service": "groq", "online_model": "m1", "online_api_key": "secret-1"},
    )
    assert r.status_code == 200
    assert r.json()["llm"]["online_api_key_set"] is True
    assert "secret-1" not in r.text
    llm = get_llm()
    assert llm.provider == "online" and llm.model == "m1" and llm.api_key == "secret-1"
    assert llm.base_url == "https://api.groq.com/openai/v1"

    # Saving again with an empty key field keeps the stored key.
    client.put("/api/settings", json={"provider": "online", "online_model": "m2", "online_api_key": ""})
    assert get_llm().api_key == "secret-1" and get_llm().model == "m2"


def test_settings_off_means_search_and_upload_still_work(client, tmp_path):
    from tests.conftest import upload, wait_done
    from tests.fixtures.generate import text_pdf

    assert client.put("/api/settings", json={"provider": "off"}).status_code == 200
    path = tmp_path / "contract.pdf"
    text_pdf(["Contract de vânzare-cumpărare, Cluj-Napoca, 18 martie 2024, vânzător Ion Popescu"], path)
    [res] = upload(client, path)
    doc = wait_done(client, res["id"])
    assert doc["status"] == "ready"
    assert doc["document_date"] == "2024-03-18" and doc["date_source"] == "regex"
    data = client.post("/api/search", json={"query": "contract vânzare Popescu"}).json()
    assert data["notice"] == "llm_off"
    assert [r["document_id"] for r in data["possibly_related"]] == [res["id"]]


def test_settings_rejects_bad_values(client):
    for body in ({"provider": "cloud"}, {"online_service": "nope"}, {"local_url": "ftp://x"}, {"bogus": "1"}):
        assert client.put("/api/settings", json=body).status_code == 400, body


def test_settings_test_endpoint_reports_failure(client):
    r = client.post("/api/settings/test", json={"provider": "local", "local_url": "http://127.0.0.1:9"})
    assert r.status_code == 502 and "nu rulează" in r.json()["error"]["message"]


@pytest.fixture(autouse=True)
def _reset_llm():
    yield
    set_llm(None)


# ---------------------------------------------------------------------------
# Choosing the model per search

def _doc(client, tmp_path):
    from tests.conftest import upload, wait_done
    from tests.fixtures.generate import text_pdf

    path = tmp_path / "testament.pdf"
    text_pdf(["Testament Popa Gheorghe, întocmit la Cluj-Napoca, 7 noiembrie 2019"], path)
    [res] = upload(client, path)
    assert wait_done(client, res["id"])["status"] == "ready"
    return res["id"]


def test_search_uses_default_model_unless_another_is_chosen(client, tmp_path):
    import json

    from app.db import get_conn

    doc = _doc(client, tmp_path)
    default = client.post("/api/search", json={"query": "testament Popa"}).json()
    assert default["model"]["provider"] == "fake" and default["notice"] is None
    assert [r["document_id"] for r in default["results"]] == [doc]

    off = client.post("/api/search", json={"query": "testament Popa", "model": {"provider": "off"}}).json()
    assert off["model"]["provider"] == "off" and off["notice"] == "llm_off"
    assert [r["document_id"] for r in off["possibly_related"]] == [doc]
    # The choice applies to that one search only.
    assert get_llm().provider == "fake"
    with get_conn() as conn:
        logged = [json.loads(r[0])["model"] for r in conn.execute("SELECT parsed FROM search_log ORDER BY id")]
    assert logged == ["fake:fake", "none"]


def test_search_with_another_local_model(client):
    from app.llm.ollama_llm import OllamaLLM
    from app.search.models import resolve_search_model

    llm = resolve_search_model("local", "gemma3:12b")
    assert isinstance(llm, OllamaLLM) and llm.model == "gemma3:12b"
    # Ollama is not running at this address: the search still answers, unjudged.
    client.put("/api/settings", json={"local_url": "http://127.0.0.1:9"})
    r = client.post("/api/search", json={"query": "x", "model": {"provider": "local", "model": "gemma3:12b"}})
    assert r.status_code == 200


@pytest.mark.parametrize(
    "model,message",
    [
        ({"provider": "online", "model": "m"}, "nu este configurat"),
        ({"provider": "local", "model": "bad name"}, "model local"),
        ({"provider": "cloud"}, "Alegeți"),
    ],
)
def test_search_rejects_unusable_model_choice(client, model, message):
    r = client.post("/api/search", json={"query": "testament", "model": model})
    assert r.status_code == 400 and message in r.json()["error"]["message"]


def test_search_model_options(client):
    client.put("/api/settings", json={"local_url": "http://127.0.0.1:9"})
    data = client.get("/api/search/models").json()
    assert data["default"] == {"provider": "local", "model": "gemma3:4b"}
    assert data["local_running"] is False
    assert [(o["provider"], o["model"]) for o in data["options"]] == [("local", "gemma3:4b"), ("off", "")]

    client.put(
        "/api/settings",
        json={"provider": "online", "online_service": "gemini", "online_model": "gm", "online_api_key": "k"},
    )
    data = client.get("/api/search/models").json()
    assert data["default"] == {"provider": "online", "model": "gm"}
    assert ("online", "gm", "Google Gemini") in [(o["provider"], o["model"], o["service"]) for o in data["options"]]
    assert "k" not in [o["model"] for o in data["options"]]


# ---------------------------------------------------------------------------
# More online services: Claude (Anthropic SDK) and OpenAI-compatible quirks

class _Block:
    def __init__(self, text):
        self.type, self.text = "text", text


class _Msg:
    def __init__(self, text='{"a": "ok"}', stop="end_turn"):
        self.content, self.stop_reason = [_Block(text)], stop


def _bad_request(message):
    import anthropic
    import httpx2

    request = httpx2.Request("POST", "https://api.anthropic.com/v1/messages")
    return anthropic.BadRequestError(message, response=httpx2.Response(400, request=request), body=None)


def test_claude_returns_parsed_json_and_drops_effort_when_unsupported(monkeypatch):
    from app.llm.anthropic_llm import AnthropicLLM

    llm = AnthropicLLM("key", "claude-haiku-4-5")
    calls = []

    def create(**kwargs):
        calls.append(dict(kwargs["output_config"]))
        if "effort" in kwargs["output_config"]:
            raise _bad_request("effort is not supported on this model")
        return _Msg()

    monkeypatch.setattr(llm.client.messages, "create", create)
    assert llm.complete_json("s", "u", SCHEMA) == {"a": "ok"}
    assert calls[0]["effort"] == "low" and "effort" not in calls[1]
    assert calls[1]["format"] == {"type": "json_schema", "schema": SCHEMA}
    llm.complete_json("s", "u", SCHEMA)  # remembered: no second failed attempt
    assert len(calls) == 3


@pytest.mark.parametrize("stop,message", [("refusal", "refuzat"), ("max_tokens", "întrerupt")])
def test_claude_stop_reasons_become_readable_errors(monkeypatch, stop, message):
    from app.llm.anthropic_llm import AnthropicLLM

    llm = AnthropicLLM("key", "claude-opus-5-5")
    monkeypatch.setattr(llm.client.messages, "create", lambda **k: _Msg("", stop))
    with pytest.raises(LLMError, match=message):
        llm.complete_json("s", "u", SCHEMA)


def test_claude_model_list_keeps_structured_output_models_newest_first(monkeypatch):
    import anthropic

    from app.llm import anthropic_llm

    class M:
        def __init__(self, id, created, structured):
            self.id, self.created_at = id, created
            self.capabilities = {"structured_outputs": {"supported": structured}}

    class FakeModels:
        def list(self):
            return iter([M("claude-old", 1, True), M("claude-new", 3, True), M("claude-nojson", 2, False)])

    class FakeClient:
        def __init__(self, **kwargs):
            self.models = FakeModels()

    monkeypatch.setattr(anthropic, "Anthropic", FakeClient)
    assert anthropic_llm.list_models("key") == ["claude-new", "claude-old"]


def test_settings_claude_routes_to_anthropic_sdk_and_key_is_optional(client):
    from app.llm.anthropic_llm import AnthropicLLM

    r = client.put("/api/settings", json={"provider": "online", "online_service": "anthropic", "online_model": "claude-opus-5-5"})
    assert r.status_code == 200
    services = r.json()["online_services"]
    assert services["anthropic"]["key_optional"] is True and services["anthropic"]["free"] is False
    assert services["groq"]["key_optional"] is False and services["groq"]["free"] is True
    assert isinstance(get_llm(), AnthropicLLM)
    # Another service still needs a key.
    r = client.put("/api/settings", json={"provider": "online", "online_service": "deepseek", "online_model": "deepseek-chat"})
    assert r.status_code == 400
    options = client.get("/api/search/models").json()["options"]
    assert ("online", "claude-opus-5-5", "Anthropic Claude") in [(o["provider"], o["model"], o["service"]) for o in options]


def test_online_retries_without_temperature_when_model_rejects_it(monkeypatch):
    sent = []

    def fake_post(url, json, headers, timeout):
        sent.append("temperature" in json)
        if "temperature" in json:
            request = httpx.Request("POST", url)
            return httpx.Response(400, json={"error": {"message": "Unsupported value: 'temperature'"}}, request=request)
        return _reply(200)

    monkeypatch.setattr(httpx, "post", fake_post)
    llm = OnlineLLM("https://example.test/v1", "key", "gpt-x")
    assert llm.complete_json("s", "u", SCHEMA) == {"a": "ok"}
    assert sent == [True, False]
    llm.complete_json("s", "u", SCHEMA)
    assert sent == [True, False, False]


def test_online_model_list_leaves_out_non_chat_models(monkeypatch):
    from app.llm.online_llm import list_models

    ids = ["gpt-5", "text-embedding-3-large", "tts-1", "whisper-1", "dall-e-3", "omni-moderation-latest", "gpt-5-mini",
           "models/antigravity-preview-09-2026", "models/deep-research-preview-04-2026"]
    request = httpx.Request("GET", "https://example.test/v1/models")
    monkeypatch.setattr(httpx, "get", lambda *a, **k: httpx.Response(200, json={"data": [{"id": i} for i in ids]}, request=request))
    assert list_models("https://example.test/v1", "key") == ["gpt-5", "gpt-5-mini"]
