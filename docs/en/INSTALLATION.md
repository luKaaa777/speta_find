<sub>**English** · [Română](../INSTALARE.md)</sub>

# Installation guide: Arhiva Notarială

This guide is for the person who installs and maintains the app on the notary office's
computer. For day-to-day use, see the [User guide](USER-GUIDE.md).

The app's interface and its scripts use Romanian names; this guide gives the English meaning
in parentheses the first time each one appears.

## Contents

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
11. [Advanced configuration](#11-advanced-configuration)
12. [Uninstalling](#12-uninstalling)
13. [Troubleshooting](#13-troubleshooting)
14. [Useful commands](#14-useful-commands)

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
| `ollama` | The local language model (`gemma3:4b`), which reads documents and checks search results |

The data (database and files) is kept in a **Docker volume** named `arhiva-notariala_date`,
separate from the app folder, so updates and reinstalls never touch the documents.

### Requirements

| | Minimum | Recommended |
|---|---|---|
| Operating system | Windows 10 (version 22H2) or Windows 11, 64-bit; macOS (one of the last three versions); Linux (Ubuntu 22.04+, Debian 12+) | Windows 11 |
| Processor | 64-bit, with virtualisation enabled | from the last 5 years |
| Memory (RAM) | 8 GB | 16 GB |
| Free disk space | 25 GB + the space taken by documents | 50 GB or more, on an SSD |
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
2. Creates the configuration file `.env` (from `.env.example`) if it does not exist.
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
3. In **Adăugare fișiere** (Add files), add a sample document (for example a PDF contract). Wait
   for the status **Gata** (Ready) and check the title, type and date filled in automatically.
4. In **Căutare** (Search), describe the document in a few words and click **Caută** (Search).
   It must appear under *Rezultate potrivite* (Matches) and open on the right.
5. At the bottom of **Setări** (Settings), the installed version is shown (for example
   *versiunea 1.0.0*).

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

| Setup | One new document | One search |
|---|---|---|
| Local model, laptop without a dedicated graphics card | 30 s – 2 min | 30 s – 2 min |
| Local model, Linux with the Intel/AMD graphics chip enabled (Vulkan) | about 25 s | 25–75 s |
| Local model, NVIDIA graphics card | a few seconds | a few seconds |
| Online model (Gemini, Claude, …) | a few seconds | a few seconds |
| No language model | a few seconds | under a second |

The Linux figures were measured on an Intel i7-1265U laptop with 16 GB of RAM. Scanned
documents take longer because of text recognition.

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

The script stops the app for a few seconds, copies the **whole archive** (database, every
document, settings) into one file and starts the app again. The copy appears in the app's
`backups` folder, named with the date and time, for example
`backups/arhiva-2026-12-12_18-30.tar.gz`.

Recommendations:

- Back up **at least weekly**, and before any work on the computer.
- Keep copies **off the computer** too: an external drive or encrypted storage. A failed disk
  or a stolen computer must not mean losing the archive.
- Backups contain client documents and, if an online model is configured, its API key. Treat
  them as confidentially as the originals.
- Now and then, check that a backup can be restored (for example on another computer).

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
undone by restoring that copy.

### Moving to another computer

Install the app on the new computer (steps 2–4), copy the backup file into its `backups`
folder and run `restaurare` (restore).

---

## 9. Updating to a new version

1. Download the new version (from **Releases**) and unzip it **over the existing folder**,
   replacing the files. If you installed with Git, the script does this step for you.
2. Run the update script:

   | Windows (double-click) | macOS / Linux (terminal) |
   |---|---|
   | `scripts\windows\actualizeaza.bat` | `bash scripts/linux-macos/actualizeaza.sh` |

The script first makes a **backup**, then rebuilds and restarts the app. Documents and
settings are kept. The new version is shown at the bottom of **Setări** (Settings). What
changed in each version: [CHANGELOG.md](../../CHANGELOG.md).

> If you edited `docker-compose.yml` (for example for an NVIDIA card), make the same edit
> again after unzipping the new version.

---

## 10. Importing an existing archive

**From the interface (recommended for a few hundred files).** In **Adăugare fișiere** (Add
files), click *Alegeți fișiere* (Choose files), open the folder, select everything (Ctrl+A, on
a Mac Cmd+A) and confirm. There is no limit on number or size. Processing continues in the
background, and each file shows its progress.

**From the command line (for large folders with subfolders).** From the app folder, in a
terminal (on Windows: a *Command Prompt* opened in the app folder):

```bash
docker compose cp "PATH/TO/ARCHIVE" app:/app/data/import
docker compose exec app python -m app.import_folder /app/data/import
docker compose exec -u 0 app rm -rf /app/data/import
```

The command walks every subfolder, adds each PDF, DOCX, JPG and PNG, skips duplicates and
prints how many files were added, how many were already in the archive and which could not be
read (with the reason). The last command deletes the temporary copy; the documents stay in the
archive. With the local model, processing takes about 30 seconds per document, so leave the
computer on overnight for thousands of documents.

---

## 11. Advanced configuration

The basic settings are made in the app (**Setări**, Settings). The `.env` file in the app
folder holds a few more options, explained in [`.env.example`](../../.env.example). After
changing `.env`, run `porneste` (start), or `docker compose up -d`.

| Option | When to change it |
|---|---|
| `PORT` | Port 8000 is used by another program. Example: `PORT=8080`; the app then opens at `http://127.0.0.1:8080` (run `instaleaza` again to update the shortcut) |
| `DOC_TYPES` | The list of document types (only with a developer, since the displayed names are in `app/static/strings.js`) |
| `LOG_QUERIES` | `false` to keep no search history |

**Guaranteed offline.** With the local model, the app needs no internet after installation.
To isolate it completely, the components can be put on a Docker network with no route out
(`internal: true`); the online model and new model downloads then stop working. See the
[technical documentation](TECHNICAL.md#8-complete-isolation-from-the-internet).

**Access from other computers** is not supported: the app has no login, and opening it to the
network would expose the archive to everyone on it.

---

## 12. Uninstalling

**Stop, keeping the data** (the app can be reinstalled at any time with `instaleaza`):

```bash
docker compose down
```

**Remove everything, including all documents.** Make a backup first! This cannot be undone:

```bash
docker compose down --volumes --rmi all
```

Then delete the app folder and the desktop shortcut. Docker Desktop is uninstalled like any
other program.

Run these commands in a terminal opened in the app folder.

---

## 13. Troubleshooting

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

**A document has the status “Eșuat”** (Failed)
The reason is shown under the document (for example a password-protected PDF or a damaged
file). Once fixed, click **Reîncearcă** (Retry) or add the file again.

**The disk is full**
Docker keeps old versions of the app after updates. Free space with `docker image prune`
(documents are not affected).

### The application log

For diagnosis, in a terminal opened in the app folder:

```bash
docker compose logs --tail 200 app
```

The log contains no file names or document content (only internal identifiers), so it can be
sent for support.

---

## 14. Useful commands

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
| `curl http://127.0.0.1:8000/api/health` | App status: version, number of documents |
