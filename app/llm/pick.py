"""Staff do not choose an online model: the app takes the service's newest fast model that
answers. Done when the settings are saved and again at each start, so a model the service
retires is replaced and a newer fast model is taken up without anyone doing anything."""

from __future__ import annotations

import logging
import re
from dataclasses import replace

from .base import LLMError, ModelUnusable, make_llm
from .config import ONLINE_SERVICES, LLMConfig

log = logging.getLogger(__name__)


def probe(config: LLMConfig) -> dict:
    """One small request, as the Test button in Settings sends."""
    return make_llm(config).complete_json(
        "You check that a model works. Answer in Romanian.",
        "Scrie data de 18 martie 2024 în formatul AAAA-LL-ZZ.",
        {"type": "object", "properties": {"date": {"type": "string"}}, "required": ["date"], "additionalProperties": False},
    )


def candidates(service: str, ids: list[str]) -> list[str]:
    """The service's fast models, best first: earlier pattern, stable before preview (previews
    are the first to be overloaded), newer version, the alias rather than a dated copy. A version without digits ("latest") counts as newest."""
    ranked = []
    for rank, pattern in enumerate(ONLINE_SERVICES[service]["fast"]):
        for model in ids:
            match = re.search(pattern, model)
            if match:
                numbers = [int(n) for n in re.findall(r"\d+", match.group(1))][:4]
                version = tuple(-n for n in numbers + [0] * (4 - len(numbers))) if numbers else (float("-inf"),)
                ranked.append((rank, bool(re.search(r"preview|exp|beta", model)), version, len(model), model))
    return list(dict.fromkeys(r[-1] for r in sorted(ranked)))


def list_ids(config: LLMConfig) -> list[str]:
    if ONLINE_SERVICES[config.online_service]["kind"] == "anthropic":
        from .anthropic_llm import list_models

        return list_models(config.online_api_key)
    from .online_llm import list_models

    return list_models(config.online_base_url, config.online_api_key)


def pick_model(config: LLMConfig) -> str:
    """The model to use, or LLMError (bad key, no internet) / ModelUnusable (none answers)."""
    found = candidates(config.online_service, list_ids(config))
    for model in found[:3]:
        try:
            probe(replace(config, online_model=model))
        except ModelUnusable:
            continue
        except LLMError:
            return model  # a limit or the network, not the model: it is still the best one
        return model
    raise ModelUnusable("Serviciul nu oferă acum niciun model potrivit pentru această cheie")


def refresh_model() -> None:
    """At start: pick again for the saved online settings and keep the result if it changed."""
    from .config import load_llm_config, save_llm_config

    config = load_llm_config()
    if config.provider != "online" or not (config.online_api_key or ONLINE_SERVICES[config.online_service]["kind"] == "anthropic"):
        return
    try:
        model = pick_model(config)
    except LLMError as exc:
        log.warning("Online model not checked at start: %s", exc)
        return
    if model != config.online_model and load_llm_config() == config:  # unchanged meanwhile
        save_llm_config(replace(config, online_model=model))
        log.info("Online model is now %s", model)
