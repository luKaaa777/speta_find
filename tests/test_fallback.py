"""When the online service has no requests left, a backup service and then the local model take over."""

from __future__ import annotations

import httpx
import pytest

from app.llm import LLMError, QuotaExhausted, ServiceBusy, set_llm
from app.llm.base import FallbackLLM, busy, make_chain, quota
from app.llm.config import LLMConfig, load_llm_config, validate
from app.llm.online_llm import OnlineLLM


class Model:
    def __init__(self, name, error=None):
        self.name, self.error, self.calls = name, error, 0

    def complete_json(self, system, user, schema):
        self.calls += 1
        if self.error:
            raise self.error
        return {"by": self.name}


def chain(*models):
    return FallbackLLM("online", "main", [(m.name, lambda m=m: m) for m in models])


def test_out_of_requests_moves_to_the_backup_and_lets_the_main_service_rest():
    main, backup, local = Model("gemini", quota("Google Gemini", 429)), Model("mistral"), Model("local")
    llm = chain(main, backup, local)
    assert llm.complete_json("s", "u", {}) == {"by": "mistral"}
    assert llm.complete_json("s", "u", {}) == {"by": "mistral"}
    assert (main.calls, backup.calls, local.calls) == (1, 2, 0)  # resting: not asked again at once

    llm._resting["gemini"] = 0  # rested: asked first again
    main.error = None
    assert llm.complete_json("s", "u", {}) == {"by": "gemini"}


def test_overloaded_services_and_a_failing_backup_end_at_the_local_model():
    llm = chain(Model("gemini", busy("Google Gemini", 503)), Model("mistral", LLMError("cheie greșită")), Model("local"))
    assert llm.complete_json("s", "u", {}) == {"by": "local"}


def test_when_nothing_answers_the_main_service_reason_is_shown():
    llm = chain(Model("gemini", quota("Google Gemini", 429)), Model("local", LLMError("Ollama nu rulează")))
    with pytest.raises(QuotaExhausted, match="Google Gemini"):
        llm.complete_json("s", "u", {})


def test_a_wrong_main_key_is_not_hidden_by_a_backup():
    backup = Model("mistral")
    with pytest.raises(LLMError, match="cheia"):
        chain(Model("gemini", LLMError("Serviciul online nu a acceptat cheia API.")), backup).complete_json("s", "u", {})
    assert backup.calls == 0


@pytest.mark.parametrize("status,message", [
    (429, "Resource has been exhausted (e.g. check quota)."),
    (402, "Insufficient Balance"),
    (403, "Your team does not have any credits or licenses yet."),
    (400, "Your credit balance is too low."),
])
def test_services_saying_the_requests_ran_out(monkeypatch, status, message):
    request = httpx.Request("POST", "https://example.test/v1/chat/completions")
    monkeypatch.setattr(httpx, "post", lambda *a, **k: httpx.Response(status, json={"error": {"message": message}}, request=request))
    with pytest.raises(QuotaExhausted, match="pe cheia Mistral s-au terminat"):
        OnlineLLM("https://example.test/v1", "key", "m", label="Mistral").complete_json("s", "u", {})


def test_a_plain_403_is_still_a_key_problem(monkeypatch):
    request = httpx.Request("POST", "https://example.test/v1/chat/completions")
    monkeypatch.setattr(httpx, "post", lambda *a, **k: httpx.Response(403, json={"error": {"message": "Forbidden"}}, request=request))
    with pytest.raises(LLMError, match="cheia API") as info:
        OnlineLLM("https://example.test/v1", "key", "m").complete_json("s", "u", {})
    assert not isinstance(info.value, (QuotaExhausted, ServiceBusy))


def test_claude_out_of_requests(monkeypatch):
    import anthropic

    from app.llm.anthropic_llm import AnthropicLLM

    llm = AnthropicLLM("key", "claude-haiku-9")
    response = httpx.Response(429, request=httpx.Request("POST", "https://api.anthropic.com/v1/messages"))
    error = anthropic.RateLimitError("rate limited", response=response, body=None)
    monkeypatch.setattr(llm.client.messages, "create", lambda **k: (_ for _ in ()).throw(error))
    with pytest.raises(QuotaExhausted, match="Anthropic Claude"):
        llm.complete_json("s", "u", {"type": "object"})


