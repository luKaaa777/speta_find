"""Which model a single search may use: the one saved in Settings, another local
model installed in Ollama, the configured online model, or none."""

from __future__ import annotations

from dataclasses import replace

from ..llm import LLM, LLMError, get_llm, make_llm
from ..llm.base import NoLLM
from ..llm.config import ONLINE_SERVICES, ConfigError, LLMConfig, key_optional, load_llm_config


def _online_ready(config: LLMConfig) -> bool:
    has_key = bool(config.online_api_key) or key_optional(config.online_service)
    return bool(has_key and config.online_model and config.online_base_url)


def _default(config: LLMConfig) -> dict:
    model = {"local": config.local_model, "online": config.online_model}.get(config.provider, "")
    return {"provider": config.provider, "model": model}


def search_model_options() -> dict:
    from ..llm.ollama_llm import list_models

    config = load_llm_config()
    try:
        installed = list_models(config.local_url, timeout=3.0)
        local_running = True
    except LLMError:
        installed, local_running = [], False
    # The saved local model stays in the list even while Ollama is not running,
    # so the choice does not silently change; searching then reports the problem.
    local = list(dict.fromkeys(([config.local_model] if config.local_model else []) + installed))
    options = [{"provider": "local", "model": name, "service": ""} for name in local]
    if _online_ready(config):
        service = ONLINE_SERVICES[config.online_service]["label"]
        options.append({"provider": "online", "model": config.online_model, "service": service})
    options.append({"provider": "off", "model": "", "service": ""})
    return {"options": options, "default": _default(config), "local_running": local_running}


def resolve_search_model(provider: str | None, model: str | None) -> LLM:
    """The client for the chosen model, or ConfigError with a message for staff."""
    if not provider:
        return get_llm()
    config = load_llm_config()
    model = (model or "").strip()
    if {"provider": provider, "model": model} == _default(config) or (provider == "off" == config.provider):
        return get_llm()
    if provider == "off":
        return NoLLM()
    if provider == "local":
        if not model or len(model) > 200 or any(c.isspace() for c in model):
            raise ConfigError("Alegeți un model local.")
        return make_llm(replace(config, provider="local", local_model=model))
    if provider == "online":
        if not _online_ready(config):
            raise ConfigError("Modelul online nu este configurat încă (vezi Setări).")
        if model and model != config.online_model:
            raise ConfigError("Se poate folosi doar modelul online ales în Setări.")
        return make_llm(replace(config, provider="online"))
    raise ConfigError("Alegeți un model local, modelul online sau niciun model.")
