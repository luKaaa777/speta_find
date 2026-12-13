"""The Windows installer's inputs: the files it ships must stay usable on Windows."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent


def _prepare():
    spec = importlib.util.spec_from_file_location("prepare", ROOT / "installer" / "prepare.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_installed_compose_pulls_the_image_and_is_otherwise_the_same():
    prepare = _prepare()
    source = yaml.safe_load((ROOT / "docker-compose.yml").read_text(encoding="utf-8"))
    installed = yaml.safe_load(prepare.release_compose("ghcr.io/lukaaa777/speta_find:9.9.9"))

    assert "build" not in installed["services"]["app"]
    assert installed["services"]["app"]["image"] == "ghcr.io/lukaaa777/speta_find:9.9.9"
    for service in source["services"].values():
        service.pop("build", None)
        service.pop("image", None)
    for service in installed["services"].values():
        service.pop("image", None)
    assert installed == source


def test_the_default_image_is_this_version():
    prepare = _prepare()
    from app import __version__

    assert prepare.app_version() == __version__


def test_windows_scripts_keep_windows_line_endings():
    for script in (ROOT / "scripts" / "windows").glob("*.bat"):
        data = script.read_bytes()
        assert b"\r\n" in data and b"\n" not in data.replace(b"\r\n", b""), script.name


def test_installer_script_is_utf8_with_a_byte_order_mark():
    # Inno Setup reads a script without a BOM as ANSI, which would garble the Romanian text.
    data = (ROOT / "installer" / "ArhivaNotariala.iss").read_bytes()
    assert data.startswith(b"\xef\xbb\xbf")
    assert "Arhiva Notarială" in data.decode("utf-8-sig")
