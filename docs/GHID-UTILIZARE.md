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
8. [Folderul arhivei](#8-folderul-arhivei)
9. [Aspect: mod întunecat și teme de sărbători](#9-aspect-mod-întunecat-și-teme-de-sărbători)
10. [Confidențialitate și siguranța datelor](#10-confidențialitate-și-siguranța-datelor)
11. [Întrebări frecvente](#11-întrebări-frecvente)

---

## 1. Pe scurt

1. **Adăugați** spețele în fila *Adăugare fișiere*: câte o speță pe fișier sau culegeri
   întregi. Aplicația le citește singură și completează titlul și data.
2. **Căutați** în fila *Căutare*, descriind situația juridică sau întrebarea cu propriile
   cuvinte.
3. **Deschideți** rezultatul: speța apare în dreapta, la pagina potrivită.

Aplicația are patru file, în bara de sus: **Căutare**, **Adăugare fișiere**,
**Toate spețele** și **Setări**. În dreapta barei se află numele folderului arhivei deschise
(vedeți [secțiunea 8](#8-folderul-arhivei)) și comutatorul **Mod întunecat**.

---

## 2. Deschiderea aplicației

Faceți dublu-clic pe scurtătura **Arhiva Notarială** de pe Desktop. Pe Windows, aplicația se
deschide în fereastra ei; închiderea ferestrei o oprește (dacă se procesează încă spețe, rămâne
lângă ceas până termină). Versiunea cu Docker și cea pentru Mac se deschid în browser, la adresa
**<http://127.0.0.1:8000>** (Chrome, Edge, Firefox sau Safari).

Pe Windows, programul verifică în fiecare oră dacă există o versiune nouă și o descarcă în
fundal; versiunea nouă se instalează la următoarea pornire a programului. Actualizările pot fi
oprite sau căutate imediat din **Setări › Actualizări**.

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

Fișierul este păstrat în folderul arhivei sub numele lui. Dacă există deja un fișier cu
același nume, cel nou primește un număr, de exemplu *speta (2).pdf*; niciun fișier nu este
suprascris.

### Ce se întâmplă după adăugare

Fiecare fișier apare în listă, cu starea lui:

| Stare | Înțeles |
|---|---|
| **Se încarcă** | Fișierul este copiat în folderul arhivei |
| **În așteptare** | Așteaptă la rând să fie citit |
| **Se procesează** | Aplicația citește textul, recunoaște scanările și completează detaliile |
| **Gata** | Fișierul este în arhivă și poate fi găsit la căutare. Titlul, tipul și data pot sosi puțin mai târziu (vedeți mai jos) |
| **Eșuat** | Fișierul nu a putut fi citit; motivul este afișat dedesubt |
| **Neadăugat** | Fișierul nu a fost adăugat (tip nesuportat, fișier gol sau duplicat) |

Un fișier ajunge **Gata**, deci poate fi căutat, de obicei în câteva secunde; un fișier scanat
are nevoie de încă câteva secunde pentru fiecare pagină. Titlul, tipul și data sunt completate
apoi de modelul de limbaj, în fundal, fișier după fișier: cu modelul local, aproximativ 15–60 de
secunde pentru fiecare; cu un model online, câteva secunde. Până atunci, titlul este numele
fișierului, data este cea găsită în text, iar sub titlu scrie *Se poate căuta deja. Titlul, tipul
și data se completează automat în câteva minute.*

Puteți lucra în continuare în celelalte file, sau chiar închide fereastra: procesarea continuă
în fundal (programul rămâne lângă ceas până termină).

După ce detaliile au fost completate, verificați titlul și data. Dacă trebuie corectate, apăsați
**Editează** (vedeți [secțiunea 6](#6-corectarea-titlului-și-a-datei)). O corectură făcută
înainte ca modelul să termine rămâne: modelul nu o suprascrie.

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
- **Căutare în listă:** scrieți în caseta din stânga sus un cuvânt din titlu, din numele
  fișierului, numele unei părți, un număr de înregistrare sau o adresă. Lista se restrânge pe
  măsură ce scrieți; literele mari și diacriticele nu contează („stefanescu” găsește
  „Ștefănescu”). Cu mai multe cuvinte, rămân spețele care le conțin pe toate. Pentru a găsi
  spețe după conținut, folosiți fila *Căutare*.
- **Filtrare:** lista de lângă caseta de căutare arată doar fișierele cu o anumită stare (de
  exemplu *Eșuat*).
- **Deschidere:** clic pe titlu.
- **Editează:** corectează titlul și data direct în listă.
- **Recompletează detaliile:** modelul de limbaj ales în **Setări** citește din nou fișierul și
  completează titlul, tipul, data și părțile. Este util după ce ați ales un model mai bun.
  Ce ați corectat de mână (titlul, tipul, data) se păstrează. Butonul
  **Recompletează detaliile la toate**, de sus, face același lucru pentru toate spețele gata;
  lucrul se face în fundal, iar căutarea funcționează între timp. Dacă modelul nu răspunde
  (de exemplu, s-a atins limita unui plan gratuit și nu este adăugat niciun serviciu de
  rezervă), speța își păstrează detaliile de până atunci și apare un mesaj sub titlu; încercați
  din nou mai târziu.
- **Reîncearcă erorile** (sus, lângă căutare): reia dintr-o dată tot ce nu a reușit:
  procesează din nou fișierele *Eșuate* și completează detaliile spețelor la care nu au fost
  completate (de exemplu când serverele serviciului online erau supraîncărcate). Lucrul se
  face în fundal; un mesaj spune câte fișiere și câte spețe au fost reluate. Detaliile care
  lipsesc sunt reluate și singure, la fiecare pornire a aplicației.
- **Reîncearcă:** procesează din nou un singur fișier eșuat (sau unul lăsat neterminat de alt
  calculator, vedeți [secțiunea 8](#arhiva-pe-nas-mai-multe-calculatoare)).
- **Șterge:** scoate speța din arhivă, după confirmare. Fișierul nu este distrus: este mutat
  în subfolderul **Șterse** al folderului arhivei, de unde poate fi recuperat (vedeți
  [Întrebări frecvente](#11-întrebări-frecvente)).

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

După orice schimbare, apăsați **Salvează**. **Testează** verifică înainte de salvare dacă
modelul răspunde corect. Alegerea se aplică fișierelor adăugate și căutărilor făcute de acum
înainte; pentru spețele deja adăugate, folosiți **Recompletează detaliile** (vedeți
[secțiunea 5](#5-lista-tuturor-spețelor)).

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
2. Alegeți **Serviciul**. Fiecare este marcat *plan gratuit* (Google Gemini, Mistral) sau
   *cu plată* (Anthropic Claude, OpenAI, DeepSeek, xAI Grok).
3. Apăsați **Obțineți o cheie API**: se deschide pagina serviciului unde vă creați un cont și o
   cheie. Copiați cheia în câmpul **Cheie API**.
4. Apăsați **Salvează**. Salvarea durează câteva secunde: aplicația caută cel mai nou model
   rapid pe care îl oferă cheia (de exemplu Gemini Flash la Google, Claude Haiku la Anthropic)
   și verifică dacă răspunde. Numele modelului apare apoi sub cheie, cu mențiunea
   *ales automat*.

Modelul nu se alege de mână. O dată pe zi, la pornire, aplicația verifică din nou și trece singură la
un model mai nou sau îl înlocuiește pe unul retras de serviciu. Dacă salvarea nu reușește, un
mesaj spune de ce: de obicei cheia este greșită sau calculatorul nu are internet.

Cheia este păstrată doar pe acest calculator și nu mai este afișată după salvare. Pentru a o
schimba, scrieți una nouă; lăsat gol, câmpul păstrează cheia existentă.

#### Servicii de rezervă

Planurile gratuite au o limită de cereri pe minut și pe zi. Ca lucrul să nu se oprească atunci
când limita este atinsă, puteți adăuga **servicii de rezervă**, fiecare cu propria cheie:

1. Sub *Servicii de rezervă*, alegeți serviciul (de exemplu Mistral, care are și el un plan
   gratuit).
2. Copiați cheia lui în câmpul de sub listă și apăsați **Adaugă**. Aplicația verifică cheia și
   alege singură modelul, ca la serviciul principal.

Când cererile serviciului principal se termină sau serverele lui sunt supraîncărcate, aplicația
trece singură la primul serviciu de rezervă, apoi la următorul, iar la final la modelul local,
dacă Ollama și modelul local sunt instalate pe calculator (Ollama este pornit automat). Nu
trebuie apăsat nimic. După câteva minute, aplicația încearcă din nou serviciul principal.
Dacă niciunul nu poate răspunde, sub titlul speței apare un mesaj și speța se reia cu
**Reîncearcă erorile**.

**Elimină**, lângă un serviciu din listă, îl scoate dintre rezerve. Dacă alegeți alt serviciu
principal, cheia celui vechi nu se pierde: devine prima rezervă.

---

## 8. Folderul arhivei

Spețele sunt păstrate într-un **folder al arhivei**, ca fișiere obișnuite, sub numele lor.
Numele folderului deschis apare în bara de sus, în dreapta; un clic pe el deschide **Setări**,
unde, în secțiunea **Arhiva**, se văd locul folderului și numărul de spețe.

În folder se află:

- fișierele spețelor, sub numele cu care au fost adăugate;
- subfolderul **Șterse**, cu fișierele șterse din aplicație;
- un subfolder ascuns, **.arhiva**, cu titlul, data și indexul de căutare al fiecărei spețe.
  Nu îl modificați și nu îl ștergeți: datorită lui, folderul se deschide pe orice calculator
  imediat, fără ca spețele să fie procesate din nou.

Implicit, aplicația folosește folderul *Arhiva Notarială* din locația **Acest calculator**
(folderul `arhive` din folderul aplicației).

### Alegerea altui folder

1. În **Setări**, secțiunea **Arhiva**, apăsați **Schimbă folderul…**.
2. Sus apar locațiile disponibile: **Acest calculator** și, dacă a fost configurat, NAS-ul
   biroului. Deschideți un folder cu un clic; **Înapoi la folderul părinte** urcă un nivel.
   Folderele marcate *arhivă* au mai fost folosite de aplicație. În programul pentru Windows,
   **+ Locație de rețea** adaugă NAS-ul: adresa lui (de exemplu `\\192.168.2.5\Agnes`) și, dacă
   cere, utilizatorul și parola NAS-ului; **Elimină locația din listă** o scoate din listă, fără
   să atingă ceva pe NAS.
3. Pentru o arhivă nouă, scrieți un nume în caseta de jos și apăsați **Creează folderul**.
4. Apăsați **Deschide acest folder**. Un folder care nu este încă arhivă devine una nouă, goală
   (aplicația cere confirmare).

Folderul nu poate fi schimbat cât timp acest calculator procesează fișiere. Setările (modelul
de limbaj, cheia API) și istoricul căutărilor aparțin calculatorului: nu se schimbă odată cu
folderul și nu sunt puse în el.

### Predarea unei arhive altcuiva

Copiați **folderul întreg** (cu tot ce conține) pe un disc extern sau un stick. Persoana care
îl primește îl pune în folderul `arhive` al aplicației ei, apoi îl deschide cu
**Schimbă folderul…**. Spețele apar imediat, cu titlurile, datele și corecturile făcute; nimic
nu este procesat din nou.

### Fișiere puse direct în folder

Fișierele copiate în folderul arhivei din afara aplicației (de exemplu din File Explorer sau
Finder) **nu** sunt adăugate automat. Apăsați **Importă fișierele din folder**: aplicația
caută fișierele PDF, Word, JPG și PNG care nu sunt încă în arhivă (în afară de cele din
*Șterse*) și le adaugă acolo unde sunt, fără să le copieze. Fiecare fișier nou este procesat
o singură dată, pe calculatorul care l-a importat.

Nu redenumiți și nu mutați fișierele care sunt deja în arhivă: aplicația nu le mai găsește
(speța rămâne în listă, dar fișierul nu se mai deschide). Readuceți fișierul la numele și locul
inițial.

### Arhiva pe NAS (mai multe calculatoare)

Dacă biroul are un NAS (adăugat ca locație de rețea, ca mai sus, sau configurat în versiunea cu
Docker: vedeți [Ghidul de instalare](INSTALARE.md#11-arhiva-pe-nas)), aplicația se instalează pe fiecare
calculator și fiecare deschide **același folder** de pe NAS. Atunci:

- fiecare calculator vede spețele adăugate de celelalte, în cel mult un minut; butonul
  **Sincronizează acum** le aduce imediat, iar fila *Toate spețele* le aduce la fiecare
  deschidere;
- un fișier este procesat o singură dată, pe calculatorul care l-a adăugat; celelalte primesc
  rezultatul gata făcut;
- corecturile de titlu și dată și ștergerile ajung și ele pe celelalte calculatoare. Dacă două
  persoane corectează aceeași speță în același timp, rămâne ultima salvare;
- fiecare calculator își păstrează propriile setări și propriul istoric al căutărilor.

Dacă un calculator a fost oprit în timp ce procesa un fișier, după 30 de minute fișierul poate
fi procesat de pe alt calculator: în *Toate spețele*, apăsați **Reîncearcă** lângă el.

Dacă NAS-ul nu este accesibil (rețea căzută, NAS oprit), apare un mesaj în **Setări** și în
bara de sus. Aplicația reîncearcă singură în fiecare minut.

---

## 9. Aspect: mod întunecat și teme de sărbători

![Căutare în modul întunecat](imagini/cautare-mod-intunecat.png)

Comutatorul **Mod întunecat**, în dreapta barei de sus, schimbă culorile interfeței. Alegerea
este reținută de browser. Până la prima alegere, aplicația urmează setarea de culori a
calculatorului. Fișierele deschise își păstrează culorile originale.

De sărbători, aplicația își schimbă singură culorile și pune un semn lângă nume, în ambele
moduri:

| Temă | Perioada | Semn |
|---|---|---|
| Halloween | 20 octombrie – 1 noiembrie | 🎃, culori portocalii |
| Paște (ortodox) | de la Florii până în a doua zi de Paște | 🐣, culori violet |
| Crăciun | 1 decembrie – 1 ianuarie | 🎄, culori verzi |

Tema nu schimbă nimic altceva și dispare singură la sfârșitul perioadei.

---

## 10. Confidențialitate și siguranța datelor

- Spețele, detaliile lor și indexul de căutare sunt păstrate **doar în folderul arhivei**: pe
  acest calculator sau, dacă biroul îl folosește, pe NAS-ul biroului. Oricine are acces la
  folder poate citi spețele; dați-l doar persoanelor care au dreptul să le vadă.
- Cu modelul local, **nicio informație** nu este trimisă pe internet. Aplicația funcționează și
  fără conexiune la internet.
- Aplicația poate fi deschisă **doar de pe acest calculator**: nici alte calculatoare din rețea,
  nici site-urile deschise în browser nu au acces la arhivă.
- Jurnalul tehnic al aplicației nu conține numele fișierelor sau conținutul spețelor.
- **Copiile de siguranță** se fac cu scriptul `backup` (vedeți
  [Ghidul de instalare](INSTALARE.md#8-copii-de-siguranță-și-restaurare)). Persoana responsabilă
  cu calculatorul ar trebui să le facă regulat și să le păstreze și în afara calculatorului.
  O arhivă de pe NAS se salvează împreună cu restul NAS-ului.

---

## 11. Întrebări frecvente

**Pot folosi aplicația de pe alt calculator sau de pe telefon?**
De pe telefon, nu. Pe alt calculator, da: instalați aplicația și acolo, apoi deschideți același
folder de pe NAS sau o copie a folderului (vedeți [secțiunea 8](#8-folderul-arhivei)).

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
Fișierul este în subfolderul **Șterse** al folderului arhivei. Mutați-l înapoi în folderul
arhivei și apăsați **Importă fișierele din folder** (în **Setări**). Speța este procesată din
nou, deci titlul și data corectate manual trebuie corectate încă o dată.

**Pot goli folderul „Șterse”?**
Da. Fișierele de acolo nu mai fac parte din arhivă; ștergeți-le când sunteți sigur că nu mai
aveți nevoie de ele.

**Sub titlu scrie că serverele Google Gemini sunt supraîncărcate.**
Serverele Google sunt prea aglomerate în acel moment, de obicei la orele de vârf; problema
este la Google, nu în aplicație și nici în fișier. Aplicația reîncearcă singură de două ori,
după câteva secunde, și încă o dată la următoarea pornire. Ca să nu așteptați, apăsați după
câteva minute **Reîncearcă erorile** în *Toate spețele*. Fișierul poate fi căutat între timp; doar titlul,
tipul și data așteaptă. Același mesaj poate apărea, cu alt nume, și la celelalte servicii.

**Sub titlu scrie că cererile disponibile pe cheie s-au terminat.**
Limita planului (de obicei cea gratuită) a fost atinsă și nu a mai răspuns niciun serviciu de
rezervă sau modelul local. Adăugați un serviciu de rezervă în **Setări** (vedeți
[secțiunea 7](#servicii-de-rezervă)) sau așteptați: limitele pe minut trec după un minut, cele pe
zi a doua zi. Apoi apăsați **Reîncearcă erorile** în *Toate spețele*.

**Pot alege eu modelul online?**
Nu. Aplicația folosește întotdeauna cel mai nou model rapid al serviciului ales, pe care îl
verifică singură. Așa nu poate fi ales din greșeală un model care nu funcționează.

**Numele modelului online s-a schimbat.**
Este normal: serviciul a lansat un model mai nou sau l-a retras pe cel vechi, iar aplicația a
trecut singură la cel nou la pornire. Nu trebuie făcut nimic.

**Serviciul online pe care îl foloseam nu mai apare în listă.**
Aplicația oferă acum doar serviciile la care poate alege singură modelul: Google Gemini,
Mistral, Anthropic Claude, OpenAI, DeepSeek și xAI Grok. Alegeți unul dintre ele în **Setări**,
introduceți cheia lui și salvați (vedeți [secțiunea 7](#modelul-online)).

**Ceva nu merge și am nevoie de ajutor.**
În **Setări**, sub *Raport pentru asistență*, apăsați **Copiază raportul**, apoi lipiți-l
(Ctrl+V) într-un e-mail către cel care vă ajută. Raportul conține versiunea aplicației,
serviciul și modelul folosite, spețele cu erori, mesajele primite de la serviciul online și
ultimele rânduri din jurnalul aplicației. Cheia API nu apare în raport.

**Pot adăuga spețe în limba engleză?**
Da. Aplicația este gândită pentru spețe în limba română, dar recunoaște și texte în engleză.
