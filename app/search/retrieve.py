"""Steps 2-4: FTS5 keyword search, vector search, rank fusion, filters."""

from __future__ import annotations

import json
import re
import sqlite3
from dataclasses import dataclass, field

from ..embeddings import ModelUnavailable, get_embedder, get_index
from .parse import ParsedQuery

PER_LIST = 50
RRF_K = 60
CHUNKS_PER_DOC = 3
MAX_CANDIDATES = 15


@dataclass
class Snippet:
    chunk_id: int
    page: int
    text: str
    score: float


@dataclass
class Candidate:
    document_id: str
    title: str
    doc_type: str | None
    document_date: str | None
    parties: list[str]
    page_count: int
    score: float
    snippets: list[Snippet] = field(default_factory=list)

    @property
    def best_page(self) -> int:
        return self.snippets[0].page if self.snippets else 1


_TOKEN_RE = re.compile(r"\w+", re.UNICODE)


def _fts_term(term: str, is_name: bool = False) -> str | None:
    tokens = [t.lower() for t in _TOKEN_RE.findall(term)]
    if is_name:
        tokens = [t for t in tokens if len(t) > 1]  # drop initials: "J. Jansen" -> "jansen"
    if not tokens:
        return None
    if len(tokens) == 1:
        tok = tokens[0]
        # Prefix match helps Dutch compounds and inflections ("koopakte" -> "koopakten").
        return f'"{tok}"*' if len(tok) >= 4 and not tok.isdigit() else f'"{tok}"'
    return '"' + " ".join(tokens) + '"'


def build_fts_query(parsed: ParsedQuery) -> str:
    terms: list[str] = []
    for kw in parsed.keywords:
        # Keywords are matched word by word; a multi-word keyword phrase is too strict.
        for tok in _TOKEN_RE.findall(kw):
            terms.append(_fts_term(tok))
    for name in parsed.names:
        terms.append(_fts_term(name, is_name=True))
    for addr in parsed.addresses:
        terms.append(_fts_term(addr))
    unique = list(dict.fromkeys(t for t in terms if t))
    return " OR ".join(unique)


def keyword_search(conn: sqlite3.Connection, fts_query: str, limit: int = PER_LIST) -> list[int]:
    if not fts_query:
        return []
    rows = conn.execute(
        "SELECT c.id FROM chunks_fts f"
        " JOIN chunks c ON c.id = f.rowid"
        " JOIN documents d ON d.id = c.document_id AND d.status = 'ready'"
        " WHERE chunks_fts MATCH ? ORDER BY bm25(chunks_fts) LIMIT ?",
        (fts_query, limit),
    ).fetchall()
    return [r[0] for r in rows]


def vector_search(text: str, limit: int = PER_LIST) -> list[int]:
    index = get_index()
    index.sync()
    if len(index) == 0:
        return []
    try:
        vec = get_embedder().embed_query(text)
    except ModelUnavailable:
        return []  # keyword search still answers while the model cannot be fetched
    return [cid for cid, _ in index.search(vec, limit)]


def rrf(*ranked_lists: list[int], k: int = RRF_K) -> dict[int, float]:
    scores: dict[int, float] = {}
    for ranked in ranked_lists:
        for rank, chunk_id in enumerate(ranked, start=1):
            scores[chunk_id] = scores.get(chunk_id, 0.0) + 1.0 / (k + rank)
    return scores


def _passes(c: Candidate, parsed: ParsedQuery) -> bool:
    if parsed.doc_types and c.doc_type not in parsed.doc_types:
        return False
    if c.document_date:
        if parsed.date_from and c.document_date < parsed.date_from:
            return False
        if parsed.date_to and c.document_date > parsed.date_to:
            return False
    return True


def retrieve(conn: sqlite3.Connection, parsed: ParsedQuery) -> tuple[list[Candidate], dict]:
    """Return up to 15 candidate documents plus some diagnostics."""
    fts_query = build_fts_query(parsed)
    kw_ids = keyword_search(conn, fts_query)
    vec_ids = vector_search(parsed.rewritten_query)
    scores = rrf(kw_ids, vec_ids)
    info = {"fts_query": fts_query, "keyword_hits": len(kw_ids), "vector_hits": len(vec_ids)}
    if not scores:
        return [], info

    ids = list(scores)
    placeholders = ",".join("?" * len(ids))
    rows = conn.execute(
        "SELECT c.id, c.document_id, c.page, c.text, d.title, d.doc_type, d.document_date,"
        " d.parties, d.page_count FROM chunks c JOIN documents d ON d.id = c.document_id"
        f" WHERE c.id IN ({placeholders}) AND d.status = 'ready'",
        ids,
    ).fetchall()

    docs: dict[str, Candidate] = {}
    for r in rows:
        snippet = Snippet(chunk_id=r["id"], page=r["page"], text=r["text"], score=scores[r["id"]])
        cand = docs.get(r["document_id"])
        if cand is None:
            try:
                parties = json.loads(r["parties"]) if r["parties"] else []
            except json.JSONDecodeError:
                parties = []
            cand = Candidate(
                document_id=r["document_id"],
                title=r["title"] or "",
                doc_type=r["doc_type"],
                document_date=r["document_date"],
                parties=parties,
                page_count=r["page_count"] or 1,
                score=0.0,
            )
            docs[r["document_id"]] = cand
        cand.snippets.append(snippet)

    for cand in docs.values():
        cand.snippets.sort(key=lambda s: s.score, reverse=True)
        cand.snippets = cand.snippets[:CHUNKS_PER_DOC]
        cand.score = cand.snippets[0].score

    ranked = sorted(docs.values(), key=lambda c: c.score, reverse=True)
    filtered = [c for c in ranked if _passes(c, parsed)]
    if parsed.doc_types or parsed.date_from or parsed.date_to:
        info["filters_applied"] = True
        if not filtered:
            # The parse step may have guessed a filter the documents don't carry;
            # better to let the judge look at unfiltered candidates than show nothing.
            info["filters_dropped"] = True
            filtered = ranked
    return filtered[:MAX_CANDIDATES], info
