"""The archive folder: readable files, shareable without recomputation, safe to share on a NAS."""

from __future__ import annotations

import json
import os
import uuid
from pathlib import Path

import numpy as np
import pytest
from fastapi.testclient import TestClient

from app import archive, embeddings
from app.config import Settings, set_settings
from app.db import get_conn, init_db, now_iso
from app.llm import set_llm
from tests.conftest import FakeEmbedder, FakeLLM, upload, wait_done
from tests.fixtures.generate import text_pdf

SPETA_1 = "Acceptarea succesiunii de catre un mostenitor minor\nAutorizarea instantei de tutela si curator special."
SPETA_2 = "Vanzarea unui teren aflat in indiviziune\nActele de dispozitie cer acordul tuturor coproprietarilor."


def pdf(tmp_path: Path, name: str, text: str) -> Path:
    path = tmp_path / name
    text_pdf([text], path)
    return path


class NoProcessingEmbedder(FakeEmbedder):
    """Answers search queries, but fails the test if any document is embedded again."""

    def embed_passages(self, texts):
        raise AssertionError("a document was embedded again")


class NoMetadataLLM(FakeLLM):
    def complete_json(self, system, user, schema):
        if "doc_type" in schema["properties"]:
            raise AssertionError("a document's details were extracted again")
        return super().complete_json(system, user, schema)


def other_computer(tmp_path: Path, settings: Settings, name: str = "b") -> Settings:
    """A second computer: its own local data, the same archive locations."""
    other = Settings(
        data_dir=tmp_path / name,
        llm_provider="local",
        allowed_hosts=settings.allowed_hosts,
        archive_roots=settings.roots(),
    )
    set_settings(other)
    archive.reset()
    embeddings.reset_index()
    embeddings.set_embedder(NoProcessingEmbedder())
    set_llm(NoMetadataLLM())
    return other


def computer_a_adds_two(tmp_path: Path) -> list[dict]:
    from app.main import app

    with TestClient(app) as a:
        results = upload(a, pdf(tmp_path, "speta minor.pdf", SPETA_1), pdf(tmp_path, "speta teren.pdf", SPETA_2))
        return [wait_done(a, r["id"]) for r in results]


# --- layout -------------------------------------------------------------------

def test_files_keep_their_names_and_the_folder_holds_everything(client, tmp_path):
    [res] = upload(client, pdf(tmp_path, "Speța moștenitor minor.pdf", SPETA_1))
    doc = wait_done(client, res["id"])
    a = archive.current()
    assert a.root.name == "Arhiva Notarială"
    assert (a.root / "Speța moștenitor minor.pdf").exists()
    rec = json.loads(a.record_path(doc["id"]).read_text(encoding="utf-8"))
    assert rec["status"] == "ready" and rec["file_path"] == "Speța moștenitor minor.pdf"
    assert rec["title"] == doc["title"] and rec["chunks"] and "tutela" in rec["chunks"][0]["text"]
    vectors = np.load(a.vectors_path(doc["id"]))
    assert vectors.shape == (len(rec["chunks"]), embeddings.DIM)
    assert a.view_path(doc["id"]).read_bytes().startswith(b"%PDF")
    # Nothing about this computer is in the folder: no settings, no search history, no keys.
    assert sorted(p.name for p in a.meta_dir.iterdir()) == ["arhiva.json", "spete", "vectori", "vizualizare"]


def test_same_name_gets_a_number_not_overwritten(client, tmp_path):
    first = upload(client, pdf(tmp_path, "speta.pdf", SPETA_1))[0]
    second = upload(client, pdf(tmp_path / ".." / tmp_path.name, "speta.pdf", SPETA_2))[0]
    assert first["file_path"] == "speta.pdf" and second["file_path"] == "speta (2).pdf"


def test_names_that_windows_or_a_nas_refuse_are_cleaned(client, tmp_path):
    body = pdf(tmp_path, "x.pdf", SPETA_1).read_bytes()
    [res] = upload(client, ("speta: nouă? <2024>|.pdf", body))
    assert res["file_path"] == "speta_ nouă_ _2024__.pdf"


def test_edits_are_written_to_the_folder(client, tmp_path):
    [res] = upload(client, pdf(tmp_path, "s.pdf", SPETA_1))
    wait_done(client, res["id"])
    client.patch(f"/api/documents/{res['id']}", json={"title": "Moștenitor minor", "document_date": "2024-05-02"})
    rec = json.loads(archive.current().record_path(res["id"]).read_text(encoding="utf-8"))
    assert rec["title"] == "Moștenitor minor" and rec["document_date"] == "2024-05-02"
    assert rec["date_source"] == "manual" and rec["chunks"]


