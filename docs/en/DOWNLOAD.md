<sub>**English** · [Română](../DESCARCARE.md)</sub>

# Download and installation: Arhiva Notarială

This guide shows, step by step, how to install Arhiva Notarială on a notary office computer. No
technical knowledge is needed. For details and rarer problems, see the
[Installation guide](INSTALLATION.md).

The app, its installer and its scripts are in Romanian. On-screen labels are given in
**bold Romanian** with their English meaning in parentheses.

## Contents

1. [Before you start](#1-before-you-start)
2. [Installing on Windows](#2-installing-on-windows)
3. [Installing on a Mac](#3-installing-on-a-mac)
4. [Check that it works](#4-check-that-it-works)
5. [Good to know](#5-good-to-know)
6. [If something goes wrong](#6-if-something-goes-wrong)

---

## 1. Before you start

Check that you have:

- [ ] a computer with **Windows 10 or Windows 11, 64-bit**, or a **Mac**;
- [ ] at least **8 GB of memory (RAM)**; 16 GB is better;
- [ ] at least **10 GB free** on the disk, plus the space the spețe take;
- [ ] **internet** during installation and the first start: about 5 GB is downloaded (the
  search model and the language model);
- [ ] about **half an hour**, most of it waiting.

On Windows you do **not** need an administrator account, Docker or a restart. After installation
the app works **without internet**, and the spețe never leave the office.

---

## 2. Installing on Windows

### Step 1. Download the installer

Click the link below:

**[⬇ Download ArhivaNotariala-Setup.exe](https://github.com/luKaaa777/speta_find/releases/latest/download/ArhivaNotariala-Setup.exe)**

If the browser says the file *isn't commonly downloaded*, choose **Keep**; in Edge: **…** →
**Keep** → **Show more** → **Keep anyway**.

### Step 2. Run it

1. Open the downloaded file (from the corner of the browser or the **Downloads** folder).
2. If **Windows protected your PC** appears, click **More info**, then **Run anyway**. The
   message appears because the program has no digital signature yet; it is safe.
3. Tick **Accept licența** (I accept the licence) and click **Continuă** (Next).
4. Leave **Instalează Ollama** (install Ollama, for the local language model) ticked. If the
   older Docker version is on the computer, also leave **Dezinstalează versiunea veche**
   (uninstall the old version) ticked: its spețe open in the new program, and Windows asks for
   one confirmation.
5. Click **Instalează** (Install), then **Finalizează** (Finish).

### Step 3. The first start

1. The app opens by itself at the end; otherwise double-click the **Arhiva Notarială** shortcut
   on the desktop.
2. The first time, a blue band under the menu shows the download of the search model and then of
   the language model (about 4 GB in all, 10–30 minutes). Keyword search already works; spețe
   added meanwhile are processed right after the download.
3. The spețe are kept in the **Documents › Arhiva Notarială** folder. For a NAS, see
   [Good to know](#5-good-to-know).

From then on the shortcut starts the app in a few seconds, and new versions install themselves.

---

## 3. Installing on a Mac

There is no installer for the Mac yet, and the app runs in **Docker Desktop**, a program that is
free for companies with fewer than 250 employees and under USD 10 million in annual revenue. The
steps are below; the Mac needs an administrator account.

1. **Docker Desktop.** Find the processor type: Apple menu → **About This Mac**: **Apple
   M1/M2/M3/M4…** or **Intel**. Download the matching version from
   <https://www.docker.com/products/docker-desktop/>, open the `.dmg` file and drag **Docker**
   into **Applications**. Start Docker and accept the terms (no account needed: **Skip**), then
   in **Settings** → **Resources** set **Memory** to at least **6 GB**, and under **General**
   tick **Start Docker Desktop when you sign in**.
2. **The app.** Open <https://github.com/luKaaa777/speta_find/releases/latest> and, under
   **Assets**, click **Source code (zip)**. Safari unzips it in **Downloads**. Move the folder
   (for example `speta_find-1.2.0`) into your home folder (in Finder: **Go → Home**) and rename
   it to **`ArhivaNotariala`**. Do not leave it in *Downloads*, on the *Desktop* or in
   *Documents*: these folders may be synced with iCloud, and the spețe would end up in the cloud.
3. **Installation.** With Docker running, open **Terminal** (Cmd+Space, `Terminal`, Enter), paste
   the command below and press Enter. Leave Terminal open for 20–40 minutes.

   ```bash
   bash ~/ArhivaNotariala/scripts/linux-macos/instaleaza.sh
   ```

At the end, the app opens in the browser and an **Arhiva Notarială** shortcut appears on the
desktop.

---

## 4. Check that it works

1. Go to the **Setări** (Settings) tab and click **Testează** (Test). Within a minute,
   *Modelul a răspuns corect.* (the model answered correctly) must appear.
2. In the **Adăugare fișiere** (Add files) tab, add a test speță (a PDF or a Word file) and wait
   for the status **Gata** (Ready).
3. In the **Căutare** (Search) tab, describe the situation in the speță in a few words and click
   **Caută** (Search). The speță must appear and open on the right.

Done! How to use the app is explained in the [User guide](USER-GUIDE.md).

---

## 5. Good to know

- **Where the spețe are.** In the archive folder: on Windows usually **Documents › Arhiva
  Notarială** (with the Docker version: `C:\ArhivaNotariala\arhive`; Mac: `ArhivaNotariala/arhive`).
  The open folder is shown in **Setări › Arhiva** (Settings › Archive). Do not delete its hidden
  `.arhiva` subfolder: it holds the titles, dates and search index.
- **Backups.** The archive folder holds everything: copy it to an external disk at least once a
  week. A copy opens at once, from **Setări › Arhiva › Schimbă folderul…** (change folder),
  without processing again. (Docker version and Mac: see
  [Backups](INSTALLATION.md#8-backups-and-restore).)
- **Archive on a NAS.** In **Setări › Arhiva** click **Schimbă folderul…**, then
  **+ Locație de rețea** (network location). Type the NAS address (for example
  `\\192.168.2.5\Agnes`) and, if the NAS asks for one, its user name and password (not the
  computer's); Windows remembers them. Then choose the archive folder and click **Deschide acest
  folder** (open this folder). Mapped network drives, such as `Z:`, appear in the list by
  themselves. Install the app on every computer and open the same folder on each: see
  [Archive on a NAS](INSTALLATION.md#11-archive-on-a-nas).
- **New versions.** They install themselves when the app starts, after being downloaded in the
  background. They can be turned off, or looked for now, in **Setări › Actualizări** (updates).
- **Closing.** Closing the window stops the app. If spețe are still being processed, the app
  stays next to the clock (the magnifier icon) until it is done.
- **Uninstalling (Windows).** Windows Settings → **Apps** → **Arhiva Notarială** → **Uninstall**.
  The spețe in the archive folder and the settings stay; a new installation uses them again.

---

## 6. If something goes wrong

| Problem | What to do |
|---|---|
| The app's window stays white or does not open | Microsoft Edge WebView2 is missing: install it from <https://developer.microsoft.com/microsoft-edge/webview2/> (**Evergreen Bootstrapper**) and start the app again |
| The blue band says the search model **could not be downloaded** | Check the internet connection; the app tries again every minute |
| **Setări › Testează** (Settings › Test) says Ollama is not running | Start **Ollama** from the Start menu, or install it from <https://ollama.com>, then start the app again |
| The NAS **cannot be reached** | Check the address (`\\192.168.2.5\Agnes`: the NAS address, then the shared folder's name), that the NAS is on, and that the user name and password are the NAS's |
| Error **1219** (*multiple connections … by the same user*) | Windows is already connected to the NAS as another user. Restart the computer and add the location again |
| The antivirus blocks the program | Add the folder `%LOCALAPPDATA%\Programs\ArhivaNotariala` to its exceptions |
| Everything works, but a search takes almost a minute | Normal on a computer without a graphics card. See [Performance](INSTALLATION.md#7-performance) |

The Docker version (`ArhivaNotariala-Docker-Setup.exe`, same page) and the Mac installation have
their own common problems: [Troubleshooting](INSTALLATION.md#14-troubleshooting).
