"""Bulk import of an existing folder tree.

    python -m app.import_folder PATH [--no-wait]

Every supported file goes through the same code path as a browser upload: it is copied
into the open archive folder, under its own name (subfolders are not kept). By default
the command also processes the queue itself and prints a summary when done. It can
run while the web app is running; both then share the work.
"""

from __future__ import annotations

import argparse
import logging
import sys
import time
from pathlib import Path

from . import archive
from .config import get_settings
from .db import get_conn, init_db
from .documents import add_document
from .ingest.worker import process_next_details_job, process_next_job
from .storage import SUPPORTED_EXTENSIONS


def find_files(root: Path) -> list[Path]:
    return sorted(
        p for p in root.rglob("*")
        if p.is_file() and p.suffix.lower() in SUPPORTED_EXTENSIONS and not p.name.startswith(".")
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Importă în arhivă un folder cu documente.")
    parser.add_argument("path", type=Path, help="folderul de importat (inclusiv subfolderele)")
    parser.add_argument("--no-wait", action="store_true", help="doar pune fișierele în coadă; aplicația pornită le procesează")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    root: Path = args.path.expanduser().resolve()
    if not root.is_dir():
        print(f"Nu este un folder: {root}", file=sys.stderr)
        return 2

    get_settings()
    init_db()
    archive.startup()
    if not archive.is_open():
        print(archive.status()["error"], file=sys.stderr)
        return 2
    if root.is_relative_to(archive.current().root):
        print("Acest folder este în arhivă. Folosiți „Importă fișierele din folder” din Setări.", file=sys.stderr)
        return 2
    files = find_files(root)
    print(f"Am găsit {len(files)} fișiere acceptate în {root}")

    added: dict[str, Path] = {}
    duplicates: list[tuple[Path, str | None]] = []
    refused: list[tuple[Path, str]] = []
    for i, path in enumerate(files, 1):
        try:
            with path.open("rb") as fh:
                result = add_document(path.name, fh)
        except OSError as exc:
            refused.append((path, f"nu a putut fi citit: {exc.strerror}"))
            continue
        if "id" in result:
            added[result["id"]] = path
        elif result.get("error") == "duplicate":
            duplicates.append((path, result.get("existing_id")))
        else:
            refused.append((path, result.get("message", result.get("error", "refused"))))
        print(f"\r  în coadă {i}/{len(files)}", end="", flush=True)
    print()

    if not args.no_wait and added:
        print("Procesare (extragerea textului, OCR, detalii, indexare)...")
        while True:
            worked = process_next_job() or process_next_details_job()
            with get_conn() as conn:
                placeholders = ",".join("?" * len(added))
                pending = conn.execute(
                    f"SELECT COUNT(*) FROM documents WHERE id IN ({placeholders})"
                    " AND (status IN ('queued', 'processing') OR details = 'pending')",
                    list(added),
                ).fetchone()[0]
            print(f"\r  rămase {pending}   ", end="", flush=True)
            if pending == 0:
                break
            if not worked:
                time.sleep(1)  # the web app's worker has the remaining jobs
        print()

    failed: list[tuple[Path, str]] = []
    ready = queued = 0
    if added:
        with get_conn() as conn:
            placeholders = ",".join("?" * len(added))
            rows = conn.execute(
                f"SELECT id, status, error FROM documents WHERE id IN ({placeholders})", list(added)
            ).fetchall()
        for row in rows:
            if row["status"] == "ready":
                ready += 1
            elif row["status"] == "failed":
                failed.append((added[row["id"]], row["error"] or "failed"))
            else:
                queued += 1

    print()
    print("Rezumat")
    print(f"  adăugate:   {len(added)}" + (f" ({ready} gata, {queued} încă în coadă)" if args.no_wait else f" ({ready} gata)"))
    print(f"  duplicate:  {len(duplicates)}")
    print(f"  eșuate:     {len(failed) + len(refused)}")
    for path, reason in refused + failed:
        print(f"    {path.relative_to(root)}: {reason}")
    if duplicates:
        print("  duplicate (deja în arhivă):")
        for path, existing in duplicates:
            print(f"    {path.relative_to(root)} -> {existing}")
    return 1 if (failed or refused) else 0


if __name__ == "__main__":
    sys.exit(main())
