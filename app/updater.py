"""Automatic updates for the desktop program.

Every 12 hours the program asks GitHub for the latest release. A release carries the installer
and `actualizare.json`, a small file naming the version, the installer and its SHA-256,
signed with the publisher's Ed25519 key (`actualizare.json.sig`). Only the publisher has
the private key; the public key is below. An update is used only when the signature is
valid, the version is newer than this one and the downloaded installer matches the SHA-256,
so neither a changed download nor an older release can be passed off as an update.

The installer is downloaded in the background and installed the next time the program
starts: a small progress window, no questions, no administrator prompt (the program is
installed for the current Windows user). The data folder is not touched by the update.
"""

from __future__ import annotations

import base64
import hashlib
import json
import logging
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

from . import __version__

log = logging.getLogger(__name__)

REPO = "luKaaa777/speta_find"
LATEST_URL = f"https://api.github.com/repos/{REPO}/releases/latest"
MANIFEST = "actualizare.json"
SIGNATURE = MANIFEST + ".sig"
CHECK_EVERY = 12 * 3600
# Ed25519 public key of the publisher (raw 32 bytes, base64). The private key never leaves
# the publisher's computer; installer/publica.py signs each release with it.
PUBLIC_KEY = "XCx3l67ayr94V5Ts3zeGEpzqGXrJr7cVp4XqDwLB6XA="

_lock = threading.Lock()
_state: dict[str, Any] = {"checking": False, "error": None}


class UpdateError(Exception):
    pass


def parse_version(text: str) -> tuple:
    """'1.3.0' -> (1, 3, 0, 1); '1.3.0-rc.2' -> (1, 3, 0, 0, 2): a test build sorts before its release."""
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.]+))?", text.strip())
    if not m:
        raise UpdateError(f"Versiune necunoscută: {text!r}")
    base = tuple(int(x) for x in m.groups()[:3])
    if m.group(4) is None:
        return (*base, 1)
    return (*base, 0, *(int(p) if p.isdigit() else 0 for p in m.group(4).split(".")))


def verify_manifest(manifest: bytes, signature: bytes, public_key: str | None = None) -> dict:
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    try:
        key = Ed25519PublicKey.from_public_bytes(base64.b64decode(public_key or PUBLIC_KEY))
        key.verify(base64.b64decode(signature.strip()), manifest)
    except (InvalidSignature, ValueError) as exc:
        raise UpdateError("Semnătura actualizării nu este validă.") from exc
    data = json.loads(manifest)
    if not isinstance(data, dict) or not {"version", "file", "sha256", "size"} <= data.keys():
        raise UpdateError("Fișierul actualizării este incomplet.")
    if not re.fullmatch(r"[A-Za-z0-9._-]+\.exe", data["file"]) or not re.fullmatch(r"[0-9a-f]{64}", data["sha256"]):
        raise UpdateError("Fișierul actualizării este incomplet.")
    return data


# ---------------------------------------------------------------------------
# State kept in the data folder

def _folder(data: Path) -> Path:
    return data / "actualizari"


