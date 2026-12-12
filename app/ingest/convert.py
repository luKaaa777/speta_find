"""Make view.pdf: the copy every browser can display."""

from __future__ import annotations

import html
import io
import shutil
import subprocess
import tempfile
from pathlib import Path

import pymupdf
from PIL import Image, ImageOps

from . import IngestError

MIN_IMAGE_DPI = 100
ASSUMED_DPI = 300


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
            buf = io.BytesIO()
            img.save(buf, format="PNG" if src.suffix.lower() == ".png" else "JPEG", quality=90)
            width, height = img.size
    except (OSError, ValueError) as exc:
        raise IngestError("Această imagine nu a putut fi deschisă; fișierul poate fi deteriorat.") from exc
    doc = pymupdf.open()
    page = doc.new_page(width=width * 72 / dpi, height=height * 72 / dpi)
    page.insert_image(page.rect, stream=buf.getvalue())
    doc.save(out)
    doc.close()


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
    text = docx_text(src)
    body = "".join(f"<p>{html.escape(line) or '&nbsp;'}</p>" for line in text.split("\n"))
    story = pymupdf.Story(html=f"<body style='font-family: sans-serif; font-size: 11pt'>{body}</body>")
    writer = pymupdf.DocumentWriter(str(out))
    mediabox = pymupdf.paper_rect("a4")
    where = mediabox + (56, 56, -56, -56)
    more = True
    while more:
        device = writer.begin_page(mediabox)
        more, _ = story.place(where)
        story.draw(device)
        writer.end_page()
    writer.close()
