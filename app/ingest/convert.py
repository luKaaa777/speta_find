"""Make view.pdf: the copy every browser can display."""

from __future__ import annotations

import html
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageOps

from . import IngestError

MIN_IMAGE_DPI = 100
ASSUMED_DPI = 300

# The built-in PDF fonts have no ă, ș, ț: Romanian text needs a real font file.
FONT_FILES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    "/usr/share/fonts/liberation/LiberationSans-Regular.ttf",
    "/usr/share/fonts/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
    "/Library/Fonts/Arial Unicode.ttf",
    "C:/Windows/Fonts/arial.ttf",
]


def find_font() -> str | None:
    return next((f for f in FONT_FILES if Path(f).exists()), None)


def _pdf_font() -> str:
    """Register a Unicode font with reportlab; Helvetica if none is installed."""
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont

    path = find_font()
    if path is None:
        return "Helvetica"
    if "Unicode" not in pdfmetrics.getRegisteredFontNames():
        pdfmetrics.registerFont(TTFont("Unicode", path))
    return "Unicode"


def make_view_pdf(original: Path, mime_type: str, out: Path) -> None:
    tmp = out.with_suffix(".pdf.part")
    if mime_type == "application/pdf":
        shutil.copyfile(original, tmp)
    elif mime_type in ("image/jpeg", "image/png"):
        image_to_pdf(original, tmp)
    else:
        docx_to_pdf(original, tmp)
    tmp.replace(out)


def image_to_pdf(src: Path, out: Path) -> None:
    """Wrap an image in a one-page PDF. OCR then happens in the extraction step,
    because the page has no text layer."""
    try:
        with Image.open(src) as img:
            img = ImageOps.exif_transpose(img)  # phone photos carry a rotation flag
            dpi = img.info.get("dpi", (0, 0))[0] or 0
            if dpi < MIN_IMAGE_DPI:
                dpi = ASSUMED_DPI
            if img.mode not in ("RGB", "L"):
                img = img.convert("RGB")
            # Pillow writes a one-page PDF; the page size follows from the resolution.
            img.save(out, format="PDF", resolution=float(dpi), quality=90)
    except (OSError, ValueError) as exc:
        raise IngestError("Această imagine nu a putut fi deschisă; fișierul poate fi deteriorat.") from exc


def _soffice() -> str | None:
    return shutil.which("soffice") or shutil.which("libreoffice")


def docx_to_pdf(src: Path, out: Path) -> None:
    binary = _soffice()
    if binary is None:
        # Fallback for machines without LibreOffice: plain-text PDF from python-docx.
        # Layout is lost, but the text and the viewer still work.
        docx_to_plain_pdf(src, out)
        return
    with tempfile.TemporaryDirectory(prefix="nf-lo-") as tmp:
        tmp_path = Path(tmp)
        profile = (tmp_path / "profile").as_uri()
        try:
            subprocess.run(
                [
                    binary,
                    f"-env:UserInstallation={profile}",
                    "--headless",
                    "--norestore",
                    "--convert-to",
                    "pdf",
                    "--outdir",
                    str(tmp_path),
                    str(src),
                ],
                check=True,
                capture_output=True,
                timeout=180,
            )
        except subprocess.TimeoutExpired as exc:
            raise IngestError("Conversia acestui fișier Word a durat prea mult.") from exc
        except subprocess.CalledProcessError as exc:
            raise IngestError("LibreOffice nu a putut converti acest fișier Word.") from exc
        produced = tmp_path / (src.stem + ".pdf")
        if not produced.exists():
            raise IngestError("LibreOffice nu a putut converti acest fișier Word.")
        shutil.move(str(produced), out)


def docx_text(src: Path) -> str:
    import docx

    try:
        document = docx.Document(str(src))
    except Exception as exc:  # python-docx raises several unrelated types
        raise IngestError("Acest fișier Word nu a putut fi deschis; poate fi deteriorat.") from exc
    parts = [p.text for p in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            parts.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(parts)


def docx_to_plain_pdf(src: Path, out: Path) -> None:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

    text = docx_text(src)
    style = ParagraphStyle("body", fontName=_pdf_font(), fontSize=11, leading=14, spaceAfter=4)
    story = [
        Paragraph(html.escape(line), style) if line.strip() else Spacer(1, 8)
        for line in text.split("\n")
    ]
    margin = 56
    SimpleDocTemplate(
        str(out), pagesize=A4, leftMargin=margin, rightMargin=margin, topMargin=margin, bottomMargin=margin
    ).build(story or [Spacer(1, 1)])