def test_the_chain_is_main_then_backups_then_local():
    config = LLMConfig("online", "http://localhost:11434", "gemma3:4b", "gemini", "k1", "gemini-9-flash",
                       backup_keys={"mistral": "k2", "openai": "k3"}, backup_models={"mistral": "mistral-small-latest"})
    llm = make_chain(config)
    assert [name for name, _ in llm.links] == ["gemini", "mistral", "openai", "local gemma3:4b"]
    assert (llm.provider, llm.model) == ("online", "gemini-9-flash")
    backup = llm.links[1][1]()
    assert (backup.api_key, backup.model, backup.label) == ("k2", "mistral-small-latest", "Mistral")
    assert make_chain(LLMConfig("local", "http://localhost:11434", "gemma3:4b", "gemini", "", "")).provider == "local"


def test_another_main_service_keeps_the_old_key_as_a_backup(client):
    current = LLMConfig("online", "", "", "gemini", "g-key", "gemini-9-flash", backup_keys={"mistral": "m-key"},
                        backup_models={"mistral": "mistral-small-latest"})
    config = validate({"online_service": "mistral", "online_api_key": ""}, current)
    assert (config.online_api_key, config.online_model) == ("m-key", "mistral-small-latest")
    assert config.backup_keys == {"gemini": "g-key"} and config.backup_models == {"gemini": "gemini-9-flash"}
    assert current.backup_keys == {"mistral": "m-key"}  # the saved settings are not changed in place


def test_adding_and_removing_backups_in_settings(client):
    assert client.put("/api/settings", json={"provider": "online", "online_service": "gemini", "online_api_key": "g"}).status_code == 200
    r = client.post("/api/settings/backups", json={"service": "mistral", "key": "m-secret"})
    assert r.status_code == 200, r.text
    assert r.json()["llm"]["backups"] == [{"service": "mistral", "label": "Mistral", "model": "picked-model"}]
    assert "m-secret" not in r.text
    assert load_llm_config().backup_keys == {"mistral": "m-secret"}

    r = client.post("/api/settings/backups", json={"service": "gemini", "key": "x"})
    assert r.status_code == 400 and "principal" in r.json()["error"]["message"]
    assert client.post("/api/settings/backups", json={"service": "openai", "key": ""}).status_code == 400

    assert client.delete("/api/settings/backups/mistral").json()["llm"]["backups"] == []
    assert load_llm_config().backup_keys == {}


def test_backup_models_are_picked_again_at_start(client, monkeypatch):
    from dataclasses import replace

    from app.llm import pick
    from app.llm.config import save_llm_config

    save_llm_config(replace(load_llm_config(), provider="online", online_service="gemini", online_api_key="g",
                            online_model="old", backup_keys={"mistral": "m"}, backup_models={"mistral": "old"}))
    monkeypatch.setattr(pick, "pick_model", lambda c: f"new-{c.online_service}")
    pick.refresh_model()
    config = load_llm_config()
    assert (config.online_model, config.backup_models) == ("new-gemini", {"mistral": "new-mistral"})


def test_a_document_read_when_every_service_ran_out_says_to_try_again(client, tmp_path):
    from tests.conftest import upload, wait_done
    from tests.test_redo_and_list_search import make_pdf

    set_llm(chain(Model("gemini", quota("Google Gemini", 429))))
    doc = wait_done(client, upload(client, make_pdf(tmp_path, ["Procura. 01.02.2023"], "procura.pdf"))[0]["id"])
    assert "s-au terminat" in doc["error"] and "Reîncearcă erorile" in doc["error"]


def test_online_models_are_checked_at_most_once_a_day(client, monkeypatch):
    from dataclasses import replace

    from app.llm import pick
    from app.llm.config import add_backup, save_llm_config

    save_llm_config(replace(load_llm_config(), provider="online", online_service="gemini", online_api_key="g"))
    picks = []
    monkeypatch.setattr(pick, "pick_model", lambda c: picks.append(c.online_service) or "m")
    pick.refresh_model()
    pick.refresh_model()  # the next start the same day: no requests
    assert picks == ["gemini"]

    save_llm_config(add_backup(load_llm_config(), "mistral", "k", "m"))  # another key: checked again
    pick.refresh_model()
    assert picks == ["gemini", "gemini", "mistral"]
