"""Text recognition for scanned pages, with Tesseract called directly.

Each scanned page is rendered with PDFium and given to Tesseract, which returns a one-page
PDF: the same picture with the recognised text laid invisibly over it. That page takes the
scan's place in the viewing copy, so the text can be extracted, selected and searched in
the viewer. Pages that already have text are copied unchanged. The original file is never
touched.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pypdfium2 as pdfium

from . import IngestError

DPI = 300
MAX_SIDE = 7000  # pixels: very large pages are rendered smaller rather than at full DPI
PAGE_TIMEOUT = 300
NOT_INSTALLED = (
    "Recunoașterea textului (OCR) nu este instalată pe acest calculator. "
    "Instalați Tesseract sau folosiți programul de instalare al aplicației."
)
# Hide the console window Tesseract would otherwise open on Windows.
NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)


def tesseract_cmd() -> str | None:
    """TESSERACT_CMD (a path or a program name) or `tesseract` on the PATH."""
    configured = os.environ.get("TESSERACT_CMD", "").strip()
    if configured:
        return configured if Path(configured).is_file() else shutil.which(configured)
    return shutil.which("tesseract")


def _render(page: pdfium.PdfPage, out: Path) -> None:
    width, height = page.get_size()
    scale = min(DPI / 72, MAX_SIDE / max(width, height, 1))
    image = page.render(scale=scale).to_pil()
    if image.mode != "RGB":
        image = image.convert("RGB")
    # Black-and-white and grey scans stay grey: a third of the size of a colour page.
    small = np.asarray(image.resize((max(1, image.width // 8), max(1, image.height // 8))), dtype=np.int16)
    if int((small.max(axis=2) - small.min(axis=2)).max()) < 24:
        image = image.convert("L")
    dpi = round(scale * 72)
    image.save(out, format="JPEG", quality=85, dpi=(dpi, dpi))


def _tesseract(exe: str, image: Path, languages: str) -> Path:
    base = image.with_suffix("")
    env = dict(os.environ, OMP_THREAD_LIMIT="1")  # pages already run side by side
    try:
        result = subprocess.run(
            [exe, str(image), str(base), "-l", languages, "pdf"],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=PAGE_TIMEOUT,
            env=env,
            creationflags=NO_WINDOW,
        )
    except subprocess.TimeoutExpired as exc:
        raise IngestError("Recunoașterea textului a durat prea mult pentru acest fișier.") from exc
    except OSError as exc:
        raise IngestError(NOT_INSTALLED) from exc
    out = base.with_suffix(".pdf")
    if result.returncode != 0 or not out.exists():
        missing = re.search(r"Failed loading language '([^']+)'", result.stderr or "")
        if missing:
            raise IngestError(
                f"Limba „{missing.group(1)}” pentru recunoașterea textului nu este instalată pe acest calculator."
            )
        raise IngestError(f"Recunoașterea textului a eșuat (cod {result.returncode}).")
    return out


def run_ocr(pdf: Path, languages: str, pages: list[int] | None = None) -> None:
    """Recognise the text of `pages` (1-based; all pages if None) of `pdf`, in place."""
    exe = tesseract_cmd()
    if exe is None:
        raise IngestError(NOT_INSTALLED)
    src = pdfium.PdfDocument(pdf)
    try:
        numbers = sorted(set(pages or range(1, len(src) + 1)))
        with tempfile.TemporaryDirectory(prefix="nf-ocr-") as tmp:
            images = {}
            for n in numbers:
                page = src[n - 1]
                try:
                    images[n] = Path(tmp) / f"p{n:05d}.jpg"
                    _render(page, images[n])
                finally:
                    page.close()
            workers = max(1, min(4, (os.cpu_count() or 2) // 2))
            with ThreadPoolExecutor(max_workers=workers) as pool:
                done = dict(zip(images, pool.map(lambda n: _tesseract(exe, images[n], languages), images)))

            out = pdfium.PdfDocument.new()
            opened = []
            try:
                for i in range(len(src)):
                    if i + 1 in done:
                        page_pdf = pdfium.PdfDocument(done[i + 1])
                        opened.append(page_pdf)
                        out.import_pages(page_pdf, [0])
                    else:
                        out.import_pages(src, [i])
                part = pdf.with_suffix(".ocr.part")
                out.save(part)
            finally:
                out.close()
                for d in opened:
                    d.close()
    finally:
        src.close()
    part.replace(pdf)
