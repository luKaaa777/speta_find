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
   - [Folderul arhivei](#folderul-arhivei)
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

Un singur proces Python (FastAPI + uvicorn), un **folder al arhivei** (fișierele spețelor și,
alături, titlurile, datele și indexul lor) și un fișier SQLite cu copia locală a indexului și
setările calculatorului:

| Componentă | Tehnologie |
|---|---|
| Server web și API | FastAPI, uvicorn |
| Interfață | HTML, CSS și JavaScript simplu (fără build), în `app/static/` |
| Bază de date | SQLite în mod WAL, cu FTS5 (`unicode61 remove_diacritics 2`) pentru căutarea după cuvinte |
| Căutare după sens | `intfloat/multilingual-e5-base`, exportul lui ONNX rulat cu ONNX Runtime și `tokenizers` (local, fără PyTorch), căutare vectorială în NumPy |
| Extragerea textului | PDFium (pypdfium2) |
| OCR | Tesseract, apelat direct pentru fiecare pagină scanată (`ron+eng`; imaginea Docker și programul pentru Windows au și `nld`) |
| Conversie Word | LibreOffice (`soffice --headless`), dacă este instalat (Docker), altfel Microsoft Word prin COM (Windows), altfel text simplu |
| Model de limbaj | Ollama (local), servicii compatibile OpenAI, sau Anthropic Claude prin SDK-ul oficial |
| Procesare în fundal | două fire de execuție (text și vectori; detaliile de la modelul de limbaj); sarcinile sunt păstrate în baza de date și supraviețuiesc repornirilor |
| Programul pentru Windows | PyInstaller, pywebview (Microsoft Edge WebView2), pystray, Inno Setup; actualizări semnate Ed25519 (`cryptography`) |

Cu Docker Compose rulează două containere: `app` (imaginea construită din `Dockerfile`) și
`ollama` (imaginea oficială `ollama/ollama`, fără port publicat). Folderul `./arhive` de lângă
aplicație este montat la `/arhive/local` (locația *Acest calculator*); setările și indexul local
sunt în volumul `arhiva-notariala_date` (montat la `/app/data`), iar modelele Ollama în
`arhiva-notariala_modele`. Cu `docker-compose.nas.yml`, un folder SMB este montat de Docker
(volumul `arhiva-notariala_nas`, driver `cifs`) la `/arhive/nas`.
Numele proiectului Compose este fixat (`name: arhiva-notariala`), ca volumele să rămână aceleași
indiferent de numele folderului.

Modelul de indexare este exportul ONNX al `multilingual-e5-base` publicat odată cu modelul, la o
revizie fixă ale cărei fișiere sunt verificate cu sume SHA-256 (`KNOWN_MODELS` în
`app/embeddings.py`). Dă aceiași vectori ca varianta sentence-transformers (cosinus 1,000000 pe
spețe reale), deci arhivele făcute de versiunile anterioare nu se reprocesează. Imaginea Docker
îl conține (`MODELS_DIR=/opt/modele`); în rest se descarcă o singură dată în `DATA_DIR/modele`,
cu progresul în `/api/health`. Până atunci, documentele așteaptă în coadă, iar căutarea
folosește doar cuvintele.

### Programul pentru Windows

`app/desktop.py` rulează aceeași aplicație fără Docker:

- serverul web (uvicorn) într-un fir de execuție, pe `127.0.0.1` și un port liber, afișat într-o
  fereastră pywebview (WebView2); `--fara-fereastra` pornește doar serverul (folosit în CI);
- datele acestui calculator în `%LOCALAPPDATA%\ArhivaNotariala` (`DATA_DIR`): `app.db`, `modele/`,
  `jurnal/aplicatie.log`, `fereastra/` (profilul WebView2), `actualizari/` și un `.env` opțional,
  citit înaintea valorilor implicite; programul în `%LOCALAPPDATA%\Programs\ArhivaNotariala`;
- locații: folderul utilizatorului (*Acest calculator*), `C:\ArhivaNotariala\arhive` al versiunii
  cu Docker, dacă există, locațiile de rețea salvate din alegerea folderului și unitățile de
  rețea; prima arhivă este `Documente\Arhiva Notarială` (`DEFAULT_ARCHIVE`);
- utilizatorul și parola NAS-ului introduse la alegerea folderului sunt scrise în depozitul de
  acreditări Windows cu `CredWriteW` (`app/wincred.py`), ca la „Memorează acreditările” din Explorer;
- o singură copie odată (un blocaj în folderul de date); a doua pornire îi cere primei, prin
  `/api/desktop/show` și un jeton nou la fiecare pornire, în `instanta.json`, să-și aducă fereastra în față;
- închiderea ferestrei oprește programul, în afară de cazul în care sunt sarcini în coadă:
  atunci fereastra se ascunde, iar o pictogramă lângă ceas arată progresul până se golește coada;
- la prima pornire, preia arhiva și NAS-ul versiunii cu Docker (`.env` și `docker-arhiva.json`,
  lăsat de programul de instalare din `/api/archive` al acelei versiuni);
- pornește Ollama (`ollama serve`) dacă este instalat, dar nu rulează, și descarcă modelul
  implicit dacă nu este instalat niciun model.

**Actualizări** (`app/updater.py`): în fiecare oră, programul citește ultima versiune de pe GitHub.
Fiecare versiune are `actualizare.json` (versiunea, numele programului de instalare, mărimea,
SHA-256) și semnătura lui Ed25519, `actualizare.json.sig`; cheia publică este în `app/updater.py`.
Programul de instalare este descărcat doar dacă semnătura este validă și versiunea este mai nouă,
păstrat doar dacă mărimea și SHA-256 corespund, verificat din nou înainte de rulare și pornit la
următoarea pornire cu `/SILENT /PORNESTE=1`. O actualizare care nu se instalează de două ori este
lăsată deoparte până la versiunea următoare.

**Programul de instalare** (`installer/desktop/ArhivaNotariala.iss`): pentru utilizatorul curent
(`PrivilegesRequired=lowest`), deci actualizările nu cer administrator; șterge folderul
`_internal` al versiunii anterioare înainte de copiere, nu atinge folderul de date, instalează
WebView2 dacă lipsește, oferă Ollama și oferă dezinstalarea versiunii cu Docker (care cere o
confirmare de administrator).

## 2. Structura proiectului

```
app/
  main.py            rutele HTTP, pornirea, antetele de securitate
  guard.py           acces doar local (Host, Origin, Sec-Fetch-Site)
  config.py          setările din .env
  db.py              schema SQLite, migrări
  archive.py         folderul arhivei: formatul, scrierea înregistrărilor, sincronizarea, alegerea folderului
  documents.py       adăugare, listare, editare, ștergere, import (comun pentru interfață și linia de comandă)
  storage.py         fișierele originale (în folderul arhivei, sub numele lor) și copiile pentru vizualizare
  embeddings.py      modelul e5 (ONNX Runtime), descărcarea lui și indexul vectorial din memorie
  desktop.py         programul pentru Windows: fereastra, pictograma de lângă ceas, folderul de date, o singură copie
  updater.py         actualizările automate, semnate, ale programului pentru Windows
  diagnostics.py     raportul pentru asistență (Setări › Copiază raportul)
  wincred.py         utilizatorul și parola NAS-ului în depozitul de acreditări Windows
  import_folder.py   importul unui folder din linia de comandă
  ingest/            procesarea documentelor: conversie, extragere, OCR, detalii, fragmente
  search/            căutarea: interpretarea cererii, regăsire, verificare, ordonare
  llm/               adaptoarele pentru modelele de limbaj și setările lor
  static/            interfața; tot textul afișat este în strings.js
installer/           programele de instalare pentru Windows: versiunea cu Docker (ArhivaNotariala.iss, prepare.py) și
  desktop/           programul fără Docker (specificația PyInstaller, scriptul Inno Setup); publica.py semnează versiunile
scripts/
  windows/           instalare, pornire, oprire, backup, restaurare, actualizare (.bat)
  linux-macos/       aceleași, pentru bash
tests/               teste pytest, documente fictive de test, evaluare, verificarea serviciilor online (live_check.py)
docs/                ghiduri și capturi de ecran
```

## 3. Cum funcționează

### Adăugarea unui document

Fiecare fișier este:

1. copiat în folderul arhivei, sub numele lui (curățat de caracterele pe care Windows sau un
   NAS nu le acceptă; la un nume existent se adaugă „ (2)”), în bucăți de 1 MB (fără limită de
   mărime), cu calculul SHA-256 pentru detectarea duplicatelor;
2. convertit într-un PDF pentru vizualizare (DOCX cu LibreOffice sau, pe Windows, cu Microsoft
   Word, altfel ca text simplu; imaginile sunt puse într-o pagină PDF cu Pillow), într-un folder
   temporar local, apoi copiat în `.arhiva/`;
3. citit pagină cu pagină cu PDFium (pypdfium2); fiecare pagină cu sub 25 de caractere este
   redată la 300 dpi și dată lui Tesseract (`-l ron+eng`), al cărui PDF de o pagină (imaginea, cu
   textul recunoscut așezat invizibil peste ea) înlocuiește pagina, apoi textul se extrage din nou;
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
7. indexat: vectori e5 locali și FTS5;
8. publicat în folderul arhivei (vedeți mai jos).

Dacă modelul de limbaj nu răspunde, documentul **nu** eșuează: textul este indexat, titlul
provine din numele fișierului, data din expresiile regulate, tipul este „altele”, iar o notă
cere verificarea detaliilor.

### Folderul arhivei

Formatul 1:

```
<folder>/                      fișierele spețelor, sub numele lor (subfolderele sunt permise)
<folder>/Șterse/               fișierele șterse din aplicație, cu subfolderul lor
<folder>/.arhiva/arhiva.json   {format, id, created_at, app_version, embedding_model}
<folder>/.arhiva/spete/<uuid>.json       înregistrarea: detaliile, starea, fragmentele (text și pagină)
<folder>/.arhiva/vectori/<uuid>.npy      vectorii fragmentelor (float32, câte un rând pe fragment)
<folder>/.arhiva/vizualizare/<uuid>.pdf  copia pentru vizualizare
```

**De ce nu o bază de date comună.** SQLite nu este sigur pe un folder de rețea (blocările SMB
nu sunt de încredere), iar o bază de date coruptă ar însemna toată arhiva. De aceea în folder
sunt doar fișiere independente, câte unul pe speță, iar fiecare calculator are propria bază de
date SQLite (`DATA_DIR/app.db`), o copie de lucru reconstruită din folder.

- **Scriere.** Fiecare fișier este scris într-un fișier temporar (`.nume.xxxx.part`) și apoi
  înlocuit atomic (`os.replace`). Vectorii și copia de vizualizare sunt scrise înaintea
  înregistrării, deci o înregistrare vizibilă are întotdeauna datele ei. Numele fișierelor noi
  sunt rezervate cu `O_CREAT | O_EXCL`, deci două calculatoare nu pot alege același nume.
- **Sincronizare.** La fiecare 60 de secunde (și la cerere: `POST /api/archive/sync`, fila
  *Toate spețele*), aplicația listează `.arhiva/spete/` și compară semnătura fiecărei
  înregistrări (mărime și `mtime_ns`) cu cea reținută local (`documents.record_sig`).
  Înregistrările noi sau schimbate sunt citite, validate și încărcate (vectorii din `.npy`,
  fără recalculare); documentele a căror înregistrare a dispărut sunt șterse local.
  Documentele pe care acest calculator le are în lucru sunt sărite.
- **Procesare.** Doar calculatorul care a adăugat un fișier îl procesează. Starea
  (`queued` → `processing` → `ready`/`failed`) este publicată în înregistrare la fiecare pas.
  O înregistrare rămasă `queued`/`processing` mai mult de 30 de minute fără ca acest calculator
  să o aibă în lucru poate fi preluată cu `POST /api/documents/{id}/retry` (câmpul `can_retry`).
- **Două etape.** Sarcina `ingest` face copia de vizualizare, OCR-ul, textul și vectorii;
  documentul devine `ready` (vizibil și căutabil) cu detalii rapide: numele fișierului ca titlu
  și data găsită în text. Dacă este ales un model de limbaj, documentul primește
  `details = 'pending'` și o sarcină `details` (cu textul pe care îl citește modelul, în
  `jobs.payload`), rulată de al doilea fir: modelul completează titlul, tipul, data și părțile,
  apoi înregistrarea este publicată din nou. Pe un calculator fără placă grafică, apelul
  modelului ocupă cea mai mare parte a timpului; așa, documentul următor este procesat între
  timp. Ce a corectat personalul de mână rămâne: titlul și tipul sunt notate în
  `documents.edited` (și în înregistrarea din folder), data prin `date_source = 'manual'`. Dacă
  modelul nu răspunde, documentul își păstrează detaliile. Sarcinile `details` așteaptă cât
  timp rulează o căutare sau se descarcă modelul.
- **Recompletarea detaliilor** (`POST /api/documents/{id}/details`, sau
  `POST /api/documents/details` pentru toate documentele gata) pune din nou o sarcină
  `details`. Textul pentru model este refăcut din fragmentele păstrate pentru căutare
  (suprapunerile sunt eliminate), deci fișierul nu este procesat din nou.
- **Apelul pentru detalii.** Instrucțiunile fixe (inclusiv lista de tipuri și un exemplu de
  răspuns) sunt la început și identice pentru toate documentele, ca Ollama să le refolosească
  între apeluri; răspunsul este JSON compact, pe un rând (aproximativ jumătate din tokenii unui
  JSON indentat). Jurnalul arată durata fiecărei etape (`Document … ready in …`,
  `Details of document … in …`).
- **Alt model de indexare.** Dacă vectorii au fost calculați cu alt `EMBEDDING_MODEL`, doar ei
  sunt recalculați, din textul fragmentelor; textul nu este extras din nou.
- **Conflicte.** Ultima scriere câștigă. Două editări simultane ale aceleiași spețe păstrează
  ultima salvare.
- **Securitate.** Un folder primit de la altcineva nu este de încredere: identificatorii
  trebuie să fie UUID-uri, `file_path` trebuie să rămână în folder (după rezolvarea căii), iar
  câmpurile, numărul de fragmente și dimensiunile vectorilor sunt limitate și verificate.
  Alegerea folderului este limitată la locațiile din `ARCHIVE_ROOTS`.
- **Compatibilitate.** Un folder cu `format` mai mare decât cel cunoscut este refuzat.
- **Migrare de la 1.0.** La prima pornire, dacă baza de date are documente fără `file_path`,
  fișierele din `DATA_DIR/files/{id}/` sunt copiate în folderul arhivei implicite, sub numele
  lor originale, cu vectorii din baza de date. Folderul vechi este lăsat pe loc.

Setările modelului de limbaj, cheia API și istoricul căutărilor (`search_log`) rămân doar în
baza de date locală.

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
| Online, compatibil OpenAI (detaliile: 3 documente deodată, `worker.DETAILS_THREADS_ONLINE`) | `app/llm/online_llm.py`: `json_schema`, apoi `json_object`, apoi doar instrucțiuni; modul care funcționează este reținut. La 500/502/503/504 (serviciu supraîncărcat) cererea este reluată de două ori, după 3 și 10 s |
| Anthropic Claude | `app/llm/anthropic_llm.py`: SDK-ul oficial `anthropic`, cu `output_config.format` (schemă JSON) și `effort: low` |
| Fără model | `NoLLM` din `app/llm/base.py` |

Serviciile disponibile sunt definite în `app/llm/config.py` (`ONLINE_SERVICES`): Gemini,
Mistral, Anthropic, OpenAI, DeepSeek și xAI. Modelul online nu este ales de personal:
`app/llm/pick.py` ia din lista de modele a cheii cel mai nou model rapid stabil (o versiune *preview* doar dacă nu există alta; tiparele `fast` ale
serviciului, de exemplu Gemini Flash, GPT mini, Claude Haiku), îl verifică printr-o cerere mică
și trece la următorul dacă serviciul îl refuză. Se face la salvarea setărilor și din nou la
pornire, cel mult o dată pe zi (`pick.CHECK_EVERY`; din nou imediat dacă s-au schimbat serviciile sau cheile), ca un model retras să fie înlocuit singur; apoi, tot la pornire, spețele cu
detaliile necompletate (eroare salvată) sunt citite din nou (`documents.retry_missing_details`). Un serviciu salvat care nu mai este
oferit trebuie configurat din nou. Fiecare
căutare poate folosi alt model (`POST /api/search` cu `model`), listat de
`GET /api/search/models`.

**Servicii de rezervă.** Pentru modelul online, `get_llm()` întoarce un `FallbackLLM`
(`app/llm/base.py`): serviciul principal, apoi serviciile de rezervă (`backup_keys` și
`backup_models` din setări, în ordinea adăugării; modelul lor este ales tot de `pick.py`, la
adăugare și la pornire, o dată pe zi), apoi modelul local (`local_model`, Ollama pornit dacă este
instalat). Se trece la următorul doar la `Unavailable`: `QuotaExhausted` (429, 402, sau 400/403
cu un mesaj despre credit, cotă sau sold; la Claude `RateLimitError` și „credit balance”) și
`ServiceBusy` (5xx după reîncercări, 529). Unul care nu a putut răspunde „se odihnește” 10 minute
(este încercat ultimul), apoi este din nou primul. Alte erori ale serviciului principal (cheie
greșită, fără internet) sunt afișate imediat, fără trecere la rezervă. Dacă nimeni nu răspunde,
se afișează eroarea serviciului principal.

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
  browserului. Nu este scrisă în folderul arhivei.
- Conținutul unui folder de arhivă este tratat ca date nesigure (vedeți
  [Folderul arhivei](#folderul-arhivei)).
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
| `DATA_DIR` | `./data` | Baza de date locală: setările, istoricul căutărilor, copia indexului (în Docker: `/app/data`, volumul `date`) |
| `ARCHIVE_ROOTS` | `Acest calculator=DATA_DIR/arhive` | Locațiile în care se pot alege sau crea foldere de arhivă: `Etichetă=cale`, separate prin `;`. Prima este folosită pentru arhiva implicită. În Docker: `Acest calculator=/arhive/local` și, cu NAS, `NAS=/arhive/nas` |
| `LLM_PROVIDER` | `local` | `local`, `online` sau `off`; doar valoarea de pornire |
| `OLLAMA_URL` | `http://localhost:11434` | Serverul Ollama (în Docker Compose: `http://ollama:11434`, fix) |
| `LOCAL_MODEL` | `gemma3:4b` | Orice model instalat în Ollama |
| `ONLINE_SERVICE` | `gemini` | Una dintre cheile din `ONLINE_SERVICES` |
| `ONLINE_API_KEY` | gol | Pentru serviciul online; modelul este ales de aplicație |
| `EMBEDDING_MODEL` | `intfloat/multilingual-e5-base` | Un model cu export ONNX în depozitul lui (`onnx/model.onnx`, `onnx/tokenizer.json`); doar cel implicit are fișierele fixate și verificate |
| `MODELS_DIR` | `DATA_DIR/modele` | Unde sunt păstrate fișierele modelului de indexare (Docker: `/opt/modele`, incluse) |
| `OCR_LANGS` | `ron+eng` | Limbile Tesseract |
| `TESSERACT_CMD` | `tesseract` din PATH | Programul Tesseract (programul pentru Windows îl setează la propria copie) |
| `ACTUALIZARI_AUTOMATE` | `1` | Programul pentru Windows: `0` oprește actualizările automate (și din Setări) |
| `DOC_TYPES` | deed_of_sale, mortgage_deed, donation_contract, will, … | Tipurile pe care modelul le poate atribui; nu mai sunt afișate în interfață și nu filtrează căutarea |
| `LOG_QUERIES` | `true` | Salvează căutările în `search_log` |

Nu există limită pentru numărul sau mărimea fișierelor încărcate. Interfața le trimite în
grupuri de cel mult 20 de fișiere sau 200 MB, doar pentru afișarea progresului.

Tot textul interfeței este în `app/static/strings.js`; mesajele de eroare ale serverului sunt
în fișierele Python din `app/`.

## 7. Rulare fără Docker

Necesită Python 3.11+, `tesseract` (cu datele `ron` și `eng`) pentru OCR, LibreOffice
(`soffice`) pentru fișierele Word și [Ollama](https://ollama.com) pentru modelul local.

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
ollama pull gemma3:4b
.venv/bin/python -m app.main
```

La prima pornire se descarcă modelul de indexare (aproximativ 1,1 GB) în `DATA_DIR/modele`.
`python -m app.desktop` pornește în schimb programul pentru Windows (cu `pip install -r
installer/desktop/requirements-desktop.txt`). Fără LibreOffice, fișierele Word se pot vizualiza doar ca text simplu; fără
Tesseract, paginile scanate și imaginile eșuează cu un mesaj clar.

Importul unui folder din afara arhivei: `.venv/bin/python -m app.import_folder /cale/folder`
(`--no-wait` doar pune fișierele în coadă). Fișierele sunt copiate în folderul arhivei. Pentru
fișiere aflate deja în folderul arhivei se folosește `POST /api/archive/import` (butonul
*Importă fișierele din folder*).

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
GEMINI_API_KEY=... python -m tests.live_check  # serviciile online, de-adevăratelea (vedeți mai jos)
```

Testele folosesc un model de indexare și un model de limbaj false, deci rulează offline, în
câteva secunde. Testele OCR sunt sărite dacă Tesseract nu este instalat. `run_eval` folosește
modelul de indexare real și modelul de limbaj din variabilele de mediu și nu atinge arhiva reală.

Documentele de test sunt **inventate**. Sunt acte notariale (contracte, testamente, procuri),
din versiunea dinaintea trecerii la spețe; testele și evaluarea nu conțin încă spețe. Nu puneți
niciodată documente reale sau spețe cu date personale în `tests/`. `tests/eval_queries.json` asociază fiecărei cereri numele fișierelor așteptate;
cererile reale din `search_log` pot fi adăugate în timp.

`tests/live_check.py` face, pentru fiecare serviciu online cu o cheie în mediu (`GEMINI_API_KEY`,
`MISTRAL_API_KEY`, `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `DEEPSEEK_API_KEY`, `XAI_API_KEY`),
ce face aplicația la salvarea cheii: citește lista de modele, păstrează modelele rapide
(tiparele din `app/llm/config.py`), alege unul și citește cu el detaliile unui document de test
(`--pdf` pentru altul). Eșuează dacă un serviciu și-a redenumit modelele rapide sau nu răspunde.
Rulați-l înainte de fiecare versiune nouă; fluxul `.github/workflows/live-check.yml` îl rulează
și în fiecare luni, pentru cheile puse în *Settings › Secrets and variables › Actions* ale
depozitului (fără nicio cheie, nu verifică nimic).

## 10. Interfața HTTP

Toate rutele răspund doar cererilor locale (secțiunea 5).

| Rută | Rol |
|---|---|
| `GET /api/health` | Starea: versiune, număr de documente și fragmente, furnizorul modelului, dacă o arhivă este deschisă |
| `GET /api/session` | Versiunea și tipurile de documente (interfața nu le mai folosește) |
| `POST /api/documents` | Încărcare (multipart `files[]`; opțional `on_duplicate` = `refuse` / `keep` / `replace` și `replace_id`) |
| `GET /api/documents` | Listă paginată (`status`, `doc_type`, `page`, `page_size`, `sort`, `order`, `q`: cuvinte căutate în titlu, numele fișierului, părți, numere și adrese, fără diacritice) |
| `GET /api/documents/{id}` | Un document |
| `PATCH /api/documents/{id}` | Editare: `title`, `document_date` (și `doc_type`, nefolosit de interfață) |
| `DELETE /api/documents/{id}` | Ștergere: fișierul este mutat în `Șterse/`, înregistrarea și datele derivate sunt șterse |
| `POST /api/documents/{id}/details` | Modelul de limbaj citește din nou documentul (corecturile manuale rămân) |
| `POST /api/documents/details` | La fel, pentru toate documentele gata; răspunde cu `queued` |
| `POST /api/documents/retry-failed` | Butonul *Reîncearcă erorile*: reprocesează fișierele eșuate și citește din nou detaliile lipsă |
| `POST /api/documents/{id}/retry` | Reprocesarea unui document eșuat sau a unuia lăsat neterminat de alt calculator (`can_retry`) |
| `GET /api/archive` | Arhiva deschisă: locul, numărul de documente, eroarea curentă, locațiile |
| `GET /api/archive/browse` | Conținutul unui folder (`root`, `path`): subfoldere, dacă sunt arhive |
| `POST /api/archive/folders` | Crearea unui folder (`root`, `path`, `name`) |
| `POST /api/archive/open` | Deschiderea unui folder ca arhivă (`root`, `path`); 409 la trecerea la altă arhivă cât timp acest calculator mai procesează fișiere |
| `POST /api/archive/sync` | Sincronizare imediată; răspunde cu `added`, `updated`, `removed` |
| `POST /api/archive/import` | Adăugarea fișierelor din folderul arhivei care nu sunt încă în arhivă |
| `POST /api/search` | Căutare: `query`, opțional `model: {provider, model}` |
| `GET /api/search/models` | Modelele disponibile pentru căutare |
| `GET`/`PUT /api/settings` | Setările modelului de limbaj |
| `POST /api/settings/backups`, `DELETE /api/settings/backups/{serviciu}` | Adăugarea (`service`, `key`; modelul este ales și verificat) și eliminarea unui serviciu de rezervă |
| `POST /api/settings/test` | Testarea setărilor (o cerere mică, cu o dată în română) |
| `POST /api/settings/models` | Modelele instalate în Ollama (modelul online îl alege aplicația) |
| `GET /api/diagnostics` | Raportul pentru asistență, ca text (butonul *Copiază raportul*) |
| `GET /api/updates`, `POST /api/updates/check`, `POST /api/updates/automatic` | Actualizările programului pentru Windows |
| `POST`/`GET /api/settings/local/pull` | Descărcarea unui model local și progresul ei |
| `GET /files/{id}/view` | `view.pdf` (vizualizare) |
| `GET /files/{id}/original` | Fișierul original |

## 11. Lansarea unei versiuni noi

1. Actualizați `__version__` în `app/__init__.py` și adăugați o secțiune în `CHANGELOG.md`.
2. Rulați testele și `python -m tests.live_check` cu cel puțin o cheie reală.
3. Creați o etichetă Git și publicați-o: `git tag v1.3.0 && git push origin v1.3.0`. Pentru o
   versiune de probă: `v1.3.0-rc.1`.
4. După ce fluxul s-a terminat, semnați și publicați versiunea de pe calculatorul autorului:
   `python installer/publica.py v1.3.0`.

Fluxul `.github/workflows/release.yml`:

- publică imaginea aplicației la `ghcr.io/lukaaa777/speta_find:<versiune>` (și `latest`, doar
  pentru versiunile finale);
- construiește programul pentru Windows pe Windows: rulează testele acolo, construiește
  `ArhivaNotariala.exe` cu PyInstaller și Tesseract din Chocolatey, plus datele de limbă
  `tessdata_fast` 4.1.0, apoi testează programul construit (un PDF scanat, un fișier Word și un PDF
  cu text adăugate, căutarea, fereastra, a doua pornire) și programul lui de instalare
  `ArhivaNotariala-Setup.exe` (instalare, actualizare, dezinstalare, reinstalare, cu folderul de
  date și `.env` păstrate, și repornirea după o actualizare automată);
- construiește și testează programul de instalare al versiunii cu Docker,
  `ArhivaNotariala-Docker-Setup.exe` (`installer/prepare.py`, `installer/ArhivaNotariala.iss`,
  `/NODOCKER=1`);
- creează pe GitHub o **ciornă** de versiune, cu ambele programe de instalare și notele din
  `CHANGELOG.md`.

`installer/publica.py` descarcă programul de instalare din ciornă, scrie și semnează
`actualizare.json` cu cheia privată (`~/.config/arhiva-notariala/cheie-actualizari.pem` sau
`ARHIVA_CHEIE`), încarcă ambele fișiere și publică versiunea (versiunile `-rc` ca *pre-release*,
pe care `releases/latest` și actualizările automate le ignoră). `python installer/publica.py cheie`
a creat cheia o singură dată și a scris partea ei publică în `app/updater.py`. **Cheia privată
trebuie păstrată într-o copie de siguranță și nu se dă nimănui și nu se pune în depozit:**
programele instalate acceptă doar actualizări semnate cu ea, deci fără ea fiecare calculator
trebuie să instaleze o dată manual versiunea următoare (cu o cheie nouă).

La fiecare modificare a aplicației sau a programelor de instalare, același flux le construiește
și le testează pe amândouă, fără să publice nimic. Pachetul de imagini de pe GitHub trebuie să fie
**public**.

Programele de instalare nu sunt semnate cu un certificat de cod, deci Windows afișează
avertismentul SmartScreen la prima rulare. (Actualizările automate nu sunt afectate: programul
verifică propria semnătură.)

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
- **Folderul arhivei.** Fișierele redenumite sau mutate în afara aplicației nu sunt urmărite
  (speța rămâne, dar originalul nu se mai deschide), iar fișierele puse în folder în afara
  aplicației sunt adăugate doar cu *Importă fișierele din folder*. Modificările de pe alte
  calculatoare apar după cel mult un minut. Două copii ale aceluiași folder modificate separat
  nu se unesc.
- **NAS.** Testat cu două instanțe Docker pe același folder (montat local), nu încă pe un NAS
  real prin SMB. Dacă NAS-ul nu este accesibil la pornire, containerul nu pornește (Docker nu
  poate monta volumul).
- **Programul pentru Windows** este construit și testat automat pe un server Windows (GitHub
  Actions), dar nu încă pe un calculator de birou. Conversia fișierelor Word cu Microsoft Word nu
  este acoperită de aceste teste (acolo nu există Office): fără Word, sau dacă eșuează, textul
  este păstrat fără aspect. Programele de instalare nu sunt semnate cu un certificat de cod.
- **Programul de instalare al versiunii cu Docker** este construit și testat automat (fără
  Docker), dar instalarea Docker Desktop depinde de calculator (virtualizare, WSL). Imaginea
  publicată este doar `linux/amd64` (calculatoare Intel/AMD).
- Testat pe Linux x86-64. Imaginea Docker ar trebui să se construiască și pe Windows (WSL 2) și
  pe Mac cu procesor Apple, dar acestea nu au fost încă verificate.
