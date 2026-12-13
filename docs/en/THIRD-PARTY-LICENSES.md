<sub>**English** · [Română](../LICENTE-TERTI.md)</sub>

# Third-party components

Arhiva Notarială uses the following components, each distributed under its own license. The
Arhiva Notarială license ([LICENSE](../../LICENSE)) does not apply to them.

## Python libraries

| Component | License |
|---|---|
| FastAPI | MIT |
| Starlette | BSD-3-Clause |
| Uvicorn | BSD-3-Clause |
| Pydantic | MIT |
| python-multipart | Apache-2.0 |
| python-dotenv | BSD-3-Clause |
| pypdfium2 and PDFium | Apache-2.0 / BSD-3-Clause |
| ReportLab | BSD-3-Clause |
| python-docx | MIT |
| OCRmyPDF | MPL-2.0 |
| pikepdf | MPL-2.0 |
| img2pdf (used by OCRmyPDF) | LGPL-3.0 |
| Pillow | MIT-CMU |
| sentence-transformers | Apache-2.0 |
| Transformers (Hugging Face) | Apache-2.0 |
| PyTorch | BSD-3-Clause |
| NumPy | BSD-3-Clause |
| HTTPX | BSD-3-Clause |
| Anthropic Python SDK | Apache-2.0 |

## Programs included in the Docker image

| Component | License |
|---|---|
| Python | PSF License |
| Debian (base image `python:3.12-slim`) | various free licenses |
| Tesseract OCR and language data | Apache-2.0 |
| Ghostscript | AGPL-3.0 (separate program, called by OCRmyPDF) |
| LibreOffice | MPL-2.0 |
| DejaVu, Liberation, Carlito and Caladea fonts | free font licenses (Bitstream Vera, SIL OFL) |

## Models and services

| Component | License |
|---|---|
| Ollama (`ollama/ollama` image) | MIT |
| Embedding model `intfloat/multilingual-e5-base` | MIT |
| Gemma 3 models (`gemma3:1b`, `gemma3:4b`, `gemma3:12b`) | [Gemma Terms of Use](https://ai.google.dev/gemma/terms) and [Gemma Prohibited Use Policy](https://ai.google.dev/gemma/prohibited_use_policy) |
| Docker Desktop | [Docker Subscription Service Agreement](https://www.docker.com/legal/docker-subscription-service-agreement/) (free for small businesses) |

The optional online services (Google Gemini, Anthropic Claude, OpenAI, …) are used under each
provider's terms, accepted by the user when creating the account and the API key.
