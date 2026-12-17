from __future__ import annotations

import uuid
from datetime import date
from pathlib import Path

import pypdfium2 as pdfium
import pytest

from app import archive
from app.db import get_conn
from app.ingest.chunk import chunk_pages, split_text
from app.ingest.metadata import dutch_number, find_date
from app.storage import detect_type
from tests.conftest import FailingLLM, has_ocr, upload, wait_done
from tests.fixtures.generate import docx_file, jpg, scanned_pdf, text_pdf
from app.llm import set_llm


def make_pdf(tmp_path: Path, pages: list[str], name="doc.pdf") -> Path:
    path = tmp_path / name
    text_pdf(pages, path)
    return path


# --- local only (no login) ----------------------------------------------------

def test_no_login_needed(client):
    assert client.get("/api/session").status_code == 200
    assert client.get("/api/documents").status_code == 200
    assert client.post("/api/login", json={"password": "x"}).status_code in (404, 405)


@pytest.mark.parametrize("host", ["127.0.0.1:8000", "localhost:8000", "[::1]:8000", "localhost"])
def test_this_computer_can_open_the_app(client, host):
    assert client.get("/", headers={"host": host}).status_code == 200
    assert client.get("/api/documents", headers={"host": host}).status_code == 200


@pytest.mark.parametrize("host", ["evil.example:8000", "192.168.1.20:8000", "127.0.0.1.evil.example"])
def test_other_host_names_are_refused(client, host):
    # A web site pointing its own name at 127.0.0.1 (DNS rebinding) must not read the archive.
    for path in ("/", "/api/documents", "/api/health"):
        r = client.get(path, headers={"host": host})
        assert r.status_code == 403, (host, path)
        assert r.json()["error"]["code"] == "forbidden"


def test_changes_from_other_sites_are_refused(client):
    from app.main import api, files

    some_id = str(uuid.uuid4())
    checked = 0
    for route in [*api.routes, *files.routes]:
        for method in route.methods - {"GET", "HEAD", "OPTIONS"}:
            url = route.path.replace("{doc_id}", some_id)
            for headers in ({"origin": "https://evil.example"}, {"origin": "null"},
                            {"sec-fetch-site": "cross-site"}):
                r = client.request(method, url, json={}, headers=headers)
                assert r.status_code == 403, (method, url, headers, r.status_code)
            checked += 1
    assert checked >= 6


def test_changes_from_the_app_page_are_allowed(client, tmp_path):
    path = make_pdf(tmp_path, ["Testament olograf"])
    headers = {"origin": "http://testserver", "sec-fetch-site": "same-origin"}
    r = client.post("/api/documents", files=[("files[]", (path.name, path.read_bytes()))], headers=headers)
    assert r.status_code == 200 and "id" in r.json()["results"][0]


