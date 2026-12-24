# Istoricul versiunilor

<sub>[English](#english) · **Română**</sub>

Formatul urmează [Keep a Changelog](https://keepachangelog.com/ro/1.1.0/), iar numerotarea
versiunilor urmează [Semantic Versioning](https://semver.org/lang/ro/).

## 1.7.1 - 2026-12-24

### Adăugat
- Versiunea aplicației se vede mereu sus, lângă numele aplicației.

### Îmbunătățit
- Cu un model online, detaliile spețelor se completează câte trei deodată: importurile mari și
  „Recompletează detaliile la toate” merg de până la trei ori mai repede.
- O căutare nu mai așteaptă până se termină indexarea unui fișier mare adăugat în același timp.
- Modelul online este verificat la pornire cel mult o dată pe zi (mai puține cereri din limita
  gratuită, pornire mai rapidă).

## 1.7.0 - 2026-12-22

### Adăugat
- Servicii de rezervă (Setări › Servicii de rezervă): când cererile serviciului online se termină
  sau serverele lui sunt supraîncărcate, aplicația trece singură la următorul serviciu cu cheie
  salvată, iar la final la modelul local (dacă Ollama și modelul sunt instalate). După câteva
  minute revine singură la serviciul principal.
- Dacă alegeți alt serviciu principal, cheia celui vechi devine prima rezervă, în loc să se piardă.

## 1.6.3 - 2026-12-21

### Adăugat
- În Setări, butonul „Copiază raportul”: copiază un raport pentru cel care vă ajută (versiunea,
  serviciul și modelul, spețele cu erori, ce a răspuns serviciul online, ultimele mesaje ale
  aplicației). Se lipește (Ctrl+V) într-un e-mail. Cheia API nu apare în raport.

### Reparat
- În programul pentru Windows, „Descarcă originalul” salvează din nou fișierul.
- O cheie Google Gemini greșită este semnalată ca atare, nu ca „eroare (400)”.

## 1.6.2 - 2026-12-21

### Adăugat
- La fiecare pornire, aplicația completează singură detaliile spețelor la care nu au fost
  completate data trecută (de exemplu când serverele Google Gemini erau supraîncărcate sau
  Ollama nu rula). Nu mai trebuie apăsat „Reîncearcă erorile” pentru ele.

## 1.6.1 - 2026-12-21

### Adăugat
- **Butonul „Reîncearcă erorile”** în *Toate spețele*: reia dintr-o dată fișierele eșuate și
  completează detaliile spețelor la care nu au fost completate.

### Reparat
- Când serverele serviciului online sunt supraîncărcate (eroarea 503 de la Google Gemini, 529
  de la Claude), aplicația reîncearcă singură de două ori, după 3 și 10 secunde. Dacă tot nu
  merge, mesajul spune clar că problema este la serviciu (de exemplu la Google Gemini), nu în
  aplicație, și că detaliile se reiau cu „Reîncearcă erorile”.
- Alegerea automată a modelului ia un model stabil înaintea unei versiuni *preview* mai noi;
  versiunile *preview* sunt cele mai des supraîncărcate.

## 1.6.0 - 2026-12-19

### Modificat
- **Modelul online este ales automat.** În Setări se aleg doar serviciul și cheia API; la
  salvare, aplicația ia cel mai nou model rapid pe care îl oferă cheia (de exemplu Gemini
  Flash, Claude Haiku, GPT mini) și verifică dacă răspunde. La fiecare pornire verifică din
  nou, trece singură la un model mai nou și înlocuiește un model retras de serviciu. Așa nu
  mai poate fi ales din greșeală un model care nu funcționează (cum a fost „antigravity”).
- Serviciile online oferite sunt Google Gemini, Mistral, Anthropic Claude, OpenAI, DeepSeek
  și xAI Grok. Groq, OpenRouter, Cerebras, Hugging Face, Together AI și opțiunea „Altul” au
  fost scoase; un calculator care folosea unul dintre ele cere o nouă configurare în Setări.
- Ghidul de utilizare descrie alegerea automată a modelului, verificarea orară a
  actualizărilor și temele de sărbători.

## 1.5.1 - 2026-12-18

### Modificat
- Programul verifică dacă există actualizări în fiecare oră, nu la 12 ore, ca reparațiile să
  ajungă mai repede. Actualizarea se instalează tot la următoarea pornire.

## 1.5.0 - 2026-12-18

### Adăugat
- **Teme de sărbători.** Aplicația își schimbă singură culorile și pune un semn lângă nume:
  de Crăciun (1 decembrie - 1 ianuarie) 🎄, de Halloween (20 octombrie - 1 noiembrie) 🎃 și
  de Paște (de la Florii până în a doua zi de Paște, după calendarul ortodox) 🐣. Merge și
  în modul luminos, și în cel întunecat.

## 1.4.1 - 2026-12-18

### Reparat
- Lista de modele Google Gemini din Setări nu mai oferă agenții Gemini (de exemplu
  „antigravity”). Aceștia nu pot completa detaliile: fiecare fișier primea eroarea 400. Dacă
  un astfel de agent este ales, alegeți în Setări un model Gemini obișnuit și apoi
  „Recompletează detaliile”.

## 1.4.0 - 2026-12-17

### Adăugat
- **Căutare în lista „Toate spețele”.** O casetă de căutare restrânge lista după titlu, numele
  fișierului, părți, numere de înregistrare și adrese, fără să conteze literele mari și
  diacriticele.
- **Recompletează detaliile**, pentru o speță sau pentru toate: modelul de limbaj citește din
  nou fișierele și completează titlul, tipul, data și părțile (de exemplu după alegerea unui
  model mai bun). Corecturile făcute de mână se păstrează; fișierele nu sunt procesate din nou.

### Modificat
- Programul verifică dacă există actualizări la fiecare 12 ore, nu o dată pe zi.
- Când modelul de limbaj nu răspunde (de exemplu la limita unui plan gratuit), speța își
  păstrează detaliile pe care le avea.

## 1.3.3 - 2026-12-17

### Modificat
- **Fișierele noi pot fi căutate mult mai repede.** Un fișier ajunge *Gata* după ce textul și
  indexul de căutare sunt făcute, de obicei în câteva secunde, fără să mai aștepte modelul de
  limbaj. Titlul, tipul și data sunt completate apoi în fundal, iar între timp fișierul
  următor este deja procesat. O corectură făcută între timp nu este suprascrisă.
- Modelul de limbaj completează detaliile mai repede: răspunde pe scurt (JSON compact) și
  refolosește instrucțiunile fixe de la un fișier la altul.
- Jurnalul arată cât a durat fiecare etapă a procesării.

## 1.3.0 - 2026-12-17

### Adăugat
- **Program pentru Windows, fără Docker.** `ArhivaNotariala-Setup.exe` instalează acum aplicația
  ca program obișnuit, cu fereastra ei, pentru utilizatorul Windows curent: fără Docker, fără WSL,
  fără drepturi de administrator și fără repornirea calculatorului. Recunoașterea textului
  (Tesseract) este inclusă; Ollama, pentru modelul de limbaj local, se instalează opțional.
- **Actualizări automate.** Programul verifică o dată pe zi dacă există o versiune nouă, o
  descarcă în fundal și o instalează la următoarea pornire. Sunt acceptate doar versiunile
  semnate de autor. Se pot opri din **Setări › Actualizări**.
- **Locații de rețea** în alegerea folderului arhivei: adresa NAS-ului (de exemplu
  `\\192.168.2.5\Agnes`), cu utilizatorul și parola lui, reținute de Windows. Unitățile de
  rețea (de exemplu `Z:`) apar singure. Fișierul `.env` nu mai este necesar pentru NAS.
- La prima pornire, programul deschide arhiva folosită de versiunea cu Docker și preia NAS-ul
  din `.env`-ul ei. Programul de instalare poate dezinstala versiunea cu Docker; spețele,
  copiile de siguranță și setările ei rămân.
- Fișierele Word sunt convertite cu Microsoft Word, dacă este instalat, cu aspectul lor.
- Închiderea ferestrei în timp ce se procesează spețe lasă programul lângă ceas până termină.

### Modificat
- Modelul de căutare rulează pe ONNX Runtime în locul PyTorch: aceleași rezultate (vectori
  identici, deci arhivele existente nu se reprocesează), o instalare mult mai mică. Modelul se
  descarcă o singură dată, la prima pornire, iar până atunci căutarea după cuvinte funcționează.
- Recunoașterea textului apelează direct Tesseract, fără OCRmyPDF și Ghostscript.
- Versiunea cu Docker rămâne disponibilă, ca `ArhivaNotariala-Docker-Setup.exe`, și pentru
  macOS și Linux.

## 1.2.1 - 2026-12-16

### Reparat
- Alegerea folderului pe un NAS nu mai eșuează cu „Ceva nu a mers bine pe server” când un
  folder partajat conține subfoldere pe care utilizatorul NAS nu le poate deschide. Un folder
  în care aplicația nu poate scrie afișează acum un mesaj clar.

## 1.2.0 - 2026-12-13

### Adăugat
- **Program de instalare pentru Windows**: `ArhivaNotariala-Setup.exe`, atașat fiecărei
  versiuni. Instalează Docker Desktop dacă lipsește, pune aplicația în `C:\ArhivaNotariala` și
  creează scurtăturile. Nu mai este nevoie de dezarhivare, de redenumirea folderului sau de
  rularea scripturilor.
- Aplicația este publicată gata construită la fiecare versiune, deci nu mai este construită pe
  calculatorul biroului (fără cele 20–40 de minute de construire).
- Actualizare prin rularea noului program de instalare, cu o copie de siguranță făcută înainte.
- Pictogramă pentru aplicație.

### Modificat
- Scurtătura și scriptul `porneste` pornesc și Docker Desktop, dacă nu rulează, și descarcă
  modelul de limbaj la prima pornire.

## 1.1.0 - 2026-12-13

### Adăugat
- **Folderul arhivei.** Spețele sunt păstrate într-un folder ales de utilizator, ca fișiere
  obișnuite, sub numele lor. Titlurile, datele și indexul de căutare sunt păstrate alături, în
  subfolderul ascuns `.arhiva`, deci un folder copiat pe alt calculator se deschide imediat,
  fără o nouă procesare.
- Alegerea și crearea folderului din **Setări › Arhiva**, numele arhivei deschise în bara de sus.
- **Arhiva pe NAS**: mai multe calculatoare folosesc același folder; fiecare vede spețele
  adăugate de celelalte în cel mult un minut, iar un fișier este procesat o singură dată.
  Configurare din `.env` (`docker-compose.nas.yml`).
- **Importă fișierele din folder**: adaugă fișierele puse direct în folderul arhivei.
- Un fișier lăsat neterminat de un calculator oprit poate fi reprocesat de pe alt calculator.

### Modificat
- Ștergerea mută fișierul în subfolderul **Șterse** al arhivei, de unde poate fi recuperat.
- Spețele existente sunt mutate automat în folderul arhivei la prima pornire, fără o nouă
  procesare.
- Copiile de siguranță includ folderul `arhive`; copiile făcute cu 1.0 se pot restaura în
  continuare.
- Extragerea textului folosește PDFium (pypdfium2) în locul PyMuPDF, ca toate componentele să
  aibă licențe permisive.

## 1.0.0 - 2026-12-12

Prima versiune.

### Arhivă
- Arhivă de spețe notariale: adăugarea fișierelor PDF, Word (.docx), JPG și PNG, oricâte odată,
  de orice mărime, fiecare cu o singură speță sau cu o culegere.
- Recunoașterea textului din scanări și fotografii (OCR în limba română).
- Completarea automată a titlului (problema juridică a speței) și a datei, inclusiv din formule
  notariale ca „anul 2024, luna martie, ziua 18”. Spețele nu trebuie împărțite pe categorii.
- Fișiere duplicate: alegere între *Păstrează ambele*, *Înlocuiește existentul* și *Renunță*.
- Lista tuturor spețelor, cu ordonare, filtrare după stare, editare, reprocesare și ștergere.

### Căutare
- Căutare după descrierea situației juridice, după cuvinte și după sens, cu verificarea
  rezultatelor de către un model de limbaj și o explicație scurtă, în limba română, pentru
  fiecare rezultat.
- Spețele confirmate sunt ordonate de la cea mai nouă, cu cele posibil relevante dedesubt; cea
  mai nouă se deschide la pagina potrivită (la o culegere, pagina speței care răspunde).
- Alegerea modelului pentru fiecare căutare.

### Modele de limbaj
- Model local (Gemma 3 prin Ollama), implicit: nimic nu părăsește calculatorul.
- Modele online opționale: Google Gemini, Groq, OpenRouter, Mistral, Cerebras, Hugging Face,
  Anthropic Claude, OpenAI, DeepSeek, xAI, Together AI sau orice serviciu compatibil OpenAI.
- Funcționare fără model de limbaj.

### Interfață și instalare
- Interfață în limba română, cu mod luminos și mod întunecat.
- Fără autentificare: aplicația poate fi deschisă doar de pe calculatorul pe care este instalată.
- Instalare cu Docker și scripturi pentru Windows, macOS și Linux: instalare, pornire, oprire,
  copie de siguranță, restaurare, actualizare.
- Ghid de instalare, ghid de utilizare și documentație tehnică în limba română și în limba engleză.

---

## English

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

### 1.7.1 - 2026-12-24

#### Added
- The app's version is always shown at the top, next to its name.

#### Improved
- With an online model, the details of spețe are read three at a time: large imports and
  "Recompletează detaliile la toate" are up to three times faster.
- A search no longer waits for a large file added at the same time to finish indexing.
- The online model is checked at start at most once a day (fewer requests from the free limit,
  faster start).

### 1.7.0 - 2026-12-22

#### Added
- Backup services (Settings › Servicii de rezervă): when the online service runs out of requests
  or its servers are overloaded, the app moves by itself to the next service with a saved key,
  and finally to the local model (if Ollama and the model are installed). After a few minutes it
  goes back to the main service by itself.
- Choosing another main service keeps the old one's key as the first backup instead of losing it.

### 1.6.3 - 2026-12-21

#### Added
- In Settings, the "Copiază raportul" button copies a report for whoever helps you (version,
  service and model, spețe with errors, what the online service answered, the app's latest
  messages), to paste (Ctrl+V) into an e-mail. The API key is not in it.

#### Fixed
- In the Windows program, "Descarcă originalul" (download the original) saves the file again.
- A wrong Google Gemini key is reported as such, not as "error (400)".

### 1.6.2 - 2026-12-21

#### Added
- At every start, the app fills in by itself the details of spețe that did not get them last
  time (when Google Gemini's servers were overloaded or Ollama was not running, say). There is
  no need to press "Reîncearcă erorile" for them any more.

### 1.6.1 - 2026-12-21

#### Added
- **The "Reîncearcă erorile" (Retry errors) button** in *Toate spețele*: takes up failed files
  and fills in the details of spețe that did not get them, all at once.

#### Fixed
- When the online service's servers are overloaded (error 503 from Google Gemini, 529 from
  Claude), the app tries again by itself twice, after 3 and 10 seconds. If that does not help,
  the message says plainly that the problem is on the service's side (Google Gemini's, say),
  not in the app, and that "Reîncearcă erorile" takes the details up again.
- The automatic model choice takes a stable model before a newer *preview* one; previews are
  the most often overloaded.

### 1.6.0 - 2026-12-19

#### Changed
- **The online model is picked automatically.** Settings ask only for the service and the API
  key; on saving, the app takes the newest fast model the key offers (Gemini Flash, Claude
  Haiku, GPT mini, say) and checks that it answers. At each start it checks again, moves to a
  newer model by itself and replaces one the service has retired. A model that does not work
  (as "antigravity" did) can no longer be chosen by mistake.
- The online services offered are Google Gemini, Mistral, Anthropic Claude, OpenAI, DeepSeek
  and xAI Grok. Groq, OpenRouter, Cerebras, Hugging Face, Together AI and the "Altul" (other)
  option were removed; a computer that used one of them asks to be set up again in Settings.
- The user guide describes the automatic model choice, the hourly update check and the holiday
  themes.

### 1.5.1 - 2026-12-18

#### Changed
- The program checks for updates every hour instead of every 12 hours, so fixes arrive sooner.
  An update is still installed at the next start.

### 1.5.0 - 2026-12-18

#### Added
- **Holiday themes.** The app changes its colours by itself and puts a mark beside its name:
  Christmas (1 December - 1 January) 🎄, Halloween (20 October - 1 November) 🎃 and Easter
  (Palm Sunday to Easter Monday, Orthodox calendar) 🐣. In light and dark mode alike.

### 1.4.1 - 2026-12-18

#### Fixed
- The Google Gemini model list in Settings no longer offers Gemini agents (such as
  "antigravity"). They cannot fill in the details: every file got error 400. If such an agent
  is selected, choose a regular Gemini model in Settings, then "Recompletează detaliile".

### 1.4.0 - 2026-12-17

#### Added
- **Search in the "Toate spețele" (All spețe) list.** A search box narrows the list by title,
  file name, parties, registration numbers and addresses, ignoring capitals and diacritics.
- **Recompletează detaliile** (Fill in the details again), for one speță or for all: the
  language model reads the files again and fills in the title, type, date and parties (after
  choosing a better model, say). Corrections made by hand stay; the files are not processed
  again.

#### Changed
- The program checks for updates every 12 hours instead of once a day.
- When the language model does not answer (a free plan's limit, say), the speță keeps the
  details it had.

### 1.3.3 - 2026-12-17

#### Changed
- **New files can be searched much sooner.** A file is *Gata* (Ready) once its text and search
  index are made, usually within seconds, without waiting for the language model. The title,
  type and date are filled in afterwards in the background, while the next file is already
  being processed. A correction made meanwhile is not overwritten.
- The language model fills in the details faster: it answers briefly (compact JSON) and reuses
  the fixed instructions from one file to the next.
- The log shows how long each processing stage took.

### 1.3.0 - 2026-12-17

#### Added
- **A Windows program, without Docker.** `ArhivaNotariala-Setup.exe` now installs the app as an
  ordinary program with its own window, for the current Windows user: no Docker, no WSL, no
  administrator rights and no restart. Text recognition (Tesseract) is included; Ollama, for the
  local language model, is installed optionally.
- **Automatic updates.** Once a day the program looks for a new version, downloads it in the
  background and installs it at the next start. Only versions signed by the author are accepted.
  They can be turned off in **Settings › Updates**.
- **Network locations** in the archive folder chooser: the NAS address (for example
  `\\192.168.2.5\Agnes`), with its user name and password, remembered by Windows. Mapped network
  drives (for example `Z:`) appear by themselves. The `.env` file is no longer needed for the NAS.
- At its first start the program opens the archive the Docker version used and takes over the
  NAS from its `.env`. The installer can uninstall the Docker version; its spețe, backups and
  settings stay.
- Word files are converted with Microsoft Word, when it is installed, keeping their layout.
- Closing the window while spețe are being processed leaves the program next to the clock until
  it is done.

#### Changed
- The search model runs on ONNX Runtime instead of PyTorch: the same results (identical vectors,
  so existing archives are not processed again) and a much smaller installation. The model is
  downloaded once, at the first start; until then keyword search works.
- Text recognition calls Tesseract directly, without OCRmyPDF and Ghostscript.
- The Docker version remains available, as `ArhivaNotariala-Docker-Setup.exe`, and for macOS and
  Linux.

### 1.2.1 - 2026-12-16

#### Fixed
- Choosing a folder on a NAS no longer fails with “Ceva nu a mers bine pe server” (something
  went wrong on the server) when a shared folder holds subfolders the NAS user cannot open. A
  folder the app cannot write to now shows a clear message.

### 1.2.0 - 2026-12-13

#### Added
- **Windows installer**: `ArhivaNotariala-Setup.exe`, attached to every release. It installs
  Docker Desktop if it is missing, puts the app in `C:\ArhivaNotariala` and creates the
  shortcuts. No more unzipping, renaming folders or running scripts.
- The app is published ready-built with every release, so it is no longer built on the office
  computer (no more 20–40 minute build).
- Updating by running the new installer, with a backup made first.
- An icon for the app.

#### Changed
- The shortcut and the `porneste` (start) script also start Docker Desktop when it is not
  running, and download the language model at the first start.

### 1.1.0 - 2026-12-13

#### Added
- **Archive folder.** Spețe are kept in a folder the user chooses, as ordinary files under their
  own names. Titles, dates and the search index are kept next to them, in the hidden `.arhiva`
  subfolder, so a folder copied to another computer opens at once, with nothing processed again.
- Choosing and creating the folder in **Setări › Arhiva**; the open archive's name in the top bar.
- **Archive on a NAS**: several computers use the same folder; each sees the spețe the others
  add within a minute, and every file is processed only once. Set up in `.env`
  (`docker-compose.nas.yml`).
- **Importă fișierele din folder** (import the folder's files): adds files put straight into
  the archive folder.
- A file left unfinished by a computer that was switched off can be processed again from
  another computer.

#### Changed
- Deleting moves the file to the archive's **Șterse** (deleted) subfolder, where it can be
  recovered.
- Existing spețe are moved into the archive folder at the first start, with nothing processed
  again.
- Backups include the `arhive` folder; backups made with 1.0 can still be restored.
- Text extraction uses PDFium (pypdfium2) instead of PyMuPDF, so every component has a
  permissive licence.

### 1.0.0 - 2026-12-12

First release.

#### Archive
- An archive of notarial *spețe* (case studies): add PDF, Word (.docx), JPG and PNG files, any
  number at once, of any size, each holding one speță or a collection.
- Text recognition for scans and photos (Romanian OCR).
- Automatic title (the legal problem of the speță) and date, including notarial formulas such as
  “anul 2024, luna martie, ziua 18”. Spețe need no categories.
- Duplicate files: choose between *Keep both*, *Replace existing* and *Discard*.
- List of all spețe, with sorting, filtering by status, editing, reprocessing and deletion.

#### Search
- Search by describing the legal situation, by keywords and by meaning, with every result
  checked by a language model and a short explanation, in Romanian, for each one.
- Confirmed spețe are ordered newest first, with possibly related ones below; the newest opens
  at the page that matched (for a collection, the page of the speță that answers).
- Model choice for each search.

#### Language models
- Local model (Gemma 3 through Ollama) by default: nothing leaves the computer.
- Optional online models: Google Gemini, Groq, OpenRouter, Mistral, Cerebras, Hugging Face,
  Anthropic Claude, OpenAI, DeepSeek, xAI, Together AI or any OpenAI-compatible service.
- Works without a language model.

#### Interface and installation
- Romanian interface with light and dark mode.
- No login: the app can only be opened from the computer it is installed on.
- Docker installation with scripts for Windows, macOS and Linux: install, start, stop, backup,
  restore, update.
- Installation guide, user guide and technical documentation in Romanian and English.
