"""Which language model the app uses, as chosen in the Settings tab.

.env gives the starting values; whatever staff save in Settings is stored in the
database (table `settings`, key "llm") and wins from then on.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, replace

from ..config import PROVIDER_ALIASES, PROVIDERS, get_settings
from ..db import get_conn, now_iso

# Online services. "openai" kind: OpenAI-compatible chat API over HTTP; "anthropic":
# Claude through Anthropic's SDK. `free`: has a free plan. The model list is fetched from
# the service itself (Settings > Load models), so no model names are hard-coded here.
def _svc(label, url, key_url, free, kind="openai"):
    return {"label": label, "url": url, "key_url": key_url, "free": free, "kind": kind}


ONLINE_SERVICES: dict[str, dict] = {
    # Free plans
    "gemini": _svc("Google Gemini", "https://generativelanguage.googleapis.com/v1beta/openai",
                   "https://aistudio.google.com/apikey", True),
    "groq": _svc("Groq", "https://api.groq.com/openai/v1", "https://console.groq.com/keys", True),
    "openrouter": _svc("OpenRouter (doar modele gratuite)", "https://openrouter.ai/api/v1",
                       "https://openrouter.ai/settings/keys", True),
    "mistral": _svc("Mistral", "https://api.mistral.ai/v1", "https://console.mistral.ai/api-keys", True),
    "cerebras": _svc("Cerebras", "https://api.cerebras.ai/v1", "https://cloud.cerebras.ai", True),
    "huggingface": _svc("Hugging Face", "https://router.huggingface.co/v1",
                        "https://huggingface.co/settings/tokens", True),
    # Paid
    "anthropic": _svc("Anthropic Claude", "https://api.anthropic.com",
                      "https://platform.claude.com/settings/keys", False, kind="anthropic"),
    "openai": _svc("OpenAI (modele ChatGPT)", "https://api.openai.com/v1",
                   "https://platform.openai.com/api-keys", False),
    "deepseek": _svc("DeepSeek", "https://api.deepseek.com/v1", "https://platform.deepseek.com/api_keys", False),
    "xai": _svc("xAI Grok", "https://api.x.ai/v1", "https://console.x.ai", False),
    "together": _svc("Together AI", "https://api.together.xyz/v1",
                     "https://api.together.ai/settings/api-keys", False),
    "custom": _svc("Altul (compatibil OpenAI)", "", "", False),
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
    online_url: str
    online_api_key: str
    online_model: str

    @property
    def online_base_url(self) -> str:
        if self.online_service != "custom":
            return ONLINE_SERVICES[self.online_service]["url"]
        return self.online_url

    def public(self) -> dict:
        """What the browser may see: the API key is never sent back, only whether one is set."""
        data = asdict(self)
        data.pop("online_api_key")
        data["online_api_key_set"] = bool(self.online_api_key)
        data["online_base_url"] = self.online_base_url
        return data


def _defaults() -> LLMConfig:
    s = get_settings()
    service = s.online_service if s.online_service in ONLINE_SERVICES else "custom"
    return LLMConfig(
        provider=s.llm_provider,
        local_url=s.ollama_url,
        local_model=s.local_model,
        online_service=service,
        online_url=s.online_url,
        online_api_key=s.online_api_key,
        online_model=s.online_model,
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
        config = replace(config, **known)
    return config


def _clean_url(value: str, label: str) -> str:
    value = value.strip().rstrip("/")
    if value and not value.startswith(("http://", "https://")):
        raise ConfigError(f"{label} trebuie să înceapă cu http:// sau https://.")
    return value


def validate(changes: dict, current: LLMConfig) -> LLMConfig:
    """Apply changes from the Settings form to the current config, or raise ConfigError."""
    allowed = set(asdict(current))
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

    config.provider = PROVIDER_ALIASES.get(config.provider, config.provider)
    if config.provider not in PROVIDERS:
        raise ConfigError("Alegeți un model local, un model online sau niciun model.")
    if config.online_service not in ONLINE_SERVICES:
        raise ConfigError("Alegeți unul dintre serviciile online din listă.")
    config.local_url = _clean_url(config.local_url, "Adresa serverului de modele locale")
    config.online_url = _clean_url(config.online_url, "Adresa serviciului online")
    if config.provider == "local":
        if not config.local_url:
            raise ConfigError("Introduceți adresa serverului de modele locale (Ollama).")
        if not config.local_model:
            raise ConfigError("Alegeți ce model local să fie folosit.")
    if config.provider == "online":
        if not config.online_base_url:
            raise ConfigError("Introduceți adresa serviciului online.")
        if not config.online_model:
            raise ConfigError("Alegeți ce model online să fie folosit.")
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
