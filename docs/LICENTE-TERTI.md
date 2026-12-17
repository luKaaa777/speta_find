<sub>[English](en/THIRD-PARTY-LICENSES.md) · **Română**</sub>

# Componente terțe

Arhiva Notarială folosește următoarele componente, fiecare distribuită sub propria licență.
Licența Arhivei Notariale ([LICENSE](../LICENSE)) nu se aplică acestor componente.

## Biblioteci Python

| Componentă | Licență |
|---|---|
| FastAPI | MIT |
| Starlette | BSD-3-Clause |
| Uvicorn | BSD-3-Clause |
| Pydantic | MIT |
| python-multipart | Apache-2.0 |
| python-dotenv | BSD-3-Clause |
| pypdfium2 și PDFium | Apache-2.0 / BSD-3-Clause |
| ReportLab | BSD-3-Clause |
| python-docx | MIT |
| Pillow | MIT-CMU |
| ONNX Runtime | MIT |
| tokenizers (Hugging Face) | Apache-2.0 |
| NumPy | BSD-3-Clause |
| HTTPX | BSD-3-Clause |
| Anthropic Python SDK | Apache-2.0 |
| cryptography | Apache-2.0 / BSD-3-Clause |

## Programul pentru Windows

Pe lângă bibliotecile Python de mai sus, `ArhivaNotariala-Setup.exe` conține:

| Componentă | Licență |
|---|---|
| Python | PSF License |
| Încărcătorul PyInstaller | GPL-2.0, cu o excepție care permite distribuirea programelor construite sub orice licență |
| pywebview | BSD-3-Clause |
| pythonnet și clr-loader | MIT |
| Bibliotecile Microsoft Edge WebView2 (încărcător și interoperabilitate) | [licența Microsoft WebView2 SDK](https://www.nuget.org/packages/Microsoft.Web.WebView2/) (redistribuibile) |
| pystray | LGPL-3.0, livrat ca fișierele `.py` originale în `_internal\pystray`, care pot fi înlocuite |
| bottle, proxy_tools (folosite de pywebview) | MIT, BSD-3-Clause |
| Tesseract OCR (varianta UB Mannheim pentru Windows), cu Leptonica și celelalte biblioteci ale lui | Apache-2.0; Leptonica BSD-2-Clause; celelalte biblioteci sub propriile licențe libere, enumerate în folderul Tesseract |
| Datele de limbă Tesseract `tessdata_fast` (română, engleză, olandeză) | Apache-2.0 |

Programul de instalare poate descărca și instala, fiecare în condițiile lui: Microsoft Edge
WebView2 Runtime ([Microsoft Software License Terms](https://developer.microsoft.com/microsoft-edge/webview2/))
și [Ollama](https://ollama.com) (MIT). Programul de instalare este făcut cu Inno Setup (Inno Setup
License).

## Programe incluse în imaginea Docker

| Componentă | Licență |
|---|---|
| Python | PSF License |
| Debian (imaginea de bază `python:3.12-slim`) | diverse licențe libere |
| Tesseract OCR și datele de limbă | Apache-2.0 |
| LibreOffice | MPL-2.0 |
| Fonturile DejaVu, Liberation, Carlito, Caladea | licențe libere pentru fonturi (Bitstream Vera, SIL OFL) |

## Modele și servicii

| Componentă | Licență |
|---|---|
| Ollama (imaginea `ollama/ollama` sau instalat pe Windows) | MIT |
| Modelul de indexare `intfloat/multilingual-e5-base` (exportul lui ONNX, descărcat la prima pornire) | MIT |
| Modelele Gemma 3 (`gemma3:1b`, `gemma3:4b`, `gemma3:12b`) | [Gemma Terms of Use](https://ai.google.dev/gemma/terms) și [Gemma Prohibited Use Policy](https://ai.google.dev/gemma/prohibited_use_policy) |
| Docker Desktop (doar versiunea cu Docker) | [Docker Subscription Service Agreement](https://www.docker.com/legal/docker-subscription-service-agreement/) (gratuit pentru firme mici) |

Serviciile online opționale (Google Gemini, Anthropic Claude, OpenAI etc.) se folosesc conform
condițiilor fiecărui furnizor, acceptate de utilizator la crearea contului și a cheii API.
