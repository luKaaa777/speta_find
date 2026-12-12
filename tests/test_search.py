from __future__ import annotations

from pathlib import Path

from app.db import get_conn, init_db
from app.llm import set_llm
from app.search.judge import check_answer
from app.search.parse import ParsedQuery, fallback_parse
from app.search.retrieve import Candidate, Snippet, build_fts_query, keyword_search, rrf
from tests.conftest import FailingLLM, upload, wait_done
from tests.fixtures.generate import text_pdf


def cand(doc_id: str, pages: int = 3, date: str | None = "2020-01-01") -> Candidate:
    return Candidate(doc_id, f"title {doc_id}", "will", date, [], pages, 0.1, [Snippet(1, 2, "text", 0.1)])


def test_fts_query_quotes_and_survives_hostile_input(settings):
    parsed = ParsedQuery(
        rewritten_query="x",
        keywords=['koopakte', 'AND', 'NEAR(', '"quoted"', "leve-ring", "*"],
        names=["J. Jansen", "de Vries", 'O"Brien'],
        addresses=["Kerkstraat 12"],
    )
    q = build_fts_query(parsed)
    assert '"koopakte"*' in q
    assert '"jansen"*' in q  # initials dropped
    assert '"de vries"' in q
    assert '"kerkstraat 12"' in q
    init_db()
    with get_conn() as conn:
        keyword_search(conn, q)  # must not raise an FTS5 syntax error
        keyword_search(conn, build_fts_query(fallback_parse('") OR * NEAR AND -- ;')))


def test_rrf():
    scores = rrf([1, 2, 3], [3, 4])
    assert scores[3] > scores[1] > scores[2]
    assert abs(scores[1] - 1 / 61) < 1e-12
    assert abs(scores[3] - (1 / 63 + 1 / 61)) < 1e-12


def test_check_answer_drops_unknown_ids_clamps_pages_caps_reasons():
    cands = [cand("a", pages=3), cand("b", pages=1)]
    raw = {"results": [
        {"id": "D1", "verdict": "match", "page": 99, "reason": " ".join(["word"] * 40)},
        {"id": "D7", "verdict": "match", "page": 1, "reason": "not sent"},
        {"id": "D2", "verdict": "maybe", "page": 0, "reason": "ok"},
        {"id": "D1", "verdict": "no", "page": 1, "reason": "duplicate id ignored"},
    ]}
    verdicts, ok = check_answer(raw, ["D1", "D2"], cands)
    assert ok
    assert [(v.candidate.document_id, v.verdict, v.page) for v in verdicts] == [("a", "match", 3), ("b", "maybe", 1)]
    assert len(verdicts[0].reason.split()) == 20


def test_check_answer_empty_list_means_nothing_matches():
    assert check_answer({"results": []}, ["D1", "D2"], [cand("a"), cand("b")]) == ([], True)


def test_check_answer_malformed_means_all_maybe_in_order():
    cands = [cand("a"), cand("b")]
    for raw in (None, [], {"results": "x"}, {"results": [{"id": "D9"}]}):
        verdicts, ok = check_answer(raw, ["D1", "D2"], cands)
        assert not ok
        assert [(v.candidate.document_id, v.verdict, v.page) for v in verdicts] == [("a", "maybe", 2), ("b", "maybe", 2)]


def _add(client, tmp_path: Path, name: str, pages: list[str]) -> str:
    path = tmp_path / name
    text_pdf(pages, path)
    [res] = upload(client, path)
    assert wait_done(client, res["id"])["status"] == "ready"
    return res["id"]


def test_matches_newest_first_with_page(client, tmp_path):
    old = _add(client, tmp_path, "old.pdf", ["Inleiding van dit document, eerste pagina", "Testament van Meijer, gedateerd 29 februari 2016"])
    new = _add(client, tmp_path, "new.pdf", ["Testament van Meijer, 1 december 2022"])
    _add(client, tmp_path, "other.pdf", ["Brief over een parkeervergunning, 3 mei 2025"])
    data = client.post("/api/search", json={"query": "testament Meijer"}).json()
    ids = [r["document_id"] for r in data["results"]]
    assert ids == [new, old]
    assert data["results"][1]["page"] == 2
    assert data["results"][1]["view_url"] == f"/files/{old}/view#page=2"
    assert data["results"][0]["reason"]
    assert isinstance(data["took_ms"], int)
    with get_conn() as conn:
        assert conn.execute("SELECT COUNT(*) FROM search_log").fetchone()[0] == 1


def test_search_log_can_be_switched_off(client, tmp_path, settings):
    settings.log_queries = False
    _add(client, tmp_path, "a.pdf", ["Testament van de heer Kees Meijer"])
    client.post("/api/search", json={"query": "Meijer"})
    with get_conn() as conn:
        assert conn.execute("SELECT COUNT(*) FROM search_log").fetchone()[0] == 0


def test_search_works_when_llm_is_down(client, tmp_path):
    doc = _add(client, tmp_path, "a.pdf", ["Hypotheekakte Kerkstraat 12 Utrecht"])
    set_llm(FailingLLM())
    data = client.post("/api/search", json={"query": "hypotheek voor de Kerkstraat"}).json()
    assert data["notice"] == "not_judged"
    assert data["results"] == []
    assert [r["document_id"] for r in data["possibly_related"]] == [doc]


def test_unjudged_results_keep_relevance_order(client, tmp_path):
    # Newer but weaker match must not jump ahead of the best one without a judge.
    best = _add(client, tmp_path, "old.pdf", ["Testament van mevrouw Wilhelmina de Vries, gedateerd 3 maart 2015"])
    _add(client, tmp_path, "new.pdf", ["Leveringsakte appartement Oudegracht, gedateerd 5 oktober 2026, de Vries"])
    set_llm(FailingLLM())
    data = client.post("/api/search", json={"query": "testament Wilhelmina de Vries"}).json()
    assert data["notice"] == "not_judged"
    assert data["possibly_related"][0]["document_id"] == best


def test_empty_archive_and_empty_query(client):
    data = client.post("/api/search", json={"query": "anything"}).json()
    assert data["results"] == [] and data["notice"] == "no_candidates"
    r = client.post("/api/search", json={"query": "   "})
    assert r.status_code == 400 and r.json()["error"]["code"] == "empty_query"


def test_doc_type_filter_and_fallback(client, tmp_path):
    from app.search import retrieve as retrieve_mod

    will = _add(client, tmp_path, "w.pdf", ["Testament van de heer Jeroen Smit"])
    client.patch(f"/api/documents/{will}", json={"doc_type": "will"})
    deed = _add(client, tmp_path, "d.pdf", ["Koopakte van de heer Jeroen Smit"])
    with get_conn() as conn:
        cands, info = retrieve_mod.retrieve(conn, ParsedQuery("smit", keywords=["smit"], doc_types=["will"]))
        assert [c.document_id for c in cands] == [will]
        cands, info = retrieve_mod.retrieve(conn, ParsedQuery("smit", keywords=["smit"], doc_types=["id_copy"]))
        assert info.get("filters_dropped") and {c.document_id for c in cands} == {will, deed}
