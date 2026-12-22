"""Which language model the app uses, as chosen in the Settings tab.

.env gives the starting values; whatever staff save in Settings is stored in the
database (table `settings`, key "llm") and wins from then on.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field, replace

from ..config import PROVIDER_ALIASES, PROVIDERS, get_settings
from ..db import get_conn, now_iso

# Online services. "openai" kind: OpenAI-compatible chat API over HTTP; "anthropic":
# Claude through Anthropic's SDK. `free`: has a free plan. Staff do not choose a model:
# `fast` names the service's fast models (version in the first group), and the newest one
# that answers is used (see pick.py), so no model name is hard-coded.
def _svc(label, url, key_url, free, fast, kind="openai"):
    return {"label": label, "url": url, "key_url": key_url, "free": free, "fast": fast, "kind": kind}


ONLINE_SERVICES: dict[str, dict] = {
    # Free plans
    "gemini": _svc("Google Gemini", "https://generativelanguage.googleapis.com/v1beta/openai",
                   "https://aistudio.google.com/apikey", True,
                   [r"gemini-(\d+(?:\.\d+)?)-flash(?:-preview[-\d]*|-\d{3})?$"]),
    "mistral": _svc("Mistral", "https://api.mistral.ai/v1", "https://console.mistral.ai/api-keys", True,
                    [r"^mistral-small-(latest|\d{4})$"]),
    # Paid
    "anthropic": _svc("Anthropic Claude", "https://api.anthropic.com",
                      "https://platform.claude.com/settings/keys", False,
                      [r"^claude-haiku-(\d+(?:-\d{1,2})?)(?:-\d{8})?$", r"^claude-(\d+(?:-\d)?)-haiku(?:-\d{8})?$"],
                      kind="anthropic"),
    "openai": _svc("OpenAI (modele ChatGPT)", "https://api.openai.com/v1",
                   "https://platform.openai.com/api-keys", False,
                   [r"^gpt-(\d+(?:\.\d+)?)o?-mini(?:-\d{4}-\d\d-\d\d)?$"]),
    "deepseek": _svc("DeepSeek", "https://api.deepseek.com/v1", "https://platform.deepseek.com/api_keys", False,
                     [r"^deepseek-(chat)$"]),
    "xai": _svc("xAI Grok", "https://api.x.ai/v1", "https://console.x.ai", False,
                [r"^grok-(\d+(?:[.-]\d+)?)-fast-non-reasoning$", r"^grok-(\d+(?:[.-]\d+)?)-mini$"]),
}


def key_optional(service: str) -> bool:
    """Claude can use an `ant auth login` sign-in on this computer instead of a key."""
    return ONLINE_SERVICES.get(service, {}).get("kind") == "anthropic"


# Shown as suggestions in Settings; any model installed in Ollama can be used.
LOCAL_SUGGESTIONS = [
    {"name": "gemma3:4b", "note": "Recomandat. Română bună, aproximativ 3,3 GB, rulează cu 8 GB RAM."},
    {"name": "gemma3:12b", "note": "Răspunsuri mai bune, aproximativ 8 GB, necesită 16 GB RAM; lent fără placă video."},
    {"name": "gemma3:1b", "note": "Cel mai mic și mai rapid, română mai slabă. Pentru calculatoare mai vechi."},
]


class ConfigError(ValueError):
    """A setting staff entered is not valid. The message is shown to them."""


@dataclass
class LLMConfig:
    provider: str  # local | online | off
    local_url: str
    local_model: str
    online_service: str
    online_api_key: str
    online_model: str  # picked by the app (pick.py), not by staff
    # Backup services, in order: used when the online service has no requests left (base.FallbackLLM).
    backup_keys: dict[str, str] = field(default_factory=dict)
    backup_models: dict[str, str] = field(default_factory=dict)

    @property
    def online_base_url(self) -> str:
        return ONLINE_SERVICES[self.online_service]["url"]

    def public(self) -> dict:
        """What the browser may see: the API keys are never sent back, only whether one is set."""
        data = asdict(self)
        for secret in ("online_api_key", "backup_keys", "backup_models"):
            data.pop(secret)
        data["online_api_key_set"] = bool(self.online_api_key)
        data["online_base_url"] = self.online_base_url
        data["backups"] = [
            {"service": s, "label": ONLINE_SERVICES[s]["label"], "model": self.backup_models.get(s, "")}
            for s in self.backup_keys
        ]
        return data


def _defaults() -> LLMConfig:
    s = get_settings()
    service = s.online_service if s.online_service in ONLINE_SERVICES else "gemini"
    return LLMConfig(
        provider=s.llm_provider,
        local_url=s.ollama_url,
        local_model=s.local_model,
        online_service=service,
        online_api_key=s.online_api_key,
        online_model="",
    )


def load_llm_config() -> LLMConfig:
    config = _defaults()
    with get_conn() as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = 'llm'").fetchone()
    if row:
        try:
            saved = json.loads(row["value"])
        except ValueError:
            saved = {}
        known = {k: v for k, v in saved.items() if k in asdict(config) and isinstance(v, str)}
        for name in ("backup_keys", "backup_models"):  # services no longer offered are left out
            value = saved.get(name)
            if isinstance(value, dict):
                known[name] = {k: v for k, v in value.items() if k in ONLINE_SERVICES and isinstance(v, str)}
        config = replace(config, **known)
    if config.online_service not in ONLINE_SERVICES:  # a service no longer offered: set it up again
        config = replace(config, online_service="gemini", online_api_key="", online_model="")
    return config


def add_backup(config: LLMConfig, service: str, key: str, model: str) -> LLMConfig:
    """The config with this backup service at the end of the list (or its key replaced)."""
    keys, models = dict(config.backup_keys), dict(config.backup_models)
    keys[service], models[service] = key, model
    return replace(config, backup_keys=keys, backup_models=models)


def check_backup(config: LLMConfig, service: str, key: str) -> None:
    if service not in ONLINE_SERVICES:
        raise ConfigError("Alegeți unul dintre serviciile online din listă.")
    if service == config.online_service:
        raise ConfigError("Acesta este serviciul principal; alegeți alt serviciu ca rezervă.")
    if not key and not key_optional(service):
        raise ConfigError("Introduceți cheia API a serviciului de rezervă.")


def remove_backup(config: LLMConfig, service: str) -> LLMConfig:
    keys, models = dict(config.backup_keys), dict(config.backup_models)
    keys.pop(service, None)
    models.pop(service, None)
    return replace(config, backup_keys=keys, backup_models=models)


def _clean_url(value: str, label: str) -> str:
    value = value.strip().rstrip("/")
    if value and not value.startswith(("http://", "https://")):
        raise ConfigError(f"{label} trebuie să înceapă cu http:// sau https://.")
    return value


def validate(changes: dict, current: LLMConfig) -> LLMConfig:
    """Apply changes from the Settings form to the current config, or raise ConfigError."""
    allowed = set(asdict(current)) - {"backup_keys", "backup_models"}  # changed by add/remove_backup
    unknown = set(changes) - allowed
    if unknown:
        raise ConfigError(f"Setare necunoscută: {', '.join(sorted(unknown))}.")
    values = {}
    for key, value in changes.items():
        if value is None:
            continue
        if not isinstance(value, str):
            raise ConfigError(f"Setarea {key} trebuie să fie text.")
        values[key] = value.strip()
    # An empty key field means "keep the key that is already stored".
    if values.get("online_api_key", None) == "":
        values.pop("online_api_key")
    config = replace(current, **values)
    if config.online_service != current.online_service:
        # Another main service: the old one's key becomes the first backup, and a backup's key is
        # taken for the new main service unless one was typed.
        keys, models = dict(current.backup_keys), dict(current.backup_models)
        if current.online_api_key:
            keys = {current.online_service: current.online_api_key, **keys}
            models = {current.online_service: current.online_model, **models}
        if "online_api_key" not in values:
            config.online_api_key = keys.get(config.online_service, "")
        config.online_model = models.get(config.online_service, "")
        keys.pop(config.online_service, None)
        models.pop(config.online_service, None)
        config.backup_keys, config.backup_models = keys, models

    config.provider = PROVIDER_ALIASES.get(config.provider, config.provider)
    if config.provider not in PROVIDERS:
        raise ConfigError("Alegeți un model local, un model online sau niciun model.")
    if config.online_service not in ONLINE_SERVICES:
        raise ConfigError("Alegeți unul dintre serviciile online din listă.")
    config.local_url = _clean_url(config.local_url, "Adresa serverului de modele locale")
    if config.provider == "local":
        if not config.local_url:
            raise ConfigError("Introduceți adresa serverului de modele locale (Ollama).")
        if not config.local_model:
            raise ConfigError("Alegeți ce model local să fie folosit.")
    if config.provider == "online":
        if not config.online_api_key and not key_optional(config.online_service):
            raise ConfigError("Introduceți cheia API pentru serviciul online.")
    return config


def save_llm_config(config: LLMConfig) -> None:
    from .base import set_llm

    with get_conn() as conn:
        conn.execute(
            "INSERT INTO settings (key, value, updated_at) VALUES ('llm', ?, ?)"
            " ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at",
            (json.dumps(asdict(config)), now_iso()),
        )
    set_llm(None)  # the next call builds the model client from the new settings
