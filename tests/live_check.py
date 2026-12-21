"""Check the online services for real, before a release and once a week (GitHub Actions).

    GEMINI_API_KEY=... python -m tests.live_check [--pdf speta.pdf] [--service gemini]

For every service with a key in the environment (GEMINI_API_KEY, MISTRAL_API_KEY,
ANTHROPIC_API_KEY, OPENAI_API_KEY, DEEPSEEK_API_KEY, XAI_API_KEY) it does what the app does
when staff save the key: lists the service's models, keeps the fast ones (the patterns in
app/llm/config.py), picks one, then reads the details of one speță with it. A service whose
fast models no longer match the patterns (renamed) fails here before staff see it.

Exit code: 0 all checked services work, 1 one failed, 2 no key was given.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import time
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).parent
SAMPLE = HERE / "fixtures" / "docs" / "01_levering_kerkstraat12_2024.pdf"


def check(service: str, key: str, pdf: Path, expected_date: str | None) -> bool:
    from app.ingest.extract import extract_pages
    from app.ingest.metadata import extract_metadata
    from app.llm import LLMError, set_llm
    from app.llm.base import make_llm
    from app.llm.config import ONLINE_SERVICES, LLMConfig
    from app.llm.pick import candidates, list_ids, pick_model

    label = ONLINE_SERVICES[service]["label"]
    config = LLMConfig("online", "", "", service, key, "")
    print(f"\n== {label}")
    start = time.monotonic()
    try:
        ids = list_ids(config)
        fast = candidates(service, ids)
        print(f"   models offered: {len(ids)} · fast: {', '.join(fast[:5]) or 'NONE'}")
        if not fast:
            print("   FAIL: no model matches the fast patterns: the service may have renamed its models.")
            print(f"   offered: {', '.join(sorted(ids))}")
            return False
        model = pick_model(config)
        print(f"   picked: {model}" + ("" if model == fast[0] else f" (the first, {fast[0]}, did not answer)"))
        set_llm(make_llm(replace(config, online_model=model)))
        meta = extract_metadata(extract_pages(pdf), pdf.name, "2000-01-01T00:00:00")
    except LLMError as exc:
        print(f"   FAIL: {exc}")
        return False
    finally:
        set_llm(None)
    print(f"   read {pdf.name}: title «{meta.title}» · date {meta.document_date} ({meta.date_source}) · {time.monotonic() - start:.1f} s")
    if meta.warning:
        print(f"   FAIL: {meta.warning}")
        return False
    if meta.date_source != "llm" or (expected_date and meta.document_date != expected_date):
        print(f"   FAIL: the model did not give the right date (expected {expected_date or 'one'}).")
        return False
    print("   OK")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--service", action="append", help="only this service (can be repeated)")
    parser.add_argument("--pdf", type=Path, default=SAMPLE, help="the speță to read (default: a test document)")
    parser.add_argument("--date", help="the date the speță should get, YYYY-MM-DD (known for the default document)")
    args = parser.parse_args()

    os.environ["DATA_DIR"] = tempfile.mkdtemp(prefix="live-check-")  # never the real archive
    from app.llm.config import ONLINE_SERVICES

    expected = args.date
    if args.pdf == SAMPLE:
        if not SAMPLE.exists():
            from tests.fixtures.generate import generate

            generate(SAMPLE.parent)
        expected = expected or json.loads((SAMPLE.parent / "manifest.json").read_text())[SAMPLE.name]["document_date"]

    keys = {s: os.environ.get(f"{s.upper()}_API_KEY", "").strip() for s in args.service or ONLINE_SERVICES}
    unknown = [s for s in keys if s not in ONLINE_SERVICES]
    if unknown:
        parser.error(f"unknown service {', '.join(unknown)}; known: {', '.join(ONLINE_SERVICES)}")
    keyed = {s: k for s, k in keys.items() if k}
    if not keyed:
        print("No key given: set GEMINI_API_KEY, MISTRAL_API_KEY, ... (see --help).")
        return 2
    print(f"Skipped (no key): {', '.join(s for s in keys if s not in keyed) or 'none'}")
    failed = [s for s, k in keyed.items() if not check(s, k, args.pdf, expected)]
    print(f"\n{'FAILED: ' + ', '.join(failed) if failed else 'All checked services work.'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent))
    sys.exit(main())
