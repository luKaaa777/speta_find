<sub>[English](en/DOWNLOAD.md) · **Română**</sub>

# Descărcare și instalare: Arhiva Notarială

Acest ghid arată, pas cu pas, cum se instalează Arhiva Notarială pe calculatorul biroului
notarial. Nu sunt necesare cunoștințe tehnice. Pentru detalii și probleme mai rare, vedeți
[Ghidul de instalare](INSTALARE.md).

## Cuprins

1. [Înainte de a începe](#1-înainte-de-a-începe)
2. [Instalarea pe Windows](#2-instalarea-pe-windows)
3. [Instalarea pe Mac](#3-instalarea-pe-mac)
4. [Verificați că funcționează](#4-verificați-că-funcționează)
5. [De reținut](#5-de-reținut)
6. [Dacă ceva nu merge](#6-dacă-ceva-nu-merge)

---

## 1. Înainte de a începe

Verificați că aveți:

- [ ] un calculator cu **Windows 10 (versiunea 22H2) sau Windows 11, pe 64 de biți**, sau un
  **Mac**;
- [ ] cel puțin **8 GB de memorie (RAM)**; 16 GB este mai bine;
- [ ] cel puțin **25 GB liberi** pe disc, plus spațiul ocupat de spețe;
- [ ] **internet**: la instalare se descarcă aproximativ 8 GB;
- [ ] un **cont de administrator** pe calculator;
- [ ] aproximativ **o oră**, cea mai mare parte fiind așteptare.

După instalare, aplicația funcționează **fără internet**, iar spețele nu părăsesc biroul.

Arhiva Notarială rulează în **Docker Desktop**, un program gratuit pentru firmele cu mai puțin
de 250 de angajați și sub 10 milioane USD venit anual. Pe Windows, programul de instalare îl
instalează singur, dacă lipsește.

---

## 2. Instalarea pe Windows

### Pasul 1. Descărcați programul de instalare

Apăsați pe legătura de mai jos:

**[⬇ Descărcați ArhivaNotariala-Setup.exe](https://github.com/luKaaa777/speta_find/releases/latest/download/ArhivaNotariala-Setup.exe)**

Dacă browserul spune că fișierul *nu este descărcat frecvent*, alegeți **Păstrați** (*Keep*);
în Edge: **…** → **Păstrare** → **Afișați mai multe** → **Păstrați oricum**.

### Pasul 2. Rulați-l

1. Deschideți fișierul descărcat (din colțul browserului sau din folderul **Descărcări**).
2. Dacă apare **Windows protected your PC** (*Windows a protejat computerul*), apăsați
   **More info** (*Mai multe informații*), apoi **Run anyway** (*Rulați oricum*). Mesajul apare
   pentru că programul nu are încă o semnătură digitală; este sigur.
3. La întrebarea *Permiteți acestei aplicații să facă modificări?*, apăsați **Da**.
4. Bifați **Accept licența**, apoi apăsați **Continuă** și **Instalează**.

Dacă Docker Desktop nu este instalat, programul îl descarcă și îl instalează (5–10 minute).
La final cere **repornirea calculatorului**: lăsați bifat *Da, repornește calculatorul acum* și
apăsați **Finalizează**. Dacă Docker Desktop era deja instalat, nu este nevoie de repornire.

### Pasul 3. Prima pornire

1. Faceți dublu-clic pe scurtătura **Arhiva Notarială** de pe Desktop.
2. Se deschide o fereastră neagră care arată progresul. **Nu o închideți.** Prima dată,
   aplicația pornește Docker Desktop și descarcă aplicația și modelul de limbaj (aproximativ
   7 GB): durează 15–30 de minute, în funcție de viteza internetului.
3. Dacă se deschide fereastra Docker Desktop și cere autentificarea, alegeți **Skip** (*Omiteți*)
   sau **Continue without signing in**: nu este nevoie de cont. Fereastra se poate închide.
4. La final, Arhiva Notarială se deschide în browser.

De acum înainte, scurtătura de pe Desktop pornește aplicația în câteva secunde.

---

## 3. Instalarea pe Mac

Pe Mac nu există încă un program de instalare; pașii sunt următorii.

1. **Docker Desktop.** Aflați tipul procesorului: meniul Apple → **About This Mac** (*Despre
   acest Mac*): **Apple M1/M2/M3/M4…** sau **Intel**. Descărcați varianta potrivită de la
   <https://www.docker.com/products/docker-desktop/>, deschideți fișierul `.dmg` și trageți
   **Docker** în **Applications**. Porniți Docker, acceptați condițiile (nu este nevoie de cont:
   **Skip**), apoi în **Settings** → **Resources** setați **Memory** la cel puțin **6 GB** și
   bifați în **General** opțiunea **Start Docker Desktop when you sign in**.
2. **Aplicația.** Deschideți <https://github.com/luKaaa777/speta_find/releases/latest> și, la
   **Assets**, apăsați **Source code (zip)**. Safari dezarhivează fișierul în **Downloads**.
   Mutați folderul obținut (de exemplu `speta_find-1.2.0`) în folderul personal (în Finder:
   **Go → Home**) și redenumiți-l în **`ArhivaNotariala`**. Nu îl lăsați în *Downloads*,
   *Desktop* sau *Documents*: aceste foldere pot fi sincronizate cu iCloud, iar spețele ar ajunge
   în cloud.
3. **Instalarea.** Cu Docker pornit, deschideți **Terminal** (Cmd+Spațiu, `Terminal`, Enter),
   lipiți comanda de mai jos și apăsați Enter. Lăsați Terminalul deschis 20–40 de minute.

   ```bash
   bash ~/ArhivaNotariala/scripts/linux-macos/instaleaza.sh
   ```

La final, aplicația se deschide în browser, iar pe Desktop apare scurtătura
**Arhiva Notarială**.

---

## 4. Verificați că funcționează

1. Mergeți la fila **Setări** și apăsați **Testează**. După cel mult un minut trebuie să apară
   *Modelul a răspuns corect.*
2. În fila **Adăugare fișiere**, adăugați o speță de probă (un PDF sau un fișier Word) și
   așteptați starea **Gata**.
3. În fila **Căutare**, descrieți în câteva cuvinte situația din speță și apăsați **Caută**.
   Speța trebuie să apară și să se deschidă în dreapta.

Gata! Modul de folosire este explicat în [Ghidul de utilizare](GHID-UTILIZARE.md).

---

## 5. De reținut

- **Unde sunt spețele.** În `C:\ArhivaNotariala\arhive` (Mac: `ArhivaNotariala/arhive`). Pe
  Windows, meniul Start → **Arhiva Notarială** → **Folderul cu spețe** îl deschide. Nu ștergeți
  acest folder.
- **Copii de siguranță.** Cel puțin o dată pe săptămână: meniul Start → **Arhiva Notarială** →
  **Copie de siguranță** (Mac: `bash ~/ArhivaNotariala/scripts/linux-macos/backup.sh`). Copia
  apare în folderul `backups`; păstrați-o și pe un disc extern. Vedeți
  [Copii de siguranță](INSTALARE.md#8-copii-de-siguranță-și-restaurare).
- **Versiuni noi (Windows).** Descărcați din nou **ArhivaNotariala-Setup.exe** de la legătura
  de la pasul 1 și rulați-l. Programul face întâi o copie de siguranță; spețele și setările se
  păstrează. (Mac: vedeți [Actualizarea](INSTALARE.md#9-actualizarea-la-o-versiune-nouă).)
- **Mai multe calculatoare.** Pentru ca mai multe calculatoare să lucreze cu aceeași arhivă,
  instalați aplicația pe fiecare și puneți arhiva pe NAS-ul biroului: vedeți
  [Arhiva pe NAS](INSTALARE.md#11-arhiva-pe-nas).
- **Dezinstalare (Windows).** Setări Windows → **Aplicații** → **Arhiva Notarială** →
  **Dezinstalare**. Spețele din `C:\ArhivaNotariala\arhive` și copiile de siguranță rămân pe
  calculator.

---

## 6. Dacă ceva nu merge

| Problemă | Ce faceți |
|---|---|
| Programul de instalare spune că versiunea de Windows nu este suportată | Este nevoie de Windows 10 versiunea 22H2 sau de Windows 11, pe 64 de biți. Actualizați Windows din **Setări → Windows Update** |
| Docker cere **virtualizare** (*Virtualization*) | Virtualizarea trebuie activată din BIOS. Vedeți [Instalarea Docker](INSTALARE.md#windows) sau cereți ajutorul unui tehnician |
| *WSL 2 installation is incomplete* sau Docker cere actualizarea WSL | Deschideți **PowerShell** ca administrator, scrieți `wsl --update`, Enter, apoi reporniți calculatorul |
| Fereastra neagră spune că **Docker Desktop nu a pornit** | Deschideți Docker Desktop din meniul Start, urmați instrucțiunile din fereastra lui, așteptați **Engine running**, apoi folosiți din nou scurtătura |
| Lucrați cu un cont **fără drepturi de administrator** și Docker nu pornește | Un administrator trebuie să vă adauge în grupul *docker-users*: în PowerShell, ca administrator, `net localgroup docker-users NUMELE-CONTULUI /add`; apoi deconectați-vă și reconectați-vă |
| *Port is already allocated* | Portul 8000 este ocupat de alt program. Vedeți [Probleme frecvente](INSTALARE.md#14-probleme-frecvente) |
| Pagina nu se deschide imediat după pornirea calculatorului | Așteptați un minut și folosiți din nou scurtătura |
| Totul merge, dar o căutare durează aproape un minut | Este normal pe un calculator fără placă video. Vedeți [Performanță](INSTALARE.md#7-performanță) |

Alte probleme: [Probleme frecvente](INSTALARE.md#14-probleme-frecvente).
