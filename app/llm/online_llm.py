"""Online model through an OpenAI-compatible chat API (Gemini, Mistral, OpenAI, DeepSeek, xAI).

Services differ in how much of the JSON-schema feature they support, so the
adapter tries a strict schema first, then plain JSON mode, then instructions only,
and remembers what worked. Every answer is checked by the caller either way.
"""

from __future__ import annotations

import json
import re
import threading
import time
from typing import Any

import httpx

from .base import LLMError, ModelUnusable, busy, parse_json_text, quota

MODES = ("json_schema", "json_object", "prompt")
RETRY_WAITS = (3, 10)  # seconds before the 2nd and 3rd try of an overloaded service
# Model lists also hold models that cannot chat; leave those out of the choice.
# How services say a key has no credit or quota left when they do not answer 429 or 402.
OUT_OF_CREDIT = re.compile(r"credit|quota|balance|billing|exceeded", re.IGNORECASE)

NOT_CHAT = re.compile(
    r"embed|tts|whisper|transcri|dall-e|image|moderation|audio|realtime|speech|rerank|guard|search-preview|"
    r"antigravity|deep-research|computer-use",  # Gemini agents: not served by chat/completions
    re.I,
)


class OnlineLLM:
    provider = "online"

    def __init__(self, base_url: str, api_key: str, model: str, label: str = "serviciului online"):
        self.base_url = base_url.rstrip("/")
        self.label = label  # named in messages, e.g. "Google Gemini"
        self.api_key = api_key
        self.model = model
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
        # An overloaded service (503, Gemini's "model is overloaded") usually answers a few
        # seconds later: wait and try again twice before giving up.
        for wait in (*RETRY_WAITS, None):
            try:
                response = httpx.post(
                    f"{self.base_url}/chat/completions",
                    json=body,
                    headers={"Authorization": f"Bearer {self.api_key}"},
                    timeout=120.0,
                )
            except httpx.HTTPError as exc:
                raise LLMError(
                    "Modelul online nu poate fi accesat. Este acest calculator conectat la internet?"
                ) from exc
            if response.status_code not in (500, 502, 503, 504) or wait is None:
                return response
            time.sleep(wait)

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
            _raise_for_status(response, self.model, self.label)
            with self._lock:
                self._mode = index
            return parse_json_text(_content(response))
        raise LLMError("Modelul online nu a acceptat cererea.")  # pragma: no cover


def _raise_for_status(response: httpx.Response, model: str, label: str = "serviciului online") -> None:
    code = response.status_code
    if code == 200:
        return
    from ..diagnostics import note_service_error

    message = _service_message(response)
    note_service_error(label, model, code, message)
    if code in (402, 429) or (code in (400, 403) and OUT_OF_CREDIT.search(message)):  # xAI: 403 without credits
        raise quota(label, code)
    if code in (401, 403) or (code == 400 and "api key" in message.lower()):  # Gemini: 400 for a wrong key
        raise LLMError("Serviciul online nu a acceptat cheia API.")
    if code == 404:
        raise ModelUnusable(f"Serviciul online nu oferă modelul „{model}”.")
    if code in (500, 502, 503, 504):
        raise busy(label, code)
    error = ModelUnusable if code in (400, 422) else LLMError  # 400/422 even after every format
    raise error(f"Serviciul online a returnat o eroare ({code}).")


def _service_message(response: httpx.Response) -> str:
    """The service's own reason (error.message; Gemini sometimes wraps it in a list)."""
    try:
        body = response.json()
    except ValueError:
        return response.text[:300]
    if isinstance(body, list) and body:
        body = body[0]
    error = body.get("error") if isinstance(body, dict) else None
    message = error.get("message") if isinstance(error, dict) else error
    return message if isinstance(message, str) else ""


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


def list_models(base_url: str, api_key: str) -> list[str]:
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
    ids = [i for i in ids if not NOT_CHAT.search(i)]
    # Gemini lists its models as "models/<name>"; the chat endpoint takes either form.
    return sorted(set(ids))