def test_health_is_open(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert set(r.json()) == {"ok", "version", "documents", "chunks", "archive_open", "llm_provider", "search_model", "llm_download"}


# --- upload and ingestion -----------------------------------------------------

def test_text_pdf_is_ingested(client, tmp_path):
    pdf = make_pdf(tmp_path, ["KOOPAKTE\nHeden, 18 maart 2024, verschenen Pieter Jansen.", "Het verkochte: Kerkstraat 12 te Utrecht"])
    [res] = upload(client, pdf)
    assert res["status"] == "queued"
    doc = wait_done(client, res["id"])
    assert doc["status"] == "ready", doc
    assert doc["page_count"] == 2
    assert doc["document_date"] == "2024-03-18"
    assert doc["date_source"] == "llm"
    assert doc["title"] == "KOOPAKTE"
    with get_conn() as conn:
        pages = [r[0] for r in conn.execute("SELECT page FROM chunks WHERE document_id = ? ORDER BY chunk_index", (res["id"],))]
        assert pages == [1, 2]
        hits = conn.execute("SELECT COUNT(*) FROM chunks_fts WHERE chunks_fts MATCH 'kerkstraat'").fetchone()[0]
        assert hits == 1
    r = client.get(f"/files/{res['id']}/view")
    assert r.status_code == 200
    assert r.headers["content-type"] == "application/pdf"
    assert r.headers["content-disposition"].startswith("inline")
    r = client.get(f"/files/{res['id']}/original")
    assert r.headers["content-disposition"].startswith("attachment")


def test_duplicate_is_refused_and_points_to_existing(client, tmp_path):
    pdf = make_pdf(tmp_path, ["Testament van Hendrik de Vries, 10 september 2015"])
    [first] = upload(client, pdf)
    [second] = upload(client, pdf)
    assert second["error"] == "duplicate"
    assert second["existing_id"] == first["id"]
    # also within a single batch
    other = make_pdf(tmp_path, ["Another document with enough text"], "other.pdf")
    a, b = upload(client, other, other)
    assert "id" in a and b["error"] == "duplicate" and b["existing_id"] == a["id"]


def _send(client, path, name=None, **form):
    return client.post("/api/documents", files=[("files[]", (name or path.name, path.read_bytes()))], data=form)


def test_duplicate_can_be_kept_as_second_copy(client, tmp_path):
    pdf = make_pdf(tmp_path, ["Testament van Hendrik de Vries, 10 september 2015"])
    [first] = upload(client, pdf)
    r = _send(client, pdf, "copy.pdf", on_duplicate="keep")
    [second] = r.json()["results"]
    assert second["id"] != first["id"]
    assert wait_done(client, first["id"])["status"] == "ready"
    assert wait_done(client, second["id"])["status"] == "ready"
    names = sorted(d["original_filename"] for d in client.get("/api/documents").json()["items"])
    assert names == ["copy.pdf", pdf.name]


def test_duplicate_can_replace_the_existing_document(client, tmp_path):
    pdf = make_pdf(tmp_path, ["Testament van Hendrik de Vries, 10 september 2015"])
    [first] = upload(client, pdf)
    wait_done(client, first["id"])
    client.patch(f"/api/documents/{first['id']}", json={"title": "Edited by hand"})
    [new] = _send(client, pdf, "new-name.pdf", on_duplicate="replace", replace_id=first["id"]).json()["results"]
    assert new["replaced_id"] == first["id"]
    assert client.get(f"/api/documents/{first['id']}").status_code == 404
    doc = wait_done(client, new["id"])
    assert doc["status"] == "ready" and doc["original_filename"] == "new-name.pdf"
    assert [d["id"] for d in client.get("/api/documents").json()["items"]] == [new["id"]]
    # The old document's text is gone from search too.
    data = client.post("/api/search", json={"query": "testament de Vries"}).json()
    ids = {r["document_id"] for r in data["results"] + data["possibly_related"]}
    assert ids == {new["id"]}


def test_replace_refuses_a_different_file_and_changes_nothing(client, tmp_path):
    a = make_pdf(tmp_path, ["Testament van Hendrik de Vries, 10 september 2015"], "a.pdf")
    b = make_pdf(tmp_path, ["Koopakte Kerkstraat 12 Utrecht, 18 maart 2024, verkoper Jansen"], "b.pdf")
    [doc_a] = upload(client, a)
    r = _send(client, b, on_duplicate="replace", replace_id=doc_a["id"])
    assert r.status_code == 409
    assert client.get(f"/api/documents/{doc_a['id']}").status_code == 200
    assert client.get("/api/documents").json()["total"] == 1
    # Unknown choice, and replace with several files at once, are refused too.
    assert _send(client, a, on_duplicate="overwrite").status_code == 400
    r = client.post(
        "/api/documents",
        files=[("files[]", ("a.pdf", a.read_bytes())), ("files[]", ("b.pdf", b.read_bytes()))],
        data={"on_duplicate": "replace", "replace_id": doc_a["id"]},
    )
    assert r.status_code == 400


def test_old_database_with_unique_sha256_is_upgraded_in_place(settings):
    import sqlite3

    from app.db import SCHEMA, connect, init_db

    settings.data_dir.mkdir(parents=True, exist_ok=True)
    old = sqlite3.connect(settings.db_path)
    old.executescript(SCHEMA.replace("sha256            TEXT NOT NULL,", "sha256            TEXT NOT NULL UNIQUE,"))
    old.execute(
        "INSERT INTO documents (id, original_filename, mime_type, sha256, size_bytes, status, uploaded_at, updated_at)"
        " VALUES ('d1', 'a.pdf', 'application/pdf', 'abc', 1, 'ready', 't', 't')"
    )
    old.execute("INSERT INTO chunks (document_id, chunk_index, page, text, embedding) VALUES ('d1', 0, 1, 'hello world', x'00')")
    old.commit()
    old.close()

    init_db()
    conn = connect()
    unique_cols = [
        [c["name"] for c in conn.execute(f"PRAGMA index_info('{i['name']}')")]
        for i in conn.execute("PRAGMA index_list('documents')")
        if i["unique"]
    ]
    assert ["sha256"] not in unique_cols and ["id"] in unique_cols
    assert conn.execute("SELECT COUNT(*) FROM documents").fetchone()[0] == 1
    assert conn.execute("SELECT COUNT(*) FROM chunks WHERE document_id = 'd1'").fetchone()[0] == 1
    assert conn.execute("SELECT COUNT(*) FROM chunks_fts WHERE chunks_fts MATCH 'hello'").fetchone()[0] == 1
    # A second copy can now be stored, and deleting still cascades.
    conn.execute(
        "INSERT INTO documents (id, original_filename, mime_type, sha256, size_bytes, status, uploaded_at, updated_at)"
        " VALUES ('d2', 'b.pdf', 'application/pdf', 'abc', 1, 'ready', 't', 't')"
    )
    conn.execute("DELETE FROM documents WHERE id = 'd1'")
    assert conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0] == 0
    conn.close()


