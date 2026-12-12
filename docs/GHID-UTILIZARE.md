<sub>[English](en/USER-GUIDE.md) · **Română**</sub>

# Ghid de utilizare: Arhiva Notarială

Acest ghid este pentru personalul biroului notarial. Explică adăugarea documentelor, căutarea
și corectarea detaliilor. Instalarea și întreținerea sunt descrise în
[Ghidul de instalare](INSTALARE.md).

## Cuprins

1. [Pe scurt](#1-pe-scurt)
2. [Deschiderea aplicației](#2-deschiderea-aplicației)
3. [Adăugarea documentelor](#3-adăugarea-documentelor)
4. [Căutarea documentelor](#4-căutarea-documentelor)
5. [Lista tuturor documentelor](#5-lista-tuturor-documentelor)
6. [Corectarea detaliilor unui document](#6-corectarea-detaliilor-unui-document)
7. [Alegerea modelului de limbaj](#7-alegerea-modelului-de-limbaj)
8. [Mod luminos și mod întunecat](#8-mod-luminos-și-mod-întunecat)
9. [Confidențialitate și siguranța datelor](#9-confidențialitate-și-siguranța-datelor)
10. [Întrebări frecvente](#10-întrebări-frecvente)

---

## 1. Pe scurt

1. **Adăugați** documentele în fila *Adăugare fișiere*. Aplicația le citește singură și
   completează titlul, tipul și data.
2. **Căutați** în fila *Căutare*, descriind documentul cu propriile cuvinte.
3. **Deschideți** rezultatul: documentul apare în dreapta, la pagina potrivită.

Aplicația are patru file, în bara de sus: **Căutare**, **Adăugare fișiere**,
**Toate documentele** și **Setări**. În dreapta barei se află comutatorul **Mod întunecat**.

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

## 3. Adăugarea documentelor

![Fila Adăugare fișiere](imagini/adaugare-fisiere.png)

### Cum se adaugă

În fila **Adăugare fișiere**:

- **trageți** fișierele din File Explorer (Finder) în chenarul punctat, **sau**
- apăsați **Alegeți fișiere** și selectați-le (pentru un folder întreg: Ctrl+A, pe Mac Cmd+A).

Se acceptă **PDF, Word (.docx), JPG și PNG**, oricâte fișiere odată, de orice mărime.
Documentele scanate și fotografiile sunt citite automat (recunoaștere de text în limba română).

### Ce se întâmplă după adăugare

Fiecare fișier apare în listă, cu starea lui:

| Stare | Înțeles |
|---|---|
| **Se încarcă** | Fișierul este copiat în arhivă |
| **În așteptare** | Așteaptă la rând să fie citit |
| **Se procesează** | Aplicația citește textul, recunoaște scanările și completează detaliile |
| **Gata** | Documentul este în arhivă și poate fi găsit la căutare |
| **Eșuat** | Documentul nu a putut fi citit; motivul este afișat dedesubt |
| **Neadăugat** | Fișierul nu a fost adăugat (tip nesuportat, fișier gol sau duplicat) |

Puteți lucra în continuare în celelalte file, sau chiar închide browserul: procesarea
continuă în fundal. Cu modelul local, fiecare document durează de obicei între 30 de secunde și
două minute; cu un model online, câteva secunde.

Când un document ajunge **Gata**, verificați titlul, tipul și data afișate. Dacă trebuie
corectate, apăsați **Editează** (vedeți [secțiunea 6](#6-corectarea-detaliilor-unui-document)).

Butonul **Șterge cele finalizate** golește lista de pe ecran; documentele rămân în arhivă.

### Fișiere care există deja în arhivă

Dacă adăugați un fișier identic cu unul din arhivă, acesta **nu** este adăugat automat.
Apare mesajul *Acest fișier există deja în arhivă*, cu legătura **Arată documentul existent**
și trei opțiuni:

| Opțiune | Efect |
|---|---|
| **Păstrează ambele** | Adaugă fișierul ca a doua copie; documentul existent rămâne neschimbat |
| **Înlocuiește existentul** | Șterge documentul existent (inclusiv detaliile corectate manual) și îl adaugă pe acesta în locul lui. Aplicația cere confirmare |
| **Renunță** | Nu adaugă fișierul |

### Un document a eșuat

Sub document este afișat motivul. Cele mai frecvente:

- **PDF protejat cu parolă:** eliminați parola din PDF și adăugați-l din nou.
- **Fișier deteriorat:** deschideți-l pe calculator; dacă nu se deschide nici acolo, folosiți
  altă copie.
- **Nu s-a găsit text lizibil:** scanarea este prea neclară. Scanați din nou, la cel puțin
  300 DPI.

După rezolvarea problemei, apăsați **Reîncearcă** (sau ștergeți documentul și adăugați-l din
nou).

---

## 4. Căutarea documentelor

![Fila Căutare](imagini/cautare.png)

### Cum se caută

În fila **Căutare**, scrieți ce căutați **cu propriile cuvinte** și apăsați **Caută** (sau
Enter). Exemple:

- *contractul de vânzare al apartamentului Popescu din Cluj*
- *testamentul lui Gheorghe Popa*
- *procura dată de Elena Popa în 2023*
- *convenția matrimonială Munteanu*
- *actul constitutiv Agro Verde SRL*
- *ipoteca pe strada Lalelelor nr. 5*

Cererea nu trebuie să conțină cuvintele exacte din document: aplicația caută și după sens.
Cererile pot fi scrise și fără diacritice.

### Sfaturi pentru rezultate mai bune

- Menționați **numele** părților (de familie și, dacă îl știți, prenumele).
- Menționați **tipul actului**: contract de vânzare, ipotecă, testament, procură, donație,
  certificat de moștenitor, convenție matrimonială, act constitutiv, declarație.
- Adăugați **adresa** sau **localitatea**, dacă este relevantă.
- Pentru o perioadă, scrieți anul: *din 2021*, *între 2019 și 2022*.
- Dacă nu găsiți documentul, reformulați cererea mai simplu, de exemplu doar numele și tipul.

### Rezultatele

- Sub caseta de căutare apar numărul de documente găsite, durata căutării și modelul care a
  verificat rezultatele.
- **Rezultate potrivite** sunt documentele care corespund cererii. Sunt ordonate **de la cel mai
  nou la cel mai vechi**, după data scrisă în document.
- Fiecare rezultat arată titlul, data, tipul, pagina potrivită și **o propoziție care explică
  de ce se potrivește**.
- **Posibil legate** (sub o linie despărțitoare) sunt documente înrudite, dar pe care aplicația
  nu le poate confirma. Merită o privire dacă documentul căutat nu este printre rezultatele
  potrivite.

Cel mai nou rezultat se deschide automat **în dreapta, la pagina potrivită**. Faceți clic pe
alt rezultat pentru a-l deschide pe acela. Deasupra documentului deschis aveți:

- **Deschide într-o filă nouă:** documentul, mai mare, într-o filă separată a browserului;
- **Descarcă originalul:** fișierul exact așa cum a fost adăugat (PDF, Word sau imagine).

Pentru documentele Word și imagini, în dreapta este afișată o copie PDF; originalul se
descarcă neschimbat.

### Alegerea modelului pentru o căutare

Lângă caseta de căutare, lista **Model pentru această căutare** permite alegerea modelului doar
pentru căutarea curentă:

- modelul implicit (cel din **Setări**, marcat *implicit*);
- alte modele locale descărcate (de exemplu unul mai mare, pentru o cerere dificilă);
- modelul online, dacă a fost configurat;
- **Fără model (rapid):** rezultatele apar instantaneu, dar nu sunt verificate; sunt cele mai
  apropiate documente după text, ordonate după relevanță.

Browserul ține minte ultima alegere. Când se salvează **Setările**, lista revine la modelul
implicit.

---

## 5. Lista tuturor documentelor

![Fila Toate documentele](imagini/toate-documentele.png)

Fila **Toate documentele** arată întreaga arhivă, câte 50 de documente pe pagină (butoanele
**Înapoi** și **Înainte**, în dreapta sus).

- **Ordonare:** faceți clic pe titlul unei coloane (*Titlu*, *Tip*, *Data documentului*,
  *Adăugat*, *Stare*). Un al doilea clic inversează ordinea.
- **Filtrare:** listele din stânga sus arată doar documentele cu o anumită stare (de exemplu
  *Eșuat*) sau de un anumit tip (de exemplu *Testament*).
- **Deschidere:** clic pe titlu.
- **Editează:** corectează titlul, tipul și data direct în listă.
- **Reîncearcă:** procesează din nou un document eșuat.
- **Șterge:** elimină definitiv documentul din arhivă. Aplicația cere confirmare. **Ștergerea
  nu poate fi anulată** (decât prin restaurarea unei copii de siguranță).

Ținând mouse-ul deasupra unei date, aflați de unde provine: *data citită din document*,
*data găsită în text*, *data setată manual* sau, dacă documentul nu conține nicio dată,
*s-a folosit data încărcării*.

---

## 6. Corectarea detaliilor unui document

Titlul, tipul și data sunt completate automat, dar pot fi corectate oricând:

- din rezultatele căutării: **Editează detaliile**;
- din *Toate documentele* sau din lista de încărcări: **Editează**.

Modificați **Titlul**, **Tipul documentului** sau **Data documentului**, apoi apăsați
**Salvează**. O dată corectată manual este păstrată chiar dacă documentul este procesat din
nou.

Data contează: rezultatele căutării sunt ordonate după ea.

---

## 7. Alegerea modelului de limbaj

![Fila Setări](imagini/setari.png)

Modelul de limbaj este „cititorul” aplicației: completează detaliile documentelor noi și
verifică rezultatele căutării. Se alege în fila **Setări**:

| Alegere | Ce pleacă de pe calculator | Viteză |
|---|---|---|
| **Model local pe acest calculator** (implicit) | Nimic | Fără placă video: aprox. un minut pe căutare și pe document |
| **Model online** | Primele pagini ale fiecărui document nou și fragmente din documentele găsite la căutare | Câteva secunde |
| **Fără model de limbaj** | Nimic | Instantaneu, dar fără verificarea rezultatelor; titlurile provin din numele fișierelor |

Recunoașterea textului din scanări și indexul de căutare rulează **întotdeauna** pe acest
calculator, indiferent de alegere.

După orice schimbare, apăsați **Testează** (verifică dacă modelul răspunde corect), apoi
**Salvează**. Alegerea se aplică documentelor adăugate și căutărilor făcute de acum înainte.

### Modelul local

Câmpurile *Adresa Ollama* și *Model* sunt completate la instalare; nu trebuie schimbate. Sub
ele se pot descărca alte modele locale (necesită internet o singură dată):

- **gemma3:4b**, recomandat, instalat implicit;
- **gemma3:12b**, mai precis, dar are nevoie de 16 GB RAM și, practic, de o placă video;
- **gemma3:1b**, cel mai rapid, pentru calculatoare mai vechi; mai puțin precis în limba română.

### Modelul online

> **Important:** cu un model online, fragmente din documentele clienților sunt trimise
> serviciului ales. Planurile gratuite pot păstra textul primit și îl pot folosi pentru
> antrenarea modelelor; serviciile cu plată cer de obicei un acord de prelucrare a datelor.
> Verificați condițiile serviciului, obligația de păstrare a secretului profesional și
> GDPR **înainte** de a folosi un model online pentru documentele clienților.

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
calculatorului. Documentele deschise își păstrează culorile originale.

---

## 9. Confidențialitate și siguranța datelor

- Documentele, detaliile lor și indexul de căutare sunt păstrate **doar pe acest calculator**.
- Cu modelul local, **nicio informație** nu este trimisă pe internet. Aplicația funcționează și
  fără conexiune la internet.
- Aplicația poate fi deschisă **doar de pe acest calculator**: nici alte calculatoare din rețea,
  nici site-urile deschise în browser nu au acces la arhivă.
- Jurnalul tehnic al aplicației nu conține numele fișierelor sau conținutul documentelor.
- **Copiile de siguranță** se fac cu scriptul `backup` (vedeți
  [Ghidul de instalare](INSTALARE.md#8-copii-de-siguranță-și-restaurare)). Persoana responsabilă
  cu calculatorul ar trebui să le facă regulat și să le păstreze și în afara calculatorului.

---

## 10. Întrebări frecvente

**Pot folosi aplicația de pe alt calculator sau de pe telefon?**
Nu. Arhiva este disponibilă doar pe calculatorul pe care este instalată.

**Ce se întâmplă dacă se oprește calculatorul în timp ce documentele se procesează?**
Nimic grav. La următoarea pornire, procesarea continuă de unde a rămas.

**De ce durează o căutare aproape un minut?**
Modelul local verifică fiecare rezultat pe calculatorul biroului. Pe un calculator fără placă
video, acest lucru durează. Pentru rezultate imediate, alegeți *Fără model (rapid)* în lista de
lângă caseta de căutare.

**Documentul există, dar nu apare la căutare.**
Verificați în *Toate documentele* că are starea **Gata**. Reformulați cererea mai simplu (de
exemplu doar numele și tipul actului) și uitați-vă și la *Posibil legate*. Puteți încerca și
alegerea *Fără model (rapid)*, care arată cele mai apropiate documente după text.

**Data unui document este greșită.**
Corectați-o cu **Editează** (secțiunea 6). Data corectată manual rămâne neschimbată.

**Am șters un document din greșeală.**
Ștergerea este definitivă. Documentul poate fi recuperat doar dintr-o copie de siguranță
(scriptul `restaurare`), dar restaurarea readuce **întreaga** arhivă la momentul copiei. Cel mai
simplu este să adăugați din nou fișierul original, dacă îl mai aveți.

**Pot adăuga documente în limba engleză?**
Da. Aplicația este gândită pentru documente în limba română, dar recunoaște și documente în
engleză.
