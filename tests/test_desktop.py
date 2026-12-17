"""The desktop program's own parts that run on any system (the window is tested on Windows in CI)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from app import archive, desktop


@pytest.fixture
def docker_install(settings, tmp_path, monkeypatch):
    from app.db import init_db

    init_db()
    folder = tmp_path / "ArhivaNotariala"
    (folder / "arhive").mkdir(parents=True)
    monkeypatch.setattr(desktop, "DOCKER_INSTALL", folder)
    return folder


def test_the_docker_versions_nas_archive_is_opened_on_first_start(settings, docker_install, tmp_path):
    (docker_install / ".env").write_text("NAS_ADRESA=192.168.2.5\nNAS_DOSAR=Agnes\nNAS_UTILIZATOR=Agnes\nNAS_PAROLA='p@ss w0rd'\n", encoding="utf-8")
    data = tmp_path / "date"
    data.mkdir()
    (data / "docker-arhiva.json").write_text(json.dumps({"location": {"root": 1, "path": "OCPI/Arhiva Notarială"}}), encoding="utf-8")

    desktop.import_docker_setup(data)
    nas = "\\\\192.168.2.5\\Agnes"
    assert archive.saved_locations() == [{"label": "NAS", "path": nas}]
    assert archive._setting("archive_path") == str(Path(nas).joinpath("OCPI", "Arhiva Notarială"))


def test_the_docker_versions_local_archive_is_opened_when_it_is_not_running(settings, docker_install, tmp_path):
    local = docker_install / "arhive" / archive.DEFAULT_NAME / archive.META_DIR
    local.mkdir(parents=True)
    (local / "arhiva.json").write_text("{}", encoding="utf-8")
    desktop.import_docker_setup(tmp_path)
    assert archive._setting("archive_path") == str(docker_install / "arhive" / archive.DEFAULT_NAME)
    assert archive.saved_locations() == []


def test_nothing_is_taken_over_twice_or_without_a_docker_version(settings, docker_install, tmp_path, monkeypatch):
    from app.db import get_conn, transaction

    with get_conn() as conn, transaction(conn):
        archive._save_setting(conn, "archive_path", "/already/chosen")
    (docker_install / ".env").write_text("NAS_ADRESA=nas\nNAS_DOSAR=x\n", encoding="utf-8")
    desktop.import_docker_setup(tmp_path)
    assert archive._setting("archive_path") == "/already/chosen" and archive.saved_locations() == []

    monkeypatch.setattr(desktop, "DOCKER_INSTALL", tmp_path / "missing")
    with get_conn() as conn, transaction(conn):
        conn.execute("DELETE FROM settings WHERE key = 'archive_path'")
    desktop.import_docker_setup(tmp_path)
    assert archive._setting("archive_path") is None


def test_one_copy_at_a_time(tmp_path):
    first, second = desktop.Instance(tmp_path), desktop.Instance(tmp_path)
    assert first.acquire()
    assert not second.acquire()
    assert not second.wake_other()  # nothing published yet: no window to bring forward
    first.release()
    assert second.acquire()  # free again once the first copy has quit
    second.release()


def test_settings_from_the_data_folder_env_win(tmp_path, monkeypatch):
    for name in ("DATA_DIR", "ARCHIVE_ROOTS", "DEFAULT_ARCHIVE", "OCR_LANGS", "DESKTOP", "HOST", "TESSERACT_CMD", "TESSDATA_PREFIX"):
        monkeypatch.setenv(name, "")  # so that what configure_environment sets is undone afterwards
        monkeypatch.delenv(name)
    (tmp_path / ".env").write_text("OCR_LANGS=ron\nARCHIVE_ROOTS=Birou=/srv/spete\n", encoding="utf-8")
    desktop.configure_environment(tmp_path)
    import os

    assert os.environ["OCR_LANGS"] == "ron" and os.environ["ARCHIVE_ROOTS"] == "Birou=/srv/spete"
    assert os.environ["DATA_DIR"] == str(tmp_path) and os.environ["DESKTOP"] == "1"
    assert os.environ["DEFAULT_ARCHIVE"].endswith("Arhiva Notarială")