def test_unsupported_content_is_refused(client):
    [res] = upload(client, ("fake.pdf", b"just some text pretending to be a PDF"))
    assert res["error"] == "unsupported"
    [res] = upload(client, ("empty.png", b""))
    assert res["error"] == "empty"


def test_no_limit_on_number_of_files(client):
    # More than the old limit of 50, and more than Starlette's default of 1000 file parts.
    files = [("files[]", (f"{i}.pdf", b"%%PDF-1.4 file %d" % i)) for i in range(1005)]
    r = client.post("/api/documents", files=files)
    assert r.status_code == 200, r.text
    results = r.json()["results"]
    assert len(results) == 1005 and all("id" in res for res in results)


def test_large_file_is_stored_whole(client, settings):
    # Larger than the old 100 MB limit would be slow in a test; 12 MB is enough to cross
    # Starlette's in-memory spool size and the 1 MB copy chunk many times over.
    body = b"%PDF-1.4\n" + bytes(range(256)) * (12 * 4096)
    [res] = upload(client, ("big.pdf", body))
    assert "id" in res
    stored = archive.current().root / "big.pdf"
    assert res["file_path"] == "big.pdf" and stored.read_bytes() == body
    with get_conn() as conn:
        row = conn.execute("SELECT size_bytes, sha256 FROM documents WHERE id = ?", (res["id"],)).fetchone()
    import hashlib

    assert row["size_bytes"] == len(body) and row["sha256"] == hashlib.sha256(body).hexdigest()


def test_docx_opens_as_pdf(client, tmp_path):
    path = tmp_path / "brief.docx"
    docx_file(["Utrecht, 5 november 2018\nBetreft: nalatenschap De Vries", "Tweede pagina"], path)
    [res] = upload(client, path)
    doc = wait_done(client, res["id"])
    assert doc["status"] == "ready", doc
    assert doc["mime_type"].endswith("wordprocessingml.document")
    r = client.get(doc["view_url"])
    assert r.status_code == 200 and r.content.startswith(b"%PDF")


def test_corrupt_pdf_fails_with_plain_reason_and_can_be_retried(client):
    [res] = upload(client, ("broken.pdf", b"%PDF-1.4\nthis is not really a pdf"))
    doc = wait_done(client, res["id"])
    assert doc["status"] == "failed"
    assert doc["error"] and "deteriorat" in doc["error"]
    r = client.post(f"/api/documents/{res['id']}/retry")
    assert r.status_code == 200 and r.json()["status"] == "queued"
    assert wait_done(client, res["id"])["status"] == "failed"
    with get_conn() as conn:
        attempts = conn.execute("SELECT COUNT(*) FROM jobs WHERE document_id = ?", (res["id"],)).fetchone()[0]
    assert attempts == 2


def test_retry_only_for_failed(client, tmp_path):
    [res] = upload(client, make_pdf(tmp_path, ["Gewoon een document met tekst"]))
    wait_done(client, res["id"])
    r = client.post(f"/api/documents/{res['id']}/retry")
    assert r.status_code == 409