# --- sharing: another computer, or the same folder handed to someone ----------------

def test_another_computer_opens_the_folder_without_recomputing_anything(settings, tmp_path):
    from app.main import app

    docs = computer_a_adds_two(tmp_path)
    other_computer(tmp_path, settings)
    with TestClient(app) as b:
        status = b.get("/api/archive").json()
        assert status["open"] and status["documents"] == 2 and status["location"]["name"] == "Arhiva Notarială"
        listed = {d["id"]: d for d in b.get("/api/documents").json()["items"]}
        for doc in docs:
            assert listed[doc["id"]]["status"] == "ready"
            assert listed[doc["id"]]["title"] == doc["title"]
            assert b.get(doc["view_url"]).content.startswith(b"%PDF")
            assert b.get(doc["original_url"]).status_code == 200
        data = b.post("/api/search", json={"query": "indiviziune coproprietarilor"}).json()
        assert [r["document_id"] for r in data["results"]] == [docs[1]["id"]]


def test_changes_made_on_another_computer_arrive_with_sync(settings, tmp_path):
    from app.main import app

    docs = computer_a_adds_two(tmp_path)
    a = archive.current()
    hidden = tmp_path / "hidden.json"
    a.record_path(docs[1]["id"]).rename(hidden)  # computer B starts before this one exists

    other_computer(tmp_path, settings)
    with TestClient(app) as b:
        assert b.get("/api/documents").json()["total"] == 1

        hidden.rename(a.record_path(docs[1]["id"]))  # "added on computer A"
        assert b.post("/api/archive/sync").json()["added"] == 1
        assert b.get("/api/documents").json()["total"] == 2

        rec = json.loads(a.record_path(docs[1]["id"]).read_text(encoding="utf-8"))
        rec["title"] = "Titlu corectat pe alt calculator"
        archive.write_atomic(a.record_path(docs[1]["id"]), json.dumps(rec).encode())
        assert b.post("/api/archive/sync").json()["updated"] == 1
        assert b.get(f"/api/documents/{docs[1]['id']}").json()["title"] == "Titlu corectat pe alt calculator"

        a.record_path(docs[0]["id"]).unlink()  # "deleted on computer A"
        assert b.post("/api/archive/sync").json()["removed"] == 1
        assert b.get(f"/api/documents/{docs[0]['id']}").status_code == 404
        assert b.post("/api/search", json={"query": "tutela curator"}).json()["results"] == []


def test_vectors_from_another_embedding_model_are_redone_only_those(settings, tmp_path):
    from app.main import app

    [doc, _] = computer_a_adds_two(tmp_path)
    path = archive.current().record_path(doc["id"])
    rec = json.loads(path.read_text(encoding="utf-8"))
    rec["embedding_model"] = "some-other-model"
    archive.write_atomic(path, json.dumps(rec).encode())

    other_computer(tmp_path, settings)
    embedded = []

    class Counting(FakeEmbedder):
        def embed_passages(self, texts):
            embedded.append(len(texts))
            return super().embed_passages(texts)

    embeddings.set_embedder(Counting())
    with TestClient(app) as b:
        assert b.get("/api/documents").json()["total"] == 2
    assert embedded == [len(rec["chunks"])]


def test_a_record_left_unfinished_by_another_computer_can_be_taken_over(settings, tmp_path):
    from app.main import app

    other_computer(tmp_path, settings)
    embeddings.set_embedder(FakeEmbedder())
    set_llm(FakeLLM())
    with TestClient(app) as b:
        a = archive.current()
        pdf(a.root, "neterminat.pdf", SPETA_2)
        doc_id = str(uuid.uuid4())
        old = "2020-01-01T00:00:00+00:00"
        record = {"id": doc_id, "file_path": "neterminat.pdf", "original_filename": "neterminat.pdf",
                  "mime_type": "application/pdf", "sha256": "x", "size_bytes": 1, "status": "queued",
                  "uploaded_at": old, "updated_at": old, "chunks": []}
        archive.write_atomic(a.record_path(doc_id), json.dumps(record).encode())
        b.post("/api/archive/sync")
        doc = b.get(f"/api/documents/{doc_id}").json()
        assert doc["status"] == "queued" and doc["can_retry"]
        r = b.post(f"/api/documents/{doc_id}/retry")
        assert r.status_code == 200
        assert wait_done(b, doc_id)["status"] == "ready"
        # Fresh, or being processed here: nothing to take over.
        assert not b.get(f"/api/documents/{doc_id}").json()["can_retry"]
        assert b.post(f"/api/documents/{doc_id}/retry").status_code == 409


