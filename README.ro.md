<sub>[English](README.md) · **Română**</sub>

# Arhiva Notarială

[![Tests](https://github.com/luKaaa777/speta_find/actions/workflows/tests.yml/badge.svg)](https://github.com/luKaaa777/speta_find/actions/workflows/tests.yml)

**Arhiva digitală de spețe, cu căutare inteligentă, pentru birourile notariale.**
Adăugați spețele biroului, fie câte una, fie culegeri întregi, apoi regăsiți soluția unei
situații asemănătoare descriind-o cu propriile cuvinte: *„acceptarea succesiunii de către un
moștenitor minor”*. Speța potrivită se deschide imediat, la pagina potrivită.

Totul rulează pe calculatorul biroului. Fișierele nu sunt trimise nicăieri: stau într-un folder
al arhivei, pe calculator sau pe NAS-ul biroului.

![Căutare în Arhiva Notarială: speța găsită se deschide în dreapta, la pagina potrivită](docs/imagini/cautare.png)

---

## Ce face

- **Căutare după situația juridică.** Descrieți situația așa cum ați povesti-o unui coleg.
  Aplicația caută după cuvinte și după sens, deci găsește speța și când e formulată altfel,
  apoi un model de limbaj verifică fiecare rezultat și explică pe scurt de ce tratează aceeași
  problemă.
- **Spețe separate sau culegeri.** Un fișier poate conține o singură speță sau o culegere
  întreagă; la o culegere, rezultatul se deschide la pagina speței care răspunde.
- **Completare automată.** La fiecare fișier nou, aplicația citește textul și completează
  singură un **titlu** care numește problema juridică și **data** (inclusiv formule ca
  *„anul 2024, luna martie, ziua 18”*). Ambele se pot corecta oricând. Spețele nu trebuie
  împărțite pe categorii: căutarea le găsește după conținut.
- **Scanări și fotografii.** Textul din scanări și din poze este recunoscut automat
  (OCR, în limba română), deci și acestea pot fi căutate.
- **PDF, Word, JPG și PNG**, oricâte fișiere odată, de orice mărime. Fișierele Word și
  imaginile se pot vizualiza direct în aplicație.
- **Fișiere duplicate:** când un fișier există deja în arhivă, alegeți între *Păstrează ambele*,
  *Înlocuiește existentul* sau *Renunță*.
- **Rezultate ordonate de la cea mai nouă:** întâi spețele confirmate, de la cea mai nouă la
  cea mai veche, apoi cele posibil relevante; cu vizualizare integrată și descărcarea
  originalului.
- **Un folder pe care îl puteți da mai departe.** Spețele stau ca fișiere obișnuite într-un
  folder ales de dumneavoastră, cu titlurile, datele și indexul alături. Un folder copiat pe
  alt calculator se deschide imediat, fără o nouă procesare.
- **Mai multe calculatoare, o singură arhivă.** Cu folderul pe NAS-ul biroului, fiecare
  calculator vede spețele adăugate de celelalte, iar fiecare fișier este procesat o singură dată.
- **Interfață în limba română**, cu mod luminos și mod întunecat.

## Confidențialitate

Arhiva Notarială a fost gândită pentru secretul profesional:

- Spețele, detaliile lor și indexul de căutare sunt păstrate **doar în folderul arhivei**: pe
  acest calculator sau pe NAS-ul biroului.
- Cu **modelul local** (implicit), nicio informație nu părăsește calculatorul. După instalare,
  aplicația funcționează **fără internet**.
- Aplicația poate fi deschisă **doar de pe calculatorul pe care este instalată**. Alte
  calculatoare din rețea și paginile web deschise în browser nu au acces la ea.
- Un model **online** (Gemini, Claude, OpenAI etc.) poate fi ales opțional, pentru viteză. În acest
  caz, fragmente din spețe și cererea de căutare sunt trimise serviciului ales; aplicația afișează un avertisment
  clar înainte. Vedeți [Ghidul de utilizare](docs/GHID-UTILIZARE.md#7-alegerea-modelului-de-limbaj).

## Capturi de ecran

| Adăugarea fișierelor | Toate spețele |
|---|---|
| ![Adăugare fișiere, cu opțiunile pentru un fișier duplicat](docs/imagini/adaugare-fisiere.png) | ![Lista tuturor spețelor, cu titlu și dată completate automat](docs/imagini/toate-documentele.png) |
| **Setări** | **Mod întunecat** |
| ![Setări: alegerea modelului de limbaj](docs/imagini/setari.png) | ![Căutare în modul întunecat](docs/imagini/cautare-mod-intunecat.png) |

## Cerințe de sistem

| | Minim | Recomandat |
|---|---|---|
| Sistem de operare | Windows 10/11 (64 de biți), macOS sau Linux | Windows 11, macOS recent, Ubuntu 22.04+ |
| Memorie (RAM) | 8 GB | 16 GB |
| Spațiu liber pe disc | 10 GB (25 GB cu Docker) + fișierele arhivei | 50 GB sau mai mult |
| Placă video | nu este necesară | NVIDIA: căutări în câteva secunde |
| Programe | Windows: nimic altceva. macOS: [Docker Desktop](https://www.docker.com/products/docker-desktop/); Linux: Docker Engine | |
| Internet | doar la instalare și la actualizări | |

Fără placă video, modelul local are nevoie de aproximativ un minut pentru o căutare și
pentru fiecare fișier nou. Detalii în [Ghidul de instalare](docs/INSTALARE.md#7-performanță).

## Instalare rapidă

**Windows:** descărcați **[ArhivaNotariala-Setup.exe](https://github.com/luKaaa777/speta_find/releases/latest/download/ArhivaNotariala-Setup.exe)** și rulați-l. Aplicația
se instalează ca program obișnuit, fără Docker și fără drepturi de administrator, și se
actualizează singură. Pașii, explicați pentru biroul notarial, sunt în
**[Ghidul de descărcare și instalare](docs/DESCARCARE.md)**.

**macOS și Linux** (sau Windows, din codul sursă):

1. Instalați și porniți **Docker Desktop** (pe Linux: Docker Engine cu pluginul Compose).
2. Descărcați această aplicație: butonul verde **Code → Download ZIP** (sau secțiunea
   **Releases**) și dezarhivați-o, de exemplu în `C:\ArhivaNotariala` sau `~/ArhivaNotariala`.
3. Rulați scriptul de instalare:
   - **macOS / Linux:** în Terminal, `bash scripts/linux-macos/instaleaza.sh`
   - **Windows:** dublu-clic pe `scripts\windows\instaleaza.bat`
4. La final se deschide aplicația, la **<http://127.0.0.1:8000>**, iar pe Desktop apare o
   scurtătură **Arhiva Notarială**.

Prima instalare durează 20–40 de minute și descarcă aproximativ 8–10 GB. Pașii detaliați,
inclusiv instalarea Docker și rezolvarea problemelor, sunt în
**[Ghidul de instalare](docs/INSTALARE.md)**.

## Întreținere

Scripturile se află în `scripts/windows/` (dublu-clic) și `scripts/linux-macos/` (Terminal):

| Script | Ce face |
|---|---|
| `instaleaza` | Prima instalare (se poate rula din nou fără pierderi de date) |
| `porneste` | Pornește aplicația și o deschide în browser |
| `opreste` | Oprește aplicația |
| `backup` | Copie de siguranță completă în folderul `backups/` (o arhivă de pe NAS se salvează cu NAS-ul) |
| `restaurare` | Readuce arhiva dintr-o copie de siguranță |
| `actualizeaza` | Trece la o versiune nouă (face întâi o copie de siguranță) |

Aplicația pornește automat odată cu Docker. Faceți copii de siguranță regulat și păstrați-le
și în afara calculatorului.

## Documentație

| Română | English | Pentru cine |
|---|---|---|
| [Ghid de descărcare și instalare](docs/DESCARCARE.md) | [Download and installation](docs/en/DOWNLOAD.md) | Biroul notarial: instalarea pas cu pas, fără cunoștințe tehnice |
| [Ghid de instalare](docs/INSTALARE.md) | [Installation guide](docs/en/INSTALLATION.md) | Persoana care instalează aplicația: cerințe, instalare pe Windows, macOS și Linux, arhiva pe NAS, copii de siguranță, actualizare, dezinstalare, probleme frecvente |
| [Ghid de utilizare](docs/GHID-UTILIZARE.md) | [User guide](docs/en/USER-GUIDE.md) | Personalul biroului notarial: adăugarea spețelor, căutarea, corectarea detaliilor, folderul arhivei, setări |
| [Documentație tehnică](docs/TEHNIC.md) | [Technical documentation](docs/en/TECHNICAL.md) | Dezvoltatori: arhitectură, configurare, rulare fără Docker, teste |
| [Istoricul versiunilor](CHANGELOG.md) | [Changelog](CHANGELOG.md#english) | Ce s-a schimbat în fiecare versiune |
| [Componente terțe](docs/LICENTE-TERTI.md) | [Third-party licenses](docs/en/THIRD-PARTY-LICENSES.md) | Bibliotecile, programele și modelele folosite, cu licențele lor |

## Licență

Copyright © 2026 luKaaa777. Toate drepturile rezervate.

Arhiva Notarială este un produs comercial. Codul sursă este pus la dispoziție doar pentru
consultare. Utilizarea, copierea, modificarea sau distribuirea sunt permise numai pe baza unei
licențe acordate în scris de autor. Vedeți [LICENSE](LICENSE). Componentele terțe folosite și
licențele lor sunt enumerate în [docs/LICENTE-TERTI.md](docs/LICENTE-TERTI.md).
