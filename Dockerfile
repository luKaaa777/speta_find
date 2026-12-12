FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/opt/hf \
    HF_HUB_DISABLE_TELEMETRY=1 \
    TOKENIZERS_PARALLELISM=false

# OCR (Tesseract with Romanian, English and Dutch data, Ghostscript for ocrmypdf) and
# LibreOffice for DOCX -> PDF. Fonts so converted Word files look right.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      tesseract-ocr tesseract-ocr-ron tesseract-ocr-eng tesseract-ocr-nld \
      ghostscript \
      libreoffice-writer-nogui \
      fonts-dejavu-core fonts-liberation2 fonts-crosextra-carlito fonts-crosextra-caladea \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
# CPU-only torch keeps the image a few GB smaller than the default CUDA build.
RUN pip install torch --index-url https://download.pytorch.org/whl/cpu \
 && pip install -r requirements.txt

# The embedding model is built into the image, so the running app never downloads
# anything; from here on the Hugging Face libraries are told to stay offline.
ARG EMBEDDING_MODEL=intfloat/multilingual-e5-base
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('${EMBEDDING_MODEL}')" \
 && chmod -R a+rX /opt/hf
ENV HF_HUB_OFFLINE=1 \
    TRANSFORMERS_OFFLINE=1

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
