<sub>[English](README.md) · **Română**</sub>

# Arhiva Notarială

**Arhiva digitală și căutarea inteligentă de documente pentru birourile notariale.**
Adăugați contracte, testamente, procuri și orice alt act, apoi regăsiți-le scriind cu
propriile cuvinte ce căutați: *„contractul de vânzare al apartamentului Popescu din Cluj”*.
Documentul potrivit se deschide imediat, la pagina potrivită.

Totul rulează pe calculatorul biroului. Documentele nu sunt trimise nicăieri.

![Căutare în Arhiva Notarială: documentul găsit se deschide în dreapta, la pagina potrivită](docs/imagini/cautare.png)

---

## Ce face

- **Căutare în limbaj natural.** Scrieți cererea așa cum ați formula-o unui coleg. Aplicația
  caută după cuvinte și după sens, apoi un model de limbaj verifică fiecare rezultat și explică
  pe scurt de ce se potrivește.
- **Completare automată.** La fiecare fișier nou, aplicația citește documentul și completează
  singură **titlul, tipul actului și data** (inclusiv formule ca *„anul 2024, luna martie,
  ziua 18”*). Detaliile se pot corecta oricând.
- **Documente scanate și fotografii.** Textul din scanări și din poze este recunoscut automat
  (OCR, în limba română), deci și acestea pot fi căutate.
- **PDF, Word, JPG și PNG**, oricâte fișiere odată, de orice mărime. Fișierele Word și
  imaginile se pot vizualiza direct în aplicație.
- **Fișiere duplicate:** când un fișier există deja în arhivă, alegeți între *Păstrează ambele*,
  *Înlocuiește existentul* sau *Renunță*.
- **Rezultate ordonate de la cel mai nou**, după data scrisă în document, cu vizualizare
  integrată și descărcarea originalului.
- **Interfață în limba română**, cu mod luminos și mod întunecat.

## Confidențialitate

Arhiva Notarială a fost gândită pentru secretul profesional:

- Documentele, baza de date și indexul de căutare sunt păstrate **doar pe acest calculator**.
- Cu **modelul local** (implicit), nicio informație nu părăsește calculatorul. După instalare,
  aplicația funcționează **fără internet**.
- Aplicația poate fi deschisă **doar de pe calculatorul pe care este instalată**. Alte
  calculatoare din rețea și paginile web deschise în browser nu au acces la ea.
- Un model **online** (Gemini, Claude, OpenAI etc.) poate fi ales opțional, pentru viteză. În acest
  caz, fragmente din documente sunt trimise serviciului ales; aplicația afișează un avertisment
  clar înainte. Vedeți [Ghidul de utilizare](docs/GHID-UTILIZARE.md#7-alegerea-modelului-de-limbaj).

## Capturi de ecran

| Adăugarea fișierelor | Toate documentele |
|---|---|
| ![Adăugare fișiere, cu opțiunile pentru un fișier duplicat](docs/imagini/adaugare-fisiere.png) | ![Lista tuturor documentelor, cu titlu, tip și dată completate automat](docs/imagini/toate-documentele.png) |
| **Setări** | **Mod întunecat** |
| ![Setări: alegerea modelului de limbaj](docs/imagini/setari.png) | ![Căutare în modul întunecat](docs/imagini/cautare-mod-intunecat.png) |

## Cerințe de sistem

| | Minim | Recomandat |
|---|---|---|
| Sistem de operare | Windows 10/11 (64 de biți), macOS sau Linux | Windows 11, macOS recent, Ubuntu 22.04+ |
| Memorie (RAM) | 8 GB | 16 GB |
| Spațiu liber pe disc | 25 GB + documentele | 50 GB sau mai mult |
| Placă video | nu este necesară | NVIDIA: căutări în câteva secunde |
| Programe | [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows, macOS) sau Docker Engine (Linux) | |
| Internet | doar la instalare și la actualizări | |

Fără placă video, modelul local are nevoie de aproximativ un minut pentru o căutare și
pentru fiecare document nou. Detalii în [Ghidul de instalare](docs/INSTALARE.md#7-performanță).

## Instalare rapidă

1. Instalați și porniți **Docker Desktop** (pe Linux: Docker Engine cu pluginul Compose).
2. Descărcați această aplicație: butonul verde **Code → Download ZIP** (sau secțiunea
   **Releases**) și dezarhivați-o, de exemplu în `C:\ArhivaNotariala` sau `~/ArhivaNotariala`.
3. Rulați scriptul de instalare:
   - **Windows:** dublu-clic pe `scripts\windows\instaleaza.bat`
   - **macOS / Linux:** în Terminal, `./scripts/linux-macos/instaleaza.sh`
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
| `backup` | Copie de siguranță completă în folderul `backups/` |
| `restaurare` | Readuce arhiva dintr-o copie de siguranță |
| `actualizeaza` | Trece la o versiune nouă (face întâi o copie de siguranță) |

Aplicația pornește automat odată cu Docker. Faceți copii de siguranță regulat și păstrați-le
și în afara calculatorului.

## Documentație

| Română | English | Pentru cine |
|---|---|---|
| [Ghid de instalare](docs/INSTALARE.md) | [Installation guide](docs/en/INSTALLATION.md) | Persoana care instalează aplicația: cerințe, instalare pe Windows, macOS și Linux, copii de siguranță, actualizare, dezinstalare, probleme frecvente |
| [Ghid de utilizare](docs/GHID-UTILIZARE.md) | [User guide](docs/en/USER-GUIDE.md) | Personalul biroului notarial: adăugarea documentelor, căutarea, corectarea detaliilor, setări |
| [Documentație tehnică](docs/TEHNIC.md) | [Technical documentation](docs/en/TECHNICAL.md) | Dezvoltatori: arhitectură, configurare, rulare fără Docker, teste |
| [Istoricul versiunilor](CHANGELOG.md) | [Changelog](CHANGELOG.md#english) | Ce s-a schimbat în fiecare versiune |
| [Componente terțe](docs/LICENTE-TERTI.md) | [Third-party licenses](docs/en/THIRD-PARTY-LICENSES.md) | Bibliotecile, programele și modelele folosite, cu licențele lor |

## Licență

Copyright © 2026 luKaaa777. Toate drepturile rezervate.

Arhiva Notarială este un produs comercial. Codul sursă este pus la dispoziție doar pentru
consultare. Utilizarea, copierea, modificarea sau distribuirea sunt permise numai pe baza unei
licențe acordate în scris de autor. Vedeți [LICENSE](LICENSE). Componentele terțe folosite și
licențele lor sunt enumerate în [docs/LICENTE-TERTI.md](docs/LICENTE-TERTI.md).
