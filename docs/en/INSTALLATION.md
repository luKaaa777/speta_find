<sub>**English** · [Română](../INSTALARE.md)</sub>

# Installation guide: Arhiva Notarială

This guide is for the person who installs and maintains the app on the notary office's
computer. For day-to-day use, see the [User guide](USER-GUIDE.md). A short, step-by-step version
for the notary office: [Download and installation](DOWNLOAD.md).

The app's interface and its scripts use Romanian names; this guide gives the English meaning
in parentheses the first time each one appears.

On **Windows** the app installs as an ordinary program, without Docker: see
[The Windows program](#the-windows-program-without-docker). The rest of this guide describes the
**Docker version**, used on macOS and Linux and, if preferred, on Windows.

## Contents

- [The Windows program (without Docker)](#the-windows-program-without-docker)

1. [Before you start](#1-before-you-start)
2. [Installing Docker](#2-installing-docker)
3. [Downloading the app](#3-downloading-the-app)
4. [Installing the app](#4-installing-the-app)
5. [Checking the installation](#5-checking-the-installation)
6. [Starting, stopping and automatic start](#6-starting-stopping-and-automatic-start)
7. [Performance](#7-performance)
8. [Backups and restore](#8-backups-and-restore)
9. [Updating to a new version](#9-updating-to-a-new-version)
10. [Importing an existing archive](#10-importing-an-existing-archive)
11. [Archive on a NAS](#11-archive-on-a-nas)
12. [Advanced configuration](#12-advanced-configuration)
13. [Uninstalling](#13-uninstalling)
14. [Troubleshooting](#14-troubleshooting)
15. [Useful commands](#15-useful-commands)

---

## The Windows program (without Docker)

`ArhivaNotariala-Setup.exe` installs the app for the current Windows user, without administrator
rights: a program with its own window (Microsoft Edge WebView2), with text recognition (Tesseract,
Romanian, English and Dutch) included. The steps for the office are in the
[Download guide](DOWNLOAD.md#2-installing-on-windows).

| | |
|---|---|
| System | Windows 10 (1809 or newer) or Windows 11, 64-bit; 8 GB RAM (16 recommended); 10 GB free |
| The program | `%LOCALAPPDATA%\Programs\ArhivaNotariala` (replaced by every update) |
| This computer's data | `%LOCALAPPDATA%\ArhivaNotariala`: the local index copy, settings, the search model (`modele`), the log (`jurnal\aplicatie.log`) and, optionally, a `.env` file |
| The spețe | in the archive folder, by default `Documents\Arhiva Notarială`, or on a NAS |
| The language model | Ollama, installed optionally by the installer; the `gemma3:4b` model is downloaded at the first start |

The installer, updates and uninstalling **never touch** this computer's data, the `.env` file in
it or the archive folder: a new installation uses them again.

**First start.** The search model (1.1 GB, once) and the language model (about 3 GB) are
downloaded; a band under the menu shows the progress. Keyword search works at once.

**Updates.** Every 12 hours the program checks the versions published on GitHub, downloads a new one
in the background and installs it at the next start, with a progress window. Only versions signed
by the author are accepted (the program checks the key). Turn them off in **Setări › Actualizări**
(Settings › Updates) or with `ACTUALIZARI_AUTOMATE=0` in `.env`.

**Archive on a NAS.** From **Setări › Arhiva › Schimbă folderul… › + Locație de rețea** (Settings ›
Archive › change folder › network location): the address (`\\192.168.2.5\Agnes`) and, if the NAS
asks, its user name and password. Windows keeps them (Credential Manager), as with “Remember my
credentials” in Explorer. Mapped network drives (`Z:`) appear by themselves. See also
[section 11](#11-archive-on-a-nas).

**Backups.** The archive folder holds the spețe, titles, dates and index: a copy of it on an
external disk is a complete backup and opens directly in the app. This computer's data is rebuilt
from the folder.

**From the Docker version.** The installer can uninstall the Docker version (Windows asks for an
administrator's confirmation). At its first start the program opens the archive that version used
and takes over the NAS, with its user name and password, from `C:\ArhivaNotariala\.env`. The
`C:\ArhivaNotariala` folder, with the spețe and backups, stays. Docker Desktop can then be
uninstalled from Windows Settings if nothing else uses it.

**Advanced configuration.** A `.env` file in `%LOCALAPPDATA%\ArhivaNotariala` takes the same
variables as the Docker version ([section 12](#12-advanced-configuration)), for example
`OCR_LANGS=ron+eng+nld`; the address and port are chosen by the program.

**Uninstalling.** Windows Settings › Apps › Arhiva Notarială › Uninstall. To remove everything, then
also delete `%LOCALAPPDATA%\ArhivaNotariala`; the archive folder stays until you delete it.

---

## 1. Before you start

### How the app is built

Arhiva Notarială runs in **Docker**, a free program that runs applications in an isolated
environment that behaves the same on Windows, macOS and Linux. Docker brings everything the
app needs: Romanian text recognition (OCR), Word conversion, the search model and the server
for the local language model (Ollama). Nothing else has to be installed.

Two components run on the computer:

| Component | Role |
|---|---|
| `app` | The application itself: interface, archive, search |
| `ollama` | The local language model (`gemma3:4b`), which reads the spețe and checks search results |

The spețe are kept as ordinary files in the **archive folder**: by default
`arhive/Arhiva Notarială` inside the app folder, or on the office NAS
([section 11](#11-archive-on-a-nas)). Their titles, dates and search index are kept there too,
in a hidden `.arhiva` subfolder, so the folder can be copied to another computer and used
straight away. The app's settings and its local copy of the index are in a **Docker volume**
named `arhiva-notariala_date`. Updates and reinstalls touch neither the folder nor the volume.

### Requirements

| | Minimum | Recommended |
|---|---|---|
| Operating system | Windows 10 (version 22H2) or Windows 11, 64-bit; macOS (one of the last three versions); Linux (Ubuntu 22.04+, Debian 12+) | Windows 11 |
| Processor | 64-bit, with virtualisation enabled | from the last 5 years |
| Memory (RAM) | 8 GB | 16 GB |
| Free disk space | 25 GB + the space taken by the spețe | 50 GB or more, on an SSD |
| Internet | for installation (8–10 GB download) and updates | |

Once installed, the app works **without internet**.

### Time needed

| Step | Approximate time |
|---|---|
| Installing Docker | 10–15 minutes (plus a restart on Windows) |
| Installing the app | 20–40 minutes, depending on the internet connection |
| Checking | 5 minutes |

### Docker Desktop licence

Docker Desktop is free for businesses with fewer than 250 employees **and** under
USD 10 million in annual revenue, which covers practically every notary office. Check
[Docker's terms](https://www.docker.com/pricing/) if the office exceeds either threshold. On
Linux, Docker Engine is free without conditions.

---

## 2. Installing Docker

### Windows

1. **Check virtualisation.** Open *Task Manager* (Ctrl+Shift+Esc) → *Performance* → *CPU*.
   Bottom right, it must say *Virtualization: Enabled*. If it says *Disabled*, enable it in the
   BIOS/UEFI (the option is called *Intel VT-x*, *Intel Virtualization Technology*, *AMD-V* or
   *SVM Mode*).
2. Download **Docker Desktop for Windows** from
   <https://www.docker.com/products/docker-desktop/>.
3. Run the installer. Leave **Use WSL 2 instead of Hyper-V** ticked.
4. Restart the computer when asked.
5. Open **Docker Desktop** from the Start menu and accept the terms. A Docker account is **not**
   needed (choose *Skip* / *Continue without signing in*).
6. Wait until **Engine running** (green) appears at the bottom left.
7. In Docker Desktop → *Settings* (gear icon) → *General*, tick
   **Start Docker Desktop when you sign in to your computer**. The app is then available
   automatically after every restart.

> **Computers with 8 GB of RAM:** Docker uses half of the memory by default, which can be too
> little for the local model. Create the file `C:\Users\<user>\.wslconfig` with the content
> below, run `wsl --shutdown` in a Command Prompt and restart Docker Desktop:
>
> ```ini
> [wsl2]
> memory=6GB
> ```

### macOS

1. Download **Docker Desktop for Mac** from <https://www.docker.com/products/docker-desktop/>.
   Choose the right version: **Apple Silicon** (M1, M2, M3, M4…) or **Intel** (Apple menu →
   *About This Mac* shows the processor).
2. Open the `.dmg` file and drag Docker into *Applications*.
3. Start Docker from *Applications*, accept the terms and grant the permissions it asks for.
4. In Docker → *Settings* → *General*, tick **Start Docker Desktop when you sign in**.
5. In *Settings* → *Resources*, set **Memory** to at least **6 GB** (8 GB if the Mac has 16 GB
   or more).

### Linux (Ubuntu, Debian)

Install Docker Engine and the Compose plugin following the
[official instructions](https://docs.docker.com/engine/install/), or in short:

```bash
curl -fsSL https://get.docker.com | sudo sh
sudo systemctl enable --now docker
sudo usermod -aG docker "$USER"
```

Log out and back in (or restart), then check:

```bash
docker compose version
```

---

## 3. Downloading the app

> **Windows.** The program without Docker, **ArhivaNotariala-Setup.exe**, is described
> [above](#the-windows-program-without-docker). For the Docker version, the
> **ArhivaNotariala-Docker-Setup.exe** installer (on the same releases page) also installs Docker
> Desktop if it is missing, and does steps 2–4 by itself. The app goes into `C:\ArhivaNotariala`, with
> the same scripts and folders as below, so the rest of this guide applies to it too. The steps
> below are for installing from source (macOS, Linux or Windows).

1. On the app's GitHub page, open **Releases** and download the `.zip` of the newest version
   (or use the green **Code → Download ZIP** button). With Git:
   `git clone <repository address> ArhivaNotariala`.
2. Unzip it into a **permanent** folder (not *Downloads*), preferably with no spaces or
   diacritics in the path, for example:
   - Windows: `C:\ArhivaNotariala`
   - macOS / Linux: `~/ArhivaNotariala`

The folder must contain, among others, `docker-compose.yml`, `Dockerfile` and the folders
`app`, `docs` and `scripts`.

---

## 4. Installing the app

Docker must be running (Engine running).

### Windows

Open the app folder, then `scripts\windows`, and **double-click `instaleaza.bat`** (install).

If *Windows protected your PC* appears, click **More info → Run anyway**. The script is part
of the app and changes nothing outside Docker and the desktop shortcut.

### macOS and Linux

Open *Terminal* and run:

```bash
cd ~/ArhivaNotariala
bash scripts/linux-macos/instaleaza.sh
```

### What the installer does

1. Checks that Docker is installed and running.
2. Creates the configuration file `.env` (from `.env.example`) if it does not exist, and the
   `arhive` folder.
3. Builds the app and starts both components (this downloads most of the data and takes the
   longest).
4. Downloads the local language model **gemma3:4b** (3.3 GB, once).
5. Waits for the app to start.
6. Creates an **Arhiva Notarială** shortcut (on the desktop; on Linux also in the applications
   menu).
7. Opens the app in the browser at **<http://127.0.0.1:8000>**.

The installer can be run again at any time, for example after an interruption: it carries on
where it stopped and deletes no data.

---

## 5. Checking the installation

1. Open **<http://127.0.0.1:8000>** (or the desktop shortcut). The **Căutare** (Search) tab
   appears straight away. There is no password, because the app can only be opened from this
   computer.
2. Go to **Setări** (Settings). *Model local pe acest calculator* (local model on this
   computer) must be selected, with `gemma3:4b` marked *descărcat* (downloaded). Click
   **Testează** (Test): within a minute, *Modelul a răspuns corect.* (the model answered
   correctly) must appear.
3. In **Adăugare fișiere** (Add files), add a sample speță (a PDF or Word file). Wait for the
   status **Gata** (Ready) and check the title and date filled in automatically.
4. In **Căutare** (Search), describe the situation in the speță in a few words and click
   **Caută** (Search). It must appear under *Rezultate potrivite* (Matches) and open on the
   right.
5. At the bottom of **Setări** (Settings), the installed version is shown (for example
   *versiunea 1.2.1*).

The installation is complete. Show the staff the [User guide](USER-GUIDE.md).

---

## 6. Starting, stopping and automatic start

The app **starts automatically** with Docker. If Docker Desktop is set to start at sign-in
(step 2), the app is available shortly after the computer starts; the first page can take
about a minute to appear.

To start and stop it by hand:

| | Windows (double-click) | macOS / Linux (terminal) |
|---|---|---|
| Start | `scripts\windows\porneste.bat` | `bash scripts/linux-macos/porneste.sh` |
| Stop | `scripts\windows\opreste.bat` | `bash scripts/linux-macos/opreste.sh` |

Stopping does not affect the data.

---

## 7. Performance

Speed depends on the language model and the graphics card:

| Setup | One new file | One search |
|---|---|---|
| Local model, laptop without a dedicated graphics card | 30 s – 2 min | 30 s – 2 min |
| Local model, Linux with the Intel/AMD graphics chip enabled (Vulkan) | about 25 s | 25–75 s |
| Local model, NVIDIA graphics card | a few seconds | a few seconds |
| Online model (Gemini, Claude, …) | a few seconds | a few seconds |
| No language model | a few seconds | under a second |

The Linux figures were measured on an Intel i7-1265U laptop with 16 GB of RAM. Scanned
files and large collections take longer.

### NVIDIA graphics card (Windows and Linux)

1. Windows: install the latest NVIDIA driver. Linux: also install the
   [NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html).
2. Open `docker-compose.yml` in a text editor (Notepad) and delete the `#` at the start of the
   four lines under *With an NVIDIA graphics card*:

   ```yaml
       deploy:
         resources:
           reservations:
             devices: [{ driver: nvidia, count: all, capabilities: [gpu] }]
   ```

   Keep the leading spaces exactly as they are.
3. Run the `instaleaza` (install) or `actualizeaza` (update) script again.

### Intel/AMD graphics chip (Linux only)

In `docker-compose.yml`, delete the `#` from the `devices:` and `environment:` lines under
*Linux with an Intel/AMD graphics chip*, then run `instaleaza` again.

### Mac with an Apple processor (M1, M2, M3, M4…)

Docker cannot use a Mac's graphics. For full speed, install Ollama directly on the Mac and
point the app at it:

1. Install Ollama from <https://ollama.com/download> and run in Terminal:
   `ollama pull gemma3:4b`
2. In the app → **Setări** (Settings) → *Adresa Ollama* (Ollama address), enter
   `http://host.docker.internal:11434`, click **Testează** (Test), then **Salvează** (Save).

### Smaller or larger model

**Setări** (Settings) can download `gemma3:1b` (faster, less accurate, for older computers) or
`gemma3:12b` (more accurate; needs 16 GB of RAM and, in practice, a graphics card).

---

## 8. Backups and restore

### Backup

| Windows (double-click) | macOS / Linux (terminal) |
|---|---|
| `scripts\windows\backup.bat` | `bash scripts/linux-macos/backup.sh` |

The script stops the app for a few seconds, copies the **`arhive` folder** (every archive on
this computer, with its spețe and index) and the **data volume** (settings, search history) into
one file, and starts the app again. The copy appears in the app's
`backups` folder, named with the date and time, for example
`backups/arhiva-2026-12-12_18-30.tar.gz`.

Recommendations:

- Back up **at least weekly**, and before any work on the computer.
- Keep copies **off the computer** too: an external drive or encrypted storage. A failed disk
  or a stolen computer must not mean losing the archive.
- Backups contain every speță in the archive and, if an online model is configured, its API key. Treat
  them as confidentially as the originals.
- Now and then, check that a backup can be restored (for example on another computer).
- An archive on a **NAS** is not included: back it up with the NAS's own tools (for example a
  scheduled copy to an external drive or another location), like the office's other data.

### Restore

| Windows (double-click) | macOS / Linux (terminal) |
|---|---|
| `scripts\windows\restaurare.bat` | `bash scripts/linux-macos/restaurare.sh` |

1. Put the backup file (`arhiva-….tar.gz`) in the app's `backups` folder (on macOS and Linux
   you can also give its full path:
   `bash scripts/linux-macos/restaurare.sh /path/file.tar.gz`).
2. Run the script and choose the backup.
3. Confirm by typing `DA` (yes).

Before restoring, the current archive is saved automatically in `backups`, so a restore can be
undone by restoring that copy. Backups made with version 1.0 can be restored too.

### Moving to another computer

Install the app on the new computer (steps 2–4), copy the backup file into its `backups`
folder and run `restaurare` (restore).

To move only the spețe, it is enough to copy the archive folder (for example
`arhive/Arhiva Notarială`, with everything in it) into the new computer's `arhive` folder and
open it from **Setări › Arhiva › Schimbă folderul…** (Settings › Archive › Change folder).
Nothing is processed again. The settings (language model, API key) are then set up by hand.

---

## 9. Updating to a new version

**The Windows program** updates itself. **Installed with ArhivaNotariala-Docker-Setup.exe:**
download the new `ArhivaNotariala-Docker-Setup.exe` and
run it. It makes a backup first, then replaces the app; the new version is downloaded at the
next start. The steps below are for a source installation.

1. Download the new version (from **Releases**) and unzip it **over the existing folder**,
   replacing the files. If you installed with Git, the script does this step for you.
2. Run the update script:

   | Windows (double-click) | macOS / Linux (terminal) |
   |---|---|
   | `scripts\windows\actualizeaza.bat` | `bash scripts/linux-macos/actualizeaza.sh` |

The script first makes a **backup**, then rebuilds and restarts the app. The spețe and
settings are kept. Do not unzip the new version into a new folder: the spețe are in the app
folder's `arhive` subfolder.

> **From 1.0 to 1.1.** At the first start, the existing spețe are copied automatically into the
> archive folder `arhive/Arhiva Notarială`, under their original names, with their titles,
> dates and index (nothing is processed again). The old copy stays in the data volume as a
> safety measure, so the archive temporarily takes twice the disk space. Once you have checked
> that the spețe open, you can delete it: `docker compose exec app rm -rf /app/data/files`. The new version is shown at the bottom of **Setări** (Settings). What
changed in each version: [CHANGELOG.md](../../CHANGELOG.md).

> If you edited `docker-compose.yml` (for example for an NVIDIA card), make the same edit
> again after unzipping the new version.

---

## 10. Importing an existing archive

**From the interface (a few hundred files).** In **Adăugare fișiere** (Add files), click
*Alegeți fișiere* (Choose files), open the folder, select everything (Ctrl+A, on a Mac Cmd+A)
and confirm. There is no limit on number or size. The files are copied into the archive folder;
processing continues in the background, and each file shows its progress.

**Straight into the archive folder (large folders with subfolders).**

1. Copy the files, with their subfolders, into the archive folder: by default
   `arhive/Arhiva Notarială` inside the app folder (or the archive folder on the NAS).
2. In the app, **Setări › Arhiva › Importă fișierele din folder** (Settings › Archive › Import
   the folder's files).

The app adds every PDF, DOCX, JPG and PNG where it is (subfolders are kept), skips duplicates
and shows how many files were added and how many could not be read. With the local model,
processing takes about 30 seconds per file, so leave the computer on overnight for thousands of
files.

---

## 11. Archive on a NAS

A **NAS** (a file server on the office network, for example Synology or QNAP) lets several
computers work with the same archive. The app is installed on every computer, and each one opens
the same folder on the NAS:

- a file is processed only once, on the computer that added it; the other computers receive its
  title, date and index ready-made, within a minute;
- the NAS holds only files, with no shared database. Every computer keeps a local copy of the
  index and updates it from the folder. A network outage, or a computer switched off mid-work,
  cannot damage the archive;
- settings (language model, API key) and search history stay on each computer.

Docker connects to the NAS folder itself, the same way on Windows, macOS and Linux; no mapped
network drive is needed.

### On the NAS

1. Create a shared folder, for example `spete`, reachable over **SMB** (also called “Windows
   file sharing”).
2. Create a user, for example `arhiva`, with read and write access to this folder. Give access
   only to people entitled to see the spețe: anyone who can open the folder can read them.
3. Note the NAS's IP address, for example `192.168.1.10`. It is best if the address is fixed
   (reserved in the router).

### On every computer

1. Open the `.env` file in the app folder (with Notepad or TextEdit). In the *NAS* block, remove
   the `#` at the start of the lines and fill them in:

   ```ini
   COMPOSE_FILE=docker-compose.yml:docker-compose.nas.yml
   COMPOSE_PATH_SEPARATOR=:
   NAS_NUME=NAS birou
   NAS_ADRESA=192.168.1.10
   NAS_DOSAR=spete
   NAS_UTILIZATOR=arhiva
   NAS_PAROLA=the user's password
   ```

   `NAS_NUME` is the name the NAS is shown under in the app. The password must not contain
   commas.
2. Run `porneste` (start), or `docker compose up -d`.
3. In the app, **Setări › Arhiva › Schimbă folderul…** (Settings › Archive › Change folder),
   choose the NAS, create or choose the archive folder and press **Deschide acest folder** (Open
   this folder). On the other computers, choose **the same** folder.

**Existing spețe.** If a computer already has spețe, first copy its `arhive/Arhiva Notarială`
folder (with everything in it) to the NAS, then open the copy from the app: nothing is processed
again. From then on, use only the copy on the NAS.

**Changing the NAS address or password.** After editing `.env`, Docker has to reconnect:

```bash
docker compose down
docker volume rm arhiva-notariala_nas
docker compose up -d
```

**Good to know.**

- The NAS must be on when the app starts. If it was not, start the app with `porneste` once the
  NAS is available.
- If the NAS becomes unreachable while working, the app shows a message in **Setări**
  (Settings) and in the top bar and tries again by itself every minute.
- Do not open the same archive folder on two computers that do not share the NAS (for example
  two copies on different USB sticks, changed separately): the copies are not merged.

---

## 12. Advanced configuration

The basic settings are made in the app (**Setări**, Settings). The `.env` file in the app
folder holds a few more options, explained in [`.env.example`](../../.env.example). After
changing `.env`, run `porneste` (start), or `docker compose up -d`.

| Option | When to change it |
|---|---|
| `PORT` | Port 8000 is used by another program. Example: `PORT=8080`; the app then opens at `http://127.0.0.1:8080` (run `instaleaza` again to update the shortcut) |
| `LOG_QUERIES` | `false` to keep no search history |

**Guaranteed offline.** With the local model, the app needs no internet after installation.
To isolate it completely, the components can be put on a Docker network with no route out
(`internal: true`); the online model and new model downloads then stop working. See the
[technical documentation](TECHNICAL.md#8-complete-isolation-from-the-internet).

**Access from other computers.** Opening the app over the network is not supported: the app
has no login, and it would expose the archive to everyone on the network. For several
computers, install the app on each one and use an archive on a NAS
([section 11](#11-archive-on-a-nas)).

---

## 13. Uninstalling

**Installed with ArhivaNotariala-Docker-Setup.exe:** Windows Settings → **Apps** → **Arhiva
Notarială** → **Uninstall**. The app is stopped and its files are removed; the spețe
(`C:\ArhivaNotariala\arhive`), the backups and the data volume are kept. The app's Docker
images (about 5 GB) can be removed in Docker Desktop → **Images**.

**Stop, keeping the data** (the app can be reinstalled at any time with `instaleaza`):

```bash
docker compose down
```

**Remove everything.** Make a backup first! This cannot be undone:

```bash
docker compose down --volumes --rmi all
```

This removes the settings and the local index, but not the spețe, which are in the `arhive`
folder. Deleting the app folder afterwards (and the desktop shortcut) deletes the spețe on this
computer too; move the `arhive` folder somewhere else first if you want to keep them. An archive
on a NAS is not touched. Docker Desktop is uninstalled like any
other program.

Run these commands in a terminal opened in the app folder.

---

## 14. Troubleshooting

**“Docker nu rulează” / “Docker Desktop nu ruleaza”** (Docker is not running)
Start Docker Desktop, wait for *Engine running* and run the script again.

**Windows: “WSL 2 installation is incomplete”, or Docker does not start**
Open *PowerShell* as administrator, run `wsl --update`, then restart the computer. Check
virtualisation as well (section 2).

**Linux: “permission denied” on docker commands**
Run `sudo usermod -aG docker $USER`, then log out and back in.

**The page does not open right after the computer starts**
At start-up the app loads its search model; wait a minute and reload. If the
*Arhiva Notarială* page with an **Încearcă din nou** (Try again) button appears, click it after a
few seconds.

**“Aplicația poate fi deschisă doar de pe acest calculator”** (the app can only be opened from
this computer)
Open the app at exactly `http://127.0.0.1:8000` (or `http://localhost:8000`), not through the
computer's IP address.

**Port 8000 is taken** (installation stops with *port is already allocated*)
Set another port in `.env` (for example `PORT=8080`) and run `instaleaza` again.

**“Serverul de modele locale (Ollama) nu rulează”** (the local model server is not running)
Run `porneste` (start). If it persists: `docker compose logs --tail 50 ollama`.

**“Modelul local … nu este descărcat încă”** (the local model is not downloaded yet)
In **Setări** (Settings), in the model list, click **Descarcă** (Download) next to `gemma3:4b`
(needs internet).

**The local model does not start, or the app hangs during a search**
Usually Docker has too little memory. Increase it (section 2) or choose the smaller model
`gemma3:1b` in **Setări** (Settings).

**Everything works, but very slowly**
See [Performance](#7-performance). On a computer without a graphics card, a minute per search
is normal for the local model.

**A file has the status “Eșuat”** (Failed)
The reason is shown under the file (for example a password-protected PDF or a damaged
file). Once fixed, click **Reîncearcă** (Retry) or add the file again.

**The app does not start after setting up the NAS**
The output of `porneste` (or of `docker compose up -d`) shows the cause: *Permission denied*
means a wrong user or password; *Host is down* or *No route to host*, a wrong address or a NAS
that is switched off. Fix `.env`, then reconnect (the commands in
[section 11](#11-archive-on-a-nas)).

**“Folderul arhivei nu poate fi accesat”** (the archive folder cannot be reached), or *nu poate
fi citit* (cannot be read)
The NAS is off or the network is down. The app tries again by itself every minute. If the
problem remains once the NAS is back, run `porneste` (start).

**Linux: the app cannot write to the `arhive` folder**
Run `instaleaza` again: it gives the app permission to write to the folder.

**The disk is full**
Docker keeps old versions of the app after updates. Free space with `docker image prune`
(the spețe are not affected).

### The application log

For diagnosis, in a terminal opened in the app folder:

```bash
docker compose logs --tail 200 app
```

The log contains no file names or content of the spețe (only internal identifiers), so it can be
sent for support.

---

## 15. Useful commands

Run them all from a terminal opened in the app folder.

| Command | What it does |
|---|---|
| `docker compose ps` | Shows whether both components are running |
| `docker compose up -d` | Starts the app |
| `docker compose stop` | Stops the app |
| `docker compose logs --tail 200 app` | The app's latest messages |
| `docker compose exec ollama ollama list` | The downloaded local models |
| `docker compose exec ollama ollama pull gemma3:4b` | Downloads a local model |
| `docker volume ls` | The data volumes (`arhiva-notariala_date`, `arhiva-notariala_modele`) |
| `curl http://127.0.0.1:8000/api/health` | App status: version, number of files |