def test_llm_failure_falls_back_to_regex_date_and_filename(client, tmp_path):
    set_llm(FailingLLM())
    pdf = make_pdf(tmp_path, ["Getekend te Zeist op 08-02-2021 door T. Bakker"], "volmacht_bakker.pdf")
    [res] = upload(client, pdf)
    doc = wait_done(client, res["id"])
    assert doc["status"] == "ready"
    assert doc["document_date"] == "2021-02-08" and doc["date_source"] == "regex"
    assert doc["title"] == "volmacht bakker"
    assert doc["doc_type"] == "other"
    assert "nu au fost extrase automat" in doc["error"]


def test_no_date_uses_upload_date(client, tmp_path):
    [res] = upload(client, make_pdf(tmp_path, ["Een document zonder enige datum erin."]))
    doc = wait_done(client, res["id"])
    assert doc["date_source"] == "upload"
    assert doc["document_date"] == doc["uploaded_at"][:10]


def test_patch_and_manual_date(client, tmp_path):
    [res] = upload(client, make_pdf(tmp_path, ["Akte van levering van 1 januari 2020"]))
    wait_done(client, res["id"])
    r = client.patch(f"/api/documents/{res['id']}", json={"document_date": "2019-12-31", "doc_type": "will", "title": "Nieuw"})
    assert r.status_code == 200
    doc = r.json()
    assert (doc["document_date"], doc["date_source"], doc["doc_type"], doc["title"]) == ("2019-12-31", "manual", "will", "Nieuw")
    assert client.patch(f"/api/documents/{res['id']}", json={"doc_type": "nonsense"}).status_code == 400
    assert client.patch(f"/api/documents/{res['id']}", json={"document_date": "31-12-2019"}).status_code == 400
    assert client.patch(f"/api/documents/{res['id']}", json={"title": "  "}).status_code == 400


def test_delete_removes_rows_vectors_and_moves_the_file_to_sterse(client, tmp_path, settings):
    from app.embeddings import get_index

    [res] = upload(client, make_pdf(tmp_path, ["Testament van Kees Meijer, Oudegracht 101"]))
    wait_done(client, res["id"])
    a = archive.current()
    derived = [a.record_path(res["id"]), a.vectors_path(res["id"]), a.view_path(res["id"])]
    assert all(p.exists() for p in derived) and (a.root / "doc.pdf").exists()
    get_index().sync()
    before = len(get_index())
    assert client.post("/api/search", json={"query": "testament Meijer"}).json()["results"]

    assert client.delete(f"/api/documents/{res['id']}").status_code == 200
    assert client.get(f"/api/documents/{res['id']}").status_code == 404
    assert not any(p.exists() for p in derived)
    assert not (a.root / "doc.pdf").exists() and (a.root / "Șterse" / "doc.pdf").exists()
    assert len(get_index()) == before - 1
    assert client.get("/api/documents").json()["total"] == 0
    with get_conn() as conn:
        assert conn.execute("SELECT COUNT(*) FROM chunks").fetchone()[0] == 0
        assert conn.execute("SELECT COUNT(*) FROM chunks_fts WHERE chunks_fts MATCH 'meijer'").fetchone()[0] == 0
    data = client.post("/api/search", json={"query": "testament Meijer"}).json()
    assert data["results"] == [] and data["possibly_related"] == []


def test_document_list_sorted_by_document_date(client, tmp_path):
    for i, d in enumerate(["3 maart 2019", "5 mei 2024", "1 juni 2016"]):
        [res] = upload(client, make_pdf(tmp_path, [f"Akte nummer {i} van {d}"], f"d{i}.pdf"))
        wait_done(client, res["id"])
    items = client.get("/api/documents").json()["items"]
    assert [x["document_date"] for x in items] == ["2024-05-05", "2019-03-03", "2016-06-01"]
    items = client.get("/api/documents?sort=document_date&order=asc").json()["items"]
    assert items[0]["document_date"] == "2016-06-01"


def test_jobs_left_running_are_requeued(settings):
    from app.db import init_db, now_iso, reset_running_jobs

    init_db()
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO documents (id, original_filename, mime_type, sha256, size_bytes, status, uploaded_at, updated_at)"
            " VALUES ('x', 'a.pdf', 'application/pdf', 'h', 1, 'processing', ?, ?)", (now_iso(), now_iso()))
        conn.execute("INSERT INTO jobs (document_id, state, created_at) VALUES ('x', 'running', ?)", (now_iso(),))
    assert reset_running_jobs() == 1
    with get_conn() as conn:
        assert conn.execute("SELECT state FROM jobs").fetchone()[0] == "queued"
        assert conn.execute("SELECT status FROM documents").fetchone()[0] == "queued"


