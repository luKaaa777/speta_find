"""Online model through any OpenAI-compatible chat API (Gemini, Groq, OpenRouter, Mistral, ...).

Free services differ in how much of the JSON-schema feature they support, so the
adapter tries a strict schema first, then plain JSON mode, then instructions only,
and remembers what worked. Every answer is checked by the caller either way.
"""

from __future__ import annotations

import json
import re
import threading
from typing import Any

import httpx

from .base import LLMError, parse_json_text

MODES = ("json_schema", "json_object", "prompt")
# Model lists also hold models that cannot chat; leave those out of the choice.
NOT_CHAT = re.compile(
    r"embed|tts|whisper|transcri|dall-e|image|moderation|audio|realtime|speech|rerank|guard|search-preview|"
    r"antigravity|deep-research|computer-use",  # Gemini agents: not served by chat/completions
    re.I,
)


class OnlineLLM:
    provider = "online"

    def __init__(self, base_url: str, api_key: str, model: str, free_only: bool = False):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.free_only = free_only
        self._mode = 0
        self._temperature = True  # some models (e.g. OpenAI reasoning models) only accept the default
        self._lock = threading.Lock()

    def _body(self, mode: str, system: str, user: str, schema: dict[str, Any], temperature: bool) -> dict[str, Any]:
        if mode != "json_schema":
            system += (
                "\n\nAnswer with only a JSON object (no other text) that follows this JSON schema:\n"
                + json.dumps(schema, ensure_ascii=False)
            )
        body: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }
        if temperature:
            body["temperature"] = 0
        if mode == "json_schema":
            body["response_format"] = {
                "type": "json_schema",
                "json_schema": {"name": "result", "schema": schema, "strict": True},
            }
        elif mode == "json_object":
            body["response_format"] = {"type": "json_object"}
        return body

    def _post(self, body: dict[str, Any]) -> httpx.Response:
        try:
            return httpx.post(
                f"{self.base_url}/chat/completions",
                json=body,
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=120.0,
            )
        except httpx.HTTPError as exc:
            raise LLMError(
                "Modelul online nu poate fi accesat. Este acest calculator conectat la internet?"
            ) from exc

    def complete_json(self, system: str, user: str, schema: dict[str, Any]) -> dict[str, Any]:
        if not self.api_key:
            raise LLMError("Nu este setată nicio cheie API pentru modelul online (vezi Setări).")
        if not self.model:
            raise LLMError("Nu este ales niciun model online (vezi Setări).")
        with self._lock:
            start, temperature = self._mode, self._temperature
        index = start
        while index < len(MODES):
            response = self._post(self._body(MODES[index], system, user, schema, temperature))
            if response.status_code in (400, 422):
                if temperature and "temperature" in response.text.lower():
                    temperature = False  # retry the same format without it
                    with self._lock:
                        self._temperature = False
                    continue
                # Usually this service does not support the response format; step down.
                if index < len(MODES) - 1:
                    index += 1
                    continue
            _raise_for_status(response, self.model)
            with self._lock:
                self._mode = index
            return parse_json_text(_content(response))
        raise LLMError("Modelul online nu a acceptat cererea.")  # pragma: no cover


def _raise_for_status(response: httpx.Response, model: str) -> None:
    code = response.status_code
    if code == 200:
        return
    if code in (401, 403):
        raise LLMError("Serviciul online nu a acceptat cheia API.")
    if code == 404:
        raise LLMError(f"Serviciul online nu oferă modelul „{model}”.")
    if code == 429:
        raise LLMError(
            "Limita gratuită de cereri a serviciului online este epuizată momentan. "
            "Așteptați un minut sau treceți la modelul local."
        )
    raise LLMError(f"Serviciul online a returnat o eroare ({code}).")


def _content(response: httpx.Response) -> str:
    try:
        choice = response.json()["choices"][0]
        content = choice["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise LLMError("Modelul online a returnat un răspuns ilizibil.") from exc
    if choice.get("finish_reason") == "length":
        raise LLMError("Răspunsul modelului online a fost întrerupt.")
    if not isinstance(content, str) or not content.strip():
        raise LLMError("Modelul online nu a dat niciun răspuns.")
    return content


def list_models(base_url: str, api_key: str, free_only: bool = False) -> list[str]:
    if not api_key:
        raise LLMError("Introduceți mai întâi cheia API.")
    try:
        response = httpx.get(
            f"{base_url.rstrip('/')}/models",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=20.0,
        )
    except httpx.HTTPError as exc:
        raise LLMError(
            "Serviciul online nu poate fi accesat. Este acest calculator conectat la internet?"
        ) from exc
    _raise_for_status(response, "")
    try:
        items = response.json()["data"]
        ids = [m["id"] for m in items if isinstance(m, dict) and m.get("id")]
    except (ValueError, KeyError, TypeError) as exc:
        raise LLMError("Serviciul online a returnat o listă de modele ilizibilă.") from exc
    if free_only:
        ids = [i for i in ids if i.endswith(":free")]
    ids = [i for i in ids if not NOT_CHAT.search(i)]
    # Gemini lists its models as "models/<name>"; the chat endpoint takes either form.
    return sorted(set(ids))
