<sub>[English](en/INSTALLATION.md) · **Română**</sub>

# Ghid de instalare: Arhiva Notarială

Acest ghid este pentru persoana care instalează și întreține aplicația pe calculatorul
biroului notarial. Pentru folosirea de zi cu zi a aplicației, vedeți
[Ghidul de utilizare](GHID-UTILIZARE.md).

## Cuprins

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
11. [Configurare avansată](#11-configurare-avansată)
12. [Dezinstalare](#12-dezinstalare)
13. [Probleme frecvente](#13-probleme-frecvente)
14. [Comenzi utile](#14-comenzi-utile)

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
| `ollama` | Modelul local de limbaj (`gemma3:4b`), care citește documentele și verifică rezultatele |

Datele (baza de date și fișierele) sunt păstrate într-un **volum Docker** numit
`arhiva-notariala_date`, separat de folderul aplicației. Astfel, actualizările și
reinstalările nu ating documentele.

### Cerințe

| | Minim | Recomandat |
|---|---|---|
| Sistem de operare | Windows 10 (versiunea 22H2) sau Windows 11, 64 de biți; macOS (una dintre ultimele trei versiuni); Linux (Ubuntu 22.04+, Debian 12+) | Windows 11 |
| Procesor | 64 de biți, cu virtualizare activată | procesor din ultimii 5 ani |
| Memorie (RAM) | 8 GB | 16 GB |
| Spațiu liber pe disc | 25 GB + spațiul ocupat de documente | 50 GB sau mai mult, pe SSD |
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
2. Creează fișierul de configurare `.env` (din `.env.example`), dacă nu există.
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
3. În **Adăugare fișiere**, adăugați un document de probă (de exemplu un contract în PDF).
   Așteptați starea **Gata** și verificați titlul, tipul și data completate automat.
4. În **Căutare**, descrieți documentul în câteva cuvinte și apăsați **Caută**. Documentul
   trebuie să apară în *Rezultate potrivite* și să se deschidă în dreapta.
5. În **Setări**, jos, este afișată versiunea instalată (de exemplu *versiunea 1.0.0*).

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

| Configurație | Un document nou | O căutare |
|---|---|---|
| Model local, laptop fără placă video dedicată | 30 s – 2 min | 30 s – 2 min |
| Model local, Linux cu procesor grafic Intel/AMD activat (Vulkan) | aprox. 25 s | 25–75 s |
| Model local, placă video NVIDIA | câteva secunde | câteva secunde |
| Model online (Gemini, Claude etc.) | câteva secunde | câteva secunde |
| Fără model de limbaj | câteva secunde | sub o secundă |

Valorile pentru Linux au fost măsurate pe un laptop Intel i7-1265U cu 16 GB RAM.
Documentele scanate durează mai mult, din cauza recunoașterii textului.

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

Scriptul oprește aplicația câteva secunde, copiază **întreaga arhivă** (baza de date, toate
documentele, setările) într-un singur fișier și repornește aplicația. Copia apare în folderul
`backups` al aplicației, cu data și ora în nume, de exemplu
`backups/arhiva-2026-12-12_18-30.tar.gz`.

Recomandări:

- Faceți o copie **cel puțin săptămânal** și înainte de orice intervenție asupra calculatorului.
- Păstrați copiile și **în afara calculatorului**: un disc extern sau o stocare criptată.
  Un disc defect sau un calculator furat nu trebuie să însemne pierderea arhivei.
- Copiile conțin documentele clienților și, dacă a fost configurat un model online, cheia API.
  Tratați-le cu același grad de confidențialitate ca originalele.
- Verificați din când în când că o copie se poate restaura (de exemplu pe alt calculator).

### Restaurare

| Windows (dublu-clic) | macOS / Linux (Terminal) |
|---|---|
| `scripts\windows\restaurare.bat` | `bash scripts/linux-macos/restaurare.sh` |

1. Puneți fișierul copiei (`arhiva-….tar.gz`) în folderul `backups` al aplicației (pe macOS și
   Linux puteți da și calea completă: `bash scripts/linux-macos/restaurare.sh /cale/fisier.tar.gz`).
2. Rulați scriptul și alegeți copia.
3. Confirmați scriind `DA`.

Înainte de restaurare, arhiva curentă este salvată automat în `backups`, deci operația se
poate anula restaurând acea copie.

### Mutarea pe alt calculator

Instalați aplicația pe calculatorul nou (pașii 2–4), copiați acolo fișierul de backup în
`backups` și rulați `restaurare`.

---

## 9. Actualizarea la o versiune nouă

1. Descărcați noua versiune (din **Releases**) și dezarhivați-o **peste folderul existent**,
   înlocuind fișierele. Dacă ați instalat cu Git, acest pas este făcut automat de script.
2. Rulați scriptul de actualizare:

   | Windows (dublu-clic) | macOS / Linux (Terminal) |
   |---|---|
   | `scripts\windows\actualizeaza.bat` | `bash scripts/linux-macos/actualizeaza.sh` |

Scriptul face întâi o **copie de siguranță**, apoi reconstruiește aplicația și o repornește.
Documentele și setările se păstrează. Versiunea nouă este afișată jos, în **Setări**.
Ce s-a schimbat în fiecare versiune: [CHANGELOG.md](../CHANGELOG.md).

> Dacă ați modificat `docker-compose.yml` (de exemplu pentru placa video NVIDIA), refaceți
> modificarea după ce dezarhivați noua versiune.

---

## 10. Importul unei arhive existente

**Din interfață (recomandat pentru câteva sute de fișiere).** În fila **Adăugare fișiere**,
apăsați *Alegeți fișiere*, deschideți folderul, selectați tot (Ctrl+A, pe Mac Cmd+A) și
confirmați. Nu există limită de număr sau de mărime. Procesarea continuă în fundal; progresul
fiecărui fișier este afișat.

**Din linia de comandă (pentru foldere mari, cu subfoldere).** Din folderul aplicației,
într-un terminal (pe Windows: *Command Prompt* deschis în folderul aplicației):

```bash
docker compose cp "CALEA/CATRE/ARHIVA" app:/app/data/import
docker compose exec app python -m app.import_folder /app/data/import
docker compose exec -u 0 app rm -rf /app/data/import
```

Comanda parcurge toate subfolderele, adaugă fiecare fișier PDF, DOCX, JPG și PNG, sare peste
duplicate și afișează la final câte fișiere au fost adăugate, câte erau deja în arhivă și
care nu au putut fi citite (cu motivul). Ultima comandă șterge copia temporară; documentele
rămân în arhivă. Cu modelul local, procesarea durează aproximativ 30 de secunde pe document;
pentru mii de documente, lăsați calculatorul pornit peste noapte.

---

## 11. Configurare avansată

Setările de bază se fac din aplicație (**Setări**). Fișierul `.env` din folderul aplicației
conține câteva opțiuni suplimentare, explicate în [`.env.example`](../.env.example). După o
modificare a lui `.env`, rulați `porneste` (sau `docker compose up -d`).

| Opțiune | Când se schimbă |
|---|---|
| `PORT` | Portul 8000 este folosit de alt program. Exemplu: `PORT=8080`, apoi aplicația se deschide la `http://127.0.0.1:8080` (scurtătura se actualizează rulând din nou `instaleaza`) |
| `DOC_TYPES` | Lista tipurilor de documente (doar cu ajutorul unui dezvoltator, pentru că denumirile afișate sunt în `app/static/strings.js`) |
| `LOG_QUERIES` | `false` pentru a nu păstra istoricul căutărilor |

**Fără internet, garantat.** Cu modelul local, aplicația nu are nevoie de internet după
instalare. Pentru a o izola complet, componentele pot fi puse într-o rețea Docker fără ieșire
(`internal: true`); modelul online și descărcarea de modele noi nu mai funcționează atunci.
Vedeți [documentația tehnică](TEHNIC.md).

**Acces din alte calculatoare.** Nu este suportat: aplicația nu are autentificare, iar
deschiderea ei în rețea ar expune arhiva oricui din rețea.

---

## 12. Dezinstalare

**Oprire, cu păstrarea datelor** (aplicația se poate reinstala oricând cu `instaleaza`):

```bash
docker compose down
```

**Ștergere completă, inclusiv a tuturor documentelor.** Faceți mai întâi o copie de
siguranță! Operația este ireversibilă:

```bash
docker compose down --volumes --rmi all
```

Apoi ștergeți folderul aplicației și scurtătura de pe Desktop. Docker Desktop se dezinstalează
ca orice alt program.

Comenzile se rulează într-un terminal deschis în folderul aplicației.

---

## 13. Probleme frecvente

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

**Un document are starea „Eșuat”**
Motivul este afișat sub document (de exemplu PDF protejat cu parolă sau fișier deteriorat).
După rezolvare, apăsați **Reîncearcă** sau adăugați din nou fișierul.

**Discul este plin**
Docker păstrează versiuni vechi ale aplicației după actualizări. Eliberați spațiu cu
`docker image prune` (nu atinge documentele).

### Jurnalul aplicației

Pentru diagnosticare, într-un terminal deschis în folderul aplicației:

```bash
docker compose logs --tail 200 app
```

Jurnalul nu conține numele fișierelor sau conținutul documentelor (doar identificatori
interni), deci poate fi trimis pentru asistență.

---

## 14. Comenzi utile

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
| `curl http://127.0.0.1:8000/api/health` | Starea aplicației: versiune, număr de documente |
