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
| OCRmyPDF | MPL-2.0 |
| pikepdf | MPL-2.0 |
| img2pdf (folosit de OCRmyPDF) | LGPL-3.0 |
| Pillow | MIT-CMU |
| sentence-transformers | Apache-2.0 |
| Transformers (Hugging Face) | Apache-2.0 |
| PyTorch | BSD-3-Clause |
| NumPy | BSD-3-Clause |
| HTTPX | BSD-3-Clause |
| Anthropic Python SDK | Apache-2.0 |

## Programe incluse în imaginea Docker

| Componentă | Licență |
|---|---|
| Python | PSF License |
| Debian (imaginea de bază `python:3.12-slim`) | diverse licențe libere |
| Tesseract OCR și datele de limbă | Apache-2.0 |
| Ghostscript | AGPL-3.0 (program separat, apelat de OCRmyPDF) |
| LibreOffice | MPL-2.0 |
| Fonturile DejaVu, Liberation, Carlito, Caladea | licențe libere pentru fonturi (Bitstream Vera, SIL OFL) |

## Modele și servicii

| Componentă | Licență |
|---|---|
| Ollama (imaginea `ollama/ollama`) | MIT |
| Modelul de indexare `intfloat/multilingual-e5-base` | MIT |
| Modelele Gemma 3 (`gemma3:1b`, `gemma3:4b`, `gemma3:12b`) | [Gemma Terms of Use](https://ai.google.dev/gemma/terms) și [Gemma Prohibited Use Policy](https://ai.google.dev/gemma/prohibited_use_policy) |
| Docker Desktop | [Docker Subscription Service Agreement](https://www.docker.com/legal/docker-subscription-service-agreement/) (gratuit pentru firme mici) |

Serviciile online opționale (Google Gemini, Anthropic Claude, OpenAI etc.) se folosesc conform
condițiilor fiecărui furnizor, acceptate de utilizator la crearea contului și a cheii API.
