<sub>**English** · [Română](README.ro.md)</sub>

# Arhiva Notarială

[![Tests](https://github.com/luKaaa777/speta_find/actions/workflows/tests.yml/badge.svg)](https://github.com/luKaaa777/speta_find/actions/workflows/tests.yml)

**A private archive of *spețe* with natural-language search, built for Romanian notary offices.**
In Romanian notarial practice a *speță* is a case study: a legal situation or question together
with its solution. Notaries keep them, singly or in whole collections, to see how a similar
problem was solved before. With Arhiva Notarială they describe the situation in their own
words, for example *„acceptarea succesiunii de către un moștenitor minor”* (“acceptance of an
inheritance by a minor heir”), and the matching speță opens straight away, at the right page.

Everything runs on the office's own computer. Files never leave the office: they live in an
archive folder, on the computer or on the office NAS.

![Searching in Arhiva Notarială: the match opens on the right at the page that matched](docs/imagini/cautare.png)

> The application's interface is in Romanian, for its users. This page and the
> [English documentation](#documentation) describe it for everyone else.

---

## Features

- **Search by legal situation.** Requests are matched by keywords and by meaning, so a speță
  is found even when it uses different words; a language model then checks every candidate
  and explains in one sentence why it deals with the same problem.
- **Single spețe or whole collections.** A file may hold one speță or a collection of many;
  for a collection, the result opens at the page of the speță that answers.
- **Automatic details.** Each new file is read and given a **title** that names the legal
  problem and a **date**, including notarial date formulas such as *„anul 2024, luna martie,
  ziua 18”* (“the year 2024, the month of March, the 18th day”). Both can be corrected at any
  time. Spețe are not sorted into categories: the search finds them by content.
- **Scans and photos.** Text in scanned pages and phone photos is recognised (Romanian
  OCR), so they are searchable too.
- **PDF, Word, JPG and PNG**, any number of files at once, of any size. Word files and images
  can be viewed directly in the app.
- **Duplicate handling:** when a file is already in the archive, staff choose *Keep both*,
  *Replace existing* or *Discard*.
- **Newest first:** confirmed matches come first, ordered by date from newest to oldest, with
  possibly related spețe below; a built-in viewer and a download of the original.
- **A folder you can hand over.** Spețe are kept as ordinary files in a folder of the user's
  choice, with their titles, dates and search index alongside. A folder copied to another
  computer opens at once, with nothing processed again.
- **Several computers, one archive.** With the folder on the office NAS, every computer sees
  what the others add, and each file is processed only once.
- **Romanian interface** with light and dark mode.

## Privacy

Arhiva Notarială was designed around professional secrecy:

- Spețe, their details and the search index stay **in the archive folder only**: on this
  computer or on the office NAS.
- With the **local model** (the default), nothing leaves the computer, and after installation
  the app works **without an internet connection**.
- The app can be opened **only from the computer it is installed on**. Other computers on the
  network, and web pages open in the browser, cannot reach it.
- An **online model** (Gemini, Claude, OpenAI, …) can be chosen for speed. Parts of the spețe
  and of the request are then sent to that service, and the app shows a clear warning first.

## Technical overview

| | |
|---|---|
| Backend | Python 3.12, FastAPI, background worker with jobs persisted in SQLite (survive restarts) |
| Storage | A portable archive folder (files under their own names, plus one JSON record, a NumPy vector file and a viewer PDF per document, written atomically) that several computers can share on a NAS; each computer keeps a local SQLite (WAL) + FTS5 copy of the index, synced from the folder every minute; streamed uploads of any size |
| Retrieval | Hybrid search: BM25 (FTS5) + dense vectors (`multilingual-e5-base` on ONNX Runtime, local, no PyTorch), merged with reciprocal rank fusion |
| LLM layer | Pluggable providers: Ollama (local Gemma 3), any OpenAI-compatible API, Anthropic Claude via the official SDK; JSON-schema structured output with graceful fallbacks; per-search model choice |
| Document pipeline | PDFium (pypdfium2) text extraction, Tesseract for scans (searchable pages rebuilt per scanned page), LibreOffice or Microsoft Word for DOCX, LLM metadata extraction with a regex fallback for Romanian legal date formats |
| Frontend | Plain HTML, CSS and JavaScript (no build step), all text in one strings file, light/dark theme |
| Security | No login by design; access restricted to this computer with Host-header (DNS-rebinding) and Origin / Sec-Fetch-Site (cross-site request) checks, strict CSP |
| Packaging | Windows: a desktop program (PyInstaller, pywebview/WebView2, bundled Tesseract) with a per-user Inno Setup installer and Ed25519-signed automatic updates. Elsewhere: Docker Compose (app + Ollama) with the image published to GHCR, a Docker-based Windows installer, and backup / restore / update scripts |
| Quality | 140+ automated tests (fake embedder and LLM, run offline in seconds, on Linux and Windows), an end-to-end test of the built Windows program and its installer in CI, and a retrieval/answer evaluation on invented Romanian, English and Dutch documents |

More in the [technical documentation](docs/en/TECHNICAL.md).

## Screenshots

| Adding files | All spețe |
|---|---|
| ![Adding files, with the choices for a duplicate](docs/imagini/adaugare-fisiere.png) | ![The list of spețe, with title and date filled in automatically](docs/imagini/toate-documentele.png) |
| **Settings** | **Dark mode** |
| ![Settings: choosing the language model](docs/imagini/setari.png) | ![Search in dark mode](docs/imagini/cautare-mod-intunecat.png) |

## System requirements

| | Minimum | Recommended |
|---|---|---|
| Operating system | Windows 10/11 (64-bit), macOS or Linux | Windows 11, a recent macOS, Ubuntu 22.04+ |
| Memory (RAM) | 8 GB | 16 GB |
| Free disk space | 10 GB (25 GB with Docker) + the archive's files | 50 GB or more |
| Graphics card | not required | NVIDIA: searches in a few seconds |
| Software | Windows: nothing else. macOS: [Docker Desktop](https://www.docker.com/products/docker-desktop/); Linux: Docker Engine | |
| Internet | only for installation and updates | |

Without a graphics card, the local model needs about a minute per search and per new
file. See [Performance](docs/en/INSTALLATION.md#7-performance).

## Quick start

**Windows:** download **[ArhivaNotariala-Setup.exe](https://github.com/luKaaa777/speta_find/releases/latest/download/ArhivaNotariala-Setup.exe)** and run it. It installs
the app as an ordinary program, without Docker or administrator rights, and it updates itself.
The steps, explained for the notary office, are in the
**[Download and installation guide](docs/en/DOWNLOAD.md)**.

**macOS and Linux** (or Windows, from source):

1. Install and start **Docker Desktop** (on Linux: Docker Engine with the Compose plugin).
2. Download this repository (**Code → Download ZIP**, or **Releases**) and unzip it, for
   example to `C:\ArhivaNotariala` or `~/ArhivaNotariala`.
3. Run the installer:
   - **macOS / Linux:** `bash scripts/linux-macos/instaleaza.sh`
   - **Windows:** double-click `scripts\windows\instaleaza.bat`
4. The app opens at **<http://127.0.0.1:8000>**, and an **Arhiva Notarială** shortcut appears on
   the desktop.

The first installation takes 20–40 minutes and downloads about 8–10 GB. Step-by-step
instructions, including installing Docker and troubleshooting, are in the
**[Installation guide](docs/en/INSTALLATION.md)**.

## Maintenance

Scripts live in `scripts/windows/` (double-click) and `scripts/linux-macos/` (terminal). Their
names are Romanian:

| Script | What it does |
|---|---|
| `instaleaza` (install) | First installation (safe to run again; no data is lost) |
| `porneste` (start) | Starts the app and opens it in the browser |
| `opreste` (stop) | Stops the app |
| `backup` | Full backup into the `backups/` folder (an archive on a NAS is backed up with the NAS) |
| `restaurare` (restore) | Restores the archive from a backup |
| `actualizeaza` (update) | Moves to a new version (makes a backup first) |

The app starts automatically with Docker. Make regular backups and keep copies off the
computer as well.

## Documentation

| English | Română | For |
|---|---|---|
| [Download and installation](docs/en/DOWNLOAD.md) | [Ghid de descărcare și instalare](docs/DESCARCARE.md) | The notary office: step-by-step installation, no technical knowledge needed |
| [Installation guide](docs/en/INSTALLATION.md) | [Ghid de instalare](docs/INSTALARE.md) | Whoever installs and maintains the app |
| [User guide](docs/en/USER-GUIDE.md) | [Ghid de utilizare](docs/GHID-UTILIZARE.md) | Notary office staff |
| [Technical documentation](docs/en/TECHNICAL.md) | [Documentație tehnică](docs/TEHNIC.md) | Developers |
| [Third-party licenses](docs/en/THIRD-PARTY-LICENSES.md) | [Componente terțe](docs/LICENTE-TERTI.md) | Libraries, programs and models used |
| [Changelog](CHANGELOG.md#english) | [Istoricul versiunilor](CHANGELOG.md) | Changes in each version |

## License

Copyright © 2026 luKaaa777. All rights reserved.

Arhiva Notarială is a commercial product. The source code is published for viewing only. Use,
copying, modification or distribution require a written license from the author. See
[LICENSE](LICENSE). Third-party components and their licenses are listed in
[docs/en/THIRD-PARTY-LICENSES.md](docs/en/THIRD-PARTY-LICENSES.md).
