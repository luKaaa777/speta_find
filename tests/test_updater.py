"""Automatic updates: only a newer, correctly signed installer is ever used."""

from __future__ import annotations

import base64
import functools
import hashlib
import json

import httpx
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from app import updater

INSTALLER = b"MZ fake installer " * 1000


@pytest.fixture
def key(monkeypatch):
    monkeypatch.delenv("ACTUALIZARI_AUTOMATE", raising=False)
    private = Ed25519PrivateKey.generate()
    public = private.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    monkeypatch.setattr(updater, "PUBLIC_KEY", base64.b64encode(public).decode())
    monkeypatch.setattr(updater, "__version__", "1.3.0")
    return private


def signed(private, version="1.4.0", data=INSTALLER, file="ArhivaNotariala-Setup.exe"):
    manifest = json.dumps({"version": version, "file": file, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}).encode()
    return manifest, base64.b64encode(private.sign(manifest))


def serve(monkeypatch, manifest, signature, data=INSTALLER, seen=None):
    base = "https://github.com/luKaaa777/speta_find/releases/download/v1.4.0/"

    def handler(request: httpx.Request) -> httpx.Response:
        if seen is not None:
            seen.append(str(request.url))
        if str(request.url) == updater.LATEST_URL:
            names = ["ArhivaNotariala-Setup.exe", "actualizare.json", "actualizare.json.sig"]
            return httpx.Response(200, json={"tag_name": "v1.4.0", "assets": [{"name": n, "browser_download_url": base + n} for n in names]})
        name = str(request.url).rsplit("/", 1)[1]
        return httpx.Response(200, content={"ArhivaNotariala-Setup.exe": data, "actualizare.json": manifest, "actualizare.json.sig": signature}[name])

    real = httpx.Client
    monkeypatch.setattr(httpx, "Client", functools.partial(real, transport=httpx.MockTransport(handler)))


def test_versions_sort_with_test_builds_before_their_release():
    v = updater.parse_version
    assert v("1.10.0") > v("1.9.3") > v("1.9.3-rc.2") > v("1.9.3-rc.1") > v("1.9.2")
    with pytest.raises(updater.UpdateError):
        v("latest")


def test_only_the_publishers_signature_is_accepted(key):
    manifest, signature = signed(key)
    assert updater.verify_manifest(manifest, signature)["version"] == "1.4.0"
    with pytest.raises(updater.UpdateError, match="Semnătura"):
        updater.verify_manifest(manifest.replace(b"1.4.0", b"9.9.9"), signature)
    with pytest.raises(updater.UpdateError, match="Semnătura"):
        updater.verify_manifest(manifest, signed(Ed25519PrivateKey.generate())[1])


def test_a_newer_release_is_downloaded_and_installed_at_next_start(key, tmp_path, monkeypatch):
    serve(monkeypatch, *signed(key))
    status = updater.check(tmp_path)
    assert status["ready"] == "1.4.0" and status["latest"] == "1.4.0" and status["error"] is None
    pending = json.loads((tmp_path / "actualizari" / "pregatita.json").read_text(encoding="utf-8"))
    assert open(pending["installer"], "rb").read() == INSTALLER

    started = []
    monkeypatch.setattr(updater.sys, "platform", "win32")
    monkeypatch.setattr(updater.subprocess, "Popen", lambda args, **kw: started.append(args))
    assert updater.apply_pending(tmp_path) is True
    assert started[0][0] == pending["installer"] and "/SILENT" in started[0]


def test_a_changed_download_is_refused(key, tmp_path, monkeypatch):
    serve(monkeypatch, *signed(key), data=INSTALLER + b"virus")
    status = updater.check(tmp_path)
    assert status["ready"] is None and "nu corespunde" in status["error"]
    assert not (tmp_path / "actualizari" / "pregatita.json").exists()


def test_a_file_changed_after_download_is_not_installed(key, tmp_path, monkeypatch):
    serve(monkeypatch, *signed(key))
    updater.check(tmp_path)
    pending = json.loads((tmp_path / "actualizari" / "pregatita.json").read_text(encoding="utf-8"))
    with open(pending["installer"], "ab") as f:
        f.write(b"tampered")
    monkeypatch.setattr(updater.sys, "platform", "win32")
    monkeypatch.setattr(updater.subprocess, "Popen", lambda *a, **kw: pytest.fail("must not run"))
    assert updater.apply_pending(tmp_path) is False
    assert not (tmp_path / "actualizari" / "pregatita.json").exists()


def test_the_same_or_an_older_version_is_not_downloaded(key, tmp_path, monkeypatch):
    seen = []
    serve(monkeypatch, *signed(key, version="1.3.0"), seen=seen)
    status = updater.check(tmp_path)
    assert status["ready"] is None and status["error"] is None and status["latest"] == "1.3.0"
    assert not any(u.endswith(".exe") for u in seen)


def test_an_update_that_keeps_failing_is_given_up(key, tmp_path, monkeypatch):
    serve(monkeypatch, *signed(key))
    updater.check(tmp_path)
    monkeypatch.setattr(updater.sys, "platform", "win32")
    monkeypatch.setattr(updater.subprocess, "Popen", lambda *a, **kw: None)
    assert updater.apply_pending(tmp_path) is True
    assert updater.apply_pending(tmp_path) is True
    assert updater.apply_pending(tmp_path) is False  # two tries: wait for the next release


def test_automatic_updates_can_be_turned_off(key, tmp_path):
    assert updater.status(tmp_path)["automatic"] is True
    assert updater.set_automatic(tmp_path, False)["automatic"] is False
    assert updater.status(tmp_path)["automatic"] is False


def test_update_routes_exist_only_in_the_desktop_program(client, settings, monkeypatch):
    monkeypatch.delenv("ACTUALIZARI_AUTOMATE", raising=False)
    assert client.get("/api/updates").status_code == 404
    assert client.get("/api/session").json()["desktop"] is False
    settings.desktop = True
    r = client.get("/api/updates")
    assert r.status_code == 200 and r.json()["automatic"] is True
    assert client.post("/api/updates/automatic", json={"on": False}).json()["automatic"] is False


def test_the_published_key_is_filled_in():
    assert len(base64.b64decode(updater.PUBLIC_KEY)) == 32