# --- choosing folders ---------------------------------------------------------------

def test_new_folder_becomes_a_new_archive_and_switching_back_restores_the_old(client, tmp_path):
    [res] = upload(client, pdf(tmp_path, "s.pdf", SPETA_1))
    wait_done(client, res["id"])
    listing = client.post("/api/archive/folders", json={"root": 0, "path": "", "name": "Birou Cluj"}).json()
    assert listing["path"] == "Birou Cluj" and not listing["is_archive"]

    status = client.post("/api/archive/open", json={"root": 0, "path": "Birou Cluj"}).json()
    assert status["location"]["name"] == "Birou Cluj" and status["documents"] == 0
    assert client.get("/api/documents").json()["total"] == 0

    root = client.get("/api/archive/browse").json()
    assert {f["name"]: f["is_archive"] for f in root["folders"]} == {"Arhiva Notarială": True, "Birou Cluj": True}

    status = client.post("/api/archive/open", json={"root": 0, "path": "Arhiva Notarială"}).json()
    assert status["documents"] == 1
    assert client.get(f"/api/documents/{res['id']}").json()["status"] == "ready"


@pytest.mark.parametrize("path", ["..", "../..", "a/../..", ".arhiva", "Arhiva Notarială/.arhiva", "/etc"])
def test_the_chooser_stays_inside_its_locations(client, path):
    for r in (
        client.get("/api/archive/browse", params={"path": path}),
        client.post("/api/archive/open", json={"root": 0, "path": path}),
    ):
        assert r.status_code in (400, 404), (path, r.status_code)
    assert client.get("/api/archive/browse", params={"root": 7}).status_code == 404


def test_folder_from_a_newer_version_is_refused(client, settings):
    newer = settings.roots()[0][1] / "Din viitor" / ".arhiva"
    newer.mkdir(parents=True)
    (newer / "arhiva.json").write_text(json.dumps({"format": 99, "id": str(uuid.uuid4())}), encoding="utf-8")
    r = client.post("/api/archive/open", json={"root": 0, "path": "Din viitor"})
    assert r.status_code == 400 and r.json()["error"]["code"] == "too_new"
    assert client.get("/api/archive").json()["location"]["name"] == "Arhiva Notarială"


def test_a_received_folder_cannot_reach_files_outside_it(client, tmp_path):
    (tmp_path / "secret.txt").write_text("not for the archive", encoding="utf-8")
    a = archive.current()
    doc_id = str(uuid.uuid4())
    record = {"id": doc_id, "file_path": "../../secret.txt", "original_filename": "x.pdf",
              "mime_type": "application/pdf", "status": "failed", "uploaded_at": now_iso(),
              "updated_at": now_iso(), "chunks": []}
    archive.write_atomic(a.record_path(doc_id), json.dumps(record).encode())
    (a.records_dir / "not-a-uuid.json").write_text(json.dumps({**record, "id": "not-a-uuid"}), encoding="utf-8")
    client.post("/api/archive/sync")
    assert client.get("/api/documents").json()["total"] == 1
    r = client.get(f"/files/{doc_id}/original")
    assert r.status_code == 400 and b"not for the archive" not in r.content


# --- files already in the folder --------------------------------------------------------

def test_import_adds_the_folders_own_files_where_they_are(client, settings, tmp_path):
    a = archive.current()
    (a.root / "succesiuni").mkdir()
    pdf(a.root / "succesiuni", "minor.pdf", SPETA_1)
    (a.root / "Șterse").mkdir()
    pdf(a.root / "Șterse", "vechi.pdf", SPETA_2)
    (a.root / "note.txt").write_text("not a speță", encoding="utf-8")

    r = client.post("/api/archive/import").json()
    assert r["found"] == 1 and r["added"] == 1 and not r["duplicates"] and not r["refused"]
    [doc] = client.get("/api/documents").json()["items"]
    assert doc["file_path"] == "succesiuni/minor.pdf"
    assert wait_done(client, doc["id"])["status"] == "ready"
    assert sorted(p.name for p in a.root.iterdir()) == [".arhiva", "note.txt", "succesiuni", "Șterse"]
    assert client.post("/api/archive/import").json()["found"] == 0


# --- archives of the previous version ---------------------------------------------------

