"""Staff do not choose an online model: the app takes the service's newest fast model that
answers. Done when the settings are saved and again at each start, so a model the service
retires is replaced and a newer fast model is taken up without anyone doing anything."""

from __future__ import annotations

import logging
import re
import time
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


CHECK_EVERY = 24 * 3600  # seconds: each check sends a few requests to every service with a key


def _checked(config: LLMConfig) -> tuple[str, float]:
    """The services and keys checked last, and when (a fingerprint, not the keys)."""
    import hashlib
    import json

    from ..db import get_conn

    keys = json.dumps([config.online_service, config.online_api_key, config.backup_keys], sort_keys=True)
    fingerprint = hashlib.sha256(keys.encode()).hexdigest()
    with get_conn() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = 'llm_checked'").fetchone()
    last = json.loads(row["value"]) if row else {}
    return fingerprint, last.get("at", 0) if last.get("fingerprint") == fingerprint else 0


def _mark_checked(fingerprint: str) -> None:
    import json

    from ..db import get_conn, now_iso

    with get_conn() as conn:
        conn.execute(
            "INSERT INTO settings (key, value, updated_at) VALUES ('llm_checked', ?, ?)"
            " ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
            (json.dumps({"fingerprint": fingerprint, "at": time.time()}), now_iso()),
        )


def refresh_model() -> None:
    """At start, at most once a day: pick again for the saved online service and its backups,
    and keep what changed."""
    from .config import load_llm_config, save_llm_config

    config = load_llm_config()
    if config.provider != "online":
        return
    fingerprint, last = _checked(config)
    if time.time() - last < CHECK_EVERY:
        return
    picked = {}
    for service, key in {config.online_service: config.online_api_key, **config.backup_keys}.items():
        if not (key or ONLINE_SERVICES[service]["kind"] == "anthropic"):
            continue
        try:
            picked[service] = pick_model(replace(config, online_service=service, online_api_key=key))
        except LLMError as exc:
            log.warning("Online model of %s not checked at start: %s", service, exc)
    if picked:
        _mark_checked(fingerprint)
    main = picked.pop(config.online_service, config.online_model)
    updated = replace(config, online_model=main, backup_models={**config.backup_models, **picked})
    if updated != config and load_llm_config() == config:  # unchanged meanwhile
        save_llm_config(updated)
        log.info("Online models are now %s", {config.online_service: main, **picked})
