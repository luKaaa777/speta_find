"""Gather the files the Windows installer ships into installer/build/.

The installed app does not build anything: its docker-compose.yml pulls the image that the
release workflow publishes. Run from the repository root:

    python installer/prepare.py [--image ghcr.io/lukaaa777/speta_find:1.2.0]
"""

from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "installer" / "build"
IMAGE_REPO = "ghcr.io/lukaaa777/speta_find"


def app_version() -> str:
    text = (ROOT / "app" / "__init__.py").read_text(encoding="utf-8")
    return re.search(r'__version__ = "([^"]+)"', text).group(1)


def release_compose(image: str) -> str:
    """docker-compose.yml with the published image instead of a local build."""
    text = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
    header = "# Arhiva Notarială: start with `docker compose up -d --build` (or the scripts in scripts/).\n"
    build = "    build: .\n    image: arhiva-notariala:latest\n"
    if header not in text or build not in text:
        raise SystemExit("docker-compose.yml changed: update installer/prepare.py")
    text = text.replace(
        header,
        "# Arhiva Notarială, installed with ArhivaNotariala-Docker-Setup.exe. Start it with the desktop\n"
        "# shortcut or scripts\\windows\\porneste.bat; a new version comes with a new Setup.exe.\n",
    )
    return text.replace(build, f"    image: {image}\n")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--image", default=f"{IMAGE_REPO}:{app_version()}")
    args = parser.parse_args()

    if BUILD.exists():
        shutil.rmtree(BUILD)
    (BUILD / "scripts").mkdir(parents=True)
    (BUILD / "docker-compose.yml").write_text(release_compose(args.image), encoding="utf-8")
    for name in ("docker-compose.nas.yml", ".env.example", "LICENSE"):
        shutil.copy2(ROOT / name, BUILD / name)
    # The installer's licence page reads UTF-8 only with a byte order mark.
    (BUILD.parent / "LICENSE.txt").write_text((ROOT / "LICENSE").read_text(encoding="utf-8"), encoding="utf-8-sig")
    shutil.copytree(ROOT / "scripts" / "windows", BUILD / "scripts" / "windows")
    shutil.copytree(ROOT / "docs", BUILD / "docs")
    print(f"installer/build ready: version {app_version()}, image {args.image}")


if __name__ == "__main__":
    main()
