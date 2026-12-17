"""Reads .env (and the process environment) into one settings object."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

# local: a model on this computer (Ollama), nothing leaves the machine.
# online: an OpenAI-compatible service (free tiers: Gemini, Groq, OpenRouter, Mistral).
# off: no language model; search still works on keywords and meaning.
PROVIDERS = ("local", "online", "off")
PROVIDER_ALIASES = {"ollama": "local", "none": "off", "": "local"}
DEFAULT_LOCAL_MODEL = "gemma3:4b"

DEFAULT_DOC_TYPES = (
    "deed_of_sale,mortgage_deed,donation_contract,will,inheritance_certificate,"
    "marriage_agreement,power_of_attorney,articles_of_association,declaration,"
    "correspondence,id_copy,other"
)


def _bool(value: str | None, default: bool) -> bool:
    if value is None or value.strip() == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _roots(value: str | None, data_dir: Path) -> list[tuple[str, Path]]:
    """ARCHIVE_ROOTS: "Label=/path;Other label=/other/path". The archive folder chooser can
    only open folders inside these. Default: a folder "arhive" next to the database."""
    roots: list[tuple[str, Path]] = []
    for part in (value or "").replace("\n", ";").split(";"):
        if not part.strip():
            continue
        label, sep, path = part.partition("=")
        if not sep:
            label, path = Path(part.strip()).name or part.strip(), part
        roots.append((label.strip(), Path(path.strip()).expanduser().resolve()))
    return roots or [("Acest calculator", (data_dir / "arhive").resolve())]


def _int(value: str | None, default: int) -> int:
    if value is None or value.strip() == "":
        return default
    return int(value)


@dataclass
class Settings:
    host: str = "127.0.0.1"
    port: int = 8000
    data_dir: Path = Path("./data")
    # Starting values for the language model; the Settings tab overrides them.
    llm_provider: str = "local"
    local_model: str = DEFAULT_LOCAL_MODEL
    ollama_url: str = "http://localhost:11434"
    online_service: str = "gemini"
    online_url: str = ""
    online_api_key: str = ""
    online_model: str = ""
    embedding_model: str = "intfloat/multilingual-e5-base"
    # Where the embedding model's files are kept. None: a folder "modele" next to the database.
    models_path: Path | None = None
    ocr_langs: str = "ron+eng"
    doc_types: list[str] = field(default_factory=lambda: DEFAULT_DOC_TYPES.split(","))
    log_queries: bool = True
    # Host names the browser may use to reach the app. There is no login, so requests
    # addressed to any other name (DNS rebinding from a web page) are refused.
    allowed_hosts: list[str] = field(default_factory=lambda: ["127.0.0.1", "localhost", "::1"])
    # Where archive folders may be opened: (label shown in the app, folder). Empty: a folder
    # "arhive" next to the database. The archive itself (files, records, viewer copies) lives
    # in the chosen folder; data_dir keeps only this computer's index copy and settings.
    archive_roots: list[tuple[str, Path]] = field(default_factory=list)
    # The desktop program (no Docker): network locations can be added from the folder
    # chooser, and mapped network drives appear in it by themselves.
    desktop: bool = False
    # The archive opened on the very first start. None: "Arhiva Notarială" in the first location.
    default_archive: Path | None = None

    def roots(self) -> list[tuple[str, Path]]:
        return self.archive_roots or [("Acest calculator", (self.data_dir / "arhive").resolve())]

    @property
    def models_dir(self) -> Path:
        return self.models_path or self.data_dir / "modele"

    @property
    def db_path(self) -> Path:
        return self.data_dir / "app.db"

    @property
    def legacy_files_dir(self) -> Path:
        """Where versions before shared archive folders kept the files."""
        return self.data_dir / "files"


def load_settings() -> Settings:
    load_dotenv(override=False)
    env = os.environ
    provider = env.get("LLM_PROVIDER", "local").strip().lower()
    provider = PROVIDER_ALIASES.get(provider, provider)
    if provider not in PROVIDERS:
        raise SystemExit(f"LLM_PROVIDER must be one of {', '.join(PROVIDERS)}; got {provider!r}")
    doc_types = [
        t.strip() for t in env.get("DOC_TYPES", DEFAULT_DOC_TYPES).split(",") if t.strip()
    ]
    if "other" not in doc_types:
        doc_types.append("other")
    return Settings(
        host=env.get("HOST", "127.0.0.1"),
        port=_int(env.get("PORT"), 8000),
        data_dir=(data_dir := Path(env.get("DATA_DIR", "./data")).resolve()),
        llm_provider=provider,
        local_model=env.get("LOCAL_MODEL", "").strip() or DEFAULT_LOCAL_MODEL,
        ollama_url=env.get("OLLAMA_URL", "http://localhost:11434").strip().rstrip("/"),
        online_service=env.get("ONLINE_SERVICE", "gemini").strip().lower() or "gemini",
        online_url=env.get("ONLINE_URL", "").strip().rstrip("/"),
        online_api_key=env.get("ONLINE_API_KEY", "").strip(),
        online_model=env.get("ONLINE_MODEL", "").strip(),
        embedding_model=env.get("EMBEDDING_MODEL", "intfloat/multilingual-e5-base"),
        models_path=Path(env["MODELS_DIR"]).resolve() if env.get("MODELS_DIR") else None,
        ocr_langs=env.get("OCR_LANGS", "ron+eng"),
        doc_types=doc_types,
        log_queries=_bool(env.get("LOG_QUERIES"), True),
        allowed_hosts=[
            h.strip().strip("[]").lower()
            for h in env.get("ALLOWED_HOSTS", "127.0.0.1,localhost,::1").split(",")
            if h.strip()
        ],
        archive_roots=_roots(env.get("ARCHIVE_ROOTS"), data_dir),
        desktop=_bool(env.get("DESKTOP"), False),
        default_archive=Path(env["DEFAULT_ARCHIVE"]).expanduser() if env.get("DEFAULT_ARCHIVE") else None,
    )


_settings: Settings | None = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = load_settings()
    return _settings


def set_settings(settings: Settings) -> None:
    """Used by tests to swap in a temporary configuration."""
    global _settings
    _settings = settings