def test_an_archive_from_the_previous_version_is_moved_into_a_folder(settings, tmp_path):
    from app.main import app

    init_db()
    doc_id = str(uuid.uuid4())
    text = "Donatie cu rezerva uzufructului viager"
    legacy = settings.legacy_files_dir / doc_id
    legacy.mkdir(parents=True)
    text_pdf([text], legacy / "original.pdf")
    text_pdf([text], legacy / "view.pdf")
    vec = FakeEmbedder().embed_passages([text])[0]
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO documents (id, original_filename, mime_type, sha256, size_bytes, page_count, title,"
            " status, uploaded_at, updated_at) VALUES (?, 'uzufruct.pdf', 'application/pdf', 'h', 1, 1,"
            " 'Donație cu uzufruct', 'ready', ?, ?)", (doc_id, now_iso(), now_iso()))
        conn.execute("INSERT INTO chunks (document_id, page, chunk_index, text, embedding) VALUES (?, 1, 0, ?, ?)",
                     (doc_id, text, embeddings.to_blob(vec)))
    embeddings.set_embedder(NoProcessingEmbedder())
    with TestClient(app) as client:
        a = archive.current()
        assert (a.root / "uzufruct.pdf").read_bytes() == (legacy / "original.pdf").read_bytes()
        doc = client.get(f"/api/documents/{doc_id}").json()
        assert doc["status"] == "ready" and doc["file_path"] == "uzufruct.pdf"
        assert json.loads(a.record_path(doc_id).read_text(encoding="utf-8"))["title"] == "Donație cu uzufruct"
        found = client.post("/api/search", json={"query": "uzufructului viager"}).json()["results"]
        assert [r["document_id"] for r in found] == [doc_id]


def test_folders_this_user_cannot_open_do_not_break_the_chooser(client):
    # A Windows share often holds folders the NAS user may not open ($RECYCLE.BIN, other
    # users' folders): asking whether they are archives must not fail the whole listing.
    root = archive.current().root.parent
    locked = root / "Privat"
    (locked / "interior").mkdir(parents=True)
    locked.chmod(0)
    try:
        if os.access(locked, os.R_OK):
            pytest.skip("running as root: permissions are not enforced")
        r = client.get("/api/archive/browse")
        assert r.status_code == 200, r.text
        folders = {f["name"]: f["is_archive"] for f in r.json()["folders"]}
        assert folders["Privat"] is False and folders["Arhiva Notarială"] is True
        r = client.get("/api/archive/browse", params={"root": 0, "path": "Privat"})
        assert r.status_code == 503 and "nu poate fi citit" in r.json()["error"]["message"]
    finally:
        locked.chmod(0o755)


def test_desktop_network_locations_can_be_added_and_removed(client, settings, tmp_path):
    nas = tmp_path / "nas-share"
    (nas / "Spețe vechi").mkdir(parents=True)

    r = client.post("/api/archive/locations", json={"path": str(nas), "label": "NAS"})
    assert r.status_code == 403  # the Docker version keeps its locations in .env

    settings.desktop = True
    assert client.get("/api/archive").json()["can_add_locations"] is True
    r = client.post("/api/archive/locations", json={"path": str(tmp_path / "missing"), "label": "NAS"})
    assert r.status_code == 503 and "Memorează acreditările" in r.json()["error"]["message"]

    r = client.post("/api/archive/locations", json={"path": str(nas) + "/", "label": "NAS"})
    assert r.status_code == 200
    data = r.json()
    assert data["location"]["label"] == "NAS" and [f["name"] for f in data["folders"]] == ["Spețe vechi"]
    added = next(root for root in data["roots"] if root["label"] == "NAS")
    assert added["removable"] and added["available"]
    assert not data["roots"][0]["removable"]  # this computer's own location stays

    # Adding it again does not make a second entry.
    client.post("/api/archive/locations", json={"path": str(nas), "label": "Alt nume"})
    assert [r["label"] for r in client.get("/api/archive/browse").json()["roots"]].count("NAS") == 1

    r = client.post("/api/archive/open", json={"root": added["index"], "path": "Spețe vechi"})
    assert r.status_code == 200 and r.json()["location"]["display"] == "NAS › Spețe vechi"

    r = client.delete(f"/api/archive/locations/{added['index']}")
    assert r.status_code == 200
    assert "NAS" not in [r["label"] for r in r.json()["roots"]]
    assert (nas / "Spețe vechi").is_dir()  # nothing on the share is touched
    assert client.delete("/api/archive/locations/0").status_code == 400


def test_network_addresses_are_written_the_windows_way():
    assert archive.normalize_location("//192.168.2.5/Agnes/") == "\\\\192.168.2.5\\Agnes"
    assert archive.normalize_location("smb://nas/ocpi/Spețe") == "\\\\nas\\ocpi\\Spețe"
    assert archive.normalize_location('"\\\\nas\\Agnes\\"') == "\\\\nas\\Agnes"
    assert archive.normalize_location("z:") == "z:\\"
