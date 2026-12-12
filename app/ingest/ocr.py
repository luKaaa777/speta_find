"""ocrmypdf wrapper: adds a text layer to scanned pages, leaves the others alone."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from . import IngestError

# ocrmypdf exit codes -> message for staff
EXIT_MESSAGES = {
    2: "Acest PDF nu a putut fi citit pentru recunoașterea textului.",
    3: "Recunoașterea textului (OCR) nu este instalată pe acest calculator. Instalați Tesseract și Ghostscript sau folosiți varianta Docker.",
    8: "Acest PDF este protejat cu parolă. Eliminați parola și adăugați-l din nou.",
    15: "Recunoașterea textului a rămas fără resurse pentru acest fișier.",
}


def run_ocr(pdf: Path, languages: str) -> None:
    """OCR scanned pages of `pdf` in place."""
    out = pdf.with_suffix(".ocr.part")
    cmd = [
        sys.executable,
        "-m",
        "ocrmypdf",
        "--skip-text",
        "-l",
        languages,
        "--output-type",
        "pdf",
        "--optimize",
        "0",
        "--invalidate-digital-signatures",  # view.pdf is a viewing copy; the original stays intact
        "--tagged-pdf-mode",
        "ignore",
        "--quiet",
        str(pdf),
        str(out),
    ]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    except subprocess.TimeoutExpired as exc:
        out.unlink(missing_ok=True)
        raise IngestError("Recunoașterea textului a durat prea mult pentru acest fișier.") from exc
    if result.returncode != 0 or not out.exists():
        out.unlink(missing_ok=True)
        message = EXIT_MESSAGES.get(result.returncode)
        if message is None and "tesseract" in (result.stderr or "").lower() and "not" in (result.stderr or "").lower():
            message = EXIT_MESSAGES[3]
        raise IngestError(message or f"Recunoașterea textului a eșuat (cod {result.returncode}).")
    out.replace(pdf)
