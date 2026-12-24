"""The search box of the documents list, and reading a document's details again."""

from __future__ import annotations

import json
from pathlib import Path

from app import archive
from app.ingest.chunk import split_text
from app.ingest.worker import _join_overlapping, stored_text
from app.llm import set_llm
from app.llm.base import NoLLM
from tests.conftest import FailingLLM, FakeLLM, upload, wait_done
from tests.fixtures.generate import text_pdf


def make_pdf(tmp_path: Path, pages: list[str], name: str) -> Path:
    path = tmp_path / name
    text_pdf(pages, path)
    return path


class BetterLLM(FakeLLM):
    """Answers as a better model would: another title, a type and parties."""

    def complete_json(self, system, user, schema):
        answer = super().complete_json(system, user, schema)
        if "doc_type" in schema["properties"]:
            answer.update(title="Testament Ion Popa", doc_type="will", parties=["Ion Popa"])
        return answer


def titles(client, **params) -> set[str]:
    r = client.get("/api/documents", params=params)
    assert r.status_code == 200, r.text
    return {d["original_filename"] for d in r.json()["items"]}


# --- the search box --------------------------------------------------------------

def test_the_list_finds_documents_by_title_file_name_and_parties(client, tmp_path):
    set_llm(BetterLLM())
    ids = [
        upload(client, make_pdf(tmp_path, ["Testament. 18.03.2024"], "dosar_Ștefănescu.pdf"))[0]["id"],
        upload(client, make_pdf(tmp_path, ["Contract de vanzare. 01.02.2023"], "vanzare_ilfov.pdf"))[0]["id"],
    ]
    for doc_id in ids:
        wait_done(client, doc_id)

    assert titles(client) == {"dosar_Ștefănescu.pdf", "vanzare_ilfov.pdf"}
    # Case and diacritics do not matter.
    assert titles(client, q="STEFANESCU") == {"dosar_Ștefănescu.pdf"}
    assert titles(client, q="ștefănescu") == {"dosar_Ștefănescu.pdf"}
    # Title and parties, as the model gave them.
    assert titles(client, q="testament") == {"dosar_Ștefănescu.pdf", "vanzare_ilfov.pdf"}
    assert titles(client, q="ion popa ilfov") == {"vanzare_ilfov.pdf"}  # every word must match
    assert titles(client, q="nimic asemanator") == set()
    r = client.get("/api/documents", params={"q": "ilfov"}).json()
    assert r["total"] == 1


def test_a_search_with_sql_characters_is_only_text(client, tmp_path):
    wait_done(client, upload(client, make_pdf(tmp_path, ["Procura. 01.02.2023"], "procura_100%.pdf"))[0]["id"])
    assert titles(client, q="100%") == {"procura_100%.pdf"}
    assert titles(client, q="%") == {"procura_100%.pdf"}
    assert titles(client, q="_') OR 1=1 --") == set()


# --- reading the details again ------------------------------------------------------

def test_details_are_read_again_and_hand_edits_stay(client, tmp_path):
    doc_id = upload(client, make_pdf(tmp_path, ["Act notarial\n\nTestament. 18.03.2024"], "act.pdf"))[0]["id"]
    doc = wait_done(client, doc_id)
    assert (doc["title"], doc["doc_type"]) == ("Act notarial", "other")
    r = client.patch(f"/api/documents/{doc_id}", json={"title": "Titlul meu"})
    assert r.status_code == 200 and r.json()["edited"] == ["title"]

    set_llm(BetterLLM())  # a better model was chosen in Settings
    r = client.post(f"/api/documents/{doc_id}/details")
    assert r.status_code == 200, r.text
    assert r.json()["details"] == "pending"
    doc = wait_done(client, doc_id)
    assert doc["title"] == "Titlul meu"  # changed by hand: kept
    assert (doc["doc_type"], doc["parties"], doc["document_date"]) == ("will", ["Ion Popa"], "2024-03-18")
    assert doc["details"] is None and doc["error"] is None

    # The folder's record carries both, for the other computers.
    record = json.loads(archive.current().record_path(doc_id).read_text(encoding="utf-8"))
    assert record["doc_type"] == "will" and record["edited"] == ["title"]


def test_a_hand_set_type_and_date_stay_too(client, tmp_path):
    doc_id = upload(client, make_pdf(tmp_path, ["Testament. 18.03.2024"], "t.pdf"))[0]["id"]
    wait_done(client, doc_id)
    client.patch(f"/api/documents/{doc_id}", json={"doc_type": "power_of_attorney", "document_date": "2020-01-02"})
    set_llm(BetterLLM())
    client.post(f"/api/documents/{doc_id}/details")
    doc = wait_done(client, doc_id)
    assert (doc["title"], doc["doc_type"]) == ("Testament Ion Popa", "power_of_attorney")
    assert (doc["document_date"], doc["date_source"]) == ("2020-01-02", "manual")


def test_without_an_answer_the_details_the_document_has_stay(client, tmp_path):
    set_llm(BetterLLM())
    doc_id = upload(client, make_pdf(tmp_path, ["Testament. 18.03.2024"], "t.pdf"))[0]["id"]
    before = wait_done(client, doc_id)
    set_llm(FailingLLM())  # a free plan's limit, say
    client.post(f"/api/documents/{doc_id}/details")
    doc = wait_done(client, doc_id)
    for key in ("title", "doc_type", "document_date", "parties"):
        assert doc[key] == before[key], key
    assert "nu au fost extrase" in doc["error"]


