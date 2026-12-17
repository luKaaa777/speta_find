<sub>[English](en/INSTALLATION.md) · **Română**</sub>

# Ghid de instalare: Arhiva Notarială

Acest ghid este pentru persoana care instalează și întreține aplicația pe calculatorul
biroului notarial. Pentru folosirea de zi cu zi a aplicației, vedeți
[Ghidul de utilizare](GHID-UTILIZARE.md). O variantă scurtă, pas cu pas, pentru biroul notarial:
[Ghid de descărcare și instalare](DESCARCARE.md).

Pe **Windows**, aplicația se instalează ca program obișnuit, fără Docker: vedeți
[Programul pentru Windows](#programul-pentru-windows-fără-docker). Restul ghidului descrie
**versiunea cu Docker**, folosită pe macOS și Linux și, la alegere, pe Windows.

## Cuprins

- [Programul pentru Windows (fără Docker)](#programul-pentru-windows-fără-docker)

1. [Înainte de a începe](#1-înainte-de-a-începe)
2. [Instalarea Docker](#2-instalarea-docker)
3. [Descărcarea aplicației](#3-descărcarea-aplicației)
4. [Instalarea aplicației](#4-instalarea-aplicației)
5. [Verificarea instalării](#5-verificarea-instalării)
6. [Pornire, oprire și pornire automată](#6-pornire-oprire-și-pornire-automată)
7. [Performanță](#7-performanță)
8. [Copii de siguranță și restaurare](#8-copii-de-siguranță-și-restaurare)
9. [Actualizarea la o versiune nouă](#9-actualizarea-la-o-versiune-nouă)
10. [Importul unei arhive existente](#10-importul-unei-arhive-existente)
11. [Arhiva pe NAS](#11-arhiva-pe-nas)
12. [Configurare avansată](#12-configurare-avansată)
13. [Dezinstalare](#13-dezinstalare)
14. [Probleme frecvente](#14-probleme-frecvente)
15. [Comenzi utile](#15-comenzi-utile)

---

## Programul pentru Windows (fără Docker)

`ArhivaNotariala-Setup.exe` instalează aplicația pentru utilizatorul Windows curent, fără
drepturi de administrator: un program cu fereastra lui (Microsoft Edge WebView2), cu
recunoașterea textului (Tesseract, română, engleză și olandeză) inclusă. Pașii pentru birou
sunt în [Ghidul de descărcare](DESCARCARE.md#2-instalarea-pe-windows).

| | |
|---|---|
| Sistem | Windows 10 (1809 sau mai nou) sau Windows 11, 64 de biți; 8 GB RAM (16 recomandat); 10 GB liberi |
| Programul | `%LOCALAPPDATA%\Programs\ArhivaNotariala` (înlocuit la fiecare actualizare) |
| Datele acestui calculator | `%LOCALAPPDATA%\ArhivaNotariala`: copia locală a indexului, setările, modelul de căutare (`modele`), jurnalul (`jurnal\aplicatie.log`) și, opțional, un fișier `.env` |
| Spețele | în folderul arhivei, implicit `Documente\Arhiva Notarială`, sau pe NAS |
| Modelul de limbaj | Ollama, instalat opțional de programul de instalare; modelul `gemma3:4b` se descarcă la prima pornire |

Programul de instalare, actualizările și dezinstalarea **nu ating** datele acestui calculator,
fișierul `.env` din ele sau folderul arhivei: o nouă instalare le folosește din nou.

**Prima pornire.** Se descarcă modelul de căutare (1,1 GB, o singură dată) și modelul de limbaj
(aproximativ 3 GB); o bandă sub meniu arată progresul. Căutarea după cuvinte funcționează imediat.

**Actualizări.** Programul verifică la fiecare 12 ore versiunile publicate pe GitHub, descarcă în
fundal una nouă și o instalează la următoarea pornire, cu o fereastră de progres. Sunt
acceptate doar versiunile semnate de autor (cheia este verificată de program). Se opresc din
**Setări › Actualizări** sau cu `ACTUALIZARI_AUTOMATE=0` în `.env`.

**Arhiva pe NAS.** Din **Setări › Arhiva › Schimbă folderul… › + Locație de rețea**: adresa
(`\\192.168.2.5\Agnes`) și, dacă NAS-ul cere, utilizatorul și parola lui. Acestea sunt păstrate
de Windows (Manager de acreditări), ca la „Memorează acreditările” din Explorer. Unitățile de
rețea (`Z:`) apar singure. Vedeți și [secțiunea 11](#11-arhiva-pe-nas).

**Copii de siguranță.** Folderul arhivei conține spețele, titlurile, datele și indexul: copia
lui pe un disc extern este o copie completă și se deschide direct din aplicație. Datele
acestui calculator se refac singure din folder.

**De la versiunea cu Docker.** Programul de instalare poate dezinstala versiunea cu Docker
(Windows cere o confirmare de administrator). La prima pornire, programul deschide arhiva pe
care o folosea aceasta și preia NAS-ul, cu utilizatorul și parola, din
`C:\ArhivaNotariala\.env`. Folderul `C:\ArhivaNotariala`, cu spețele și copiile de siguranță,
rămâne. Docker Desktop se poate dezinstala apoi din Setări Windows, dacă nu mai este folosit.

**Configurare avansată.** Un fișier `.env` în `%LOCALAPPDATA%\ArhivaNotariala` acceptă
aceleași variabile ca versiunea cu Docker ([secțiunea 12](#12-configurare-avansată)), de exemplu
`OCR_LANGS=ron+eng+nld`; adresa și portul sunt alese de program.

**Dezinstalare.** Setări Windows › Aplicații › Arhiva Notarială › Dezinstalare. Pentru a șterge
tot, ștergeți apoi și `%LOCALAPPDATA%\ArhivaNotariala`; folderul arhivei rămâne până îl ștergeți.

---

## 1. Înainte de a începe

### Cum este construită aplicația

Arhiva Notarială rulează în **Docker**, un program gratuit care pornește aplicația într-un
mediu izolat, identic pe Windows, macOS și Linux. Docker aduce cu el tot ce trebuie:
recunoașterea textului (OCR) în limba română, conversia fișierelor Word, modelul de căutare
și serverul pentru modelul local de limbaj (Ollama). Nu trebuie instalat nimic altceva.

Pe calculator rulează două componente:

| Componentă | Rol |
|---|---|
| `app` | Aplicația propriu-zisă: interfața, arhiva, căutarea |
| `ollama` | Modelul local de limbaj (`gemma3:4b`), care citește spețele și verifică rezultatele |

Spețele sunt păstrate ca fișiere obișnuite în **folderul arhivei**: implicit
`arhive/Arhiva Notarială`, în folderul aplicației, sau pe NAS-ul biroului
([secțiunea 11](#11-arhiva-pe-nas)). Tot acolo, într-un subfolder ascuns `.arhiva`, sunt
titlurile, datele și indexul de căutare, așa că folderul poate fi copiat pe alt calculator și
folosit imediat. Setările aplicației și copia locală a indexului sunt într-un **volum Docker**
numit `arhiva-notariala_date`. Actualizările și reinstalările nu ating nici folderul, nici
volumul.

### Cerințe

| | Minim | Recomandat |
|---|---|---|
| Sistem de operare | Windows 10 (versiunea 22H2) sau Windows 11, 64 de biți; macOS (una dintre ultimele trei versiuni); Linux (Ubuntu 22.04+, Debian 12+) | Windows 11 |
| Procesor | 64 de biți, cu virtualizare activată | procesor din ultimii 5 ani |
| Memorie (RAM) | 8 GB | 16 GB |
| Spațiu liber pe disc | 25 GB + spațiul ocupat de spețe | 50 GB sau mai mult, pe SSD |
| Internet | la instalare (8–10 GB descărcați) și la actualizări | |

După instalare, aplicația funcționează **fără internet**.

### Durata

| Etapă | Durată aproximativă |
|---|---|
| Instalarea Docker | 10–15 minute (plus o repornire, pe Windows) |
| Instalarea aplicației | 20–40 de minute, în funcție de viteza internetului |
| Verificare | 5 minute |

### Licența Docker Desktop

Docker Desktop este gratuit pentru firmele cu mai puțin de 250 de angajați **și** sub
10 milioane USD venit anual, ceea ce acoperă practic orice birou notarial. Verificați
[condițiile Docker](https://www.docker.com/pricing/) dacă biroul depășește aceste praguri.
Pe Linux, Docker Engine este gratuit fără condiții.

---

## 2. Instalarea Docker

### Windows

1. **Verificați virtualizarea.** Deschideți *Task Manager* (Ctrl+Shift+Esc) → fila
   *Performance* → *CPU*. În dreapta jos trebuie să scrie *Virtualization: Enabled*. Dacă scrie
   *Disabled*, activați-o din BIOS/UEFI (opțiunea se numește *Intel VT-x*, *Intel Virtualization
   Technology*, *AMD-V* sau *SVM Mode*).
2. Descărcați **Docker Desktop for Windows** de la
   <https://www.docker.com/products/docker-desktop/>.
3. Rulați programul de instalare. Lăsați bifată opțiunea **Use WSL 2 instead of Hyper-V**.
4. Reporniți calculatorul când vi se cere.
5. Deschideți **Docker Desktop** din meniul Start și acceptați condițiile. Autentificarea cu un
   cont Docker **nu** este necesară (puteți alege *Skip* / *Continue without signing in*).
6. Așteptați până când, în colțul din stânga jos, apare **Engine running** (verde).
7. În Docker Desktop → *Settings* (rotița) → *General*, bifați
   **Start Docker Desktop when you sign in to your computer**. Așa, aplicația va fi disponibilă
   automat după fiecare pornire a calculatorului.

> **Calculatoare cu 8 GB RAM:** Docker folosește implicit jumătate din memorie, ceea ce poate fi
> prea puțin pentru modelul local. Creați fișierul `C:\Users\<utilizator>\.wslconfig` cu
> conținutul de mai jos, apoi rulați `wsl --shutdown` într-un Command Prompt și reporniți Docker
> Desktop:
>
> ```ini
> [wsl2]
> memory=6GB
> ```

### macOS

1. Descărcați **Docker Desktop for Mac** de la <https://www.docker.com/products/docker-desktop/>.
   Alegeți varianta potrivită: **Apple Silicon** (M1, M2, M3, M4…) sau **Intel** (meniul
   Apple → *About This Mac* arată tipul procesorului).
2. Deschideți fișierul `.dmg` și trageți Docker în *Applications*.
3. Porniți Docker din *Applications*, acceptați condițiile și acordați permisiunile cerute.
4. În Docker → *Settings* → *General*, bifați **Start Docker Desktop when you sign in**.
5. În *Settings* → *Resources*, setați **Memory** la cel puțin **6 GB** (8 GB dacă
   calculatorul are 16 GB sau mai mult).

### Linux (Ubuntu, Debian)

Instalați Docker Engine și pluginul Compose după
[instrucțiunile oficiale](https://docs.docker.com/engine/install/), sau, pe scurt:

```bash
curl -fsSL https://get.docker.com | sudo sh
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
```

Deconectați-vă și reconectați-vă (sau reporniți), apoi verificați:

```bash
docker compose version
```

---

## 3. Descărcarea aplicației

> **Windows.** Programul fără Docker, **ArhivaNotariala-Setup.exe**, este descris
> [mai sus](#programul-pentru-windows-fără-docker). Pentru versiunea cu Docker, programul de
> instalare **ArhivaNotariala-Docker-Setup.exe** (de pe aceeași pagină de versiuni) instalează
> și Docker Desktop, dacă lipsește, și face singur pașii 2–4. Aplicația ajunge în `C:\ArhivaNotariala`,
> cu aceleași scripturi și foldere ca mai jos, deci restul acestui ghid este valabil și pentru
> ea. Pașii de mai jos sunt pentru instalarea din codul sursă (macOS, Linux sau Windows).

1. Pe pagina GitHub a aplicației, deschideți secțiunea **Releases** și descărcați arhiva
   `.zip` a celei mai noi versiuni (sau butonul verde **Code → Download ZIP**).
   Dacă folosiți Git: `git clone <adresa depozitului> ArhivaNotariala`.
2. Dezarhivați-o într-un folder **permanent** (nu în *Downloads*), de preferat fără spații
   sau diacritice în cale, de exemplu:
   - Windows: `C:\ArhivaNotariala`
   - macOS / Linux: `~/ArhivaNotariala`

Folderul trebuie să conțină, printre altele, `docker-compose.yml`, `Dockerfile` și folderele
`app`, `docs` și `scripts`.

---

## 4. Instalarea aplicației

Docker trebuie să fie pornit (Engine running).

### Windows

Deschideți folderul aplicației, apoi `scripts\windows` și faceți **dublu-clic pe
`instaleaza.bat`**.

Dacă apare avertismentul *Windows protected your PC*, apăsați **More info → Run anyway**.
Scriptul face parte din aplicație și nu modifică nimic în afara Docker și a scurtăturii de pe
Desktop.

### macOS și Linux

Deschideți *Terminal* și rulați:

```bash
cd ~/ArhivaNotariala
bash scripts/linux-macos/instaleaza.sh
```

### Ce face scriptul de instalare

1. Verifică dacă Docker este instalat și pornit.
2. Creează fișierul de configurare `.env` (din `.env.example`), dacă nu există, și folderul
   `arhive`.
3. Construiește aplicația și pornește cele două componente (aici se descarcă cea mai mare parte
   a datelor; durează cel mai mult).
4. Descarcă modelul local de limbaj **gemma3:4b** (3,3 GB, o singură dată).
5. Așteaptă ca aplicația să pornească.
6. Creează o scurtătură **Arhiva Notarială** (pe Desktop; pe Linux și în meniul de aplicații).
7. Deschide aplicația în browser, la **<http://127.0.0.1:8000>**.

Scriptul se poate rula din nou oricând, de exemplu dacă a fost întrerupt: reia de unde a
rămas și nu șterge date.

---

## 5. Verificarea instalării

1. Deschideți **<http://127.0.0.1:8000>** (sau scurtătura de pe Desktop). Apare direct
   fila **Căutare**; aplicația nu are parolă, pentru că poate fi deschisă doar de pe acest
   calculator.
2. Mergeți la **Setări**. Trebuie să fie selectat *Model local pe acest calculator*, cu modelul
   `gemma3:4b` marcat *descărcat*. Apăsați **Testează**: după cel mult un minut trebuie să
   apară *Modelul a răspuns corect.*
3. În **Adăugare fișiere**, adăugați o speță de probă (un PDF sau un fișier Word).
   Așteptați starea **Gata** și verificați titlul și data completate automat.
4. În **Căutare**, descrieți situația din speță în câteva cuvinte și apăsați **Caută**. Speța
   trebuie să apară în *Rezultate potrivite* și să se deschidă în dreapta.
5. În **Setări**, jos, este afișată versiunea instalată (de exemplu *versiunea 1.2.1*).

Instalarea este completă. Arătați personalului [Ghidul de utilizare](GHID-UTILIZARE.md).

---

## 6. Pornire, oprire și pornire automată

Aplicația **pornește automat** odată cu Docker. Dacă Docker Desktop este setat să pornească la
autentificare (pasul 2), aplicația este disponibilă la scurt timp după pornirea
calculatorului; prima pagină poate apărea după aproximativ un minut.

Pentru pornire și oprire manuală:

| | Windows (dublu-clic) | macOS / Linux (Terminal) |
|---|---|---|
| Pornire | `scripts\windows\porneste.bat` | `bash scripts/linux-macos/porneste.sh` |
| Oprire | `scripts\windows\opreste.bat` | `bash scripts/linux-macos/opreste.sh` |

Oprirea nu afectează datele.

---

## 7. Performanță

Viteza depinde de modelul de limbaj ales și de placa video:

| Configurație | Un fișier nou | O căutare |
|---|---|---|
| Model local, laptop fără placă video dedicată | 30 s – 2 min | 30 s – 2 min |
| Model local, Linux cu procesor grafic Intel/AMD activat (Vulkan) | aprox. 25 s | 25–75 s |
| Model local, placă video NVIDIA | câteva secunde | câteva secunde |
| Model online (Gemini, Claude etc.) | câteva secunde | câteva secunde |
| Fără model de limbaj | câteva secunde | sub o secundă |

Valorile pentru Linux au fost măsurate pe un laptop Intel i7-1265U cu 16 GB RAM.
Fișierele scanate și culegerile mari durează mai mult.

### Placă video NVIDIA (Windows și Linux)

1. Windows: instalați cel mai nou driver NVIDIA. Linux: instalați și
   [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html).
2. Deschideți `docker-compose.yml` într-un editor de text (Notepad) și ștergeți semnul `#` de la
   începutul celor patru rânduri de sub *With an NVIDIA graphics card*:

   ```yaml
       deploy:
         resources:
           reservations:
             devices: [{ driver: nvidia, count: all, capabilities: [gpu] }]
   ```

   Păstrați exact spațiile de la începutul rândurilor.
3. Rulați din nou scriptul `instaleaza` (sau `actualizeaza`).

### Procesor grafic Intel/AMD (doar Linux)

În `docker-compose.yml`, ștergeți `#` de la rândurile `devices:` și `environment:` de sub
*Linux with an Intel/AMD graphics chip*, apoi rulați din nou `instaleaza`.

### Mac cu procesor Apple (M1, M2, M3, M4…)

Docker nu poate folosi placa video a unui Mac. Pentru viteză maximă, instalați Ollama direct
pe Mac și conectați aplicația la el:

1. Instalați Ollama de la <https://ollama.com/download> și rulați în Terminal:
   `ollama pull gemma3:4b`
2. În aplicație → **Setări** → *Adresa Ollama*, scrieți `http://host.docker.internal:11434`,
   apăsați **Testează**, apoi **Salvează**.

### Model mai mic sau mai mare

În **Setări** se poate descărca `gemma3:1b` (mai rapid, mai puțin precis, pentru calculatoare
vechi) sau `gemma3:12b` (mai precis; necesită 16 GB RAM și, practic, o placă video).

---

## 8. Copii de siguranță și restaurare

### Copie de siguranță

| Windows (dublu-clic) | macOS / Linux (Terminal) |
|---|---|
| `scripts\windows\backup.bat` | `bash scripts/linux-macos/backup.sh` |

Scriptul oprește aplicația câteva secunde, copiază într-un singur fișier **folderul `arhive`**
(toate arhivele de pe acest calculator, cu spețele și indexul lor) și **volumul de date**
(setările, istoricul căutărilor), apoi repornește aplicația. Copia apare în folderul
`backups` al aplicației, cu data și ora în nume, de exemplu
`backups/arhiva-2026-12-12_18-30.tar.gz`.

Recomandări:

- Faceți o copie **cel puțin săptămânal** și înainte de orice intervenție asupra calculatorului.
- Păstrați copiile și **în afara calculatorului**: un disc extern sau o stocare criptată.
  Un disc defect sau un calculator furat nu trebuie să însemne pierderea arhivei.
- Copiile conțin toate spețele arhivei și, dacă a fost configurat un model online, cheia API.
  Tratați-le cu același grad de confidențialitate ca originalele.
- Verificați din când în când că o copie se poate restaura (de exemplu pe alt calculator).
- O arhivă de pe **NAS** nu este inclusă: salvați-o cu instrumentele NAS-ului (de exemplu o
  copie programată pe un disc extern sau în altă locație), ca pe celelalte date ale biroului.

### Restaurare

| Windows (dublu-clic) | macOS / Linux (Terminal) |
|---|---|
| `scripts\windows\restaurare.bat` | `bash scripts/linux-macos/restaurare.sh` |

1. Puneți fișierul copiei (`arhiva-….tar.gz`) în folderul `backups` al aplicației (pe macOS și
   Linux puteți da și calea completă: `bash scripts/linux-macos/restaurare.sh /cale/fisier.tar.gz`).
2. Rulați scriptul și alegeți copia.
3. Confirmați scriind `DA`.

Înainte de restaurare, arhiva curentă este salvată automat în `backups`, deci operația se
poate anula restaurând acea copie. Se pot restaura și copiile făcute cu versiunea 1.0.

### Mutarea pe alt calculator

Instalați aplicația pe calculatorul nou (pașii 2–4), copiați acolo fișierul de backup în
`backups` și rulați `restaurare`.

Pentru a muta doar spețele, este suficient să copiați folderul arhivei (de exemplu
`arhive/Arhiva Notarială`, cu tot conținutul lui) în folderul `arhive` al calculatorului nou și
să-l deschideți din **Setări › Arhiva › Schimbă folderul…**. Nimic nu se procesează din nou.
Setările (modelul de limbaj, cheia API) se refac atunci manual.

---

## 9. Actualizarea la o versiune nouă

**Programul pentru Windows** se actualizează singur. **Instalat cu
ArhivaNotariala-Docker-Setup.exe:** descărcați noul `ArhivaNotariala-Docker-Setup.exe` și
rulați-l. Programul face întâi o copie de siguranță, apoi înlocuiește aplicația; la următoarea
pornire se descarcă noua versiune. Pașii de mai jos sunt pentru instalarea din codul sursă.

1. Descărcați noua versiune (din **Releases**) și dezarhivați-o **peste folderul existent**,
   înlocuind fișierele. Dacă ați instalat cu Git, acest pas este făcut automat de script.
2. Rulați scriptul de actualizare:

   | Windows (dublu-clic) | macOS / Linux (Terminal) |
   |---|---|
   | `scripts\windows\actualizeaza.bat` | `bash scripts/linux-macos/actualizeaza.sh` |

Scriptul face întâi o **copie de siguranță**, apoi reconstruiește aplicația și o repornește.
Spețele și setările se păstrează. Nu dezarhivați noua versiune într-un folder nou: spețele sunt
în subfolderul `arhive` al folderului aplicației.

> **De la 1.0 la 1.1.** La prima pornire, spețele existente sunt copiate automat în folderul
> arhivei `arhive/Arhiva Notarială`, sub numele lor originale, cu titlurile, datele și indexul
> lor (nimic nu se procesează din nou). Vechea copie rămâne în volumul de date, ca măsură de
> siguranță, deci arhiva ocupă temporar dublu pe disc. După ce ați verificat că spețele se
> deschid, o puteți șterge: `docker compose exec app rm -rf /app/data/files`. Versiunea nouă este afișată jos, în **Setări**.
Ce s-a schimbat în fiecare versiune: [CHANGELOG.md](../CHANGELOG.md).

> Dacă ați modificat `docker-compose.yml` (de exemplu pentru placa video NVIDIA), refaceți
> modificarea după ce dezarhivați noua versiune.

---

## 10. Importul unei arhive existente

**Din interfață (câteva sute de fișiere).** În fila **Adăugare fișiere**, apăsați *Alegeți
fișiere*, deschideți folderul, selectați tot (Ctrl+A, pe Mac Cmd+A) și confirmați. Nu există
limită de număr sau de mărime. Fișierele sunt copiate în folderul arhivei; procesarea continuă
în fundal, iar progresul fiecărui fișier este afișat.

**Direct în folderul arhivei (foldere mari, cu subfoldere).**

1. Copiați fișierele, cu subfolderele lor, în folderul arhivei: implicit
   `arhive/Arhiva Notarială`, în folderul aplicației (sau folderul arhivei de pe NAS).
2. În aplicație, **Setări › Arhiva › Importă fișierele din folder**.

Aplicația adaugă fiecare fișier PDF, DOCX, JPG și PNG acolo unde se află (subfolderele se
păstrează), sare peste duplicate și afișează câte fișiere au fost adăugate și câte nu au putut
fi citite. Cu modelul local, procesarea durează aproximativ 30 de secunde pe fișier; pentru mii
de fișiere, lăsați calculatorul pornit peste noapte.

---

## 11. Arhiva pe NAS

Un **NAS** (un server de fișiere din rețeaua biroului, de exemplu Synology sau QNAP) permite
mai multor calculatoare să lucreze cu aceeași arhivă. Aplicația se instalează pe fiecare
calculator, iar fiecare deschide același folder de pe NAS:

- un fișier este procesat o singură dată, pe calculatorul care l-a adăugat; celelalte
  calculatoare primesc titlul, data și indexul gata făcute, în cel mult un minut;
- pe NAS sunt doar fișiere, fără o bază de date comună. Fiecare calculator ține o copie locală
  a indexului și o actualizează din folder. O rețea căzută sau un calculator oprit în timpul
  lucrului nu poate strica arhiva;
- setările (modelul de limbaj, cheia API) și istoricul căutărilor rămân pe fiecare calculator.

Docker conectează singur folderul de pe NAS, la fel pe Windows, macOS și Linux; nu este nevoie
de o unitate de rețea mapată.

### Pe NAS

1. Creați un folder partajat, de exemplu `spete`, accesibil prin **SMB** (numit și „Windows
   file sharing”).
2. Creați un utilizator, de exemplu `arhiva`, cu drept de citire și scriere pe acest folder.
   Dați acces doar persoanelor care au dreptul să vadă spețele: oricine poate deschide folderul
   le poate citi.
3. Notați adresa IP a NAS-ului, de exemplu `192.168.1.10`. Este bine ca adresa să fie fixă
   (rezervată în router).

### Pe fiecare calculator

1. Deschideți fișierul `.env` din folderul aplicației (cu Notepad sau TextEdit). În blocul
   *NAS*, ștergeți `#` de la începutul rândurilor și completați-le:

   ```ini
   COMPOSE_FILE=docker-compose.yml:docker-compose.nas.yml
   COMPOSE_PATH_SEPARATOR=:
   NAS_NUME=NAS birou
   NAS_ADRESA=192.168.1.10
   NAS_DOSAR=spete
   NAS_UTILIZATOR=arhiva
   NAS_PAROLA=parola utilizatorului
   ```

   `NAS_NUME` este numele sub care apare NAS-ul în aplicație. Parola nu poate conține virgule.
2. Rulați `porneste` (sau `docker compose up -d`).
3. În aplicație, **Setări › Arhiva › Schimbă folderul…**, alegeți NAS-ul, creați sau alegeți
   folderul arhivei și apăsați **Deschide acest folder**. Pe celelalte calculatoare, alegeți
   **același** folder.

**Spețe existente.** Dacă aveți deja spețe pe un calculator, copiați întâi folderul
`arhive/Arhiva Notarială` (cu tot conținutul lui) pe NAS, apoi deschideți copia din aplicație:
nimic nu se procesează din nou. De atunci, folosiți doar copia de pe NAS.

**Schimbarea adresei sau a parolei NAS-ului.** După modificarea lui `.env`, Docker trebuie să
refacă legătura:

```bash
docker compose down
docker volume rm arhiva-notariala_nas
docker compose up -d
```

**Bine de știut.**

- NAS-ul trebuie să fie pornit când pornește aplicația. Dacă nu era, porniți aplicația cu
  `porneste` după ce NAS-ul este disponibil.
- Dacă NAS-ul devine inaccesibil în timpul lucrului, aplicația afișează un mesaj în **Setări**
  și în bara de sus și reîncearcă singură în fiecare minut.
- Nu deschideți același folder de arhivă pe două calculatoare care nu folosesc același NAS
  (de exemplu două copii pe stick-uri diferite, modificate separat): copiile nu se unesc.

---

## 12. Configurare avansată

Setările de bază se fac din aplicație (**Setări**). Fișierul `.env` din folderul aplicației
conține câteva opțiuni suplimentare, explicate în [`.env.example`](../.env.example). După o
modificare a lui `.env`, rulați `porneste` (sau `docker compose up -d`).

| Opțiune | Când se schimbă |
|---|---|
| `PORT` | Portul 8000 este folosit de alt program. Exemplu: `PORT=8080`, apoi aplicația se deschide la `http://127.0.0.1:8080` (scurtătura se actualizează rulând din nou `instaleaza`) |
| `LOG_QUERIES` | `false` pentru a nu păstra istoricul căutărilor |

**Fără internet, garantat.** Cu modelul local, aplicația nu are nevoie de internet după
instalare. Pentru a o izola complet, componentele pot fi puse într-o rețea Docker fără ieșire
(`internal: true`); modelul online și descărcarea de modele noi nu mai funcționează atunci.
Vedeți [documentația tehnică](TEHNIC.md).

**Acces din alte calculatoare.** Deschiderea aplicației prin rețea nu este suportată:
aplicația nu are autentificare și ar expune arhiva oricui din rețea. Pentru mai multe
calculatoare, instalați aplicația pe fiecare și folosiți o arhivă pe NAS
([secțiunea 11](#11-arhiva-pe-nas)).

---

## 13. Dezinstalare

**Instalat cu ArhivaNotariala-Docker-Setup.exe:** Setări Windows → **Aplicații** → **Arhiva
Notarială** → **Dezinstalare**. Aplicația este oprită și fișierele ei sunt șterse; spețele
(`C:\ArhivaNotariala\arhive`), copiile de siguranță și volumul de date rămân. Imaginile Docker
ale aplicației (aproximativ 5 GB) se pot șterge din Docker Desktop → **Images**.

**Oprire, cu păstrarea datelor** (aplicația se poate reinstala oricând cu `instaleaza`):

```bash
docker compose down
```

**Ștergere completă.** Faceți mai întâi o copie de siguranță! Operația este ireversibilă:

```bash
docker compose down --volumes --rmi all
```

Comanda șterge setările și indexul local, dar nu și spețele, care sunt în folderul `arhive`.
Ștergând apoi folderul aplicației (și scurtătura de pe Desktop), ștergeți și spețele de pe
acest calculator; mutați întâi folderul `arhive` în altă parte dacă vreți să le păstrați. O
arhivă de pe NAS nu este atinsă. Docker Desktop se dezinstalează
ca orice alt program.

Comenzile se rulează într-un terminal deschis în folderul aplicației.

---

## 14. Probleme frecvente

**„Docker nu rulează” / „Docker Desktop nu ruleaza”**
Porniți Docker Desktop și așteptați *Engine running*, apoi rulați din nou scriptul.

**Windows: „WSL 2 installation is incomplete” sau Docker nu pornește**
Deschideți *PowerShell* ca administrator, rulați `wsl --update`, apoi reporniți calculatorul.
Verificați și virtualizarea (secțiunea 2).

**Linux: „permission denied” la comenzile docker**
Rulați `sudo usermod -aG docker $USER`, apoi deconectați-vă și reconectați-vă.

**Pagina nu se deschide imediat după pornirea calculatorului**
La pornire, aplicația încarcă modelul de căutare; așteptați un minut și reîncărcați pagina.
Dacă apare pagina *Arhiva Notarială* cu butonul **Încearcă din nou**, apăsați-l după câteva
secunde.

**„Aplicația poate fi deschisă doar de pe acest calculator”**
Deschideți aplicația exact la `http://127.0.0.1:8000` (sau `http://localhost:8000`), nu prin
adresa IP a calculatorului.

**Portul 8000 este ocupat** (instalarea se oprește cu *port is already allocated*)
Setați alt port în `.env` (de exemplu `PORT=8080`) și rulați din nou `instaleaza`.

**„Serverul de modele locale (Ollama) nu rulează”**
Rulați `porneste`. Dacă problema persistă: `docker compose logs --tail 50 ollama`.

**„Modelul local … nu este descărcat încă”**
În **Setări**, la lista de modele, apăsați **Descarcă** lângă `gemma3:4b` (necesită internet).

**Modelul local nu pornește sau aplicația se blochează la căutare**
De obicei este prea puțină memorie alocată Docker. Măriți memoria (secțiunea 2) sau alegeți
în **Setări** modelul mai mic `gemma3:1b`.

**Totul funcționează, dar foarte încet**
Vedeți [Performanță](#7-performanță). Pe un calculator fără placă video, un minut pe căutare este
normal pentru modelul local.

**Un fișier are starea „Eșuat”**
Motivul este afișat sub fișier (de exemplu PDF protejat cu parolă sau fișier deteriorat).
După rezolvare, apăsați **Reîncearcă** sau adăugați din nou fișierul.

**Aplicația nu pornește după configurarea NAS-ului**
Mesajul lui `porneste` (sau al lui `docker compose up -d`) arată cauza: *Permission denied*
înseamnă utilizator sau parolă greșite; *Host is down* sau *No route to host*, o adresă greșită
sau un NAS oprit. Corectați `.env`, apoi refaceți legătura (comenzile din
[secțiunea 11](#11-arhiva-pe-nas)).

**„Folderul arhivei nu poate fi accesat” (sau „nu poate fi citit”)**
NAS-ul este oprit sau rețeaua nu funcționează. Aplicația reîncearcă singură în fiecare minut.
Dacă problema persistă după ce NAS-ul este din nou disponibil, rulați `porneste`.

**Linux: aplicația nu poate scrie în folderul `arhive`**
Rulați din nou `instaleaza`: dă aplicației dreptul de a scrie în folder.

**Discul este plin**
Docker păstrează versiuni vechi ale aplicației după actualizări. Eliberați spațiu cu
`docker image prune` (nu atinge spețele).

### Jurnalul aplicației

Pentru diagnosticare, într-un terminal deschis în folderul aplicației:

```bash
docker compose logs --tail 200 app
```

Jurnalul nu conține numele fișierelor sau conținutul spețelor (doar identificatori
interni), deci poate fi trimis pentru asistență.

---

## 15. Comenzi utile

Toate se rulează dintr-un terminal deschis în folderul aplicației.

| Comandă | Ce face |
|---|---|
| `docker compose ps` | Arată dacă cele două componente rulează |
| `docker compose up -d` | Pornește aplicația |
| `docker compose stop` | Oprește aplicația |
| `docker compose logs --tail 200 app` | Ultimele mesaje ale aplicației |
| `docker compose exec ollama ollama list` | Modelele locale descărcate |
| `docker compose exec ollama ollama pull gemma3:4b` | Descarcă un model local |
| `docker volume ls` | Volumele de date (`arhiva-notariala_date`, `arhiva-notariala_modele`) |
| `curl http://127.0.0.1:8000/api/health` | Starea aplicației: versiune, număr de fișiere |