@pytest.mark.skipif(not has_ocr(), reason="Tesseract is not installed")
def test_scanned_pdf_is_findable_by_scanned_words(client, tmp_path):
    path = tmp_path / "scan.pdf"
    scanned_pdf(["AKTE VAN VERDELING\nDe nalatenschap van Hendrik de Vries wordt verdeeld.\nToedeling: Lindelaan 3 te Utrecht."], path)
    assert all(not page.get_textpage().get_text_range().strip() for page in pdfium.PdfDocument(path))
    [res] = upload(client, path)
    doc = wait_done(client, res["id"])
    assert doc["status"] == "ready", doc
    with get_conn() as conn:
        n = conn.execute("SELECT COUNT(*) FROM chunks_fts WHERE chunks_fts MATCH 'nalatenschap AND lindelaan'").fetchone()[0]
    assert n == 1


@pytest.mark.skipif(not has_ocr(), reason="Tesseract is not installed")
def test_jpg_is_ocred(client, tmp_path):
    path = tmp_path / "volmacht.jpg"
    jpg(["VOLMACHT\nThomas Bakker verleent volmacht aan Lisa Mulder voor de verkoop van Dorpsstraat 5."], path)
    [res] = upload(client, path)
    doc = wait_done(client, res["id"])
    assert doc["status"] == "ready", doc
    with get_conn() as conn:
        n = conn.execute("SELECT COUNT(*) FROM chunks_fts WHERE chunks_fts MATCH 'dorpsstraat'").fetchone()[0]
    assert n == 1


@pytest.mark.skipif(not has_ocr(), reason="Tesseract is not installed")
def test_only_scanned_pages_are_recognised_and_page_sizes_are_kept(tmp_path):
    from app.ingest.extract import extract_pages, scanned_pages
    from app.ingest.ocr import run_ocr

    typed, scan = tmp_path / "typed.pdf", tmp_path / "scan.pdf"
    text_pdf(["CONTRACT DE VANZARE\nVanzatorul Ion Popescu vinde apartamentul din Cluj."], typed)
    scanned_pdf(["PROCURA\nElena Popa imputerniceste pe fiul ei pentru succesiune."], scan)
    mixed = pdfium.PdfDocument.new()
    for src in (typed, scan):
        d = pdfium.PdfDocument(src)
        mixed.import_pages(d)
        d.close()
    view = tmp_path / "view.pdf"
    mixed.save(view)
    mixed.close()
    before_doc = pdfium.PdfDocument(view)
    before = [p.get_size() for p in before_doc]
    before_doc.close()  # Windows cannot replace a file that is still open

    pages = extract_pages(view)
    assert scanned_pages(pages) == [2]
    run_ocr(view, "ron+eng", [2])
    after_doc = pdfium.PdfDocument(view)
    after = [p.get_size() for p in after_doc]
    after_doc.close()
    text = extract_pages(view)
    assert text[0] == pages[0]  # the typed page is copied unchanged
    assert "imputerniceste" in text[1].lower()
    assert all(abs(a - b) < 2 for x, y in zip(before, after) for a, b in zip(x, y))


def test_missing_tesseract_gives_a_readable_message(tmp_path, monkeypatch):
    from app.ingest import IngestError
    from app.ingest.ocr import run_ocr

    path = tmp_path / "scan.pdf"
    scanned_pdf(["PROCURA"], path)
    monkeypatch.setenv("TESSERACT_CMD", str(tmp_path / "no-such-tesseract"))
    with pytest.raises(IngestError, match="nu este instalată"):
        run_ocr(path, "ron+eng", [1])


# --- units ---------------------------------------------------------------------

def test_detect_type():
    assert detect_type(b"%PDF-1.7\n...") == "pdf"
    assert detect_type(b"\x89PNG\r\n\x1a\n....") == "png"
    assert detect_type(b"\xff\xd8\xff\xe0....") == "jpg"
    assert detect_type(b"PK\x03\x04 not a real zip") is None
    assert detect_type(b"MZ\x90\x00") is None


