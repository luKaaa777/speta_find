# Istoricul versiunilor

<sub>[English](#english) · **Română**</sub>

Formatul urmează [Keep a Changelog](https://keepachangelog.com/ro/1.1.0/), iar numerotarea
versiunilor urmează [Semantic Versioning](https://semver.org/lang/ro/).

## 1.0.0 - 2026-12-12

Prima versiune.

### Arhivă
- Arhivă de spețe notariale: adăugarea fișierelor PDF, Word (.docx), JPG și PNG, oricâte odată,
  de orice mărime, fiecare cu o singură speță sau cu o culegere.
- Recunoașterea textului din scanări și fotografii (OCR în limba română).
- Completarea automată a titlului (problema juridică a speței) și a datei, inclusiv din formule
  notariale ca „anul 2024, luna martie, ziua 18”. Spețele nu trebuie împărțite pe categorii.
- Fișiere duplicate: alegere între *Păstrează ambele*, *Înlocuiește existentul* și *Renunță*.
- Lista tuturor spețelor, cu ordonare, filtrare după stare, editare, reprocesare și ștergere.

### Căutare
- Căutare după descrierea situației juridice, după cuvinte și după sens, cu verificarea
  rezultatelor de către un model de limbaj și o explicație scurtă, în limba română, pentru
  fiecare rezultat.
- Spețele confirmate sunt ordonate de la cea mai nouă, cu cele posibil relevante dedesubt; cea
  mai nouă se deschide la pagina potrivită (la o culegere, pagina speței care răspunde).
- Alegerea modelului pentru fiecare căutare.

### Modele de limbaj
- Model local (Gemma 3 prin Ollama), implicit: nimic nu părăsește calculatorul.
- Modele online opționale: Google Gemini, Groq, OpenRouter, Mistral, Cerebras, Hugging Face,
  Anthropic Claude, OpenAI, DeepSeek, xAI, Together AI sau orice serviciu compatibil OpenAI.
- Funcționare fără model de limbaj.

### Interfață și instalare
- Interfață în limba română, cu mod luminos și mod întunecat.
- Fără autentificare: aplicația poate fi deschisă doar de pe calculatorul pe care este instalată.
- Instalare cu Docker și scripturi pentru Windows, macOS și Linux: instalare, pornire, oprire,
  copie de siguranță, restaurare, actualizare.
- Ghid de instalare, ghid de utilizare și documentație tehnică în limba română și în limba engleză.

---

## English

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/).

### 1.0.0 - 2026-12-12

First release.

#### Archive
- An archive of notarial *spețe* (case studies): add PDF, Word (.docx), JPG and PNG files, any
  number at once, of any size, each holding one speță or a collection.
- Text recognition for scans and photos (Romanian OCR).
- Automatic title (the legal problem of the speță) and date, including notarial formulas such as
  “anul 2024, luna martie, ziua 18”. Spețe need no categories.
- Duplicate files: choose between *Keep both*, *Replace existing* and *Discard*.
- List of all spețe, with sorting, filtering by status, editing, reprocessing and deletion.

#### Search
- Search by describing the legal situation, by keywords and by meaning, with every result
  checked by a language model and a short explanation, in Romanian, for each one.
- Confirmed spețe are ordered newest first, with possibly related ones below; the newest opens
  at the page that matched (for a collection, the page of the speță that answers).
- Model choice for each search.

#### Language models
- Local model (Gemma 3 through Ollama) by default: nothing leaves the computer.
- Optional online models: Google Gemini, Groq, OpenRouter, Mistral, Cerebras, Hugging Face,
  Anthropic Claude, OpenAI, DeepSeek, xAI, Together AI or any OpenAI-compatible service.
- Works without a language model.

#### Interface and installation
- Romanian interface with light and dark mode.
- No login: the app can only be opened from the computer it is installed on.
- Docker installation with scripts for Windows, macOS and Linux: install, start, stop, backup,
  restore, update.
- Installation guide, user guide and technical documentation in Romanian and English.
