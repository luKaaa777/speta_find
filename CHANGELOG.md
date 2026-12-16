# Istoricul versiunilor

<sub>[English](#english) · **Română**</sub>

Formatul urmează [Keep a Changelog](https://keepachangelog.com/ro/1.1.0/), iar numerotarea
versiunilor urmează [Semantic Versioning](https://semver.org/lang/ro/).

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