def test_chunks_never_cross_pages_and_overlap():
    long_page = " ".join(f"woord{i}" for i in range(700))  # ~6,000 characters
    chunks = chunk_pages([long_page, "korte tweede pagina", ""])
    assert {c.page for c in chunks} == {1, 2}
    page1 = [c for c in chunks if c.page == 1]
    assert len(page1) >= 4
    assert all(len(c.text) <= 1500 for c in chunks)
    # consecutive chunks overlap
    assert page1[0].text[-100:].split()[-1] in page1[1].text
    assert [c.index for c in chunks] == list(range(len(chunks)))
    assert split_text("") == []


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Heden, achttien maart tweeduizend vierentwintig, verschenen", "2024-03-18"),
        ("op de eenendertigste december negentienhonderd achtennegentig", "1998-12-31"),
        ("Utrecht, 2 november 2023", "2023-11-02"),
        ("Signed on March 18, 2024", "2024-03-18"),
        ("Signed in Utrecht on 19 October 2020", "2020-10-19"),
        ("Getekend op 08-02-2021", "2021-02-08"),
        ("Datum: 2019/04/23 of 23.04.2019", "2019-04-23"),
        ("Date of issue: 20 FEB 2020", "2020-02-20"),
        ("geldig tot 20 FEB 2099", None),
        ("geboren 1 januari 1850", None),
        ("op tweeëntwintig april tweeduizend negentien", "2019-04-22"),
        ("op 31-02-2020 (bestaat niet)", None),
        ("de heer Bakker, geboren te Zeist op 9 september 1986. Getekend op 08-02-2021", "2021-02-08"),
        ("Mr Meijer, born in Leusden on 17 October 1950. Signed on 19 October 2020", "2020-10-19"),
        ("Geboortedatum / Date of birth: 14 JUL 1988", None),
        # Romanian
        ("Cluj-Napoca, 18 martie 2024", "2024-03-18"),
        ("Încheiat astăzi, 05.10.2023, la sediul biroului notarial", "2023-10-05"),
        ("Popescu Ion, născut la data de 12.05.1960 în Cluj. Data: 18.03.2024", "2024-03-18"),
        ("identificată cu C.I. seria CJ nr. 123456, eliberată de SPCLEP Cluj-Napoca la data de "
         "01.02.2015, semnat la 14 iunie 2022", "2022-06-14"),
        ("dobândit prin contractul autentificat sub nr. 1234 din 12.03.2010. ÎNCHEIERE DE "
         "AUTENTIFICARE nr. 567, Anul 2021, luna IUNIE, ziua 15", "2021-06-15"),
        ("Data nașterii: 14.07.1988", None),
        ("defunctul POPA GHEORGHE, decedat la data de 28.10.2022. Eliberat astăzi, 14 februarie 2023",
         "2023-02-14"),
        ("CI valabilă până la 01.02.2031", None),
    ],
)
def test_find_date(text, expected):
    assert find_date(text, today=date(2026, 12, 11)) == expected


def test_dutch_number_words():
    assert dutch_number("achttien") == 18
    assert dutch_number("eenendertig") == 31
    assert dutch_number("tweeëntwintig") == 22
    assert dutch_number("eerste") == 1
    assert dutch_number("twintigste") == 20
    assert dutch_number("vierentwintig") == 24
    assert dutch_number("verschenen") is None


# --- details from the language model come after the document is ready ------------

class SlowLLM:
    """Holds the metadata call until released; answers like a model would."""

    provider = "fake"
    model = "slow"

    def __init__(self):
        import threading

        from tests.conftest import FakeLLM

        self.release = threading.Event()
        self.fake = FakeLLM()

    def complete_json(self, system, user, schema):
        if "doc_type" in schema["properties"]:
            assert self.release.wait(30), "never released"
            answer = self.fake.complete_json(system, user, schema)
            return {**answer, "title": "Titlul dat de model", "doc_type": "will", "parties": ["Ion Popa"]}
        return self.fake.complete_json(system, user, schema)


def _wait(client, doc_id, check, timeout=30):
    import time

    deadline = time.time() + timeout
    while time.time() < deadline:
        doc = client.get(f"/api/documents/{doc_id}").json()
        if check(doc):
            return doc
        time.sleep(0.1)
    raise AssertionError(doc)


