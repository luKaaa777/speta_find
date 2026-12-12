<sub>**English** · [Română](../GHID-UTILIZARE.md)</sub>

# User guide: Arhiva Notarială

This guide is for notary office staff. It explains how to add documents, search and correct
details. Installation and maintenance are covered in the [Installation guide](INSTALLATION.md).

The interface is in Romanian. In this guide, each on-screen label is given in **bold Romanian**
with its English meaning in parentheses.

## Contents

1. [In short](#1-in-short)
2. [Opening the app](#2-opening-the-app)
3. [Adding documents](#3-adding-documents)
4. [Searching](#4-searching)
5. [The list of all documents](#5-the-list-of-all-documents)
6. [Correcting a document's details](#6-correcting-a-documents-details)
7. [Choosing the language model](#7-choosing-the-language-model)
8. [Light and dark mode](#8-light-and-dark-mode)
9. [Privacy and data safety](#9-privacy-and-data-safety)
10. [Frequently asked questions](#10-frequently-asked-questions)

---

## 1. In short

1. **Add** documents in the *Adăugare fișiere* (Add files) tab. The app reads them and fills in
   the title, type and date.
2. **Search** in the *Căutare* (Search) tab by describing the document in your own words.
3. **Open** the result: the document appears on the right, at the page that matched.

The app has four tabs in the top bar: **Căutare** (Search), **Adăugare fișiere** (Add files),
**Toate documentele** (All documents) and **Setări** (Settings). On the right of the bar is the
**Mod întunecat** (Dark mode) switch.

---

## 2. Opening the app

Double-click the **Arhiva Notarială** shortcut on the desktop, or open
**<http://127.0.0.1:8000>** in the browser. It works in Chrome, Edge, Firefox and Safari.

There is no password: the app can only be opened from the computer it is installed on. Lock the
computer (Windows: Windows key + L; Mac: Ctrl+Cmd+Q) when you step away, so that no one else can
reach the archive.

Right after the computer starts, the app may need about a minute to become available. If a
message says the server cannot be reached, click **Încearcă din nou** (Try again) after a few
seconds.

---

## 3. Adding documents

![The Add files tab](../imagini/adaugare-fisiere.png)

### How to add

In the **Adăugare fișiere** (Add files) tab:

- **drag** files from File Explorer (Finder) into the dotted box, **or**
- click **Alegeți fișiere** (Choose files) and select them (for a whole folder: Ctrl+A, on a
  Mac Cmd+A).

**PDF, Word (.docx), JPG and PNG** files are accepted, any number at once, of any size. Scans
and photos are read automatically (Romanian text recognition).

### What happens next

Each file appears in the list with its status:

| Status | Meaning |
|---|---|
| **Se încarcă** (Uploading) | The file is being copied into the archive |
| **În așteptare** (Waiting) | Waiting its turn to be read |
| **Se procesează** (Processing) | The app is reading the text, recognising scans and filling in details |
| **Gata** (Ready) | The document is in the archive and can be found by search |
| **Eșuat** (Failed) | The document could not be read; the reason is shown below it |
| **Neadăugat** (Not added) | The file was not added (unsupported type, empty file or duplicate) |

You can keep working in the other tabs, or even close the browser: processing continues in the
background. With the local model, each document usually takes 30 seconds to two minutes; with
an online model, a few seconds.

When a document reaches **Gata** (Ready), check the title, type and date shown. To correct them,
click **Editează** (Edit); see [section 6](#6-correcting-a-documents-details).

**Șterge cele finalizate** (Clear finished) empties the list on screen; the documents stay in
the archive.

### Files already in the archive

If you add a file identical to one already in the archive, it is **not** added automatically.
The message *Acest fișier există deja în arhivă* (this file is already in the archive) appears,
with an **Arată documentul existent** (Show existing document) link and three choices:

| Choice | Effect |
|---|---|
| **Păstrează ambele** (Keep both) | Adds the file as a second copy; the existing document is unchanged |
| **Înlocuiește existentul** (Replace existing) | Deletes the existing document (including details corrected by hand) and adds this one in its place. The app asks for confirmation |
| **Renunță** (Discard) | Does not add the file |

### A document failed

The reason is shown under the document. The most common:

- **Password-protected PDF:** remove the password from the PDF and add it again.
- **Damaged file:** open it on the computer; if it does not open there either, use another
  copy.
- **No readable text found:** the scan is too blurry. Scan again at 300 DPI or more.

Once the problem is solved, click **Reîncearcă** (Retry), or delete the document and add it
again.

---

## 4. Searching

![The Search tab](../imagini/cautare.png)

### How to search

In the **Căutare** (Search) tab, write what you are looking for **in your own words** and click
**Caută** (Search), or press Enter. Examples (requests are normally written in Romanian):

- *contractul de vânzare al apartamentului Popescu din Cluj* (the sale contract for the Popescu
  apartment in Cluj)
- *testamentul lui Gheorghe Popa* (Gheorghe Popa's will)
- *procura dată de Elena Popa în 2023* (the power of attorney given by Elena Popa in 2023)
- *convenția matrimonială Munteanu* (the Munteanu marriage agreement)
- *actul constitutiv Agro Verde SRL* (the articles of association of Agro Verde SRL)
- *ipoteca pe strada Lalelelor nr. 5* (the mortgage on 5 Lalelelor Street)

The request does not need the exact words of the document: the app also searches by meaning.
Requests can be written without diacritics.

### Tips for better results

- Mention the parties' **names** (surname and, if known, first name).
- Mention the **type of deed**: sale contract, mortgage, will, power of attorney, donation,
  inheritance certificate, marriage agreement, articles of association, declaration.
- Add the **address** or **town** when relevant.
- For a period, write the year: *din 2021* (from 2021), *între 2019 și 2022* (between 2019 and
  2022).
- If the document does not turn up, simplify the request, for example to just the name and the
  type.

### The results

- Under the search box: the number of documents found, how long the search took and which model
  checked the results.
- **Rezultate potrivite** (Matches) are the documents that fit the request, ordered **newest to
  oldest** by the date written in the document.
- Each result shows the title, date, type, the matching page and **one sentence explaining why
  it matches**.
- **Posibil legate** (Possibly related), below a divider, are related documents the app cannot
  confirm. Worth a look if the document you want is not among the matches.

The newest match opens automatically **on the right, at the page that matched**. Click another
result to open that one instead. Above the open document:

- **Deschide într-o filă nouă** (Open in new tab): the document, larger, in its own browser tab;
- **Descarcă originalul** (Download original): the file exactly as it was added (PDF, Word or
  image).

For Word documents and images, a PDF copy is shown on the right; the original downloads
unchanged.

### Choosing the model for one search

Next to the search box, the **Model pentru această căutare** (Model for this search) list picks
the model for the current search only:

- the default model (the one in **Setări** (Settings), marked *implicit*, default);
- other downloaded local models (for example a larger one for a hard request);
- the online model, if one is set up;
- **Fără model (rapid)** (No model, fast): results appear instantly but are not checked; they are
  the closest documents by text, in order of relevance.

The browser remembers the last choice. Saving **Setări** (Settings) resets the list to the
default.

---

## 5. The list of all documents

![The All documents tab](../imagini/toate-documentele.png)

The **Toate documentele** (All documents) tab shows the whole archive, 50 documents per page
(**Înapoi** / **Înainte**, Previous / Next, top right).

- **Sorting:** click a column title (*Titlu* Title, *Tip* Type, *Data documentului* Document
  date, *Adăugat* Added, *Stare* Status). A second click reverses the order.
- **Filtering:** the lists at the top left show only documents with a given status (for example
  *Eșuat*, Failed) or of a given type (for example *Testament*, Will).
- **Opening:** click the title.
- **Editează** (Edit): corrects the title, type and date in place.
- **Reîncearcă** (Retry): processes a failed document again.
- **Șterge** (Delete): removes the document from the archive for good. The app asks for
  confirmation. **Deleting cannot be undone** (except by restoring a backup).

Hovering over a date shows where it came from: *data citită din document* (read from the
document), *data găsită în text* (found in the text), *data setată manual* (set by hand) or, when
the document contains no date, *s-a folosit data încărcării* (the upload date was used).

---

## 6. Correcting a document's details

The title, type and date are filled in automatically but can be corrected at any time:

- from the search results: **Editează detaliile** (Edit details);
- from *Toate documentele* (All documents) or the upload list: **Editează** (Edit).

Change **Titlu** (Title), **Tipul documentului** (Document type) or **Data documentului**
(Document date), then click **Salvează** (Save). A date corrected by hand is kept even if the
document is processed again.

The date matters: search results are ordered by it.

---

## 7. Choosing the language model

![The Settings tab](../imagini/setari.png)

The language model is the app's “reader”: it fills in the details of new documents and checks
search results. It is chosen in **Setări** (Settings):

| Choice | What leaves the computer | Speed |
|---|---|---|
| **Model local pe acest calculator** (local model on this computer), the default | Nothing | Without a graphics card: about a minute per search and per document |
| **Model online** (online model) | The first pages of each new document and parts of the documents a search finds | A few seconds |
| **Fără model de limbaj** (no language model) | Nothing | Instant, but results are not checked; titles come from file names |

Text recognition for scans and the search index **always** run on this computer, whatever the
choice.

After any change, click **Testează** (Test), which checks that the model answers correctly, then
**Salvează** (Save). The choice applies to documents added and searches made from then on.

### The local model

The *Adresa Ollama* (Ollama address) and *Model* fields are set at installation and need no
change. Below them, other local models can be downloaded (internet needed once):

- **gemma3:4b**, recommended, installed by default;
- **gemma3:12b**, more accurate, but needs 16 GB of RAM and, in practice, a graphics card;
- **gemma3:1b**, the fastest, for older computers; less accurate in Romanian.

### The online model

> **Important:** with an online model, parts of client documents are sent to the chosen
> service. Free plans may keep the text they receive and use it to train their models; paid
> services usually require a data processing agreement. Check the service's terms, the duty of
> professional secrecy and the GDPR **before** using an online model for client documents.

To set it up:

1. Choose **Model online** (online model).
2. Choose the **Serviciu** (Service). Each is marked *plan gratuit* (free plan: Google Gemini,
   Groq, OpenRouter, Mistral, Cerebras, Hugging Face) or *cu plată* (paid: Anthropic Claude,
   OpenAI, DeepSeek, xAI Grok, Together AI).
3. Click **Obțineți o cheie API** (Get an API key): the service's page opens, where you create an
   account and a key. Paste the key into **Cheie API** (API key).
4. Click **Încarcă modelele** (Load models) and pick a model from the list.
5. Click **Testează** (Test), then **Salvează** (Save).

The key is stored on this computer only and is not shown again after saving. To change it,
type a new one; left empty, the field keeps the existing key.

---

## 8. Light and dark mode

![Search in dark mode](../imagini/cautare-mod-intunecat.png)

The **Mod întunecat** (Dark mode) switch, on the right of the top bar, changes the interface
colours. The browser remembers the choice. Until the first choice, the app follows the
computer's colour setting. Open documents keep their original colours.

---

## 9. Privacy and data safety

- Documents, their details and the search index are kept **on this computer only**.
- With the local model, **no information** is sent over the internet. The app also works with no
  internet connection.
- The app can be opened **only from this computer**: neither other computers on the network nor
  websites open in the browser can reach the archive.
- The app's technical log contains no file names or document content.
- **Backups** are made with the `backup` script (see the
  [Installation guide](INSTALLATION.md#8-backups-and-restore)). Whoever looks after the computer
  should make them regularly and keep copies off the computer.

---

## 10. Frequently asked questions

**Can I use the app from another computer or from a phone?**
No. The archive is only available on the computer it is installed on.

**What if the computer shuts down while documents are being processed?**
Nothing serious. At the next start, processing continues where it stopped.

**Why does a search take almost a minute?**
The local model checks each result on the office computer, which takes time without a graphics
card. For instant results, choose *Fără model (rapid)* (No model, fast) in the list next to the
search box.

**The document exists but does not show up in the search.**
Check in *Toate documentele* (All documents) that its status is **Gata** (Ready). Simplify the
request (for example just the name and the type of deed) and look under *Posibil legate*
(Possibly related) too. You can also try *Fără model (rapid)*, which shows the closest documents
by text.

**A document's date is wrong.**
Correct it with **Editează** (Edit), see section 6. A date corrected by hand stays as it is.

**I deleted a document by mistake.**
Deleting is permanent. The document can only be recovered from a backup (the `restaurare`
script), but a restore brings the **whole** archive back to the time of the backup. The simplest
fix is to add the original file again, if you still have it.

**Can I add documents in English?**
Yes. The app is designed for Romanian documents but also recognises documents in English.
