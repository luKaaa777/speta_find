"""Local model through Ollama: the model runs on this computer, nothing leaves it."""

from __future__ import annotations

import json
import logging
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any, Callable

import httpx

from .base import LLMError, parse_json_text

log = logging.getLogger(__name__)

# Ollama's default context (2-4k tokens) would silently cut off a search's
# candidate list, so ask for enough room explicitly.
CONTEXT_TOKENS = 8192


class OllamaLLM:
    provider = "local"

    def __init__(self, url: str, model: str):
        self.url = url.rstrip("/")
        self.model = model

    def complete_json(self, system: str, user: str, schema: dict[str, Any]) -> dict[str, Any]:
        body = {
            "model": self.model,
            "messages": [
                # Indentation costs output tokens, the slow part on a CPU.
                {"role": "system", "content": system + "\n\nWrite the JSON on one line, without indentation."},
                {"role": "user", "content": user},
            ],
            "stream": False,
            "format": schema,
            "options": {"temperature": 0, "num_ctx": CONTEXT_TOKENS},
            "keep_alive": "30m",  # stay loaded between uploads and searches
        }
        try:
            # Generous: on a laptop without a graphics card a long answer takes minutes.
            response = httpx.post(f"{self.url}/api/chat", json=body, timeout=600.0)
        except httpx.HTTPError as exc:
            raise LLMError(
                f"Serverul de modele locale (Ollama) nu rulează la {self.url}."
            ) from exc
        if response.status_code == 404:
            raise LLMError(
                f"Modelul local „{self.model}” nu este descărcat încă. Descărcați-l din Setări."
            )
        if response.status_code != 200:
            raise LLMError(f"Serverul de modele locale a returnat o eroare ({response.status_code}).")
        try:
            data = response.json()
            content = data["message"]["content"]
        except (ValueError, KeyError, TypeError) as exc:
            raise LLMError("Serverul de modele locale a returnat un răspuns ilizibil.") from exc
        if data.get("done_reason") == "length":
            raise LLMError("Răspunsul modelului local a fost întrerupt.")
        return parse_json_text(content)


def list_models(url: str, timeout: float = 10.0) -> list[str]:
    try:
        response = httpx.get(f"{url.rstrip('/')}/api/tags", timeout=timeout)
        response.raise_for_status()
        return sorted(m["name"] for m in response.json().get("models", []))
    except (httpx.HTTPError, ValueError, KeyError, TypeError) as exc:
        raise LLMError(f"Serverul de modele locale (Ollama) nu rulează la {url}.") from exc


def pull_model(url: str, model: str, progress: Callable[[str, int | None], None]) -> None:
    """Download a model into Ollama, reporting (status, percent) as it goes."""
    try:
        with httpx.stream(
            "POST", f"{url.rstrip('/')}/api/pull", json={"model": model, "stream": True}, timeout=None
        ) as response:
            if response.status_code != 200:
                raise LLMError(f"Ollama nu a putut descărca „{model}” ({response.status_code}).")
            for line in response.iter_lines():
                if not line.strip():
                    continue
                event = json.loads(line)
                if event.get("error"):
                    raise LLMError(f"Ollama nu a putut descărca „{model}”: {event['error']}")
                total, done = event.get("total"), event.get("completed")
                percent = int(done * 100 / total) if total and done else None
                progress(event.get("status", ""), percent)
    except httpx.HTTPError as exc:
        raise LLMError(f"Serverul de modele locale (Ollama) nu rulează la {url}.") from exc


def start(url: str) -> bool:
    """Whether Ollama runs at url, after starting it if it is installed on this computer."""
    url = url.rstrip("/")

    def running() -> bool:
        try:
            return httpx.get(f"{url}/api/version", timeout=2).status_code == 200
        except httpx.HTTPError:
            return False

    if running():
        return True
    exe = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"
    if not exe.is_file():
        found = shutil.which("ollama")
        exe = Path(found) if found else None
    if exe is None:
        log.info("Ollama is not installed")
        return False
    no_window = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    subprocess.Popen([str(exe), "serve"], creationflags=no_window, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(30):
        if running():
            return True
        time.sleep(1)
    log.warning("Ollama did not start")
    return False