def test_a_document_is_searchable_before_the_model_has_read_it(client, tmp_path):
    llm = SlowLLM()
    set_llm(llm)
    path = make_pdf(tmp_path, ["Testament autentic. Subsemnatul Ion Popa las casa din Floresti.\n\n18.03.2024"], "testament_popa.pdf")
    doc_id = upload(client, path)[0]["id"]

    doc = _wait(client, doc_id, lambda d: d["status"] == "ready")
    assert doc["details"] == "pending"
    assert doc["title"] == "testament popa" and doc["doc_type"] == "other"
    assert doc["document_date"] == "2024-03-18" and doc["date_source"] == "regex"
    found = client.post("/api/search", json={"query": "testament Floresti", "model": {"provider": "off"}}).json()
    assert doc_id in {r["document_id"] for r in found["possibly_related"]}

    llm.release.set()
    doc = wait_done(client, doc_id)
    assert doc["details"] is None
    assert (doc["title"], doc["doc_type"], doc["parties"]) == ("Titlul dat de model", "will", ["Ion Popa"])
    record = archive.current().record_path(doc_id)  # written right after the database
    _wait(client, doc_id, lambda d: "Titlul dat de model" in record.read_text(encoding="utf-8"))
    with get_conn() as conn:
        assert conn.execute("SELECT payload FROM jobs WHERE kind = 'details'").fetchone()["payload"] is None


def test_what_staff_change_while_the_details_are_coming_is_kept(client, tmp_path):
    llm = SlowLLM()
    set_llm(llm)
    doc_id = upload(client, make_pdf(tmp_path, ["Testament. 18.03.2024"], "t.pdf"))[0]["id"]
    _wait(client, doc_id, lambda d: d["status"] == "ready")
    r = client.patch(f"/api/documents/{doc_id}", json={"title": "Titlul meu", "document_date": "2020-01-02"})
    assert r.status_code == 200, r.text

    llm.release.set()
    doc = wait_done(client, doc_id)
    assert (doc["title"], doc["document_date"], doc["date_source"]) == ("Titlul meu", "2020-01-02", "manual")
    assert doc["doc_type"] == "will"  # not changed by staff: the model's


def test_details_wait_while_a_search_uses_the_model(client, monkeypatch):
    from app.ingest import worker
    from app.search import pipeline

    assert worker._details_wait() is False
    monkeypatch.setattr(pipeline, "_running", 1)
    assert worker._details_wait() is True


def test_without_a_language_model_there_is_nothing_to_wait_for(client, tmp_path):
    from app.llm.base import NoLLM

    set_llm(NoLLM())
    doc = wait_done(client, upload(client, make_pdf(tmp_path, ["Procura. 01.02.2023"], "procura.pdf"))[0]["id"])
    assert doc["status"] == "ready" and doc["details"] is None
    assert "Niciun model" in doc["error"] and doc["document_date"] == "2023-02-01"


def test_an_older_database_gets_the_new_columns(settings):
    import sqlite3

    from app.db import init_db

    settings.data_dir.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(settings.db_path)
    conn.executescript(
        "CREATE TABLE jobs (id INTEGER PRIMARY KEY, document_id TEXT NOT NULL, state TEXT NOT NULL,"
        " attempts INTEGER NOT NULL DEFAULT 0, created_at TEXT NOT NULL, started_at TEXT, finished_at TEXT);"
        "INSERT INTO jobs (document_id, state, created_at) VALUES ('x', 'done', 'now');"
    )
    conn.close()
    init_db()
    with get_conn() as conn:
        assert {r["name"] for r in conn.execute("PRAGMA table_info('jobs')")} >= {"kind", "payload"}
        assert conn.execute("SELECT kind FROM jobs").fetchone()["kind"] == "ingest"
        assert "details" in {r["name"] for r in conn.execute("PRAGMA table_info('documents')")}


def test_a_finished_document_has_no_job_left_running(client, tmp_path):
    """The folder can be switched as soon as the documents show as done: their jobs end in
    the same write as their results."""
    ids = [r["id"] for r in upload(client, *[make_pdf(tmp_path, [f"Speța {i}. 01.02.2023"], f"s{i}.pdf") for i in range(3)])]
    seen_done = set()
    import time

    deadline = time.time() + 60
    while len(seen_done) < len(ids) and time.time() < deadline:
        with get_conn() as conn:
            rows = conn.execute(
                "SELECT d.id, d.status, d.details, (SELECT COUNT(*) FROM jobs j WHERE j.document_id = d.id"
                " AND j.state IN ('queued', 'running')) AS busy FROM documents d"
            ).fetchall()
        for r in rows:
            if r["status"] == "ready" and r["details"] is None:
                assert r["busy"] == 0, dict(r)
                seen_done.add(r["id"])
        time.sleep(0.01)
    assert seen_done == set(ids)
