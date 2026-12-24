<sub>**English** · [Română](../GHID-UTILIZARE.md)</sub>

# User guide: Arhiva Notarială

This guide is for notary office staff. It explains how to add *spețe*, search for solutions and
correct details. Installation and maintenance are covered in the
[Installation guide](INSTALLATION.md).

A *speță* (plural *spețe*) is a notarial case study: a legal situation or question together with
its solution. Notaries keep them to see how a similar problem was solved before.

The interface is in Romanian. In this guide, each on-screen label is given in **bold Romanian**
with its English meaning in parentheses.

## Contents

1. [In short](#1-in-short)
2. [Opening the app](#2-opening-the-app)
3. [Adding spețe](#3-adding-spețe)
4. [Searching for a speță](#4-searching-for-a-speță)
5. [The list of all spețe](#5-the-list-of-all-spețe)
6. [Correcting the title and date](#6-correcting-the-title-and-date)
7. [Choosing the language model](#7-choosing-the-language-model)
8. [The archive folder](#8-the-archive-folder)
9. [Appearance: dark mode and holiday themes](#9-appearance-dark-mode-and-holiday-themes)
10. [Privacy and data safety](#10-privacy-and-data-safety)
11. [Frequently asked questions](#11-frequently-asked-questions)

---

## 1. In short

1. **Add** spețe in the *Adăugare fișiere* (Add files) tab: one speță per file, or whole
   collections. The app reads them and fills in the title and date.
2. **Search** in the *Căutare* (Search) tab by describing the legal situation or question in
   your own words.
3. **Open** the result: the speță appears on the right, at the page that matched.

The app has four tabs in the top bar: **Căutare** (Search), **Adăugare fișiere** (Add files),
**Toate spețele** (All spețe) and **Setări** (Settings). On the right of the bar are the name
of the open archive folder (see [section 8](#8-the-archive-folder)) and the
**Mod întunecat** (Dark mode) switch.

---

## 2. Opening the app

Double-click the **Arhiva Notarială** shortcut on the desktop. On Windows, the app opens in its
own window; closing the window stops it (if spețe are still being processed, it stays next to the
clock until it is done). The Docker version and the Mac version open in the browser, at
**<http://127.0.0.1:8000>** (Chrome, Edge, Firefox or Safari).

On Windows, the program checks every hour for a new version and downloads it in the
background; the new version is installed the next time the program starts. Updates can be turned
off, or looked for at once, in **Setări › Actualizări** (Settings › Updates).

There is no password: the app can only be opened from the computer it is installed on. Lock the
computer (Windows: Windows key + L; Mac: Ctrl+Cmd+Q) when you step away, so that no one else can
reach the archive.

Right after the computer starts, the app may need about a minute to become available. If a
message says the server cannot be reached, click **Încearcă din nou** (Try again) after a few
seconds.

---

## 3. Adding spețe

![The Add files tab](../imagini/adaugare-fisiere.png)

### How to add

In the **Adăugare fișiere** (Add files) tab:

- **drag** files from File Explorer (Finder) onto the dotted box, **or**
- click **Alegeți fișiere** (Choose files) and select them (for a whole folder: Ctrl+A, on a
  Mac Cmd+A).

**PDF, Word (.docx), JPG and PNG** files are accepted, any number at once, of any size. Scanned
pages and photos are read automatically (Romanian text recognition).

A file can hold:

- **a single speță**: the app gives it a title that names the legal problem, for example
  *Acceptarea succesiunii de către un moștenitor minor* (acceptance of an inheritance by a minor
  heir);
- **a collection of spețe**: the app gives it a title for the whole collection, for example
  *Culegere de spețe notariale: succesiuni* (collection of notarial spețe: inheritance). Every
  speță in the collection can be found by a search, and the collection opens at the page of the
  speță that answers.

Spețe do not need to be sorted into categories. The app finds them by their content.

The file is kept in the archive folder under its own name. If a file with that name already
exists, the new one gets a number, for example *speta (2).pdf*; no file is ever overwritten.

### What happens next

Each file appears in the list with its status:

| Status | Meaning |
|---|---|
| **Se încarcă** (Uploading) | The file is being copied into the archive folder |
| **În așteptare** (Waiting) | Waiting its turn to be read |
| **Se procesează** (Processing) | The app is reading the text, recognising scans and filling in the details |
| **Gata** (Ready) | The file is in the archive and can be found by a search. The title, type and date may arrive a little later (see below) |
| **Eșuat** (Failed) | The file could not be read; the reason is shown below it |
| **Neadăugat** (Not added) | The file was not added (unsupported type, empty file or duplicate) |

A file usually reaches **Gata** (Ready), and can be searched, within a few seconds; a scanned
file needs a few more seconds per page. The language model then fills in the title, type and
date in the background, one file after another: with the local model about 15–60 seconds each;
with an online model, a few seconds. Until then the title is the file name, the date is the one
found in the text, and under the title it says *Se poate căuta deja…* (Already searchable; the
title, type and date are filled in automatically within a few minutes).

You can keep working in the other tabs, or even close the window: processing continues in the
background (the program stays next to the clock until it is done).

Once the details are filled in, check the title and date. If they need correcting, click
**Editează** (Edit), see [section 6](#6-correcting-the-title-and-date). A correction made before
the model finishes is kept: the model does not overwrite it.

The **Șterge cele finalizate** (Clear finished) button empties the list on screen; the files stay
in the archive.

### Files already in the archive

If you add a file identical to one already in the archive, it is **not** added automatically.
The message *Acest fișier există deja în arhivă* (This file is already in the archive) appears,
with an **Arată fișierul existent** (Show the existing file) link and three choices:

| Choice | Effect |
|---|---|
| **Păstrează ambele** (Keep both) | Adds the file as a second copy; the existing file is unchanged |
| **Înlocuiește existentul** (Replace existing) | Deletes the existing file (including details corrected by hand) and adds this one in its place. The app asks for confirmation |
| **Renunță** (Discard) | Does not add the file |

### A file failed

The reason is shown below the file. The most common ones:

- **Password-protected PDF:** remove the password from the PDF and add it again.
- **Damaged file:** open it on the computer; if it does not open there either, use another copy.
- **No readable text found:** the scan is too blurry. Scan again at 300 DPI or more.

Once the problem is fixed, click **Reîncearcă** (Retry), or delete the file and add it again.

---

## 4. Searching for a speță

![The Search tab](../imagini/cautare.png)

### How to search

In the **Căutare** (Search) tab, describe **the legal situation or question** in your own words,
as you would to a colleague, and click **Caută** (Search) or press Enter. Examples:

- *acceptarea succesiunii de către un moștenitor minor* (a minor heir accepting an inheritance)
- *vânzarea unui teren aflat în indiviziune fără acordul tuturor coproprietarilor* (selling
  jointly owned land without the consent of all co-owners)
- *donație cu rezerva dreptului de uzufruct viager* (a gift with a reserved life usufruct)
- *partajul bunurilor comune după divorț* (dividing common property after a divorce)
- *procură pentru vânzare dată de o persoană aflată în străinătate* (a power of attorney to sell,
  given by someone abroad)
- *moștenitor care a renunțat la succesiune și apoi vrea să revină* (an heir who renounced an
  inheritance and now wants to take it back)

The request does not need the exact words of the speță: the app also searches by meaning, so it
finds spețe worded differently. Requests can be typed without diacritics.

### Tips for better results

- Name the **legal institution** or deed involved: succession, partition, gift, usufruct,
  mortgage, matrimonial regime, power of attorney, certificate of inheritance.
- Mention the **facts that matter**: a minor heir, property held in joint ownership, a party
  living abroad, a mortgaged property, a missing consent.
- You can also write the request as a **question**: *poate un moștenitor să renunțe la succesiune
  după ce a acceptat-o?* (can an heir renounce an inheritance after accepting it?)
- For a period, write the year: *din 2021* (from 2021), *între 2019 și 2022* (between 2019 and
  2022).
- If the speță does not turn up, simplify the request, for example just the institution and the
  main fact.

### The results

- Below the search box: the number of spețe found, how long the search took, and the model that
  checked the results.
- **Rezultate potrivite** (Matching results) are the spețe that deal with the situation in the
  request. They are ordered **from newest to oldest**, by the date of the speță.
- Each result shows the title, the date, the matching page, and **one sentence saying which
  problem the speță deals with**.
- **Posibil legate** (Possibly related), below a dividing line, are related spețe that the app
  cannot confirm. Worth a look if the speță you want is not among the matching results.
- A **collection** appears once in the results, opened at the speță that fits best. If other
  spețe in the same collection interest you, page through it in the viewer.

The newest result opens automatically **on the right, at the matching page**. Click another
result to open that one. Above the open file:

- **Deschide într-o filă nouă** (Open in a new tab): the speță, larger, in a separate browser tab;
- **Descarcă originalul** (Download the original): the file exactly as it was added (PDF, Word or
  image).

For Word files and images, a PDF copy is shown on the right; the original downloads unchanged.

### Choosing the model for one search

Next to the search box, the **Model pentru această căutare** (Model for this search) list picks
the model for the current search only:

- the default model (the one in **Setări** (Settings), marked *implicit* (default));
- other downloaded local models (for example a larger one, for a hard question);
- the online model, if one is set up;
- **Fără model (rapid)** (No model, fast): results appear instantly but are not checked; they are
  the closest spețe by text and meaning, ordered by relevance.

The browser remembers the last choice. When **Setări** (Settings) is saved, the list goes back to
the default model.

---

## 5. The list of all spețe

![The All spețe tab](../imagini/toate-documentele.png)

The **Toate spețele** (All spețe) tab shows the whole archive, 50 files per page (the
**Înapoi** (Back) and **Înainte** (Next) buttons, top right). A collection takes a single row.

- **Sorting:** click a column heading (*Titlu* (Title), *Data* (Date), *Adăugat* (Added),
  *Stare* (Status)). A second click reverses the order.
- **Searching the list:** type in the box at the top left a word from the title, the file
  name, a party's name, a registration number or an address. The list narrows as you type;
  capitals and diacritics do not matter ("stefanescu" finds "Ștefănescu"). With several words,
  the spețe that contain all of them remain. To find spețe by their content, use the
  *Căutare* (Search) tab.
- **Filtering:** the list next to the search box shows only files with a given status (for
  example *Eșuat* (Failed)).
- **Opening:** click the title.
- **Editează** (Edit): corrects the title and date right in the list.
- **Recompletează detaliile** (Fill in the details again): the language model chosen in
  **Setări** (Settings) reads the file again and fills in the title, type, date and parties.
  This is useful after choosing a better model. What you corrected by hand (title, type, date)
  stays. The **Recompletează detaliile la toate** (… for all) button at the top does the same
  for every ready speță; the work happens in the background and search keeps working
  meanwhile. If the model does not answer (a free plan's limit was reached and no backup
  service is added, say), the speță
  keeps the details it had and a message appears under its title; try again later.
- **Reîncearcă erorile** (Retry errors, at the top, next to the search box): takes up everything
  that did not succeed at once: processes *Eșuat* (failed) files again and fills in the details
  of spețe that did not get them (when the online service's servers were overloaded, say). The
  work happens in the background; a message says how many files and spețe were taken up.
  Missing details are also taken up by themselves, at every start of the app.
- **Reîncearcă** (Retry): processes a single failed file again (or one another computer left
  unfinished, see [section 8](#the-archive-on-a-nas-several-computers)).
- **Șterge** (Delete): takes the speță out of the archive, after confirmation. The file is not
  destroyed: it is moved to the **Șterse** (Deleted) subfolder of the archive folder, where it
  can be recovered (see the [FAQ](#11-frequently-asked-questions)).

Hovering over a date shows where it came from: *data citită din document* (date read from the
document), *data găsită în text* (date found in the text), *data setată manual* (date set by
hand) or, when the file contains no date, *s-a folosit data încărcării* (the upload date was
used).

---

## 6. Correcting the title and date

The title and date are filled in automatically but can be corrected at any time:

- from the search results: **Editează detaliile** (Edit details);
- from *Toate spețele* (All spețe) or the upload list: **Editează** (Edit).

Change the **Titlu** (Title) or **Data** (Date), then click **Salvează** (Save). A date
corrected by hand is kept even if the file is processed again.

The date matters: search results are ordered by it. In a collection, every speță has the date
of the collection.

---

## 7. Choosing the language model

![The Settings tab](../imagini/setari.png)

The language model is the app's “reader”: it fills in the title and date of new files and
checks whether the spețe a search finds really deal with the situation asked about. It is chosen in **Setări** (Settings):

| Choice | What leaves the computer | Speed |
|---|---|---|
| **Model local pe acest calculator** (local model on this computer), the default | Nothing | Without a graphics card: about a minute per search and per file |
| **Model online** (online model) | The first pages of each new file, the search request and parts of the spețe a search finds | A few seconds |
| **Fără model de limbaj** (no language model) | Nothing | Instant, but results are not checked; titles come from file names |

Text recognition for scans and the search index **always** run on this computer, whatever the
choice.

After any change, click **Salvează** (Save). **Testează** (Test) checks before saving that the
model answers correctly. The choice applies to files added and searches made from then on; for
spețe already added, use **Recompletează detaliile** (Fill in the details again, see
[section 5](#5-the-list-of-all-spețe)).

### The local model

The *Adresa Ollama* (Ollama address) and *Model* fields are set at installation and need no
change. Below them, other local models can be downloaded (internet needed once):

- **gemma3:4b**, recommended, installed by default;
- **gemma3:12b**, more accurate, but needs 16 GB of RAM and, in practice, a graphics card;
- **gemma3:1b**, the fastest, for older computers; less accurate in Romanian.

### The online model

> **Important:** with an online model, parts of spețe are sent to the chosen service. If the
> spețe contain personal data (names, addresses, personal identification numbers), that data
> leaves the computer too. Free plans may keep the text they receive and use it to train their models; paid
> services usually require a data processing agreement. Check the service's terms, the duty of
> professional secrecy and the GDPR **before** using an online model for spețe that are not
> anonymised.

To set it up:

1. Choose **Model online** (online model).
2. Choose the **Serviciu** (Service). Each is marked *plan gratuit* (free plan: Google Gemini,
   Mistral) or *cu plată* (paid: Anthropic Claude, OpenAI, DeepSeek, xAI Grok).
3. Click **Obțineți o cheie API** (Get an API key): the service's page opens, where you create an
   account and a key. Paste the key into **Cheie API** (API key).
4. Click **Salvează** (Save). Saving takes a few seconds: the app looks for the newest fast
   model the key offers (Gemini Flash at Google, Claude Haiku at Anthropic, say) and checks that
   it answers. The model's name then shows under the key, marked *ales automat* (picked
   automatically).

The model is not chosen by hand. Once a day, at start, the app checks again and moves to a newer model
by itself, or replaces one the service has retired. If saving does not succeed, a message says
why: usually the key is wrong or the computer has no internet.

The key is stored on this computer only and is not shown again after saving. To change it,
type a new one; left empty, the field keeps the existing key.

#### Backup services

Free plans limit the requests per minute and per day. So that work does not stop when the limit
is reached, you can add **backup services** (*Servicii de rezervă*), each with its own key:

1. Under *Servicii de rezervă*, choose the service (Mistral, say, which also has a free plan).
2. Paste its key into the field below the list and press **Adaugă** (Add). The app checks the
   key and picks the model by itself, as for the main service.

When the main service runs out of requests or its servers are overloaded, the app moves by
itself to the first backup service, then the next, and finally to the local model, if Ollama and
the local model are installed on the computer (Ollama is started automatically). Nothing needs
to be pressed. After a few minutes the app tries the main service again. If none can answer, a
message appears under the speță's title and **Reîncearcă erorile** (Retry errors) takes it up
again.

**Elimină** (Remove), next to a service in the list, takes it off the backups. If you choose
another main service, the old one's key is not lost: it becomes the first backup.

---

## 8. The archive folder

Spețe are kept in an **archive folder**, as ordinary files under their own names. The name of
the open folder is shown on the right of the top bar; clicking it opens **Setări** (Settings),
where the **Arhiva** (Archive) section shows the folder's location and the number of spețe.

The folder holds:

- the spețe files, under the names they were added with;
- the **Șterse** (Deleted) subfolder, with the files deleted in the app;
- a hidden subfolder, **.arhiva**, with the title, date and search index of every speță. Do not
  change or delete it: thanks to it, the folder opens at once on any computer, with nothing
  processed again.

By default the app uses the *Arhiva Notarială* folder in the **Acest calculator** (This
computer) location: the `arhive` folder inside the app folder.

### Choosing another folder

1. In **Setări** (Settings), **Arhiva** (Archive) section, press **Schimbă folderul…** (Change
   folder).
2. The available locations are at the top: **Acest calculator** (This computer) and, if one was
   set up, the office NAS. Click a folder to open it; **Înapoi la folderul părinte** (Back to the
   parent folder) goes up one level. Folders marked *arhivă* (archive) have been used by the app
   before. In the Windows program, **+ Locație de rețea** (network location) adds the NAS: its
   address (for example `\\192.168.2.5\Agnes`) and, if it asks, the NAS's user name and password;
   **Elimină locația din listă** (remove the location from the list) takes it off the list without
   touching anything on the NAS.
3. For a new archive, type a name in the box at the bottom and press **Creează folderul**
   (Create folder).
4. Press **Deschide acest folder** (Open this folder). A folder that is not an archive yet
   becomes a new, empty one (the app asks for confirmation).

The folder cannot be changed while this computer is processing files. Settings (the language
model, the API key) and search history belong to the computer: they do not change with the
folder and are not stored in it.

### Handing an archive to someone else

Copy the **whole folder** (with everything in it) to an external drive or a USB stick. The
person who receives it puts it in their app's `arhive` folder and opens it with
**Schimbă folderul…** (Change folder). The spețe appear at once, with their titles, dates and
corrections; nothing is processed again.

### Files put straight into the folder

Files copied into the archive folder from outside the app (for example with File Explorer or
Finder) are **not** added automatically. Press **Importă fișierele din folder** (Import the
folder's files): the app looks for PDF, Word, JPG and PNG files that are not in the archive yet
(except those in *Șterse*) and adds them where they are, without copying them. Each new file is
processed once, on the computer that imported it.

Do not rename or move files that are already in the archive: the app can no longer find them
(the speță stays in the list, but the file no longer opens). Put the file back under its
original name and place.

### The archive on a NAS (several computers)

If the office has a NAS (added as a network location, as above, or set up in the Docker version:
see the [Installation guide](INSTALLATION.md#11-archive-on-a-nas)), the app is installed on every
computer and each one opens **the same folder** on the NAS. Then:

- every computer sees the spețe the others add within a minute; **Sincronizează acum** (Sync
  now) brings them at once, and the *Toate spețele* (All spețe) tab brings them each time it
  is opened;
- a file is processed only once, on the computer that added it; the others receive the finished
  result;
- title and date corrections and deletions reach the other computers too. If two people correct
  the same speță at the same time, the last save wins;
- each computer keeps its own settings and its own search history.

If a computer was switched off while processing a file, after 30 minutes the file can be
processed from another computer: in *Toate spețele* (All spețe), press **Reîncearcă** (Retry)
next to it.

If the NAS cannot be reached (network down, NAS switched off), a message appears in **Setări**
(Settings) and in the top bar. The app tries again by itself every minute.

---

## 9. Appearance: dark mode and holiday themes

![Search in dark mode](../imagini/cautare-mod-intunecat.png)

The **Mod întunecat** (Dark mode) switch, on the right of the top bar, changes the interface
colours. The browser remembers the choice. Until the first choice, the app follows the
computer's colour setting. Open files keep their original colours.

On holidays the app changes its colours by itself and puts a mark beside its name, in both
modes:

| Theme | Period | Mark |
|---|---|---|
| Halloween | 20 October – 1 November | 🎃, orange colours |
| Easter (Orthodox) | Palm Sunday to Easter Monday | 🐣, purple colours |
| Christmas | 1 December – 1 January | 🎄, green colours |

The theme changes nothing else and goes away by itself when the period ends.

---

## 10. Privacy and data safety

- Spețe, their details and the search index are kept **in the archive folder only**: on this
  computer or, if the office uses one, on the office NAS. Anyone with access to the folder can
  read the spețe; give it only to people entitled to see them.
- With the local model, **no information** is sent over the internet. The app also works with no
  internet connection.
- The app can be opened **only from this computer**: neither other computers on the network nor
  websites open in the browser can reach the archive.
- The app's technical log contains no file names or content of the spețe.
- **Backups** are made with the `backup` script (see the
  [Installation guide](INSTALLATION.md#8-backups-and-restore)). Whoever looks after the computer
  should make them regularly and keep copies off the computer. An archive on a NAS is backed
  up together with the rest of the NAS.

---

## 11. Frequently asked questions

**Can I use the app from another computer or from a phone?**
Not from a phone. From another computer, yes: install the app there too, then open the same
folder on the NAS, or a copy of the folder (see [section 8](#8-the-archive-folder)).

**What if the computer shuts down while files are being processed?**
Nothing serious. At the next start, processing continues where it stopped.

**Why does a search take almost a minute?**
The local model checks each result on the office computer, which takes time without a graphics
card. For instant results, choose *Fără model (rapid)* (No model, fast) in the list next to the
search box.

**The speță exists but does not show up in the search.**
Check in *Toate spețele* (All spețe) that the file's status is **Gata** (Ready). Simplify the
request (for example just the legal institution and the main fact) and look under *Posibil legate*
(Possibly related) too. You can also try *Fără model (rapid)*, which shows the closest spețe by
text and meaning.

**Do I have to split collections into separate files, one speță each?**
No. Collections can be added whole; a search points to the page of the matching speță. Splitting
only helps if you want each speță to have its own title and date in the list.

**Do I have to choose a category for each speță?**
No. Spețe are not sorted into categories; the app finds them by their content.

**A speță's date is wrong.**
Correct it with **Editează** (Edit), see section 6. A date corrected by hand stays as it is.

**I deleted a speță by mistake.**
The file is in the **Șterse** (Deleted) subfolder of the archive folder. Move it back into the
archive folder and press **Importă fișierele din folder** (Import the folder's files) in
**Setări** (Settings). The speță is processed again, so a title or date corrected by hand has to
be corrected once more.

**Can I empty the Șterse folder?**
Yes. The files there are no longer part of the archive; delete them once you are sure you no
longer need them.

**The message under the title says Google Gemini's servers are overloaded.**
Google's servers are too busy at that moment, usually at peak hours; the problem is on Google's
side, not in the app or the file. The app tries again by itself twice, a few seconds apart. If
the message stays, it tries once more at the next start; not to wait, click
**Reîncearcă erorile** (Retry errors) in *Toate spețele* (All spețe) after a few minutes. The file can be searched meanwhile; only its title, type and date
wait. The same message can appear, with another name, for the other services.

**The message under the title says the requests available on the key have run out.**
The plan's limit (usually the free one) was reached and no backup service, nor the local model,
could answer. Add a backup service in **Setări** (Settings; see
[section 7](#backup-services)), or wait: per-minute limits pass after a minute, daily ones the
next day. Then press **Reîncearcă erorile** (Retry errors) in *Toate spețele* (All spețe).

**Can I choose the online model myself?**
No. The app always uses the chosen service's newest fast model, which it checks itself. That way
a model that does not work cannot be chosen by mistake.

**The online model's name has changed.**
That is normal: the service released a newer model or retired the old one, and the app moved to
the new one by itself at start-up. Nothing needs to be done.

**Something does not work and I need help.**
In **Setări** (Settings), under *Raport pentru asistență* (report for support), press
**Copiază raportul** (copy the report), then paste it (Ctrl+V) into an e-mail to whoever helps
you. The report holds the app's version, the service and model in use, the spețe with errors,
what the online service answered, and the last lines of the app's log. The API key is not in it.

**The online service I used is no longer in the list.**
The app now offers only the services where it can pick the model itself: Google Gemini, Mistral,
Anthropic Claude, OpenAI, DeepSeek and xAI Grok. Choose one of them in **Setări** (Settings),
enter its key and save (see [section 7](#the-online-model)).

**Can I add spețe in English?**
Yes. The app is designed for spețe in Romanian but also recognises text in English.
