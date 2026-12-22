"""Claude through Anthropic's own API and SDK (paid; not OpenAI-compatible).

Structured output (`output_config.format`) guarantees the answer is JSON matching the
schema. With no key in Settings, the SDK looks for other credentials on this computer
(ANTHROPIC_API_KEY, or a sign-in made with `ant auth login`); inside Docker only a key works.
"""

from __future__ import annotations

import json
import threading
from typing import Any

import anthropic

from .base import LLMError, ModelUnusable, busy, quota


class AnthropicLLM:
    provider = "online"

    def __init__(self, api_key: str, model: str):
        self.model = model
        self.api_key = api_key
        self.client = anthropic.Anthropic(api_key=api_key or None, timeout=120.0, max_retries=2)
        # Low effort suits these short extraction and checking tasks. Older models
        # without effort support reject it; then it is left out from that point on.
        self._effort = True
        self._lock = threading.Lock()

    def complete_json(self, system: str, user: str, schema: dict[str, Any]) -> dict[str, Any]:
        if not self.model:
            raise LLMError("Nu este ales niciun model Claude (vezi Setări).")
        output_config: dict[str, Any] = {"format": {"type": "json_schema", "schema": schema}}
        with self._lock:
            use_effort = self._effort
        if use_effort:
            output_config["effort"] = "low"
        try:
            try:
                response = self._create(system, user, output_config)
            except anthropic.BadRequestError as exc:
                if not use_effort or "effort" not in str(exc).lower():
                    raise
                with self._lock:
                    self._effort = False
                output_config.pop("effort")
                response = self._create(system, user, output_config)
        except anthropic.AuthenticationError as exc:
            raise LLMError("Anthropic nu a acceptat cheia API.") from exc
        except anthropic.PermissionDeniedError as exc:
            raise ModelUnusable("Această cheie API Anthropic nu are acces la acest model.") from exc
        except anthropic.NotFoundError as exc:
            raise ModelUnusable(f"Anthropic nu oferă modelul „{self.model}”.") from exc
        except anthropic.RateLimitError as exc:
            raise quota("Anthropic Claude", 429) from exc
        except anthropic.BadRequestError as exc:
            if "credit balance" in str(exc.message).lower():  # no credit left on the account
                raise quota("Anthropic Claude", 400) from exc
            raise ModelUnusable(f"Anthropic a respins cererea: {exc.message}") from exc
        except anthropic.APIStatusError as exc:
            if exc.status_code >= 500:  # 529: overloaded
                raise busy("Anthropic Claude", exc.status_code) from exc
            raise LLMError(f"Anthropic a returnat o eroare ({exc.status_code}).") from exc
        except anthropic.APIConnectionError as exc:
            raise LLMError(
                "Anthropic nu poate fi accesat. Este acest calculator conectat la internet?"
            ) from exc
        except TypeError as exc:
            # Raised by the SDK while building the request when it finds no credentials.
            if "authentication" not in str(exc).lower():
                raise
            raise LLMError("Nu este setată nicio cheie API Anthropic (vezi Setări).") from exc

        if response.stop_reason == "refusal":
            raise LLMError("Claude a refuzat această cerere.")
        if response.stop_reason == "max_tokens":
            raise LLMError("Răspunsul lui Claude a fost întrerupt.")
        text = next((b.text for b in response.content if b.type == "text"), None)
        if text is None:
            raise LLMError("Claude nu a dat niciun răspuns.")
        try:
            value = json.loads(text)
        except json.JSONDecodeError as exc:
            raise LLMError("Claude a returnat un răspuns ilizibil.") from exc
        if not isinstance(value, dict):
            raise LLMError("Claude a returnat un răspuns ilizibil.")
        return value

    def _create(self, system: str, user: str, output_config: dict[str, Any]):
        try:
            return self.client.messages.create(
                model=self.model,
                max_tokens=16000,
                system=system,
                messages=[{"role": "user", "content": user}],
                output_config=output_config,
            )
        except anthropic.APIStatusError as exc:
            from ..diagnostics import note_service_error

            note_service_error("Anthropic Claude", self.model, exc.status_code, exc.message)
            raise


def list_models(api_key: str) -> list[str]:
    """Claude models this key can use that support structured output, newest first."""
    client = anthropic.Anthropic(api_key=api_key or None, timeout=20.0, max_retries=1)
    try:
        models = list(client.models.list())
    except anthropic.AuthenticationError as exc:
        raise LLMError("Anthropic nu a acceptat cheia API.") from exc
    except anthropic.APIStatusError as exc:
        raise LLMError(f"Anthropic a returnat o eroare ({exc.status_code}).") from exc
    except anthropic.APIConnectionError as exc:
        raise LLMError("Anthropic nu poate fi accesat. Este acest calculator conectat la internet?") from exc
    except TypeError as exc:
        if "authentication" not in str(exc).lower():
            raise
        raise LLMError("Introduceți mai întâi cheia API Anthropic.") from exc

    def structured(m) -> bool:
        try:
            return bool(m.capabilities["structured_outputs"]["supported"])
        except (TypeError, KeyError, AttributeError):
            return True  # capability data missing: let the person try it

    models.sort(key=lambda m: m.created_at, reverse=True)
    return [m.id for m in models if structured(m)]
