"""Keeps the app private to this computer now that there is no login.

The server only listens on this computer, but any web page open in the same browser
could still try to reach it. Two checks stop that:

* The Host header must be one of ALLOWED_HOSTS (127.0.0.1, localhost). This defeats
  DNS rebinding, where a web site points its own name at 127.0.0.1 to read the app.
* Requests that change something (upload, edit, delete, settings) must come from the
  app's own page. A form or script on another site sends a different Origin, or
  Sec-Fetch-Site: cross-site, and is refused.

Reading data from another site is already blocked by the browser (no CORS headers).
"""

from __future__ import annotations

from urllib.parse import urlsplit

from starlette.requests import Request

SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


def _hostname(netloc: str) -> str:
    """'127.0.0.1:8000' -> '127.0.0.1', '[::1]:8000' -> '::1'."""
    try:
        return (urlsplit(f"//{netloc}").hostname or "").lower()
    except ValueError:
        return ""


def refusal(request: Request, allowed_hosts: list[str]) -> str | None:
    """Why this request is refused, or None when it may go ahead."""
    host = request.headers.get("host", "")
    if _hostname(host) not in allowed_hosts:
        return "Aplicația poate fi deschisă doar de pe acest calculator (http://127.0.0.1:8000)."
    if request.method in SAFE_METHODS:
        return None
    origin = request.headers.get("origin")
    if origin is not None:
        parts = urlsplit(origin)
        if origin == "null" or parts.netloc.lower() != host.lower():
            return "Cererea nu vine din aplicație și a fost refuzată."
    elif request.headers.get("sec-fetch-site") in ("cross-site", "same-site"):
        return "Cererea nu vine din aplicație și a fost refuzată."
    return None
