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

- [ ] a computer with **Windows 10 (version 22H2) or Windows 11, 64-bit**, or a **Mac**;
- [ ] at least **8 GB of memory (RAM)**; 16 GB is better;
- [ ] at least **25 GB free** on the disk, plus the space the spețe take;
- [ ] **internet**: installation downloads about 8 GB;
- [ ] an **administrator account** on the computer;
- [ ] about **an hour**, most of it waiting.

After installation the app works **without internet**, and the spețe never leave the office.

Arhiva Notarială runs in **Docker Desktop**, a program that is free for companies with fewer
than 250 employees and under USD 10 million in annual revenue. On Windows, the installer installs
it by itself if it is missing.

---

## 2. Installing on Windows

### Step 1. Download the installer

Click the link below:

**[⬇ Download ArhivaNotariala-Setup.exe](https://github.com/luKaaa777/speta_find/releases/latest/download/ArhivaNotariala-Setup.exe)**

If the browser says the file *isn't commonly downloaded*, choose **Keep**; in Edge: **…** →
**Keep** → **Show more** → **Keep anyway**.

### Step 2. Run it

1. Open the downloaded file (from the corner of the browser or from the **Downloads** folder).
2. If **Windows protected your PC** appears, click **More info**, then **Run anyway**. The
   message appears because the installer has no digital signature yet; it is safe.
3. When asked *Do you want to allow this app to make changes?*, click **Yes**.
4. Tick **Accept licența** (I accept the licence), then click **Continuă** (Next) and
   **Instalează** (Install).

If Docker Desktop is not installed, the installer downloads and installs it (5–10 minutes). At
the end it asks to **restart the computer**: leave *Da, repornește calculatorul acum* (Yes,
restart now) ticked and click **Finalizează** (Finish). If Docker Desktop was already installed,
no restart is needed.

### Step 3. The first start

1. Double-click the **Arhiva Notarială** shortcut on the desktop.
2. A black window opens and shows the progress. **Do not close it.** The first time, the app
   starts Docker Desktop and downloads the app and the language model (about 7 GB): this takes
   15–30 minutes, depending on the internet speed.
3. If the Docker Desktop window opens and asks you to sign in, choose **Skip** or **Continue
   without signing in**: no account is needed. That window can be closed.
4. At the end, Arhiva Notarială opens in the browser.

From then on, the desktop shortcut starts the app in a few seconds.

---

## 3. Installing on a Mac

There is no installer for the Mac yet; the steps are:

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

- **Where the spețe are.** In `C:\ArhivaNotariala\arhive` (Mac: `ArhivaNotariala/arhive`). On
  Windows, Start menu → **Arhiva Notarială** → **Folderul cu spețe** (the spețe folder) opens it.
  Do not delete this folder.
- **Backups.** At least once a week: Start menu → **Arhiva Notarială** → **Copie de siguranță**
  (backup) (Mac: `bash ~/ArhivaNotariala/scripts/linux-macos/backup.sh`). The copy appears in
  the `backups` folder; keep it on an external drive as well. See
  [Backups](INSTALLATION.md#8-backups-and-restore).
- **New versions (Windows).** Download **ArhivaNotariala-Setup.exe** again from the link in
  step 1 and run it. It makes a backup first; the spețe and settings are kept. (Mac: see
  [Updating](INSTALLATION.md#9-updating-to-a-new-version).)
- **Several computers.** For several computers to work with the same archive, install the app on
  each one and put the archive on the office NAS: see
  [Archive on a NAS](INSTALLATION.md#11-archive-on-a-nas).
- **Uninstalling (Windows).** Windows Settings → **Apps** → **Arhiva Notarială** →
  **Uninstall**. The spețe in `C:\ArhivaNotariala\arhive` and the backups stay on the computer.

---

## 6. If something goes wrong

| Problem | What to do |
|---|---|
| The installer says this version of Windows is not supported | Windows 10 version 22H2 or Windows 11, 64-bit, is needed. Update Windows from **Settings → Windows Update** |
| Docker asks for **virtualization** | Virtualization has to be switched on in the BIOS. See [Installing Docker](INSTALLATION.md#windows) or ask a technician |
| *WSL 2 installation is incomplete*, or Docker asks to update WSL | Open **PowerShell** as administrator, type `wsl --update`, Enter, then restart the computer |
| The black window says **Docker Desktop nu a pornit** (Docker Desktop did not start) | Open Docker Desktop from the Start menu, follow the instructions in its window, wait for **Engine running**, then use the shortcut again |
| You use an account **without administrator rights** and Docker does not start | An administrator has to add you to the *docker-users* group: in PowerShell, as administrator, `net localgroup docker-users ACCOUNT-NAME /add`; then sign out and in again |
| *Port is already allocated* | Port 8000 is taken by another program. See [Troubleshooting](INSTALLATION.md#14-troubleshooting) |
| The page does not open right after the computer starts | Wait a minute and use the shortcut again |
| Everything works, but a search takes almost a minute | Normal on a computer without a graphics card. See [Performance](INSTALLATION.md#7-performance) |

Other problems: [Troubleshooting](INSTALLATION.md#14-troubleshooting).
