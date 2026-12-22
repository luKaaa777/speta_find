"""One interface for every model (local, online or none): complete_json(system, user, schema) -> dict."""

from __future__ import annotations

import json
import logging
import re
import threading
import time
from dataclasses import replace
from typing import Any, Callable, Protocol

log = logging.getLogger(__name__)


class LLMError(Exception):
    """Raised for any provider failure. The message is safe to show to staff."""


class ModelUnusable(LLMError):
    """The service refuses this model for the app's requests (not a limit or a network fault)."""


class Unavailable(LLMError):
    """The service cannot answer for now, but another one could (FallbackLLM moves on)."""


class ServiceBusy(Unavailable):
    """The service's servers are overloaded (503, Anthropic's 529): try again in a few minutes."""


class QuotaExhausted(Unavailable):
    """The key has no requests (or credit) left for now: 429, 402, or a message saying so."""


def busy(label: str, code: int) -> ServiceBusy:
    return ServiceBusy(
        f"Serverele {label} sunt supraîncărcate momentan (eroare {code}). Problema este la {label}, "
        "nu în aplicație sau în fișier. Încercați din nou peste câteva minute."
    )


def quota(label: str, code: int | str) -> QuotaExhausted:
    return QuotaExhausted(
        f"Cererile disponibile pe cheia {label} s-au terminat deocamdată (eroare {code}). Adăugați în "
        "Setări un serviciu de rezervă sau încercați din nou mai târziu."
    )


class LLM(Protocol):
    provider: str
    model: str

    def complete_json(self, system: str, user: str, schema: dict[str, Any]) -> dict[str, Any]:
        ...


def parse_json_text(text: str) -> dict[str, Any]:
    """Parse a JSON object from model text, tolerating code fences or stray prose."""
    text = text.strip()
    fenced = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, re.DOTALL)
    if fenced:
        text = fenced.group(1)
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end <= start:
            raise LLMError("Modelul de limbaj a returnat un răspuns ilizibil.")
        try:
            value = json.loads(text[start : end + 1])
        except json.JSONDecodeError as exc:
            raise LLMError("Modelul de limbaj a returnat un răspuns ilizibil.") from exc
    if not isinstance(value, dict):
        raise LLMError("Modelul de limbaj a returnat un răspuns ilizibil.")
    return value


class NoLLM:
    """Used when Settings say "no language model": every call fails softly, so uploads
    keep their filename/regex details and search shows the closest matches by text."""

    provider = "off"
    model = ""

    def complete_json(self, system: str, user: str, schema: dict[str, Any]) -> dict[str, Any]:
        raise LLMError("Niciun model de limbaj nu este activat (vezi Setări).")


def make_llm(config) -> LLM:
    """Build a client for an LLMConfig (saved or about to be tested)."""
    if config.provider == "local":
        from .ollama_llm import OllamaLLM

        return OllamaLLM(config.local_url, config.local_model)
    if config.provider == "online" and config.online_service == "anthropic":
        from .anthropic_llm import AnthropicLLM

        return AnthropicLLM(config.online_api_key, config.online_model)
    if config.provider == "online":
        from .config import ONLINE_SERVICES
        from .online_llm import OnlineLLM

        return OnlineLLM(
            config.online_base_url,
            config.online_api_key,
            config.online_model,
            label=ONLINE_SERVICES[config.online_service]["label"],
        )
    return NoLLM()


class FallbackLLM:
    """The online service from Settings, then each backup service, then the local model: when
    one has no requests left or its servers are overloaded, the next one does the work. One
    that could not answer rests a while, then is tried first again."""

    REST = 600.0  # seconds

    def __init__(self, provider: str, model: str, links: list[tuple[str, Callable[[], LLM]]]):
        self.provider, self.model = provider, model
        self.links = links  # (name for the log, builds the client)
        self._clients: dict[str, LLM] = {}
        self._resting: dict[str, float] = {}
        self._lock = threading.Lock()

    def _client(self, name: str, build: Callable[[], LLM]) -> LLM:
        with self._lock:
            if name not in self._clients:
                self._clients[name] = build()
            return self._clients[name]

    def complete_json(self, system: str, user: str, schema: dict[str, Any]) -> dict[str, Any]:
        now = time.monotonic()
        with self._lock:
            order = sorted(self.links, key=lambda link: self._resting.get(link[0], 0) > now)  # resting ones last
        unavailable: LLMError | None = None
        other: LLMError | None = None
        for name, build in order:
            try:
                answer = self._client(name, build).complete_json(system, user, schema)
            except Unavailable as exc:
                with self._lock:
                    self._resting[name] = time.monotonic() + self.REST
                log.warning("Language model %s cannot answer now, trying the next one: %s", name, exc)
                unavailable = unavailable or exc
                continue
            except LLMError as exc:
                if unavailable is None and name == self.links[0][0]:
                    raise  # the main service itself is the problem (key, network): no switching
                log.warning("Backup language model %s failed: %s", name, exc)
                other = other or exc
                continue
            if name != self.links[0][0]:
                log.info("Answered by the backup language model %s", name)
            return answer
        raise unavailable or other or LLMError("Niciun model de limbaj nu a putut răspunde.")


def make_chain(config) -> LLM:
    """The client the app uses: for an online service, with its backups and the local model."""
    if config.provider != "online":
        return make_llm(config)
    links = [(config.online_service, lambda: make_llm(config))]
    for service, key in config.backup_keys.items():
        backup = replace(config, online_service=service, online_api_key=key, online_model=config.backup_models.get(service, ""))
        links.append((service, lambda backup=backup: make_llm(backup)))
    if config.local_model:
        links.append((f"local {config.local_model}", lambda: _local(config)))
    return FallbackLLM("online", config.online_model, links)


def _local(config) -> LLM:
    from .ollama_llm import start

    start(config.local_url)  # installed but not running: start it (only once a model is needed)
    return make_llm(replace(config, provider="local"))


_llm: LLM | None = None
_lock = threading.Lock()


def get_llm() -> LLM:
    global _llm
    with _lock:
        if _llm is None:
            from .config import load_llm_config

            _llm = make_chain(load_llm_config())
        return _llm


def set_llm(llm: LLM | None) -> None:
    """Swap the model client (None: rebuild from the saved settings on next use)."""
    global _llm
    with _lock:
        _llm = llm