def test_all_ready_documents_are_read_again(client, tmp_path):
    ids = [
        upload(client, make_pdf(tmp_path, [f"Testament {n}. 18.03.2024"], f"t{n}.pdf"))[0]["id"]
        for n in range(3)
    ]
    for doc_id in ids:
        wait_done(client, doc_id)
    set_llm(BetterLLM())
    r = client.post("/api/documents/details")
    assert r.status_code == 200 and r.json() == {"queued": 3}
    for doc_id in ids:
        assert wait_done(client, doc_id)["doc_type"] == "will"


def test_reading_again_needs_a_model_and_a_finished_document(client, tmp_path):
    doc_id = upload(client, make_pdf(tmp_path, ["Testament. 18.03.2024"], "t.pdf"))[0]["id"]
    wait_done(client, doc_id)
    set_llm(NoLLM())
    r = client.post(f"/api/documents/{doc_id}/details")
    assert r.status_code == 409 and r.json()["error"]["code"] == "no_model"
    assert client.post("/api/documents/details").status_code == 409
    set_llm(FakeLLM())
    assert client.post("/api/documents/nu-exista/details").status_code == 404


def test_the_text_is_made_again_from_what_is_kept_for_searching():
    words = [f"cuvant{n}" for n in range(900)]
    page = " ".join(words)
    assert len(split_text(page)) > 3  # overlapping chunks
    assert _join_overlapping(split_text(page)).split() == words
    assert _join_overlapping(["un singur fragment"]) == "un singur fragment"
    assert _join_overlapping([]) == ""


def test_the_model_reads_the_same_text_as_the_first_time(client, tmp_path):
    from app.ingest.metadata import document_text

    pages = [" ".join(f"pagina{p}cuvant{n}" for n in range(500)) for p in range(4)]
    doc_id = upload(client, make_pdf(tmp_path, pages, "lung.pdf"))[0]["id"]
    wait_done(client, doc_id)
    assert stored_text(doc_id).split() == document_text(pages).split()


# --- the "Reîncearcă erorile" button ------------------------------------------------

class BusyLLM:
    """Google's servers overloaded (503)."""

    provider = "fake"
    model = "busy"

    def complete_json(self, system, user, schema):
        from app.llm.base import busy

        raise busy("Google Gemini", 503)


def test_retry_errors_takes_up_failed_files_and_missing_details(client, tmp_path):
    assert client.post("/api/documents/retry-failed").json() == {"files": 0, "details": 0}

    set_llm(BusyLLM())
    good = upload(client, make_pdf(tmp_path, ["Testament. 18.03.2024"], "t.pdf"))[0]["id"]
    error = wait_done(client, good)["error"]
    # Staff are told it is Google's side and what to press.
    assert "Google Gemini" in error and "supraîncărcate" in error and "Reîncearcă erorile" in error
    broken = upload(client, ("broken.pdf", b"%PDF-1.4\nthis is not really a pdf"))[0]["id"]
    assert wait_done(client, broken)["status"] == "failed"

    set_llm(BetterLLM())  # Google answers again
    r = client.post("/api/documents/retry-failed")
    assert r.status_code == 200 and r.json() == {"files": 1, "details": 1}
    doc = wait_done(client, good)
    assert doc["doc_type"] == "will" and doc["error"] is None
    assert wait_done(client, broken)["status"] == "failed"  # still broken, but it was tried again


def test_details_that_did_not_come_are_read_again_at_start(client, tmp_path):
    from app import documents, main

    set_llm(BusyLLM())
    doc_id = upload(client, make_pdf(tmp_path, ["Testament. 18.03.2024"], "t.pdf"))[0]["id"]
    assert wait_done(client, doc_id)["error"]

    set_llm(BetterLLM())  # the program opens again and Google answers
    main._on_start()  # what runs in the background at start (the model check is stubbed)
    doc = wait_done(client, doc_id)
    assert doc["doc_type"] == "will" and doc["error"] is None

    set_llm(NoLLM())  # no model chosen: nothing to read again
    assert documents.retry_missing_details() == 0



def test_an_online_model_reads_several_documents_side_by_side(client, tmp_path):
    import threading
    import time

    class SlowOnline(FakeLLM):
        provider = "online"

        def __init__(self):
            super().__init__()
            self.now = self.most = 0
            self.lock = threading.Lock()

        def complete_json(self, system, user, schema):
            with self.lock:
                self.now += 1
                self.most = max(self.most, self.now)
            time.sleep(0.5)
            with self.lock:
                self.now -= 1
            return super().complete_json(system, user, schema)

    llm = SlowOnline()
    set_llm(llm)
    ids = [upload(client, make_pdf(tmp_path, [f"Procura nr. {n}. 0{n}.02.2023"], f"procura_{n}.pdf"))[0]["id"] for n in range(1, 5)]
    for doc_id in ids:
        wait_done(client, doc_id)
    assert llm.most > 1
