<sub>**English** · [Română](../TEHNIC.md)</sub>

# Technical documentation: Arhiva Notarială

For developers and special installations. A normal installation is described in the
[Installation guide](INSTALLATION.md).

The archive holds **spețe**: Romanian notarial case studies, each a legal situation or question
with its solution. A file may hold a single speță or a collection. In the code and the HTTP
interface, each file is a “document” (`documents`).

## Contents

1. [Architecture](#1-architecture)
2. [Project layout](#2-project-layout)
3. [How it works](#3-how-it-works)
   - [The archive folder](#the-archive-folder)
4. [Language models](#4-language-models)
5. [Security: no login, local only](#5-security-no-login-local-only)
6. [Configuration](#6-configuration)
7. [Running without Docker](#7-running-without-docker)
8. [Complete isolation from the internet](#8-complete-isolation-from-the-internet)
9. [Tests and evaluation](#9-tests-and-evaluation)
10. [HTTP interface](#10-http-interface)
11. [Releasing a new version](#11-releasing-a-new-version)
12. [Known limits](#12-known-limits)

---

## 1. Architecture

One Python process (FastAPI + uvicorn), an **archive folder** (the spețe files and, next to
them, their titles, dates and index) and one SQLite file with this computer's copy of the index
and its settings:

| Component | Technology |
|---|---|
| Web server and API | FastAPI, uvicorn |
| Interface | Plain HTML, CSS and JavaScript (no build step), in `app/static/` |
| Database | SQLite in WAL mode, with FTS5 (`unicode61 remove_diacritics 2`) for keyword search |
| Semantic search | `intfloat/multilingual-e5-base` (sentence-transformers, local), brute-force vector search in NumPy |
| Text extraction | PDFium (pypdfium2) |
| OCR | `ocrmypdf --skip-text` with Tesseract (`ron+eng`; the Docker image also has `nld`) |
| Word conversion | LibreOffice (`soffice --headless`) |
| Language model | Ollama (local), OpenAI-compatible services, or Anthropic Claude through the official SDK |
| Background processing | One worker thread; jobs are stored in the database and survive restarts |

With Docker Compose, two containers run: `app` (built from the `Dockerfile`) and `ollama` (the
official `ollama/ollama` image, with no published port). The `./arhive` folder next to the app
is mounted at `/arhive/local` (the *Acest calculator*, “this computer”, location); settings and
the local index live in the `arhiva-notariala_date` volume (mounted at `/app/data`), and the
Ollama models in `arhiva-notariala_modele`. With `docker-compose.nas.yml`, Docker mounts an SMB
share (the `arhiva-notariala_nas` volume, `cifs` driver) at `/arhive/nas`.
The Compose project name is fixed (`name: arhiva-notariala`), so the volumes stay the same
whatever the folder is called.

The embedding model is baked into the image at build time (`HF_HOME=/opt/hf`), and at run time
the Hugging Face libraries are kept offline (`HF_HUB_OFFLINE=1`).

## 2. Project layout

```
app/
  main.py            HTTP routes, start-up, security headers
  guard.py           local-only access (Host, Origin, Sec-Fetch-Site)
  config.py          settings from .env
  db.py              SQLite schema and migrations
  archive.py         the archive folder: format, writing records, sync, folder choice
  documents.py       add, list, edit, delete, import (shared by the UI and the command line)
  storage.py         original files (in the archive folder, under their names) and viewer copies
  embeddings.py      the e5 model and the in-memory vector index
  import_folder.py   command-line folder import
  ingest/            document processing: conversion, extraction, OCR, details, chunks
  search/            search: request parsing, retrieval, judging, ordering
  llm/               language model adapters and their settings
  static/            the interface; all displayed text is in strings.js
installer/           the Windows installer (Inno Setup): ArhivaNotariala.iss, prepare.py
scripts/
  windows/           install, start, stop, backup, restore, update (.bat)
  linux-macos/       the same, for bash
tests/               pytest tests, invented test documents, evaluation
docs/                guides and screenshots (Romanian; English in docs/en/)
```

## 3. How it works

### Adding a document

Each file is:

1. copied into the archive folder under its own name (cleaned of characters that Windows or a
   NAS refuse; an existing name gets “ (2)”), in 1 MB chunks (no size limit), with a SHA-256
   hash for duplicate detection;
2. converted to a PDF for viewing (LibreOffice for DOCX; images are placed on a PDF page with
   Pillow) in a local temporary folder, then copied into `.arhiva/`;
3. read page by page with PDFium (pypdfium2); if any page has fewer than 25 characters,
   `ocrmypdf --skip-text -l ron+eng` runs and the text is extracted again;
4. sent to the language model (the first 2 pages and the end of the last page, where the date
   often appears) for the title (the legal problem of a speță, or the title of a collection),
   date, parties, addresses and reference numbers. The `doc_type` field is still extracted and
   stored, but it is no longer shown or used by search;
5. if no date was found: regular expressions (“anul 2024, luna martie, ziua 18” first; numeric
   dates read day-first; Romanian, English and Dutch month names; birth, death and ID-card dates
   skipped); otherwise the upload date;
6. split into chunks of about 1,500 characters with a 200-character overlap that never cross a
   page boundary;
7. indexed: local e5 vectors and FTS5;
8. published to the archive folder (see below).

If the language model does not answer, the document does **not** fail: the text is still
indexed, the title comes from the file name, the date from the regular expressions, the type is
“other”, and a note asks staff to check the details.

### The archive folder

Format 1:

```
<folder>/                      the spețe files, under their own names (subfolders allowed)
<folder>/Șterse/               files deleted in the app, with their subfolder
<folder>/.arhiva/arhiva.json   {format, id, created_at, app_version, embedding_model}
<folder>/.arhiva/spete/<uuid>.json       the record: details, status, chunks (text and page)
<folder>/.arhiva/vectori/<uuid>.npy      the chunk vectors (float32, one row per chunk)
<folder>/.arhiva/vizualizare/<uuid>.pdf  the viewer copy
```

**Why no shared database.** SQLite is not safe on a network folder (SMB locking cannot be
trusted), and a corrupt database would take the whole archive with it. So the folder holds only
independent files, one set per speță, and every computer has its own SQLite database
(`DATA_DIR/app.db`), a working copy rebuilt from the folder.

- **Writing.** Each file is written to a temporary file (`.name.xxxx.part`) and then replaced
  atomically (`os.replace`). The vectors and the viewer copy are written before the record, so a
  visible record always has its data. New file names are reserved with `O_CREAT | O_EXCL`, so two
  computers cannot pick the same name.
- **Sync.** Every 60 seconds (and on demand: `POST /api/archive/sync`, the *Toate spețele* tab)
  the app lists `.arhiva/spete/` and compares each record's signature (size and `mtime_ns`) with
  the one stored locally (`documents.record_sig`). New or changed records are read, validated
  and loaded (vectors from the `.npy`, nothing recomputed); documents whose record has gone are
  deleted locally. Documents this computer is working on are skipped.
- **Processing.** Only the computer that added a file processes it. The status (`queued` →
  `processing` → `ready`/`failed`) is published to the record at every step. A record left
  `queued`/`processing` for more than 30 minutes, with no job for it on this computer, can be
  taken over with `POST /api/documents/{id}/retry` (the `can_retry` field).
- **Another embedding model.** If the vectors were computed with a different `EMBEDDING_MODEL`,
  only they are recomputed, from the chunk text; the text is not extracted again.
- **Conflicts.** Last write wins. Two simultaneous edits of the same speță keep the last save.
- **Security.** A folder received from someone else is not trusted: ids must be UUIDs,
  `file_path` must stay inside the folder (after resolving the path), and fields, chunk counts
  and vector shapes are bounded and checked. Folder choice is limited to the locations in
  `ARCHIVE_ROOTS`.
- **Compatibility.** A folder whose `format` is newer than the app knows is refused.
- **Migration from 1.0.** At the first start, if the database has documents without a
  `file_path`, the files in `DATA_DIR/files/{id}/` are copied into the default archive folder
  under their original names, with the vectors from the database. The old folder is left in
  place.

Language model settings, the API key and search history (`search_log`) stay in the local
database only.

### Searching

1. The language model turns the description of the legal situation into keywords (legal terms
   in Romanian and English), names, addresses and a date range. Type is no longer used
   (`doc_types` is always empty), so no speță can be filtered out by it.
2. The top 50 chunks by FTS5 (BM25) and the top 50 by vectors are merged with reciprocal rank
   fusion and grouped per document (best 3 chunks each).
3. The date filter is applied; if it would remove every candidate, it is dropped.
4. The top 15 candidates (8, with 2 shorter snippets each, for the local model) go to the model,
   which decides *match* (deals with the same legal problem), *maybe* or *no* for each, with a
   page (for a collection, the page of the speță that answers) and a reason (in Romanian).
5. The answer is validated: unknown ids dropped, pages clamped to the document; an invalid answer
   means “maybe” for all.
6. Matches are ordered newest first, with the maybes below. Without a model, the closest 10 are
   shown in relevance order.

## 4. Language models

Settings made in the **Setări** (Settings) tab are stored in the `settings` table (key `llm`)
and take precedence over `.env`.

| Provider | Implementation |
|---|---|
| Local | `app/llm/ollama_llm.py`: `/api/chat` with `format` (JSON schema), `num_ctx` 8192, `keep_alive` 30m |
| Online, OpenAI-compatible | `app/llm/online_llm.py`: `json_schema`, then `json_object`, then prompt-only; the working mode is remembered. OpenRouter: `:free` models only |
| Anthropic Claude | `app/llm/anthropic_llm.py`: the official `anthropic` SDK, with `output_config.format` (JSON schema) and `effort: low` |
| None | `NoLLM` in `app/llm/base.py` |

The available services are defined in `app/llm/config.py` (`ONLINE_SERVICES`). Each search can
use a different model (`POST /api/search` with `model`), listed by `GET /api/search/models`.

## 5. Security: no login, local only

The app has no password; it is designed for a single computer:

- The server listens on `127.0.0.1` only (in Docker, the port is published on `127.0.0.1` only).
- `app/guard.py` refuses any request whose `Host` header is not in `ALLOWED_HOSTS` (by default
  `127.0.0.1`, `localhost`, `::1`). This prevents DNS rebinding: a website pointing its own
  domain at 127.0.0.1 cannot read the archive.
- Requests that change anything (POST, PUT, PATCH, DELETE) are accepted only if `Origin` matches
  the app's address; `Origin: null` and `Sec-Fetch-Site: cross-site` / `same-site` are refused.
  A form or script on another website therefore cannot upload, change or delete documents.
- Reading data from another website is blocked by the browser anyway (the app sends no CORS
  headers).
- Headers: `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`,
  `X-Frame-Options: DENY` (`SAMEORIGIN` for the document viewer), a strict Content-Security-Policy
  in the page, `Cache-Control: no-store` for the API.
- The online service's API key is stored in `app.db` and never sent back to the browser. It is
  never written to the archive folder.
- The content of an archive folder is treated as untrusted data (see
  [The archive folder](#the-archive-folder)).
- The log contains document ids only, never file names (which often name clients).

Do **not** expose the app on a network (by changing `HOST` or the port mapping): without a
login, anyone on that network could reach the archive.

## 6. Configuration

Settings are read from environment variables or `.env` (see `.env.example`):

| Variable | Default | Meaning |
|---|---|---|
| `HOST` / `PORT` | `127.0.0.1` / `8000` | Where the server listens without Docker. With Docker, the image sets `HOST`; `PORT` in `.env` changes the published port |
| `ALLOWED_HOSTS` | `127.0.0.1,localhost,::1` | Names accepted in the `Host` header |
| `DATA_DIR` | `./data` | The local database: settings, search history, the copy of the index (in Docker: `/app/data`, the `date` volume) |
| `ARCHIVE_ROOTS` | `Acest calculator=DATA_DIR/arhive` | Locations where archive folders can be chosen or created: `Label=path`, separated by `;`. The first holds the default archive. In Docker: `Acest calculator=/arhive/local` and, with a NAS, `NAS=/arhive/nas` |
| `LLM_PROVIDER` | `local` | `local`, `online` or `off`; starting value only |
| `OLLAMA_URL` | `http://localhost:11434` | The Ollama server (in Docker Compose: `http://ollama:11434`, fixed) |
| `LOCAL_MODEL` | `gemma3:4b` | Any model installed in Ollama |
| `ONLINE_SERVICE` | `gemini` | One of the keys of `ONLINE_SERVICES`, or `custom` |
| `ONLINE_URL` | empty | Only for `custom`: the OpenAI-compatible address, ending in `/v1` |
| `ONLINE_API_KEY` / `ONLINE_MODEL` | empty | For the online model |
| `EMBEDDING_MODEL` | `intfloat/multilingual-e5-base` | A local sentence-transformers model |
| `OCR_LANGS` | `ron+eng` | Tesseract languages |
| `DOC_TYPES` | deed_of_sale, mortgage_deed, donation_contract, will, … | Types the model may assign; no longer shown in the interface and never used to filter searches |
| `LOG_QUERIES` | `true` | Store searches in `search_log` |

There is no limit on the number or size of uploaded files. The interface sends them in groups
of at most 20 files or 200 MB, only so that progress shows early.

All interface text is in `app/static/strings.js`; server error messages are in the Python files
under `app/`.

## 7. Running without Docker

Needs Python 3.11+, `tesseract` (with the `ron` and `eng` data) and `ghostscript` for OCR,
LibreOffice (`soffice`) for Word files, and [Ollama](https://ollama.com) for the local model.

```bash
python -m venv .venv
.venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv/bin/pip install -r requirements.txt
cp .env.example .env
ollama pull gemma3:4b
.venv/bin/python -m app.main
```

The first start downloads the embedding model (about 1.1 GB) into the Hugging Face cache.
Without LibreOffice, Word files can only be viewed as plain text; without Tesseract, scanned
pages and images fail with a clear message.

Importing a folder from outside the archive: `.venv/bin/python -m app.import_folder /path/to/folder`
(`--no-wait` only queues the files). The files are copied into the archive folder. Files already
inside the archive folder are added with `POST /api/archive/import` (the *Importă fișierele din
folder* button).

## 8. Complete isolation from the internet

With the local model, the app needs no internet after installation. To guarantee it, put both
containers on an internal network by adding to `docker-compose.yml`:

```yaml
networks:
  default:
    internal: true
```

Note: on an `internal` network, Docker no longer publishes ports to the host. You then need a
proxy on a second network (or run the app without Docker, with a local Ollama). The online model
and new model downloads stop working, by design.

## 9. Tests and evaluation

```bash
.venv/bin/python -m pytest -q                  # or: docker compose run --rm app python -m pytest -q
python -m tests.fixtures.generate              # 38 invented documents (8 in Romanian)
python -m tests.run_eval                       # imports them into ./data-eval and prints the results
python -m tests.run_eval --retrieval-only      # the same, without a language model
```

The tests use a fake embedder and a fake language model, so they run offline in a few seconds.
The OCR tests are skipped when Tesseract is not installed. `run_eval` uses the real embedding
model and the language model from the environment variables, and never touches the real
archive.

The test documents are **invented**. They are notarial deeds (contracts, wills, powers of
attorney) from before the switch to spețe; the tests and the evaluation do not contain spețe yet.
Never put real documents or spețe with personal data in `tests/`.
`tests/eval_queries.json` maps each request to the expected file names; real requests from
`search_log` can be added over time.

## 10. HTTP interface

All routes answer local requests only (section 5).

| Route | Purpose |
|---|---|
| `GET /api/health` | Status: version, number of documents and chunks, model provider, whether an archive is open |
| `GET /api/session` | Version and document types (no longer used by the interface) |
| `POST /api/documents` | Upload (multipart `files[]`; optional `on_duplicate` = `refuse` / `keep` / `replace` and `replace_id`) |
| `GET /api/documents` | Paginated list (`status`, `doc_type`, `page`, `page_size`, `sort`, `order`) |
| `GET /api/documents/{id}` | One document |
| `PATCH /api/documents/{id}` | Edit `title`, `document_date` (and `doc_type`, unused by the interface) |
| `DELETE /api/documents/{id}` | Delete: the file moves to `Șterse/`, the record and derived data are removed |
| `POST /api/documents/{id}/retry` | Reprocess a failed document, or one another computer left unfinished (`can_retry`) |
| `GET /api/archive` | The open archive: location, number of documents, current error, locations |
| `GET /api/archive/browse` | A folder's content (`root`, `path`): subfolders, and whether they are archives |
| `POST /api/archive/folders` | Create a folder (`root`, `path`, `name`) |
| `POST /api/archive/open` | Open a folder as the archive (`root`, `path`); 409 when switching to another archive while this computer is still processing files |
| `POST /api/archive/sync` | Sync now; answers with `added`, `updated`, `removed` |
| `POST /api/archive/import` | Add the archive folder's files that are not in the archive yet |
| `POST /api/search` | Search: `query`, optional `model: {provider, model}` |
| `GET /api/search/models` | The models available for search |
| `GET`/`PUT /api/settings` | Language model settings |
| `POST /api/settings/test` | Test the settings (one small request with a Romanian date) |
| `POST /api/settings/models` | List an online service's models |
| `POST`/`GET /api/settings/local/pull` | Download a local model and follow its progress |
| `GET /files/{id}/view` | `view.pdf` (viewing) |
| `GET /files/{id}/original` | The original file |

## 11. Releasing a new version

1. Update `__version__` in `app/__init__.py` and add a section to `CHANGELOG.md`.
2. Run the tests.
3. Create and push a Git tag: `git tag v1.2.0 && git push origin v1.2.0`. For a test release:
   `v1.2.0-rc.1`.

The `.github/workflows/release.yml` workflow does the rest:

- publishes the app image to `ghcr.io/lukaaa777/speta_find:<version>` (and `latest`, for final
  versions only);
- builds `ArhivaNotariala-Setup.exe` on Windows (`installer/prepare.py` gathers the files, with
  a `docker-compose.yml` that pulls the image instead of building it; Inno Setup compiles
  `installer/ArhivaNotariala.iss`) and tests it: install, update and uninstall without Docker
  (`/NODOCKER=1`), checking that the spețe and `.env` survive;
- creates the GitHub release, with the notes from `CHANGELOG.md` and the installer attached.
  `-rc` versions are marked *pre-release*, so the `releases/latest` link skips them.

Any change to the installer's files makes the same workflow build and test the installer,
without publishing anything.

The image package on GitHub must be **public** (a one-time setting: *Packages → speta_find →
Package settings → Change visibility*), or customers' computers cannot pull the image.

The installer is not digitally signed, so Windows shows the SmartScreen warning on its first
run. Signing needs a code-signing certificate, used in the release workflow.

Customers who installed with the installer update by running the new
`ArhivaNotariala-Setup.exe`; the others unzip the new version over the old one and run
`actualizeaza` (update); see the [Installation guide](INSTALLATION.md#9-updating-to-a-new-version).

## 12. Known limits

- **Local model speed.** Measured on an Intel i7-1265U laptop, 16 GB of RAM, no dedicated
  graphics card, with `gemma3:4b` and Ollama on the integrated graphics (Vulkan): about 25 s per
  document and 25–75 s per search. On the CPU alone it is several times slower. With an NVIDIA
  card or an online model: a few seconds.
- **Small local model, small mistakes.** `gemma3:4b` filled in the title and date correctly for
  all 8 Romanian test deeds and 6 invented spețe (with one small grammar slip in a title); its search reasons can occasionally contain small mistakes.
  `gemma3:12b` is more accurate if memory allows.
- The local model checks only the top 8 candidates (online: 15), so a speță ranked 9–15 by
  retrieval is not shown.
- **Collections.** Results are per file: a collection appears once, at the page of the speță
  that fits best, even when several of its spețe are relevant. A collection has one title and
  one date, which is used for ordering.
- `#page=N` works in the PDF viewers of Chrome, Edge and Firefox; Safari may ignore it.
- Vector search is exhaustive, in NumPy: fine up to about 50,000 chunks (roughly 5,000
  files). Beyond that, move to sqlite-vec or pgvector.
- Numeric dates such as 03/04/2024 are read day-first (3 April).
- **Archive folder.** Files renamed or moved outside the app are not tracked (the speță stays,
  but its original no longer opens), and files put into the folder outside the app are added
  only with *Importă fișierele din folder*. Changes from other computers arrive within a minute.
  Two copies of the same folder changed separately are not merged.
- **NAS.** Tested with two Docker instances on the same (locally mounted) folder, not yet on a
  real NAS over SMB. If the NAS cannot be reached at start-up, the container does not start
  (Docker cannot mount the volume).
- **The Windows installer** is built and tested automatically (without Docker), but installing
  Docker Desktop and the first start depend on the computer (virtualization, WSL) and have not
  yet been checked on a real Windows computer. It is not digitally signed. The published image
  is `linux/amd64` only (Intel/AMD computers).
- Tested on Linux x86-64. The Docker image should also build on Windows (WSL 2) and on Apple
  Silicon Macs, but this has not been verified yet.
