"""Print hit rates for the eval set.

    python -m tests.run_eval [--data-dir ./data-eval] [--retrieval-only]

Imports the fixture documents into a separate data folder (never the real archive),
then reports:
  - document dates extracted correctly (target: 83%, i.e. 25 of 30 in the spec)
  - eval requests with the right document among the matches (target: 85%, 17 of 20)
  - retrieval recall: the right document among the 15 retrieved candidates
  - search time per request

The model comes from the environment / .env (LLM_PROVIDER=local|online|off, OLLAMA_URL,
LOCAL_MODEL, ONLINE_SERVICE, ONLINE_API_KEY; the online model is picked as in the app); choices saved in the app's Settings tab do not apply here.
--retrieval-only skips the model entirely (raw keywords + vector search) and reports
recall only.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data-dir", default="./data-eval", help="separate data folder for the eval (default ./data-eval)")
    parser.add_argument("--fixtures", default=str(HERE / "fixtures" / "docs"))
    parser.add_argument("--queries", default=str(HERE / "eval_queries.json"))
    parser.add_argument("--retrieval-only", action="store_true", help="no LLM calls: measure retrieval recall only")
    args = parser.parse_args()

    os.environ["DATA_DIR"] = args.data_dir
    os.environ.setdefault("OCR_LANGS", "ron+nld+eng")  # the fixtures are Romanian, Dutch and English
    os.environ["LOG_QUERIES"] = "true"  # the candidates of each search are read back from search_log
    fixtures = Path(args.fixtures)
    if not (fixtures / "manifest.json").exists():
        from tests.fixtures.generate import generate

        generate(fixtures)

    from app import import_folder
    from app.db import get_conn
    from app.config import get_settings
    from app.llm.config import load_llm_config
    from app.search.parse import fallback_parse
    from app.search.pipeline import run_search
    from app.search.retrieve import retrieve

    if args.retrieval_only:
        from app.llm import set_llm
        from app.llm.base import NoLLM

        set_llm(NoLLM())

    settings = get_settings()
    from app.db import init_db

    init_db()
    llm = load_llm_config()
    if llm.provider == "online" and not args.retrieval_only:  # as the app does (app/llm/pick.py)
        from app.llm import make_llm, set_llm
        from app.llm.pick import pick_model

        llm.online_model = pick_model(llm)
        set_llm(make_llm(llm))
    label = {"local": f"local / {llm.local_model}", "online": f"online / {llm.online_service} / {llm.online_model}"}
    print(f"Data folder: {settings.data_dir}  Model: {'none' if args.retrieval_only else label.get(llm.provider, 'off')}")
    import_folder.main([str(fixtures)])

    manifest = json.loads((fixtures / "manifest.json").read_text(encoding="utf-8"))
    with get_conn() as conn:
        rows = conn.execute("SELECT id, original_filename, status, document_date, date_source, doc_type FROM documents").fetchall()
    by_name = {r["original_filename"]: r for r in rows}
    id_to_name = {r["id"]: r["original_filename"] for r in rows}

    # Dates
    print("\nDocument dates")
    right = 0
    for name, expected in manifest.items():
        row = by_name.get(name)
        got = row["document_date"] if row else None
        ok = got == expected["document_date"]
        right += ok
        if not ok:
            src = row["date_source"] if row else "-"
            print(f"  WRONG {name}: got {got} ({src}), expected {expected['document_date']}")
    ready = sum(1 for r in rows if r["status"] == "ready" and r["original_filename"] in manifest)
    date_target = math.ceil(0.83 * len(manifest))
    print(f"  ready: {ready}/{len(manifest)}   dates right: {right}/{len(manifest)} (target {date_target})")

    # Searches
    queries = json.loads(Path(args.queries).read_text(encoding="utf-8"))
    print("\nSearches")
    hits = recall = 0
    times = []
    for q in queries:
        expected = set(q["expected"])
        if args.retrieval_only:
            with get_conn() as conn:
                cands, _ = retrieve(conn, fallback_parse(q["query"]))
            in_cands = any(id_to_name.get(c.document_id) in expected for c in cands)
            recall += in_cands
            mark = "ok " if in_cands else "MISS"
            rank = next((i + 1 for i, c in enumerate(cands) if id_to_name.get(c.document_id) in expected), None)
            print(f"  {mark} {q['query']!r}  (candidate rank {rank})")
            continue
        started = time.perf_counter()
        result = run_search(q["query"])
        times.append(time.perf_counter() - started)
        with get_conn() as conn:
            logged = conn.execute("SELECT result_ids FROM search_log ORDER BY id DESC LIMIT 1").fetchone()
        cand_ids = json.loads(logged["result_ids"])["candidates"]
        in_cands = any(id_to_name.get(c) in expected for c in cand_ids)
        recall += in_cands
        matches = [id_to_name.get(r["document_id"]) for r in result["results"]]
        hit = bool(expected & set(matches))
        hits += hit
        dates = [r["document_date"] or "" for r in result["results"]]
        ordered = dates == sorted(dates, reverse=True)
        print(f"  {'ok ' if hit else 'MISS'} {q['query']!r}: {len(matches)} match(es) in {times[-1]:.1f} s{'' if ordered else ' NOT NEWEST FIRST'}"
              f"{'' if hit else f' -> got {matches[:3]}'}{'' if in_cands else ' (not retrieved)'}")

    print("\nSummary")
    print(f"  ready:              {ready}/{len(manifest)}")
    print(f"  dates right:        {right}/{len(manifest)} (target {date_target})")
    print(f"  retrieval recall:   {recall}/{len(queries)} (right document among the 15 candidates)")
    if not args.retrieval_only:
        print(f"  right doc matched:  {hits}/{len(queries)} (target {math.ceil(0.85 * len(queries))})")
        print(f"  search time:        median {statistics.median(times):.1f} s, max {max(times):.1f} s")
    return 0


if __name__ == "__main__":
    sys.path.insert(0, str(HERE.parent))
    sys.exit(main())
