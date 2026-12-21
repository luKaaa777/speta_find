"""The desktop program: the app in its own window, without Docker.

    ArhivaNotariala.exe                 the window (WebView2 on Windows)
    ArhivaNotariala.exe --fara-fereastra   only the server, until stopped (tests, CI)

The web server runs in a thread on 127.0.0.1 and a free port; the window shows it. Everything
this computer keeps (index copy, settings, models, logs, optional .env) lives in the data
folder, %LOCALAPPDATA%\\ArhivaNotariala, which installing, updating and uninstalling never
touch. The spețe themselves stay in the archive folder (Documents\\Arhiva Notarială or a NAS).

Closing the window quits, unless spețe are still being processed: then the window hides and
an icon next to the clock shows the progress; the program quits by itself when it is done.
"""

from __future__ import annotations

import argparse
import json
import logging
import logging.handlers
import os
import secrets
import socket
import subprocess
import sys
import threading
import time
from pathlib import Path

APP_NAME = "Arhiva Notarială"
ICON = Path(__file__).resolve().parent / "static" / "arhiva.ico"
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
DOCKER_INSTALL = Path(os.environ.get("SystemDrive", "C:") + "\\") / "ArhivaNotariala"

log = logging.getLogger("desktop")


# ---------------------------------------------------------------------------
# Folders

def data_dir() -> Path:
    if os.environ.get("ARHIVA_DATE"):
        return Path(os.environ["ARHIVA_DATE"])
    if os.name == "nt":
        return Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "ArhivaNotariala"
    return Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share")) / "arhiva-notariala"


