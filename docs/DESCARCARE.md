<sub>[English](en/DOWNLOAD.md) · **Română**</sub>

# Descărcare și instalare: Arhiva Notarială

Acest ghid arată, pas cu pas, cum se instalează Arhiva Notarială pe calculatorul biroului
notarial. Nu sunt necesare cunoștințe tehnice. Durează aproximativ o oră, cea mai mare parte
fiind așteptare. Pentru detalii și probleme mai rare, vedeți
[Ghidul de instalare](INSTALARE.md).

## Cuprins

1. [Înainte de a începe](#1-înainte-de-a-începe)
2. [Instalați Docker Desktop](#2-instalați-docker-desktop)
3. [Descărcați Arhiva Notarială](#3-descărcați-arhiva-notarială)
4. [Instalați aplicația](#4-instalați-aplicația)
5. [Verificați că funcționează](#5-verificați-că-funcționează)
6. [De reținut](#6-de-reținut)
7. [Dacă ceva nu merge](#7-dacă-ceva-nu-merge)

---

## 1. Înainte de a începe

Verificați că aveți:

- [ ] un calculator cu **Windows 10 sau 11 (64 de biți)** sau un **Mac**;
- [ ] cel puțin **8 GB de memorie (RAM)**; 16 GB este mai bine;
- [ ] cel puțin **25 GB liberi** pe disc, plus spațiul ocupat de spețe;
- [ ] **internet**: la instalare se descarcă aproximativ 8–10 GB;
- [ ] un **cont de administrator** pe calculator (pentru instalarea Docker);
- [ ] aproximativ **o oră**.

După instalare, aplicația funcționează **fără internet**, iar spețele nu părăsesc biroul.

---

## 2. Instalați Docker Desktop

Docker Desktop este programul gratuit în care rulează Arhiva Notarială. Se instalează o singură
dată. Este gratuit pentru firmele cu mai puțin de 250 de angajați și sub 10 milioane USD venit
anual.

### Windows

1. Deschideți <https://www.docker.com/products/docker-desktop/> și apăsați
   **Download for Windows**.
2. Deschideți fișierul descărcat (*Docker Desktop Installer.exe*). Lăsați bifată opțiunea
   **Use WSL 2 instead of Hyper-V** și apăsați **OK**.
3. La final, apăsați **Close and restart**: calculatorul repornește.
4. Deschideți **Docker Desktop** din meniul Start. Acceptați condițiile (**Accept**). Nu este
   nevoie de cont: alegeți **Skip** sau **Continue without signing in** ori de câte ori vi se
   cere.
5. Așteptați până când în colțul din stânga jos scrie **Engine running**, pe verde.
6. Apăsați rotița (**Settings**) din dreapta sus și, la **General**, bifați
   **Start Docker Desktop when you sign in to your computer**. Așa, aplicația pornește singură
   după fiecare pornire a calculatorului.

> Dacă Docker afișează un mesaj despre **virtualizare** sau **WSL**, vedeți
> [Dacă ceva nu merge](#7-dacă-ceva-nu-merge).

### Mac

1. Aflați tipul procesorului: meniul Apple → **About This Mac** (*Despre acest Mac*). Scrie fie
   **Apple M1/M2/M3/M4…**, fie **Intel**.
2. Deschideți <https://www.docker.com/products/docker-desktop/> și descărcați varianta potrivită
   (**Apple Silicon** sau **Intel**).
3. Deschideți fișierul `.dmg` și trageți **Docker** în **Applications**.
4. Porniți **Docker** din **Applications**, acceptați condițiile și permisiunile cerute. Nu este
   nevoie de cont (**Skip**).
5. În **Settings** → **General**, bifați **Start Docker Desktop when you sign in**.
6. În **Settings** → **Resources**, setați **Memory** la cel puțin **6 GB**, apoi
   **Apply & restart**.

---

## 3. Descărcați Arhiva Notarială

1. Deschideți pagina celei mai noi versiuni:
   **<https://github.com/luKaaa777/speta_find/releases/latest>**
2. Jos, la **Assets**, apăsați **Source code (zip)**. Se descarcă un fișier cu un nume ca
   `speta_find-1.1.0.zip`.

### Windows

3. Deschideți folderul **Downloads** (*Descărcări*), faceți clic dreapta pe fișierul `.zip` și
   alegeți **Extract All…** (*Extrageți tot…*).
4. La destinație, ștergeți ce scrie și tastați `C:\`, apoi apăsați **Extract**. Apare folderul
   `C:\speta_find-1.1.0`.
5. Redenumiți acest folder în **`ArhivaNotariala`** (clic dreapta → **Rename**). Rezultatul
   este folderul `C:\ArhivaNotariala`, care conține, printre altele, folderele `app`, `docs` și
   `scripts`.

### Mac

3. Safari dezarhivează singur fișierul în **Downloads** (dacă nu, faceți dublu-clic pe el).
   Apare folderul `speta_find-1.1.0`.
4. Mutați acest folder în folderul personal (în Finder: **Go → Home**) și redenumiți-l în
   **`ArhivaNotariala`**.

> **Important:** nu lăsați aplicația în *Downloads*, pe *Desktop* sau în *Documents*. Aceste
> foldere sunt adesea sincronizate cu OneDrive sau iCloud, iar spețele, care se păstrează în
> folderul aplicației, ar ajunge astfel în cloud. Folosiți `C:\ArhivaNotariala` (Windows) sau
> folderul personal (Mac).

---

## 4. Instalați aplicația

Docker Desktop trebuie să fie deschis, cu **Engine running** pe verde.

### Windows

1. Deschideți `C:\ArhivaNotariala`, apoi folderul **`scripts`**, apoi **`windows`**.
2. Faceți dublu-clic pe **`instaleaza.bat`**.
3. Dacă apare *Windows protected your PC*, apăsați **More info**, apoi **Run anyway**.
4. Se deschide o fereastră neagră care arată progresul. **Nu o închideți.** Durează 20–40 de
   minute, în funcție de viteza internetului.
5. La final, fereastra arată **Instalare incheiata**, aplicația se deschide în browser, iar pe
   Desktop apare scurtătura **Arhiva Notariala**. Apăsați orice tastă pentru a închide
   fereastra.

### Mac

1. Deschideți **Terminal** (Cmd+Spațiu, scrieți `Terminal`, Enter).
2. Copiați comanda de mai jos, lipiți-o în Terminal și apăsați Enter:

   ```bash
   bash ~/ArhivaNotariala/scripts/linux-macos/instaleaza.sh
   ```

3. Lăsați Terminalul deschis 20–40 de minute. La final, aplicația se deschide în browser, iar
   pe Desktop apare scurtătura **Arhiva Notarială**.

Dacă instalarea s-a întrerupt (de exemplu a căzut internetul), rulați din nou același script:
reia de unde a rămas și nu șterge nimic.

---

## 5. Verificați că funcționează

1. Deschideți scurtătura **Arhiva Notarială** de pe Desktop (sau adresa
   **<http://127.0.0.1:8000>** în browser).
2. Mergeți la fila **Setări** și apăsați **Testează**. După cel mult un minut trebuie să apară
   *Modelul a răspuns corect.*
3. În fila **Adăugare fișiere**, adăugați o speță de probă (un PDF sau un fișier Word) și
   așteptați starea **Gata**.
4. În fila **Căutare**, descrieți în câteva cuvinte situația din speță și apăsați **Caută**.
   Speța trebuie să apară și să se deschidă în dreapta.

Gata! Modul de folosire este explicat în [Ghidul de utilizare](GHID-UTILIZARE.md).

---

## 6. De reținut

- **Spețele sunt în folderul aplicației**, în `ArhivaNotariala\arhive`. Nu ștergeți și nu
  mutați folderul `ArhivaNotariala`.
- **Mai multe calculatoare.** Pentru ca mai multe calculatoare să lucreze cu aceeași arhivă,
  instalați aplicația pe fiecare și puneți arhiva pe NAS-ul biroului: vedeți
  [Arhiva pe NAS](INSTALARE.md#11-arhiva-pe-nas).
- **Copii de siguranță.** Cel puțin o dată pe săptămână, faceți dublu-clic pe
  `scripts\windows\backup.bat` (Mac: `bash ~/ArhivaNotariala/scripts/linux-macos/backup.sh`) și
  păstrați copia din folderul `backups` și pe un disc extern. Vedeți
  [Copii de siguranță](INSTALARE.md#8-copii-de-siguranță-și-restaurare).
- **Versiuni noi.**
  1. Descărcați și dezarhivați noua versiune ca la pasul 3 (pe Windows, în `C:\`). Apare un
     folder cu numele versiunii, de exemplu `speta_find-1.2.0`.
  2. Deschideți-l, selectați tot conținutul (Ctrl+A; pe Mac apăsați întâi Cmd+Shift+. pentru a
     vedea și fișierele ascunse, apoi Cmd+A), copiați-l și lipiți-l în
     folderul `ArhivaNotariala`. La întrebare, alegeți **Replace the files in the destination**
     (pe Mac: **Replace**, sau **Merge** pentru foldere). Folderul `arhive`, cu spețele, nu
     este atins.
  3. Ștergeți folderul `speta_find-1.2.0`.
  4. Faceți dublu-clic pe `scripts\windows\actualizeaza.bat` (Mac:
     `bash ~/ArhivaNotariala/scripts/linux-macos/actualizeaza.sh`). Scriptul face întâi o copie
     de siguranță. Spețele și setările se păstrează.

---

## 7. Dacă ceva nu merge

| Problemă | Ce faceți |
|---|---|
| Docker cere **virtualizare** (*Virtualization*) | Virtualizarea trebuie activată din BIOS. Vedeți [Instalarea Docker](INSTALARE.md#windows) sau cereți ajutorul unui tehnician |
| *WSL 2 installation is incomplete* | Deschideți **PowerShell** ca administrator, scrieți `wsl --update`, Enter, apoi reporniți calculatorul |
| Scriptul spune **Docker nu rulează** | Deschideți Docker Desktop, așteptați **Engine running**, apoi rulați din nou scriptul |
| *Port is already allocated* | Portul 8000 este ocupat. Vedeți [Probleme frecvente](INSTALARE.md#14-probleme-frecvente) |
| Pagina nu se deschide imediat după pornirea calculatorului | Așteptați un minut și reîncărcați pagina |
| Totul merge, dar o căutare durează aproape un minut | Este normal pe un calculator fără placă video. Vedeți [Performanță](INSTALARE.md#7-performanță) |

Alte probleme: [Probleme frecvente](INSTALARE.md#14-probleme-frecvente).
