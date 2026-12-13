<sub>[English](en/USER-GUIDE.md) · **Română**</sub>

# Ghid de utilizare: Arhiva Notarială

Acest ghid este pentru personalul biroului notarial. Explică adăugarea spețelor, căutarea
soluțiilor și corectarea detaliilor. Instalarea și întreținerea sunt descrise în
[Ghidul de instalare](INSTALARE.md).

## Cuprins

1. [Pe scurt](#1-pe-scurt)
2. [Deschiderea aplicației](#2-deschiderea-aplicației)
3. [Adăugarea spețelor](#3-adăugarea-spețelor)
4. [Căutarea unei spețe](#4-căutarea-unei-spețe)
5. [Lista tuturor spețelor](#5-lista-tuturor-spețelor)
6. [Corectarea titlului și a datei](#6-corectarea-titlului-și-a-datei)
7. [Alegerea modelului de limbaj](#7-alegerea-modelului-de-limbaj)
8. [Mod luminos și mod întunecat](#8-mod-luminos-și-mod-întunecat)
9. [Confidențialitate și siguranța datelor](#9-confidențialitate-și-siguranța-datelor)
10. [Întrebări frecvente](#10-întrebări-frecvente)

---

## 1. Pe scurt

1. **Adăugați** spețele în fila *Adăugare fișiere*: câte o speță pe fișier sau culegeri
   întregi. Aplicația le citește singură și completează titlul și data.
2. **Căutați** în fila *Căutare*, descriind situația juridică sau întrebarea cu propriile
   cuvinte.
3. **Deschideți** rezultatul: speța apare în dreapta, la pagina potrivită.

Aplicația are patru file, în bara de sus: **Căutare**, **Adăugare fișiere**,
**Toate spețele** și **Setări**. În dreapta barei se află comutatorul **Mod întunecat**.

---

## 2. Deschiderea aplicației

Faceți dublu-clic pe scurtătura **Arhiva Notarială** de pe Desktop, sau deschideți în browser
adresa **<http://127.0.0.1:8000>**. Funcționează în Chrome, Edge, Firefox și Safari.

Nu este nevoie de parolă: aplicația poate fi deschisă doar de pe calculatorul pe care este
instalată. Blocați calculatorul (Windows: tasta Windows + L; Mac: Ctrl+Cmd+Q) când vă
îndepărtați de el, ca nimeni altcineva să nu aibă acces la arhivă.

Imediat după pornirea calculatorului, aplicația poate avea nevoie de aproximativ un minut până
devine disponibilă. Dacă apare un mesaj că serverul nu poate fi accesat, apăsați
**Încearcă din nou** după câteva secunde.

---

## 3. Adăugarea spețelor

![Fila Adăugare fișiere](imagini/adaugare-fisiere.png)

### Cum se adaugă

În fila **Adăugare fișiere**:

- **trageți** fișierele din File Explorer (Finder) în chenarul punctat, **sau**
- apăsați **Alegeți fișiere** și selectați-le (pentru un folder întreg: Ctrl+A, pe Mac Cmd+A).

Se acceptă **PDF, Word (.docx), JPG și PNG**, oricâte fișiere odată, de orice mărime.
Paginile scanate și fotografiile sunt citite automat (recunoaștere de text în limba română).

Un fișier poate conține:

- **o singură speță**: aplicația îi dă un titlu care numește problema juridică, de exemplu
  *Acceptarea succesiunii de către un moștenitor minor*;
- **o culegere de spețe**: aplicația îi dă un titlu pentru întreaga culegere, de exemplu
  *Culegere de spețe notariale: succesiuni*. La căutare, fiecare speță din culegere poate fi
  găsită, iar culegerea se deschide la pagina speței care răspunde.

Spețele nu trebuie împărțite pe categorii. Aplicația le găsește după conținut.

### Ce se întâmplă după adăugare

Fiecare fișier apare în listă, cu starea lui:

| Stare | Înțeles |
|---|---|
| **Se încarcă** | Fișierul este copiat în arhivă |
| **În așteptare** | Așteaptă la rând să fie citit |
| **Se procesează** | Aplicația citește textul, recunoaște scanările și completează detaliile |
| **Gata** | Fișierul este în arhivă și poate fi găsit la căutare |
| **Eșuat** | Fișierul nu a putut fi citit; motivul este afișat dedesubt |
| **Neadăugat** | Fișierul nu a fost adăugat (tip nesuportat, fișier gol sau duplicat) |

Puteți lucra în continuare în celelalte file, sau chiar închide browserul: procesarea
continuă în fundal. Cu modelul local, fiecare fișier durează de obicei între 30 de secunde și
două minute (o culegere mare, mai mult); cu un model online, câteva secunde.

Când un fișier ajunge **Gata**, verificați titlul și data afișate. Dacă trebuie corectate,
apăsați **Editează** (vedeți [secțiunea 6](#6-corectarea-titlului-și-a-datei)).

Butonul **Șterge cele finalizate** golește lista de pe ecran; fișierele rămân în arhivă.

### Fișiere care există deja în arhivă

Dacă adăugați un fișier identic cu unul din arhivă, acesta **nu** este adăugat automat.
Apare mesajul *Acest fișier există deja în arhivă*, cu legătura **Arată fișierul existent**
și trei opțiuni:

| Opțiune | Efect |
|---|---|
| **Păstrează ambele** | Adaugă fișierul ca a doua copie; fișierul existent rămâne neschimbat |
| **Înlocuiește existentul** | Șterge fișierul existent (inclusiv detaliile corectate manual) și îl adaugă pe acesta în locul lui. Aplicația cere confirmare |
| **Renunță** | Nu adaugă fișierul |

### Un fișier a eșuat

Sub fișier este afișat motivul. Cele mai frecvente:

- **PDF protejat cu parolă:** eliminați parola din PDF și adăugați-l din nou.
- **Fișier deteriorat:** deschideți-l pe calculator; dacă nu se deschide nici acolo, folosiți
  altă copie.
- **Nu s-a găsit text lizibil:** scanarea este prea neclară. Scanați din nou, la cel puțin
  300 DPI.

După rezolvarea problemei, apăsați **Reîncearcă** (sau ștergeți fișierul și adăugați-l din
nou).

---

## 4. Căutarea unei spețe

![Fila Căutare](imagini/cautare.png)

### Cum se caută

În fila **Căutare**, descrieți **situația juridică sau întrebarea** cu propriile cuvinte, așa
cum ați povesti-o unui coleg, și apăsați **Caută** (sau Enter). Exemple:

- *acceptarea succesiunii de către un moștenitor minor*
- *vânzarea unui teren aflat în indiviziune fără acordul tuturor coproprietarilor*
- *donație cu rezerva dreptului de uzufruct viager*
- *partajul bunurilor comune după divorț*
- *procură pentru vânzare dată de o persoană aflată în străinătate*
- *moștenitor care a renunțat la succesiune și apoi vrea să revină*

Cererea nu trebuie să conțină cuvintele exacte din speță: aplicația caută și după sens, deci
găsește și spețele formulate altfel. Cererile pot fi scrise și fără diacritice.

### Sfaturi pentru rezultate mai bune

- Numiți **instituția juridică** sau actul în discuție: succesiune, partaj, donație, uzufruct,
  ipotecă, regim matrimonial, procură, certificat de moștenitor.
- Menționați **faptele care contează**: un moștenitor minor, un bun în indiviziune, o parte
  aflată în străinătate, un bun ipotecat, lipsa unui acord.
- Puteți scrie cererea și ca **întrebare**: *poate un moștenitor să renunțe la succesiune
  după ce a acceptat-o?*
- Pentru o perioadă, scrieți anul: *din 2021*, *între 2019 și 2022*.
- Dacă nu găsiți speța, reformulați cererea mai simplu, de exemplu doar instituția și faptul
  principal.

### Rezultatele

- Sub caseta de căutare apar numărul de spețe găsite, durata căutării și modelul care a
  verificat rezultatele.
- **Rezultate potrivite** sunt spețele care tratează situația din cerere. Sunt ordonate **de la
  cea mai nouă la cea mai veche**, după data speței.
- Fiecare rezultat arată titlul, data, pagina potrivită și **o propoziție care explică ce
  problemă tratează speța**.
- **Posibil legate** (sub o linie despărțitoare) sunt spețe înrudite, dar pe care aplicația
  nu le poate confirma. Merită o privire dacă speța căutată nu este printre rezultatele
  potrivite.
- O **culegere** apare o singură dată în rezultate, deschisă la speța care se potrivește cel
  mai bine. Dacă vă interesează și alte spețe din aceeași culegere, răsfoiți-o în vizualizare.

Cel mai nou rezultat se deschide automat **în dreapta, la pagina potrivită**. Faceți clic pe
alt rezultat pentru a-l deschide pe acela. Deasupra fișierului deschis aveți:

- **Deschide într-o filă nouă:** speța, mai mare, într-o filă separată a browserului;
- **Descarcă originalul:** fișierul exact așa cum a fost adăugat (PDF, Word sau imagine).

Pentru fișierele Word și imagini, în dreapta este afișată o copie PDF; originalul se
descarcă neschimbat.

### Alegerea modelului pentru o căutare

Lângă caseta de căutare, lista **Model pentru această căutare** permite alegerea modelului doar
pentru căutarea curentă:

- modelul implicit (cel din **Setări**, marcat *implicit*);
- alte modele locale descărcate (de exemplu unul mai mare, pentru o întrebare dificilă);
- modelul online, dacă a fost configurat;
- **Fără model (rapid):** rezultatele apar instantaneu, dar nu sunt verificate; sunt cele mai
  apropiate spețe după text și sens, ordonate după relevanță.

Browserul ține minte ultima alegere. Când se salvează **Setările**, lista revine la modelul
implicit.

---

## 5. Lista tuturor spețelor

![Fila Toate spețele](imagini/toate-documentele.png)

Fila **Toate spețele** arată întreaga arhivă, câte 50 de fișiere pe pagină (butoanele
**Înapoi** și **Înainte**, în dreapta sus). O culegere apare pe un singur rând.

- **Ordonare:** faceți clic pe titlul unei coloane (*Titlu*, *Data*, *Adăugat*, *Stare*). Un al
  doilea clic inversează ordinea.
- **Filtrare:** lista din stânga sus arată doar fișierele cu o anumită stare (de exemplu
  *Eșuat*).
- **Deschidere:** clic pe titlu.
- **Editează:** corectează titlul și data direct în listă.
- **Reîncearcă:** procesează din nou un fișier eșuat.
- **Șterge:** elimină definitiv fișierul din arhivă. Aplicația cere confirmare. **Ștergerea
  nu poate fi anulată** (decât prin restaurarea unei copii de siguranță).

Ținând mouse-ul deasupra unei date, aflați de unde provine: *data citită din document*,
*data găsită în text*, *data setată manual* sau, dacă fișierul nu conține nicio dată,
*s-a folosit data încărcării*.

---

## 6. Corectarea titlului și a datei

Titlul și data sunt completate automat, dar pot fi corectate oricând:

- din rezultatele căutării: **Editează detaliile**;
- din *Toate spețele* sau din lista de încărcări: **Editează**.

Modificați **Titlul** sau **Data**, apoi apăsați **Salvează**. O dată corectată manual este
păstrată chiar dacă fișierul este procesat din nou.

Data contează: rezultatele căutării sunt ordonate după ea. Într-o culegere, toate spețele au
data culegerii.

---

## 7. Alegerea modelului de limbaj

![Fila Setări](imagini/setari.png)

Modelul de limbaj este „cititorul” aplicației: completează titlul și data fișierelor noi și
verifică dacă spețele găsite tratează cu adevărat situația căutată. Se alege în fila **Setări**:

| Alegere | Ce pleacă de pe calculator | Viteză |
|---|---|---|
| **Model local pe acest calculator** (implicit) | Nimic | Fără placă video: aprox. un minut pe căutare și pe fișier |
| **Model online** | Primele pagini ale fiecărui fișier nou, cererea de căutare și fragmente din spețele găsite | Câteva secunde |
| **Fără model de limbaj** | Nimic | Instantaneu, dar fără verificarea rezultatelor; titlurile provin din numele fișierelor |

Recunoașterea textului din scanări și indexul de căutare rulează **întotdeauna** pe acest
calculator, indiferent de alegere.

După orice schimbare, apăsați **Testează** (verifică dacă modelul răspunde corect), apoi
**Salvează**. Alegerea se aplică fișierelor adăugate și căutărilor făcute de acum înainte.

### Modelul local

Câmpurile *Adresa Ollama* și *Model* sunt completate la instalare; nu trebuie schimbate. Sub
ele se pot descărca alte modele locale (necesită internet o singură dată):

- **gemma3:4b**, recomandat, instalat implicit;
- **gemma3:12b**, mai precis, dar are nevoie de 16 GB RAM și, practic, de o placă video;
- **gemma3:1b**, cel mai rapid, pentru calculatoare mai vechi; mai puțin precis în limba română.

### Modelul online

> **Important:** cu un model online, fragmente din spețe sunt trimise serviciului ales. Dacă
> spețele conțin date personale (nume, adrese, coduri numerice personale), acestea pleacă și
> ele de pe calculator. Planurile gratuite pot păstra textul primit și îl pot folosi pentru
> antrenarea modelelor; serviciile cu plată cer de obicei un acord de prelucrare a datelor.
> Verificați condițiile serviciului, obligația de păstrare a secretului profesional și
> GDPR **înainte** de a folosi un model online pentru spețe care nu sunt anonimizate.

Pentru configurare:

1. Alegeți **Model online**.
2. Alegeți **Serviciul**. Fiecare este marcat *plan gratuit* (Google Gemini, Groq, OpenRouter,
   Mistral, Cerebras, Hugging Face) sau *cu plată* (Anthropic Claude, OpenAI, DeepSeek,
   xAI Grok, Together AI).
3. Apăsați **Obțineți o cheie API**: se deschide pagina serviciului unde vă creați un cont și o
   cheie. Copiați cheia în câmpul **Cheie API**.
4. Apăsați **Încarcă modelele** și alegeți un model din listă.
5. Apăsați **Testează**, apoi **Salvează**.

Cheia este păstrată doar pe acest calculator și nu mai este afișată după salvare. Pentru a o
schimba, scrieți una nouă; lăsat gol, câmpul păstrează cheia existentă.

---

## 8. Mod luminos și mod întunecat

![Căutare în modul întunecat](imagini/cautare-mod-intunecat.png)

Comutatorul **Mod întunecat**, în dreapta barei de sus, schimbă culorile interfeței. Alegerea
este reținută de browser. Până la prima alegere, aplicația urmează setarea de culori a
calculatorului. Fișierele deschise își păstrează culorile originale.

---

## 9. Confidențialitate și siguranța datelor

- Spețele, detaliile lor și indexul de căutare sunt păstrate **doar pe acest calculator**.
- Cu modelul local, **nicio informație** nu este trimisă pe internet. Aplicația funcționează și
  fără conexiune la internet.
- Aplicația poate fi deschisă **doar de pe acest calculator**: nici alte calculatoare din rețea,
  nici site-urile deschise în browser nu au acces la arhivă.
- Jurnalul tehnic al aplicației nu conține numele fișierelor sau conținutul spețelor.
- **Copiile de siguranță** se fac cu scriptul `backup` (vedeți
  [Ghidul de instalare](INSTALARE.md#8-copii-de-siguranță-și-restaurare)). Persoana responsabilă
  cu calculatorul ar trebui să le facă regulat și să le păstreze și în afara calculatorului.

---

## 10. Întrebări frecvente

**Pot folosi aplicația de pe alt calculator sau de pe telefon?**
Nu. Arhiva este disponibilă doar pe calculatorul pe care este instalată.

**Ce se întâmplă dacă se oprește calculatorul în timp ce fișierele se procesează?**
Nimic grav. La următoarea pornire, procesarea continuă de unde a rămas.

**De ce durează o căutare aproape un minut?**
Modelul local verifică fiecare rezultat pe calculatorul biroului. Pe un calculator fără placă
video, acest lucru durează. Pentru rezultate imediate, alegeți *Fără model (rapid)* în lista de
lângă caseta de căutare.

**Speța există, dar nu apare la căutare.**
Verificați în *Toate spețele* că fișierul are starea **Gata**. Reformulați cererea mai simplu
(de exemplu doar instituția juridică și faptul principal) și uitați-vă și la *Posibil legate*.
Puteți încerca și alegerea *Fără model (rapid)*, care arată cele mai apropiate spețe după text
și sens.

**Trebuie să împart culegerile în fișiere separate, câte o speță?**
Nu. Culegerile pot fi adăugate întregi; căutarea indică pagina speței potrivite. Împărțirea
ajută doar dacă vreți ca fiecare speță să aibă propriul titlu și propria dată în listă.

**Trebuie să aleg o categorie pentru fiecare speță?**
Nu. Spețele nu se împart pe categorii; aplicația le găsește după conținut.

**Data unei spețe este greșită.**
Corectați-o cu **Editează** (secțiunea 6). Data corectată manual rămâne neschimbată.

**Am șters o speță din greșeală.**
Ștergerea este definitivă. Fișierul poate fi recuperat doar dintr-o copie de siguranță
(scriptul `restaurare`), dar restaurarea readuce **întreaga** arhivă la momentul copiei. Cel mai
simplu este să adăugați din nou fișierul original, dacă îl mai aveți.

**Pot adăuga spețe în limba engleză?**
Da. Aplicația este gândită pentru spețe în limba română, dar recunoaște și texte în engleză.
