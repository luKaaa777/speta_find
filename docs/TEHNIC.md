<sub>[English](en/TECHNICAL.md) · **Română**</sub>

# Documentație tehnică: Arhiva Notarială

Pentru dezvoltatori și pentru instalări speciale. Instalarea obișnuită este descrisă în
[Ghidul de instalare](INSTALARE.md).

Arhiva păstrează **spețe**: cazuri practice notariale, fiecare cu o situație sau o întrebare
juridică și soluția ei. Un fișier poate conține o singură speță sau o culegere. În cod și în
interfața HTTP, fiecare fișier este un „document” (`documents`).

## Cuprins

1. [Arhitectură](#1-arhitectură)
2. [Structura proiectului](#2-structura-proiectului)
3. [Cum funcționează](#3-cum-funcționează)
4. [Modele de limbaj](#4-modele-de-limbaj)
5. [Securitate: fără autentificare, doar local](#5-securitate-fără-autentificare-doar-local)
6. [Configurare](#6-configurare)
7. [Rulare fără Docker](#7-rulare-fără-docker)
8. [Izolare completă de internet](#8-izolare-completă-de-internet)
9. [Teste și evaluare](#9-teste-și-evaluare)
10. [Interfața HTTP](#10-interfața-http)
11. [Lansarea unei versiuni noi](#11-lansarea-unei-versiuni-noi)
12. [Limitări cunoscute](#12-limitări-cunoscute)

---

## 1. Arhitectură

Un singur proces Python (FastAPI + uvicorn), un fișier SQLite și un folder de fișiere:

| Componentă | Tehnologie |
|---|---|
| Server web și API | FastAPI, uvicorn |
| Interfață | HTML, CSS și JavaScript simplu (fără build), în `app/static/` |
| Bază de date | SQLite în mod WAL, cu FTS5 (`unicode61 remove_diacritics 2`) pentru căutarea după cuvinte |
| Căutare după sens | `intfloat/multilingual-e5-base` (sentence-transformers, local), căutare vectorială în NumPy |
| Extragerea textului | PDFium (pypdfium2) |
| OCR | `ocrmypdf --skip-text` cu Tesseract (`ron+eng`; imaginea Docker are și `nld`) |
| Conversie Word | LibreOffice (`soffice --headless`) |
| Model de limbaj | Ollama (local), servicii compatibile OpenAI, sau Anthropic Claude prin SDK-ul oficial |
| Procesare în fundal | un fir de execuție; sarcinile sunt păstrate în baza de date și supraviețuiesc repornirilor |

Cu Docker Compose rulează două containere: `app` (imaginea construită din `Dockerfile`) și
`ollama` (imaginea oficială `ollama/ollama`, fără port publicat). Datele sunt în volumele
`arhiva-notariala_date` (montat la `/app/data`) și `arhiva-notariala_modele` (modelele Ollama).
Numele proiectului Compose este fixat (`name: arhiva-notariala`), ca volumele să rămână aceleași
indiferent de numele folderului.

Modelul de indexare este inclus în imagine la construire (`HF_HOME=/opt/hf`), iar în timpul
rulării bibliotecile Hugging Face sunt în mod offline (`HF_HUB_OFFLINE=1`).

## 2. Structura proiectului

```
app/
  main.py            rutele HTTP, pornirea, antetele de securitate
  guard.py           acces doar local (Host, Origin, Sec-Fetch-Site)
  config.py          setările din .env
  db.py              schema SQLite, migrări
  documents.py       adăugare, listare, editare, ștergere (comun pentru interfață și import)
  storage.py         fișierele de pe disc: data/files/{id}/original.*, view.pdf
  embeddings.py      modelul e5 și indexul vectorial din memorie
  import_folder.py   importul unui folder din linia de comandă
  ingest/            procesarea documentelor: conversie, extragere, OCR, detalii, fragmente
  search/            căutarea: interpretarea cererii, regăsire, verificare, ordonare
  llm/               adaptoarele pentru modelele de limbaj și setările lor
  static/            interfața; tot textul afișat este în strings.js
scripts/
  windows/           instalare, pornire, oprire, backup, restaurare, actualizare (.bat)
  linux-macos/       aceleași, pentru bash
tests/               teste pytest, documente fictive de test, evaluare
docs/                ghiduri și capturi de ecran
```

## 3. Cum funcționează

### Adăugarea unui document

Fiecare fișier este:

1. copiat pe disc în bucăți de 1 MB (fără limită de mărime; fișierul nu este ținut întreg în
   memorie), cu calculul SHA-256 pentru detectarea duplicatelor;
2. convertit în `view.pdf` pentru vizualizare (LibreOffice pentru DOCX; imaginile sunt puse
   într-o pagină PDF cu Pillow);
3. citit pagină cu pagină cu PDFium (pypdfium2); dacă vreo pagină are sub 25 de caractere, se rulează
   `ocrmypdf --skip-text -l ron+eng` și textul se extrage din nou;
4. trimis modelului de limbaj (primele 2 pagini și sfârșitul ultimei pagini, unde apare adesea
   data) pentru titlu (problema juridică a speței sau titlul culegerii), dată, părți, adrese și
   numere de referință. Câmpul `doc_type` este încă extras și păstrat, dar nu mai este afișat
   și nu mai este folosit la căutare;
5. dacă nu s-a găsit o dată: căutare cu expresii regulate („anul 2024, luna martie, ziua 18”
   are prioritate; datele numerice se citesc zi-lună-an; luni în română, engleză și olandeză;
   datele nașterii, ale decesului și ale actelor de identitate sunt ignorate); altfel, data
   încărcării;
6. împărțit în fragmente de aproximativ 1.500 de caractere, cu suprapunere de 200, care nu
   trec peste granița paginii;
7. indexat: vectori e5 locali și FTS5.

Dacă modelul de limbaj nu răspunde, documentul **nu** eșuează: textul este indexat, titlul
provine din numele fișierului, data din expresiile regulate, tipul este „altele”, iar o notă
cere verificarea detaliilor.

### Căutarea

1. Modelul de limbaj transformă descrierea situației juridice în cuvinte cheie (termeni
   juridici în română și engleză), nume, adrese și interval de date. Tipul nu mai este folosit
   (`doc_types` este întotdeauna gol), ca să nu fie excluse spețe.
2. Se iau primele 50 de fragmente după FTS5 (BM25) și primele 50 după vectori, combinate prin
   *reciprocal rank fusion* și grupate pe document (cele mai bune 3 fragmente).
3. Se aplică filtrul de dată; dacă ar elimina toți candidații, este ignorat.
4. Primii 15 candidați (8, cu 2 fragmente mai scurte, pentru modelul local) sunt trimiși
   modelului, care decide pentru fiecare *potrivit* (tratează aceeași problemă juridică),
   *posibil* sau *nu*, cu pagina (la o culegere, pagina speței care răspunde) și motivul (în
   limba română).
5. Răspunsul este verificat: identificatori necunoscuți eliminați, pagini limitate la
   document; un răspuns invalid înseamnă „posibil” pentru toți.
6. Potrivirile sunt ordonate de la cea mai nouă, iar cele posibile apar dedesubt. Fără model,
   se afișează cele mai apropiate 10, în ordinea relevanței.

## 4. Modele de limbaj

Setările din fila **Setări** sunt păstrate în tabelul `settings` (cheia `llm`) și au
prioritate față de `.env`.

| Furnizor | Implementare |
|---|---|
| Local | `app/llm/ollama_llm.py`: `/api/chat` cu `format` (schema JSON), `num_ctx` 8192, `keep_alive` 30m |
| Online, compatibil OpenAI | `app/llm/online_llm.py`: `json_schema`, apoi `json_object`, apoi doar instrucțiuni; modul care funcționează este reținut. OpenRouter: doar modelele `:free` |
| Anthropic Claude | `app/llm/anthropic_llm.py`: SDK-ul oficial `anthropic`, cu `output_config.format` (schemă JSON) și `effort: low` |
| Fără model | `NoLLM` din `app/llm/base.py` |

Serviciile disponibile sunt definite în `app/llm/config.py` (`ONLINE_SERVICES`). Fiecare
căutare poate folosi alt model (`POST /api/search` cu `model`), listat de
`GET /api/search/models`.

## 5. Securitate: fără autentificare, doar local

Aplicația nu are parolă; este gândită pentru un singur calculator:

- Serverul ascultă doar pe `127.0.0.1` (în Docker, portul este publicat doar pe `127.0.0.1`).
- `app/guard.py` refuză orice cerere al cărei antet `Host` nu este în `ALLOWED_HOSTS`
  (implicit `127.0.0.1`, `localhost`, `::1`). Aceasta împiedică *DNS rebinding*: un site care își
  îndreaptă propriul domeniu spre 127.0.0.1 nu poate citi arhiva.
- Cererile care modifică ceva (POST, PUT, PATCH, DELETE) sunt acceptate doar dacă `Origin`
  coincide cu adresa aplicației; `Origin: null` sau `Sec-Fetch-Site: cross-site` / `same-site`
  sunt refuzate. Astfel, un formular sau un script de pe alt site nu poate încărca, modifica sau
  șterge documente.
- Citirea datelor de pe alt site este oricum blocată de browser (aplicația nu trimite antete
  CORS).
- Antete: `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`,
  `X-Frame-Options: DENY` (`SAMEORIGIN` pentru vizualizatorul de documente), o politică
  Content-Security-Policy strictă în pagină, `Cache-Control: no-store` pentru API.
- Cheia API a serviciului online este păstrată în `app.db` și nu este trimisă niciodată înapoi
  browserului.
- Jurnalul conține doar identificatorii documentelor, nu numele fișierelor (care conțin adesea
  numele clienților).

**Nu** expuneți aplicația în rețea (schimbând `HOST` sau maparea porturilor): fără
autentificare, oricine din rețea ar avea acces la arhivă.

## 6. Configurare

Setările se citesc din variabile de mediu sau din `.env` (vedeți `.env.example`):

| Variabilă | Implicit | Semnificație |
|---|---|---|
| `HOST` / `PORT` | `127.0.0.1` / `8000` | Unde ascultă serverul fără Docker. Cu Docker, `HOST` este setat de imagine; `PORT` din `.env` schimbă portul publicat |
| `ALLOWED_HOSTS` | `127.0.0.1,localhost,::1` | Numele acceptate în antetul `Host` |
| `DATA_DIR` | `./data` | Baza de date și fișierele (în Docker: `/app/data`, volumul `date`) |
| `LLM_PROVIDER` | `local` | `local`, `online` sau `off`; doar valoarea de pornire |
| `OLLAMA_URL` | `http://localhost:11434` | Serverul Ollama (în Docker Compose: `http://ollama:11434`, fix) |
| `LOCAL_MODEL` | `gemma3:4b` | Orice model instalat în Ollama |
| `ONLINE_SERVICE` | `gemini` | Una dintre cheile din `ONLINE_SERVICES` sau `custom` |
| `ONLINE_URL` | gol | Doar pentru `custom`: adresa compatibilă OpenAI, terminată în `/v1` |
| `ONLINE_API_KEY` / `ONLINE_MODEL` | gol | Pentru modelul online |
| `EMBEDDING_MODEL` | `intfloat/multilingual-e5-base` | Model sentence-transformers local |
| `OCR_LANGS` | `ron+eng` | Limbile Tesseract |
| `DOC_TYPES` | deed_of_sale, mortgage_deed, donation_contract, will, … | Tipurile pe care modelul le poate atribui; nu mai sunt afișate în interfață și nu filtrează căutarea |
| `LOG_QUERIES` | `true` | Salvează căutările în `search_log` |

Nu există limită pentru numărul sau mărimea fișierelor încărcate. Interfața le trimite în
grupuri de cel mult 20 de fișiere sau 200 MB, doar pentru afișarea progresului.

Tot textul interfeței este în `app/static/strings.js`; mesajele de eroare ale serverului sunt
în fișierele Python din `app/`.

## 7. Rulare fără Docker

Necesită Python 3.11+, `tesseract` (cu datele `ron` și `eng`) și `ghostscript` pentru OCR,
LibreOffice (`soffice`) pentru fișierele Word și [Ollama](https://ollama.com) pentru modelul
local.

```bash
python -m venv .venv
.venv/bin/pip install torch --index-url https://download.pytorch.org/whl/cpu
.venv/bin/pip install -r requirements.txt
cp .env.example .env
ollama pull gemma3:4b
.venv/bin/python -m app.main
```

La prima pornire se descarcă modelul de indexare (aproximativ 1,1 GB) în memoria cache
Hugging Face. Fără LibreOffice, fișierele Word se pot vizualiza doar ca text simplu; fără
Tesseract, paginile scanate și imaginile eșuează cu un mesaj clar.

Importul unui folder: `.venv/bin/python -m app.import_folder /cale/arhiva` (`--no-wait` doar
pune fișierele în coadă).

## 8. Izolare completă de internet

Cu modelul local, aplicația nu are nevoie de internet după instalare. Pentru a garanta acest
lucru, puneți ambele containere într-o rețea internă, adăugând în `docker-compose.yml`:

```yaml
networks:
  default:
    internal: true
```

Atenție: într-o rețea `internal`, Docker nu mai publică porturile pe calculator. Este nevoie de
un proxy în a doua rețea (sau de rularea aplicației fără Docker, cu Ollama local). Modelul online
și descărcarea de modele noi nu mai funcționează, intenționat.

## 9. Teste și evaluare

```bash
.venv/bin/python -m pytest -q                  # sau: docker compose run --rm app python -m pytest -q
python -m tests.fixtures.generate              # 38 de documente fictive (8 în română)
python -m tests.run_eval                       # le importă în ./data-eval și afișează rezultatele
python -m tests.run_eval --retrieval-only      # la fel, fără model de limbaj
```

Testele folosesc un model de indexare și un model de limbaj false, deci rulează offline, în
câteva secunde. Testele OCR sunt sărite dacă Tesseract nu este instalat. `run_eval` folosește
modelul de indexare real și modelul de limbaj din variabilele de mediu și nu atinge arhiva reală.

Documentele de test sunt **inventate**. Sunt acte notariale (contracte, testamente, procuri),
din versiunea dinaintea trecerii la spețe; testele și evaluarea nu conțin încă spețe. Nu puneți
niciodată documente reale sau spețe cu date personale în `tests/`. `tests/eval_queries.json` asociază fiecărei cereri numele fișierelor așteptate;
cererile reale din `search_log` pot fi adăugate în timp.

## 10. Interfața HTTP

Toate rutele răspund doar cererilor locale (secțiunea 5).

| Rută | Rol |
|---|---|
| `GET /api/health` | Starea: versiune, număr de documente și fragmente, furnizorul modelului |
| `GET /api/session` | Versiunea și tipurile de documente (interfața nu le mai folosește) |
| `POST /api/documents` | Încărcare (multipart `files[]`; opțional `on_duplicate` = `refuse` / `keep` / `replace` și `replace_id`) |
| `GET /api/documents` | Listă paginată (`status`, `doc_type`, `page`, `page_size`, `sort`, `order`) |
| `GET /api/documents/{id}` | Un document |
| `PATCH /api/documents/{id}` | Editare: `title`, `document_date` (și `doc_type`, nefolosit de interfață) |
| `DELETE /api/documents/{id}` | Ștergere |
| `POST /api/documents/{id}/retry` | Reprocesarea unui document eșuat |
| `POST /api/search` | Căutare: `query`, opțional `model: {provider, model}` |
| `GET /api/search/models` | Modelele disponibile pentru căutare |
| `GET`/`PUT /api/settings` | Setările modelului de limbaj |
| `POST /api/settings/test` | Testarea setărilor (o cerere mică, cu o dată în română) |
| `POST /api/settings/models` | Lista modelelor unui serviciu online |
| `POST`/`GET /api/settings/local/pull` | Descărcarea unui model local și progresul ei |
| `GET /files/{id}/view` | `view.pdf` (vizualizare) |
| `GET /files/{id}/original` | Fișierul original |

## 11. Lansarea unei versiuni noi

1. Actualizați `__version__` în `app/__init__.py` și adăugați o secțiune în `CHANGELOG.md`.
2. Rulați testele.
3. Creați o etichetă Git și publicați-o: `git tag v1.1.0 && git push origin v1.1.0`.
4. Pe GitHub, *Releases → Draft a new release*, alegeți eticheta și copiați notele din
   `CHANGELOG.md`. GitHub atașează automat arhivele `.zip` și `.tar.gz` ale codului.

Clienții actualizează dezarhivând noua versiune peste cea veche și rulând `actualizeaza`
(vedeți [Ghidul de instalare](INSTALARE.md#9-actualizarea-la-o-versiune-nouă)).

## 12. Limitări cunoscute

- **Viteza modelului local.** Măsurat pe un laptop Intel i7-1265U, 16 GB RAM, fără placă video
  dedicată, cu `gemma3:4b` și Ollama pe procesorul grafic integrat (Vulkan): aproximativ 25 s
  pe document și 25–75 s pe căutare. Numai pe procesor este de câteva ori mai lent. Cu o placă
  NVIDIA sau cu un model online: câteva secunde.
- **Model local mic, greșeli mici.** `gemma3:4b` a completat corect titlul și data pentru
  toate cele 8 acte de test în română și pentru 6 spețe fictive (cu o mică greșeală de acord
  într-un titlu); motivele de la căutare pot conține uneori mici greșeli.
  `gemma3:12b` este mai precis, dacă memoria permite.
- Modelul local verifică doar primii 8 candidați (online: 15), deci o speță clasată pe
  locurile 9–15 la regăsire nu este afișată.
- **Culegeri.** Rezultatele sunt pe fișier: o culegere apare o singură dată, la pagina speței
  care se potrivește cel mai bine, chiar dacă mai multe spețe din ea sunt relevante. O culegere
  are un singur titlu și o singură dată, folosită la ordonare.
- `#page=N` funcționează în vizualizatoarele PDF din Chrome, Edge și Firefox; Safari îl poate
  ignora.
- Căutarea vectorială este exhaustivă, în NumPy: potrivită până la aproximativ 50.000 de
  fragmente (în jur de 5.000 de fișiere). Peste acest volum, ar trebui folosit sqlite-vec sau
  pgvector.
- Datele numerice ca 03/04/2024 sunt citite zi-lună-an (3 aprilie).
- Testat pe Linux x86-64. Imaginea Docker ar trebui să se construiască și pe Windows (WSL 2) și
  pe Mac cu procesor Apple, dar acestea nu au fost încă verificate.
