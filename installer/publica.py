"""Sign and publish a release of the desktop program (run on the publisher's computer).

    python installer/publica.py cheie            once: make the signing key
    python installer/publica.py v1.3.0           sign the draft release v1.3.0 and publish it

The release workflow builds the installer and leaves the release as a draft. This script
downloads the installer from the draft, writes actualizare.json (version, file name, size,
SHA-256), signs it with the private key, uploads both files and publishes the release.
The desktop program installs only updates signed with this key, so the key must never be
shared or committed, and must be backed up: without it, installed copies can no longer be
updated automatically (a new key means installing the next version by hand once).

Needs the GitHub CLI (gh), logged in, and the Python package cryptography.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY = Path(os.environ.get("ARHIVA_CHEIE", Path.home() / ".config" / "arhiva-notariala" / "cheie-actualizari.pem"))
INSTALLER = "ArhivaNotariala-Setup.exe"
MANIFEST = "actualizare.json"
REPO = "luKaaa777/speta_find"


def make_key() -> None:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    if KEY.exists():
        sys.exit(f"A key already exists at {KEY}. It is not replaced: installed copies trust it.")
    private = Ed25519PrivateKey.generate()
    KEY.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    pem = private.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())
    fd = os.open(KEY, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as f:
        f.write(pem)
    public = base64.b64encode(private.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)).decode()
    updater = ROOT / "app" / "updater.py"
    text = updater.read_text(encoding="utf-8")
    text = re.sub(r'^PUBLIC_KEY = ".*"$', f'PUBLIC_KEY = "{public}"', text, count=1, flags=re.M)
    updater.write_text(text, encoding="utf-8")
    print(f"Private key: {KEY}  (back it up somewhere safe; never share or commit it)")
    print(f"Public key written to app/updater.py: {public}")


def load_key():
    from cryptography.hazmat.primitives import serialization

    try:
        return serialization.load_pem_private_key(KEY.read_bytes(), password=None)
    except FileNotFoundError:
        sys.exit(f"No signing key at {KEY}. Restore it from the backup (or set ARHIVA_CHEIE).")


def check_key_matches(private) -> None:
    from cryptography.hazmat.primitives import serialization

    public = base64.b64encode(private.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)).decode()
    text = (ROOT / "app" / "updater.py").read_text(encoding="utf-8")
    if f'PUBLIC_KEY = "{public}"' not in text:
        sys.exit("This key does not match the public key in app/updater.py; the app would refuse the update.")


def sign_manifest(private, version: str, installer: Path) -> tuple[bytes, bytes]:
    data = installer.read_bytes()
    manifest = json.dumps(
        {"version": version, "file": installer.name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()},
        indent=2,
    ).encode()
    return manifest, base64.b64encode(private.sign(manifest)) + b"\n"


def gh(*args: str, capture: bool = False) -> str:
    result = subprocess.run(["gh", *args, "--repo", REPO], check=True, text=True, capture_output=capture)
    return result.stdout if capture else ""


def publish(tag: str, keep_draft: bool) -> None:
    sys.path.insert(0, str(ROOT))
    from app.updater import verify_manifest

    if not re.fullmatch(r"v\d+\.\d+\.\d+(-[0-9A-Za-z.]+)?", tag):
        sys.exit("Give the release tag, for example v1.3.0.")
    private = load_key()
    check_key_matches(private)
    info = json.loads(gh("release", "view", tag, "--json", "isDraft,isPrerelease,assets", capture=True))
    names = {a["name"] for a in info["assets"]}
    if INSTALLER not in names:
        sys.exit(f"The release {tag} has no {INSTALLER} yet. Wait for the release workflow to finish.")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        gh("release", "download", tag, "--pattern", INSTALLER, "--dir", tmp)
        manifest, signature = sign_manifest(private, tag[1:], tmp_path / INSTALLER)
        verify_manifest(manifest, signature)  # the app's own check, before anything is uploaded
        (tmp_path / MANIFEST).write_bytes(manifest)
        (tmp_path / (MANIFEST + ".sig")).write_bytes(signature)
        gh("release", "upload", tag, str(tmp_path / MANIFEST), str(tmp_path / (MANIFEST + ".sig")), "--clobber")
    print(f"Signed {INSTALLER} of {tag}: {json.loads(manifest)['sha256']}")
    if keep_draft or not info["isDraft"]:
        return
    flags = ["--prerelease"] if info["isPrerelease"] else ["--latest"]
    gh("release", "edit", tag, "--draft=false", *flags)
    print(f"Published {tag}." + ("" if info["isPrerelease"] else " Installed copies update at their next start after their daily check."))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("what", help="'cheie' to make the key, or a release tag such as v1.3.0")
    parser.add_argument("--ramane-ciorna", action="store_true", help="sign and upload, but leave the release a draft")
    args = parser.parse_args()
    if args.what == "cheie":
        make_key()
    else:
        publish(args.what, args.ramane_ciorna)


if __name__ == "__main__":
    main()
