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

- [ ] un calculator cu **Windows 10 sau Windows 11, pe 64 de biți**, sau un **Mac**;
- [ ] cel puțin **8 GB de memorie (RAM)**; 16 GB este mai bine;
- [ ] cel puțin **10 GB liberi** pe disc, plus spațiul ocupat de spețe;
- [ ] **internet** la instalare și la prima pornire: se descarcă aproximativ 5 GB (modelul de
  căutare și modelul de limbaj);
- [ ] aproximativ **o jumătate de oră**, cea mai mare parte fiind așteptare.

Pe Windows **nu** este nevoie de cont de administrator, de Docker sau de repornirea
calculatorului. După instalare, aplicația funcționează **fără internet**, iar spețele nu
părăsesc biroul.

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
3. Bifați **Accept licența** și apăsați **Continuă**.
4. Lăsați bifat **Instalează Ollama** (pentru modelul de limbaj local). Dacă pe calculator este
   versiunea mai veche, cu Docker, lăsați bifat și **Dezinstalează versiunea veche**: spețele ei
   se deschid în programul nou, iar Windows cere o singură confirmare.
5. Apăsați **Instalează**, apoi **Finalizează**.

### Pasul 3. Prima pornire

1. Aplicația se deschide singură la final; altfel, faceți dublu-clic pe scurtătura
   **Arhiva Notarială** de pe Desktop.
2. Prima dată, o bandă albastră sub meniu arată descărcarea modelului de căutare și apoi a
   modelului de limbaj (în total aproximativ 4 GB, 10–30 de minute). Căutarea după cuvinte
   funcționează deja; spețele adăugate între timp se procesează imediat după descărcare.
3. Spețele se păstrează în folderul **Documente › Arhiva Notarială**. Pentru un NAS, vedeți
   [De reținut](#5-de-reținut).

De acum înainte, scurtătura pornește aplicația în câteva secunde, iar versiunile noi se
instalează singure.

---

## 3. Instalarea pe Mac

Pe Mac nu există încă un program de instalare, iar aplicația rulează în **Docker Desktop**, un
program gratuit pentru firmele cu mai puțin de 250 de angajați și sub 10 milioane USD venit
anual. Pașii sunt următorii; pe Mac este nevoie de un cont de administrator.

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

- **Unde sunt spețele.** În folderul arhivei: pe Windows, de obicei **Documente › Arhiva
  Notarială** (cu versiunea cu Docker: `C:\ArhivaNotariala\arhive`; Mac: `ArhivaNotariala/arhive`).
  Folderul deschis este afișat în **Setări › Arhiva**. Nu ștergeți subfolderul ascuns
  `.arhiva`: acolo sunt titlurile, datele și indexul de căutare.
- **Copii de siguranță.** Folderul arhivei conține tot: copiați-l, cel puțin o dată pe
  săptămână, pe un disc extern. O copie se deschide imediat, din **Setări › Arhiva › Schimbă
  folderul…**, fără o nouă procesare. (Versiunea cu Docker și Mac: vedeți
  [Copii de siguranță](INSTALARE.md#8-copii-de-siguranță-și-restaurare).)
- **Arhiva pe NAS.** În **Setări › Arhiva** apăsați **Schimbă folderul…**, apoi
  **+ Locație de rețea**. Scrieți adresa NAS-ului (de exemplu `\\192.168.2.5\Agnes`) și, dacă
  NAS-ul cere, utilizatorul și parola lui (nu pe cele ale calculatorului); Windows le reține.
  Alegeți apoi folderul arhivei și apăsați **Deschide acest folder**. Unitățile de rețea, de
  exemplu `Z:`, apar în listă singure. Instalați aplicația pe fiecare calculator și deschideți
  pe fiecare același folder: vedeți [Arhiva pe NAS](INSTALARE.md#11-arhiva-pe-nas).
- **Versiuni noi.** Se instalează singure, la pornirea aplicației, după ce au fost descărcate
  în fundal. Se pot opri sau căuta acum din **Setări › Actualizări**.
- **Închiderea.** Închiderea ferestrei oprește aplicația. Dacă se procesează încă spețe,
  aplicația rămâne lângă ceas (pictograma cu lupă) până termină.
- **Dezinstalare (Windows).** Setări Windows → **Aplicații** → **Arhiva Notarială** →
  **Dezinstalare**. Spețele din folderul arhivei și setările rămân; o nouă instalare le
  folosește din nou.

---

## 6. Dacă ceva nu merge

| Problemă | Ce faceți |
|---|---|
| Fereastra aplicației rămâne albă sau nu se deschide | Lipsește Microsoft Edge WebView2: instalați-l de la <https://developer.microsoft.com/microsoft-edge/webview2/> (**Evergreen Bootstrapper**) și porniți din nou aplicația |
| Banda albastră spune că modelul de căutare **nu a putut fi descărcat** | Verificați conexiunea la internet; aplicația încearcă din nou în fiecare minut |
| **Setări › Testează** spune că Ollama nu rulează | Porniți **Ollama** din meniul Start, sau instalați-l de la <https://ollama.com>, apoi porniți din nou aplicația |
| NAS-ul **nu poate fi accesat** | Verificați adresa (`\\192.168.2.5\Agnes`: adresa NAS-ului, apoi numele folderului partajat), că NAS-ul este pornit și că utilizatorul și parola sunt ale NAS-ului |
| Eroarea **1219** (*multiple connections … by the same user*) | Windows este deja conectat la NAS cu alt utilizator. Reporniți calculatorul și adăugați din nou locația |
| Antivirusul blochează programul | Adăugați folderul `%LOCALAPPDATA%\Programs\ArhivaNotariala` la excepții |
| Totul merge, dar o căutare durează aproape un minut | Este normal pe un calculator fără placă video. Vedeți [Performanță](INSTALARE.md#7-performanță) |

Versiunea cu Docker (`ArhivaNotariala-Docker-Setup.exe`, aceeași pagină) și instalarea pe Mac
au propriile probleme frecvente: [Probleme frecvente](INSTALARE.md#14-probleme-frecvente).
