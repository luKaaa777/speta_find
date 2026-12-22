"""The diagnostic report (Settings › "Copiază raportul"): what someone helping from
afar needs, as plain text staff paste into an e-mail. Copied, not downloaded: the desktop
window does not save downloads."""

from __future__ import annotations

import platform
import sys
import threading
import time
from collections import deque
from pathlib import Path

from . import __version__

_service_errors: deque[str] = deque(maxlen=30)
_lock = threading.Lock()


def note_service_error(service: str, model: str, code: int | str, message: str) -> None:
    """An online service refused a request: keep its own words for the report (and the log,
    which keeps them across restarts on the desktop program)."""
    import logging

    message = " ".join(str(message).split())[:300]
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {service}  {model or '-'}  {code}: {message or '(fără mesaj)'}"
    with _lock:
        _service_errors.append(line)
    logging.getLogger("online").warning("Service error: %s %s %s: %s", service, model or "-", code, message)


def _kind() -> str:
    from .config import get_settings

    if get_settings().desktop:
        return "program desktop"
    return "Docker" if Path("/.dockerenv").exists() else "server"


def _llm_lines() -> list[str]:
    from .llm.config import ONLINE_SERVICES, load_llm_config

    c = load_llm_config()
    if c.provider == "online":
        label = ONLINE_SERVICES[c.online_service]["label"]
        key = "cheie salvată" if c.online_api_key else "fără cheie"
        backups = [f"{ONLINE_SERVICES[s]['label']} ({c.backup_models.get(s) or '?'})" for s in c.backup_keys]
        return [
            f"Model de limbaj: online · {label} · {c.online_model or '(încă neales)'} · {key}",
            f"Rezerve: {', '.join(backups) or 'niciuna'}, apoi modelul local {c.local_model}",
        ]
    if c.provider == "local":
        return [f"Model de limbaj: local · {c.local_model} · {c.local_url}"]
    return ["Model de limbaj: niciunul"]


def _archive_lines() -> list[str]:
    from . import archive
    from .db import get_conn

    s = archive.status()
    lines = [f"Arhiva: {s['location']} · {'deschisă' if s['open'] else 'NEDESCHISĂ'}" + (f" · eroare: {s['error']}" if s["error"] else "")]
    with get_conn() as conn:
        by_status = dict(conn.execute("SELECT status, COUNT(*) FROM documents GROUP BY status").fetchall())
        missing, pending = conn.execute(
            "SELECT COALESCE(SUM(status = 'ready' AND error IS NOT NULL), 0),"
            " COALESCE(SUM(details = 'pending'), 0) FROM documents"
        ).fetchone()
        errors = conn.execute(
            "SELECT updated_at, status, original_filename, error FROM documents WHERE error IS NOT NULL"
            " ORDER BY updated_at DESC LIMIT 20"
        ).fetchall()
    counts = ", ".join(f"{k}: {v}" for k, v in sorted(by_status.items())) or "niciunul"
    lines.append(f"Documente: {counts} · fără detalii (cu eroare): {missing} · detalii în curs: {pending}")
    lines.append("")
    lines.append(f"Documente cu erori (ultimele {len(errors)}):")
    lines += [f"  {r['updated_at'][:16]}  {r['status']}  {r['original_filename']}  —  {r['error']}" for r in errors] or ["  niciunul"]
    return lines


def _update_lines() -> list[str]:
    from .config import get_settings

    if not get_settings().desktop:
        return []
    from . import updater

    u = updater.status(get_settings().data_dir)
    return [f"Actualizări: {'automate' if u.get('automatic') else 'oprite'} · ultima verificare: {u.get('last_check') or '-'}"
            f" · ultima versiune: {u.get('latest') or '-'}" + (f" · eroare: {u['error']}" if u.get("error") else "")]


def _log_tail(lines: int = 80) -> list[str]:
    from .config import get_settings

    path = get_settings().data_dir / "jurnal" / "aplicatie.log"
    if not path.is_file():
        return []
    with path.open("rb") as f:
        f.seek(max(0, path.stat().st_size - 64_000))
        tail = f.read().decode("utf-8", errors="replace").splitlines()[-lines:]
    return ["", f"Jurnal (ultimele {len(tail)} rânduri):", *tail]


def report() -> str:
    from .embeddings import model_status

    parts = [
        "Arhiva Notarială · raport de diagnostic",
        f"Creat: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        f"Versiunea {__version__} · {_kind()} · {platform.platform()} · Python {sys.version.split()[0]}",
    ]
    for section in (_llm_lines, _update_lines, _archive_lines):
        try:
            parts += section()
        except Exception as exc:  # the report must come even when one part cannot be read
            parts.append(f"({section.__name__} nu a putut fi citit: {type(exc).__name__}: {exc})")
    try:
        m = model_status()
        parts.insert(4, f"Model de căutare: {m.get('state')}")
    except Exception:
        pass
    with _lock:
        service = list(_service_errors)
    parts += ["", f"Erori de la serviciul online de la ultima pornire ({len(service)}):", *(f"  {s}" for s in service or ["niciuna"])]
    parts += _log_tail()
    return "\n".join(parts) + "\n"
