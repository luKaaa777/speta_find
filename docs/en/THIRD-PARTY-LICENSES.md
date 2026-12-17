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
| Pillow | MIT-CMU |
| ONNX Runtime | MIT |
| tokenizers (Hugging Face) | Apache-2.0 |
| NumPy | BSD-3-Clause |
| HTTPX | BSD-3-Clause |
| Anthropic Python SDK | Apache-2.0 |
| cryptography | Apache-2.0 / BSD-3-Clause |

## The Windows program

Besides the Python libraries above, `ArhivaNotariala-Setup.exe` contains:

| Component | License |
|---|---|
| Python | PSF License |
| PyInstaller bootloader | GPL-2.0 with an exception that allows distributing the programs it builds under any license |
| pywebview | BSD-3-Clause |
| pythonnet and clr-loader | MIT |
| Microsoft Edge WebView2 loader and interop libraries | [Microsoft WebView2 SDK license](https://www.nuget.org/packages/Microsoft.Web.WebView2/) (redistributable) |
| pystray | LGPL-3.0, shipped as its original `.py` files in `_internal\pystray`, which may be replaced |
| bottle, proxy_tools (used by pywebview) | MIT, BSD-3-Clause |
| Tesseract OCR (UB Mannheim build for Windows) with Leptonica and its other libraries | Apache-2.0; Leptonica BSD-2-Clause; the other libraries under their own free licenses, listed in the Tesseract folder |
| Tesseract language data `tessdata_fast` (Romanian, English, Dutch) | Apache-2.0 |

The installer may also download and install, each under its own terms: Microsoft Edge WebView2
Runtime ([Microsoft Software License Terms](https://developer.microsoft.com/microsoft-edge/webview2/))
and [Ollama](https://ollama.com) (MIT). The installer itself is made with Inno Setup (Inno Setup
License).

## Programs included in the Docker image

| Component | License |
|---|---|
| Python | PSF License |
| Debian (base image `python:3.12-slim`) | various free licenses |
| Tesseract OCR and language data | Apache-2.0 |
| LibreOffice | MPL-2.0 |
| DejaVu, Liberation, Carlito and Caladea fonts | free font licenses (Bitstream Vera, SIL OFL) |

## Models and services

| Component | License |
|---|---|
| Ollama (`ollama/ollama` image, or installed on Windows) | MIT |
| Embedding model `intfloat/multilingual-e5-base` (its ONNX export, downloaded at the first start) | MIT |
| Gemma 3 models (`gemma3:1b`, `gemma3:4b`, `gemma3:12b`) | [Gemma Terms of Use](https://ai.google.dev/gemma/terms) and [Gemma Prohibited Use Policy](https://ai.google.dev/gemma/prohibited_use_policy) |
| Docker Desktop (Docker version only) | [Docker Subscription Service Agreement](https://www.docker.com/legal/docker-subscription-service-agreement/) (free for small businesses) |

The optional online services (Google Gemini, Anthropic Claude, OpenAI, …) are used under each
provider's terms, accepted by the user when creating the account and the API key.
