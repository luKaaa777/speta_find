"""Runs the search steps, orders the matches, logs the query."""

from __future__ import annotations

import json
import threading
import time

from ..config import get_settings
from ..db import get_conn, now_iso
from ..llm import get_llm
from .judge import Verdict, judge
from .parse import parse_query
from .retrieve import retrieve

NEAR_MISSES = 5
# Without the judge nothing is filtered, so show more, in retrieval (relevance) order.
UNJUDGED_SHOWN = 10


def _newest_first(verdicts: list[Verdict]) -> list[Verdict]:
    # Stable sort: dated documents newest first, undated last (in retrieval order).
    dated = sorted(
        (v for v in verdicts if v.candidate.document_date),
        key=lambda v: v.candidate.document_date,
        reverse=True,
    )
    undated = [v for v in verdicts if not v.candidate.document_date]
    return dated + undated


def _result(v: Verdict) -> dict:
    c = v.candidate
    return {
        "document_id": c.document_id,
        "title": c.title,
        "doc_type": c.doc_type,
        "document_date": c.document_date,
        "verdict": v.verdict,
        "reason": v.reason,
        "page": v.page,
        "view_url": f"/files/{c.document_id}/view#page={v.page}",
    }


def model_label(llm) -> str:
    if llm.provider == "off":
        return "none"
    return f"{llm.provider}:{llm.model}"


_running = 0
_running_lock = threading.Lock()


def searches_running() -> int:
    """Searches in progress: background work for the model waits while staff do."""
    return _running


def run_search(query: str, llm=None) -> dict:
    """llm: the model chosen for this search (None: the one saved in Settings)."""
    global _running
    with _running_lock:
        _running += 1
    try:
        return _run_search(query, llm)
    finally:
        with _running_lock:
            _running -= 1


def _run_search(query: str, llm=None) -> dict:
    started = time.perf_counter()
    llm = llm or get_llm()
    parsed = parse_query(query, llm)
    with get_conn() as conn:
        candidates, info = retrieve(conn, parsed)
    verdicts, judged = judge(query, candidates, llm)

    matches = _newest_first([v for v in verdicts if v.verdict == "match"])
    if judged:
        maybes = _newest_first([v for v in verdicts if v.verdict == "maybe"])
        if not matches:
            maybes = maybes[:NEAR_MISSES]
    else:
        # A date order says nothing about relevance when no model has looked.
        maybes = [v for v in verdicts if v.verdict == "maybe"][:UNJUDGED_SHOWN]

    notice = None
    if not candidates:
        notice = "no_candidates"
    elif not judged:
        notice = "llm_off" if llm.provider == "off" else "not_judged"

    took_ms = int((time.perf_counter() - started) * 1000)
    response = {
        "results": [_result(v) for v in matches],
        "possibly_related": [_result(v) for v in maybes],
        "took_ms": took_ms,
        "notice": notice,
        "model": {"provider": llm.provider, "model": llm.model},
    }

    if get_settings().log_queries:
        with get_conn() as conn:
            conn.execute(
                "INSERT INTO search_log (query, parsed, result_ids, duration_ms, created_at)"
                " VALUES (?, ?, ?, ?, ?)",
                (
                    query,
                    json.dumps({**parsed.to_dict(), **info, "model": model_label(llm)}, ensure_ascii=False),
                    json.dumps(
                        {
                            "matches": [v.candidate.document_id for v in matches],
                            "maybe": [v.candidate.document_id for v in maybes],
                            "candidates": [c.document_id for c in candidates],
                        }
                    ),
                    took_ms,
                    now_iso(),
                ),
            )
    return response
