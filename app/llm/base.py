"""One interface for every model (local, online or none): complete_json(system, user, schema) -> dict."""

from __future__ import annotations

import json
import re
import threading
from typing import Any, Protocol


class LLMError(Exception):
    """Raised for any provider failure. The message is safe to show to staff."""


class ModelUnusable(LLMError):
    """The service refuses this model for the app's requests (not a limit or a network fault)."""


class ServiceBusy(LLMError):
    """The service's servers are overloaded (503, Anthropic's 529): try again in a few minutes."""


def busy(label: str, code: int) -> ServiceBusy:
    return ServiceBusy(
        f"Serverele {label} sunt supraîncărcate momentan (eroare {code}). Problema este la {label}, "
        "nu în aplicație sau în fișier. Încercați din nou peste câteva minute."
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


_llm: LLM | None = None
_lock = threading.Lock()


def get_llm() -> LLM:
    global _llm
    with _lock:
        if _llm is None:
            from .config import load_llm_config

            _llm = make_llm(load_llm_config())
        return _llm


def set_llm(llm: LLM | None) -> None:
    """Swap the model client (None: rebuild from the saved settings on next use)."""
    global _llm
    with _lock:
        _llm = llm
