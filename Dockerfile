FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    MODELS_DIR=/opt/modele \
    TOKENIZERS_PARALLELISM=false

# OCR (Tesseract with Romanian, English and Dutch data) and LibreOffice for DOCX -> PDF.
# Fonts so converted Word files look right.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      tesseract-ocr tesseract-ocr-ron tesseract-ocr-eng tesseract-ocr-nld \
      libreoffice-writer-nogui \
      fonts-dejavu-core fonts-liberation2 fonts-crosextra-carlito fonts-crosextra-caladea \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

# The embedding model (ONNX, checked against pinned SHA-256 sums) is built into the
# image, so the running app never downloads it. Only the modules that fetch it are
# copied first, so code changes do not download it again.
COPY app/__init__.py app/config.py app/db.py app/embeddings.py ./app/
RUN python -m app.embeddings && chmod -R a+rX /opt/modele

COPY app ./app
COPY tests ./tests

RUN useradd --create-home --uid 1000 notary \
 && mkdir -p /app/data \
 && chown -R notary:notary /app/data
USER notary

ENV HOST=0.0.0.0 \
    PORT=8000 \
    DATA_DIR=/app/data
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=60s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=4)" || exit 1

LABEL org.opencontainers.image.title="Arhiva Notarială" \
      org.opencontainers.image.description="Arhivă și căutare de documente pentru birouri notariale" \
      ro.arhiva-notariala="1"

CMD ["python", "-m", "app.main"]