def _read(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _write(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def preferences(data: Path) -> dict:
    prefs = _read(_folder(data) / "stare.json")
    prefs.setdefault("automatic", os.environ.get("ACTUALIZARI_AUTOMATE", "1").strip().lower() not in ("0", "false", "nu", "no"))
    return prefs


def set_automatic(data: Path, on: bool) -> dict:
    prefs = preferences(data)
    prefs["automatic"] = bool(on)
    _write(_folder(data) / "stare.json", prefs)
    return status(data)


def status(data: Path) -> dict:
    prefs = preferences(data)
    pending = _read(_folder(data) / "pregatita.json")
    with _lock:
        state = dict(_state)
    return {
        "version": __version__,
        "automatic": prefs["automatic"],
        "last_check": prefs.get("last_check"),
        "latest": prefs.get("latest"),
        "ready": pending.get("version") if pending and _newer(pending.get("version", "")) else None,
        "checking": state["checking"],
        "error": state["error"],
    }


def _newer(version: str) -> bool:
    try:
        return parse_version(version) > parse_version(__version__)
    except UpdateError:
        return False


# ---------------------------------------------------------------------------
# Checking and downloading

def _client():
    import httpx

    return httpx.Client(
        follow_redirects=True,
        timeout=httpx.Timeout(30, read=120),
        headers={"User-Agent": f"ArhivaNotariala/{__version__}", "Accept": "application/vnd.github+json"},
    )


def check(data: Path) -> dict:
    """Look for a newer release and download it. Returns the status."""
    import httpx

    with _lock:
        if _state["checking"]:
            return status(data)
        _state.update(checking=True, error=None)
    prefs = preferences(data)
    try:
        with _client() as client:
            r = client.get(LATEST_URL)
            r.raise_for_status()
            release = r.json()
            assets = {a["name"]: a["browser_download_url"] for a in release.get("assets", [])}
            if MANIFEST not in assets or SIGNATURE not in assets:
                raise UpdateError("Ultima versiune publicată nu are fișierul de actualizare semnat.")
            manifest_bytes = client.get(assets[MANIFEST]).raise_for_status().content
            signature = client.get(assets[SIGNATURE]).raise_for_status().content
            manifest = verify_manifest(manifest_bytes, signature)
            prefs["latest"] = manifest["version"]
            if _newer(manifest["version"]) and manifest["file"] in assets:
                _download(client, data, manifest, assets[manifest["file"]], manifest_bytes, signature)
        prefs["last_check"] = time.strftime("%Y-%m-%dT%H:%M:%S")
        _write(_folder(data) / "stare.json", prefs)
    except UpdateError as exc:
        log.warning("Update check: %s", exc)
        with _lock:
            _state["error"] = str(exc)
    except (httpx.HTTPError, OSError, ValueError, KeyError) as exc:
        log.info("Update check failed: %s", type(exc).__name__)
        with _lock:
            _state["error"] = "Serverul de actualizări nu a putut fi contactat. Se încearcă din nou mai târziu."
    finally:
        with _lock:
            _state["checking"] = False
    return status(data)


def _download(client, data: Path, manifest: dict, url: str, manifest_bytes: bytes, signature: bytes) -> None:
    pending = _read(_folder(data) / "pregatita.json")
    if pending.get("version") == manifest["version"] and Path(pending.get("installer", "")).is_file():
        return
    target = _folder(data) / manifest["version"]
    target.mkdir(parents=True, exist_ok=True)
    installer = target / manifest["file"]
    part = installer.with_suffix(".part")
    h = hashlib.sha256()
    size = 0
    with client.stream("GET", url) as r:
        r.raise_for_status()
        with part.open("wb") as out:
            for block in r.iter_bytes(1 << 20):
                out.write(block)
                h.update(block)
                size += len(block)
    if h.hexdigest() != manifest["sha256"] or size != manifest["size"]:
        part.unlink(missing_ok=True)
        raise UpdateError("Actualizarea descărcată nu corespunde celei semnate; a fost ștearsă.")
    part.replace(installer)
    (target / MANIFEST).write_bytes(manifest_bytes)
    (target / SIGNATURE).write_bytes(signature)
    _write(_folder(data) / "pregatita.json", {"version": manifest["version"], "installer": str(installer), "sha256": manifest["sha256"]})
    log.info("Update %s downloaded; it is installed at the next start", manifest["version"])
    for old in _folder(data).iterdir():  # earlier downloads
        if old.is_dir() and old.name != manifest["version"]:
            _remove_tree(old)


def _remove_tree(path: Path) -> None:
    import shutil

    shutil.rmtree(path, ignore_errors=True)


def check_in_background(data: Path) -> None:
    """Started with the program: check now and then every 12 hours, unless turned off."""
    time.sleep(20)  # let the window and the models come up first
    while True:
        prefs = preferences(data)
        if prefs["automatic"]:
            last = prefs.get("last_check")
            due = True
            if last:
                try:
                    due = time.time() - time.mktime(time.strptime(last, "%Y-%m-%dT%H:%M:%S")) >= CHECK_EVERY
                except ValueError:
                    pass
            if due:
                check(data)
        time.sleep(3600)


# ---------------------------------------------------------------------------
# Installing at start

def apply_pending(data: Path) -> bool:
    """Start the downloaded installer if there is one. True: the program must exit now."""
    folder = _folder(data)
    pending = _read(folder / "pregatita.json")
    if not pending:
        return False
    version, installer = pending.get("version", ""), Path(pending.get("installer", ""))
    if not _newer(version) or not installer.is_file():
        (folder / "pregatita.json").unlink(missing_ok=True)
        return False
    # Checked again: the file sat in the data folder since it was downloaded.
    try:
        manifest = verify_manifest((installer.parent / MANIFEST).read_bytes(), (installer.parent / SIGNATURE).read_bytes())
        if manifest["version"] != version or _sha256(installer) != manifest["sha256"]:
            raise UpdateError("changed")
    except (UpdateError, OSError, ValueError) as exc:
        log.warning("Downloaded update discarded: %s", exc)
        (folder / "pregatita.json").unlink(missing_ok=True)
        _remove_tree(installer.parent)
        return False
    attempts = _read(folder / "incercari.json")
    if attempts.get(version, 0) >= 2:  # it did not install twice: wait for the next release
        log.warning("Update %s failed to install twice; skipped", version)
        (folder / "pregatita.json").unlink(missing_ok=True)
        return False
    attempts[version] = attempts.get(version, 0) + 1
    _write(folder / "incercari.json", attempts)
    if sys.platform != "win32":
        return False
    log.info("Installing update %s", version)
    subprocess.Popen(
        [str(installer), "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/NOCANCEL", "/PORNESTE=1"],
        close_fds=True,
        creationflags=getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
    )
    return True


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()