def bundle_dir() -> Path:
    """Where the program's own files are: next to the .exe when built, the repo otherwise."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).resolve().parent.parent


def documents_dir() -> Path:
    if os.name == "nt":
        import ctypes
        import uuid
        from ctypes import wintypes

        class GUID(ctypes.Structure):
            _fields_ = [("d1", wintypes.DWORD), ("d2", wintypes.WORD), ("d3", wintypes.WORD), ("d4", ctypes.c_ubyte * 8)]

        g = uuid.UUID("FDD39AD0-238F-46AF-ADB4-6C85480369C7")  # FOLDERID_Documents
        guid = GUID(g.fields[0], g.fields[1], g.fields[2], (ctypes.c_ubyte * 8).from_buffer_copy(g.bytes[8:]))
        out = ctypes.c_wchar_p()
        if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(out)) == 0:
            try:
                return Path(out.value)
            finally:
                ctypes.windll.ole32.CoTaskMemFree(out)
    return Path.home() / "Documents"


def configure_environment(data: Path) -> None:
    """Settings for the app, before it reads them. A .env in the data folder wins."""
    from dotenv import load_dotenv

    load_dotenv(data / ".env", override=False)
    env = os.environ
    env.setdefault("DATA_DIR", str(data))
    env["DESKTOP"] = "1"
    env["HOST"] = "127.0.0.1"
    roots = [f"Acest calculator={Path.home()}"]
    if (DOCKER_INSTALL / "arhive").is_dir():
        roots.append(f"Versiunea Docker={DOCKER_INSTALL / 'arhive'}")
    env.setdefault("ARCHIVE_ROOTS", ";".join(roots))
    env.setdefault("DEFAULT_ARCHIVE", str(documents_dir() / "Arhiva Notarială"))
    tesseract = bundle_dir() / "tesseract"
    if (tesseract / "tesseract.exe").is_file():
        env.setdefault("TESSERACT_CMD", str(tesseract / "tesseract.exe"))
        env.setdefault("TESSDATA_PREFIX", str(tesseract / "tessdata"))
        env.setdefault("OCR_LANGS", "ron+eng")


def setup_logging(data: Path) -> None:
    logs = data / "jurnal"
    logs.mkdir(parents=True, exist_ok=True)
    handler = logging.handlers.RotatingFileHandler(logs / "aplicatie.log", maxBytes=2_000_000, backupCount=3, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    root.addHandler(handler)
    if sys.stderr is not None:  # a windowed .exe has no console
        root.addHandler(logging.StreamHandler())
    logging.getLogger("httpx").setLevel(logging.WARNING)  # one line per request otherwise


# ---------------------------------------------------------------------------
# One copy at a time: a second start brings the first one's window forward

class Instance:
    def __init__(self, data: Path):
        self.lock_path = data / "instanta.lock"
        self.info_path = data / "instanta.json"
        self._file = None

    def acquire(self) -> bool:
        self._file = open(self.lock_path, "a+b")  # noqa: SIM115 - held for the process lifetime
        try:
            if os.name == "nt":
                import msvcrt

                self._file.seek(0)
                msvcrt.locking(self._file.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(self._file.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self._file.close()
            self._file = None
            return False
        return True

    def release(self) -> None:
        if self._file is not None:
            self._file.close()
            self._file = None

    def publish(self, port: int, token: str) -> None:
        self.info_path.write_text(json.dumps({"port": port, "token": token, "pid": os.getpid()}), encoding="utf-8")

    def wake_other(self) -> bool:
        import httpx

        try:
            info = json.loads(self.info_path.read_text(encoding="utf-8"))
            r = httpx.post(f"http://127.0.0.1:{info['port']}/api/desktop/show", headers={"X-Desktop-Token": info["token"]}, timeout=5)
            return r.status_code == 200
        except (OSError, ValueError, KeyError, httpx.HTTPError):
            return False


# ---------------------------------------------------------------------------
# Moving over from the Docker version (first start only)

def import_docker_setup(data: Path) -> None:
    """Open the archive the Docker version used and add its NAS, once (first start only).

    The installer asks the running Docker version which archive is open and leaves the
    answer in docker-arhiva.json before it removes that version; without that file, the
    Docker version is asked directly, in case it still runs."""
    from dotenv import dotenv_values

    from . import archive
    from .db import get_conn, transaction

    if archive._setting("archive_path") is not None or not DOCKER_INSTALL.is_dir():
        return
    env = dotenv_values(DOCKER_INSTALL / ".env") if (DOCKER_INSTALL / ".env").is_file() else {}
    nas_root = None
    if env.get("NAS_ADRESA") and env.get("NAS_DOSAR"):
        nas_root = f"\\\\{env['NAS_ADRESA'].strip()}\\{env['NAS_DOSAR'].strip().strip('/')}"
        if env.get("NAS_UTILIZATOR"):
            from . import wincred

            try:
                wincred.save_server_login(env["NAS_ADRESA"].strip(), env["NAS_UTILIZATOR"].strip(), env.get("NAS_PAROLA") or "")
            except OSError as exc:
                log.warning("Could not save the NAS login from the Docker version: %s", type(exc).__name__)
        with get_conn() as conn, transaction(conn):
            archive._save_setting(conn, archive.LOCATIONS_KEY, [{"label": env.get("NAS_NUME") or "NAS", "path": nas_root}])

    status = None
    saved = data / "docker-arhiva.json"
    try:
        status = json.loads(saved.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError):
        try:
            import httpx

            status = httpx.get(f"http://127.0.0.1:{env.get('PORT') or 8000}/api/archive", timeout=3).json()
        except Exception:  # noqa: BLE001 - not running, or an older version
            status = None
    chosen = None
    loc = (status or {}).get("location") or {}
    base = {0: DOCKER_INSTALL / "arhive", 1: Path(nas_root) if nas_root else None}.get(loc.get("root"))
    if base is not None:
        chosen = base.joinpath(*[p for p in (loc.get("path") or "").split("/") if p])
    else:
        local = DOCKER_INSTALL / "arhive" / archive.DEFAULT_NAME
        if (local / archive.META_DIR / "arhiva.json").is_file():
            chosen = local
    if chosen is not None:
        log.info("Opening the archive the Docker version used")
        with get_conn() as conn, transaction(conn):
            archive._save_setting(conn, "archive_path", str(chosen))


# ---------------------------------------------------------------------------
# The local language model (Ollama)

def ensure_ollama() -> None:
    """Start Ollama if it is installed but not running, and fetch the default model on the
    very first start. Without Ollama the app still works; Settings explains what is missing."""
    import httpx

    from .llm.config import load_llm_config

    config = load_llm_config()
    if config.provider != "local":
        return
    url = config.local_url.rstrip("/")

    def running() -> bool:
        try:
            return httpx.get(f"{url}/api/version", timeout=2).status_code == 200
        except httpx.HTTPError:
            return False

    if not running():
        exe = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"
        if not exe.is_file():
            import shutil

            found = shutil.which("ollama")
            exe = Path(found) if found else None
        if exe is None:
            log.info("Ollama is not installed")
            return
        subprocess.Popen([str(exe), "serve"], creationflags=NO_WINDOW, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(30):
            if running():
                break
            time.sleep(1)
        else:
            log.warning("Ollama did not start")
            return
    try:
        models = httpx.get(f"{url}/api/tags", timeout=10).json().get("models", [])
    except (httpx.HTTPError, ValueError):
        return
    if not models:
        from .main import PullBody, pull_local_model

        log.info("Downloading the language model %s", config.local_model)
        pull_local_model(PullBody(model=config.local_model))


# ---------------------------------------------------------------------------
# Server

def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Server:
    def __init__(self, port: int):
        import uvicorn

        from .main import app

        self.port = port
        self.url = f"http://127.0.0.1:{port}/"
        config = uvicorn.Config(app, host="127.0.0.1", port=port, log_config=None, access_log=False)
        self.server = uvicorn.Server(config)
        self.thread = threading.Thread(target=self.server.run, name="server", daemon=True)

    def start(self, timeout: float = 120) -> None:
        import httpx

        self.thread.start()
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if not self.thread.is_alive():
                raise RuntimeError("The server stopped while starting")
            try:
                if httpx.get(self.url + "api/health", timeout=2).status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            time.sleep(0.2)
        raise RuntimeError("The server did not start in time")

    def stop(self) -> None:
        self.server.should_exit = True
        self.thread.join(timeout=15)


def jobs_left() -> int:
    from .db import get_conn

    with get_conn() as conn:
        return conn.execute("SELECT COUNT(*) FROM jobs WHERE state IN ('queued', 'running')").fetchone()[0]


# ---------------------------------------------------------------------------
# Window and tray icon

class Desktop:
    def __init__(self, server: Server):
        self.server = server
        self.window = None
        self.tray = None
        self.quitting = False
        self.loaded = False

    def run(self, storage: Path) -> None:
        import webview

        webview.settings["ALLOW_DOWNLOADS"] = True  # "Descarcă originalul": off by default, it cancels the download
        self.window = webview.create_window(
            APP_NAME, self.server.url, width=1280, height=860, min_size=(900, 600), text_select=True
        )
        self.window.events.closing += self._on_closing
        self.window.events.loaded += self._on_loaded
        webview.start(private_mode=False, storage_path=str(storage), icon=str(ICON) if ICON.is_file() else None)

    def show(self) -> None:
        if self.window is not None:
            self.window.show()
            self.window.restore()
        self._stop_tray()

    def _on_loaded(self):
        if not self.loaded:
            self.loaded = True
            log.info("Window loaded")

    def _on_closing(self):
        if self.quitting or jobs_left() == 0:
            return True
        self.window.hide()
        self._start_tray()
        return False

    def _start_tray(self) -> None:
        if self.tray is not None:
            return
        try:
            import pystray
            from PIL import Image
        except ImportError:
            return
        image = Image.open(ICON)
        menu = pystray.Menu(
            pystray.MenuItem(f"Deschide {APP_NAME}", lambda: self.show(), default=True),
            pystray.MenuItem("Ieșire (procesarea continuă la următoarea pornire)", lambda: self.quit()),
        )
        self.tray = pystray.Icon("ArhivaNotariala", image, APP_NAME, menu)
        threading.Thread(target=self.tray.run, name="tray", daemon=True).start()
        threading.Thread(target=self._watch_jobs, name="tray-watch", daemon=True).start()

    def _watch_jobs(self) -> None:
        while self.tray is not None:
            left = jobs_left()
            if left == 0:
                self.quit()
                return
            self.tray.title = f"{APP_NAME}: se procesează {left} {'speță' if left == 1 else 'spețe'}…"
            time.sleep(3)

    def _stop_tray(self) -> None:
        tray, self.tray = self.tray, None
        if tray is not None:
            tray.stop()

    def quit(self) -> None:
        self.quitting = True
        self._stop_tray()
        if self.window is not None:
            self.window.destroy()


def add_desktop_routes(desktop: Desktop | None, token: str, stop: threading.Event) -> None:
    from fastapi import Header, HTTPException

    from .main import app

    def show_window(x_desktop_token: str = Header(default="")):
        if not secrets.compare_digest(x_desktop_token, token):
            raise HTTPException(403)
        if desktop is not None:
            desktop.show()
        return {"ok": True}

    def quit_app(x_desktop_token: str = Header(default="")):
        if not secrets.compare_digest(x_desktop_token, token):
            raise HTTPException(403)
        if desktop is not None:
            desktop.quit()
        stop.set()
        return {"ok": True}

    app.add_api_route("/api/desktop/show", show_window, methods=["POST"], include_in_schema=False)
    app.add_api_route("/api/desktop/quit", quit_app, methods=["POST"], include_in_schema=False)


# ---------------------------------------------------------------------------

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="ArhivaNotariala")
    parser.add_argument("--fara-fereastra", action="store_true", help="only the server, without a window")
    parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args(argv)

    data = data_dir()
    data.mkdir(parents=True, exist_ok=True)
    instance = Instance(data)
    if not instance.acquire():
        return 0 if instance.wake_other() else 1

    configure_environment(data)
    setup_logging(data)
    # A windowed .exe has no console: a library that prints would otherwise fail.
    if sys.stdout is None:
        sys.stdout = open(os.devnull, "w", encoding="utf-8")  # noqa: SIM115
    if sys.stderr is None:
        sys.stderr = open(os.devnull, "w", encoding="utf-8")  # noqa: SIM115
    from . import __version__

    log.info("%s %s starting (data folder %s)", APP_NAME, __version__, data)

    from . import updater

    if updater.apply_pending(data):  # an update downloaded last time: install it now
        return 0

    from .db import init_db

    init_db()
    try:
        import_docker_setup(data)
    except Exception:  # noqa: BLE001 - never stop the start over this
        log.exception("Could not take over the Docker version's settings")

    token = secrets.token_urlsafe(24)
    stop = threading.Event()
    server = Server(args.port or free_port())
    desktop = None if args.fara_fereastra else Desktop(server)
    add_desktop_routes(desktop, token, stop)
    server.start()
    instance.publish(server.port, token)
    log.info("Listening on %s", server.url)

    threading.Thread(target=ensure_ollama, name="ollama", daemon=True).start()
    threading.Thread(target=updater.check_in_background, args=(data,), name="updates", daemon=True).start()

    try:
        if desktop is None:
            while not stop.wait(1):
                pass
        else:
            desktop.run(data / "fereastra")
    except KeyboardInterrupt:
        pass
    finally:
        server.stop()
        log.info("Stopped")
    return 0


if __name__ == "__main__":
    sys.exit(main())
