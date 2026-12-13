<sub>**English** · [Română](../DESCARCARE.md)</sub>

# Download and installation: Arhiva Notarială

This guide shows, step by step, how to install Arhiva Notarială on a notary office computer. No
technical knowledge is needed. It takes about an hour, most of it waiting. For details and rarer
problems, see the [Installation guide](INSTALLATION.md).

The app's interface and scripts are in Romanian. On-screen labels are given in **bold Romanian**
with their English meaning in parentheses.

## Contents

1. [Before you start](#1-before-you-start)
2. [Install Docker Desktop](#2-install-docker-desktop)
3. [Download Arhiva Notarială](#3-download-arhiva-notarială)
4. [Install the app](#4-install-the-app)
5. [Check that it works](#5-check-that-it-works)
6. [Good to know](#6-good-to-know)
7. [If something goes wrong](#7-if-something-goes-wrong)

---

## 1. Before you start

Check that you have:

- [ ] a computer with **Windows 10 or 11 (64-bit)** or a **Mac**;
- [ ] at least **8 GB of memory (RAM)**; 16 GB is better;
- [ ] at least **25 GB free** on the disk, plus the space the spețe take;
- [ ] **internet**: installation downloads about 8–10 GB;
- [ ] an **administrator account** on the computer (to install Docker);
- [ ] about **an hour**.

After installation the app works **without internet**, and the spețe never leave the office.

---

## 2. Install Docker Desktop

Docker Desktop is the free program Arhiva Notarială runs in. It is installed once. It is free for
companies with fewer than 250 employees and under USD 10 million in annual revenue.

### Windows

1. Open <https://www.docker.com/products/docker-desktop/> and click **Download for Windows**.
2. Open the downloaded file (*Docker Desktop Installer.exe*). Leave **Use WSL 2 instead of
   Hyper-V** ticked and click **OK**.
3. At the end, click **Close and restart**: the computer restarts.
4. Open **Docker Desktop** from the Start menu. Accept the terms (**Accept**). No account is
   needed: choose **Skip** or **Continue without signing in** whenever asked.
5. Wait until the bottom-left corner shows **Engine running**, in green.
6. Click the gear (**Settings**) at the top right and, under **General**, tick
   **Start Docker Desktop when you sign in to your computer**. The app then starts by itself
   every time the computer starts.

> If Docker shows a message about **virtualization** or **WSL**, see
> [If something goes wrong](#7-if-something-goes-wrong).

### Mac

1. Find the processor type: Apple menu → **About This Mac**. It shows either
   **Apple M1/M2/M3/M4…** or **Intel**.
2. Open <https://www.docker.com/products/docker-desktop/> and download the matching version
   (**Apple Silicon** or **Intel**).
3. Open the `.dmg` file and drag **Docker** into **Applications**.
4. Start **Docker** from **Applications** and accept the terms and the permissions it asks for.
   No account is needed (**Skip**).
5. In **Settings** → **General**, tick **Start Docker Desktop when you sign in**.
6. In **Settings** → **Resources**, set **Memory** to at least **6 GB**, then
   **Apply & restart**.

---

## 3. Download Arhiva Notarială

1. Open the page of the latest version:
   **<https://github.com/luKaaa777/speta_find/releases/latest>**
2. At the bottom, under **Assets**, click **Source code (zip)**. A file named like
   `speta_find-1.1.0.zip` is downloaded.

### Windows

3. Open the **Downloads** folder, right-click the `.zip` file and choose **Extract All…**.
4. Clear the destination, type `C:\` and click **Extract**. The folder `C:\speta_find-1.1.0`
   appears.
5. Rename this folder to **`ArhivaNotariala`** (right-click → **Rename**). The result is the
   folder `C:\ArhivaNotariala`, which contains, among others, the folders `app`, `docs` and
   `scripts`.

### Mac

3. Safari unzips the file in **Downloads** by itself (if not, double-click it). The folder
   `speta_find-1.1.0` appears.
4. Move this folder into your home folder (in Finder: **Go → Home**) and rename it to
   **`ArhivaNotariala`**.

> **Important:** do not leave the app in *Downloads*, on the *Desktop* or in *Documents*. These
> folders are often synced with OneDrive or iCloud, and the spețe, which are kept in the app
> folder, would end up in the cloud. Use `C:\ArhivaNotariala` (Windows) or your home folder
> (Mac).

---

## 4. Install the app

Docker Desktop must be open, showing **Engine running** in green.

### Windows

1. Open `C:\ArhivaNotariala`, then the **`scripts`** folder, then **`windows`**.
2. Double-click **`instaleaza.bat`** (install).
3. If *Windows protected your PC* appears, click **More info**, then **Run anyway**.
4. A black window opens and shows the progress. **Do not close it.** It takes 20–40 minutes,
   depending on the internet speed.
5. At the end, the window shows **Instalare incheiata** (installation finished), the app opens
   in the browser, and an **Arhiva Notariala** shortcut appears on the desktop. Press any key to
   close the window.

### Mac

1. Open **Terminal** (Cmd+Space, type `Terminal`, Enter).
2. Copy the command below, paste it into Terminal and press Enter:

   ```bash
   bash ~/ArhivaNotariala/scripts/linux-macos/instaleaza.sh
   ```

3. Leave Terminal open for 20–40 minutes. At the end, the app opens in the browser and an
   **Arhiva Notarială** shortcut appears on the desktop.

If the installation was interrupted (the internet dropped, for example), run the same script
again: it picks up where it stopped and deletes nothing.

---

## 5. Check that it works

1. Open the **Arhiva Notarială** shortcut on the desktop (or the address
   **<http://127.0.0.1:8000>** in the browser).
2. Go to the **Setări** (Settings) tab and click **Testează** (Test). Within a minute,
   *Modelul a răspuns corect.* (the model answered correctly) must appear.
3. In the **Adăugare fișiere** (Add files) tab, add a test speță (a PDF or a Word file) and wait
   for the status **Gata** (Ready).
4. In the **Căutare** (Search) tab, describe the situation in the speță in a few words and click
   **Caută** (Search). The speță must appear and open on the right.

Done! How to use the app is explained in the [User guide](USER-GUIDE.md).

---

## 6. Good to know

- **The spețe are in the app folder**, in `ArhivaNotariala\arhive`. Do not delete or move the
  `ArhivaNotariala` folder.
- **Several computers.** For several computers to work with the same archive, install the app on
  each one and put the archive on the office NAS: see
  [Archive on a NAS](INSTALLATION.md#11-archive-on-a-nas).
- **Backups.** At least once a week, double-click `scripts\windows\backup.bat` (Mac:
  `bash ~/ArhivaNotariala/scripts/linux-macos/backup.sh`) and keep the copy from the `backups`
  folder on an external drive as well. See [Backups](INSTALLATION.md#8-backups-and-restore).
- **New versions.**
  1. Download and unzip the new version as in step 3 (on Windows, into `C:\`). A folder named
     after the version appears, for example `speta_find-1.2.0`.
  2. Open it, select everything in it (Ctrl+A; on a Mac first press Cmd+Shift+. to show hidden
     files, then Cmd+A), copy it and paste it into the `ArhivaNotariala` folder. When asked,
     choose **Replace the files in the destination** (on a Mac: **Replace**, or **Merge** for
     folders). The `arhive` folder, with the spețe, is not touched.
  3. Delete the `speta_find-1.2.0` folder.
  4. Double-click `scripts\windows\actualizeaza.bat` (update; Mac:
     `bash ~/ArhivaNotariala/scripts/linux-macos/actualizeaza.sh`). The script makes a backup
     first. The spețe and settings are kept.

---

## 7. If something goes wrong

| Problem | What to do |
|---|---|
| Docker asks for **virtualization** | Virtualization has to be switched on in the BIOS. See [Installing Docker](INSTALLATION.md#windows) or ask a technician |
| *WSL 2 installation is incomplete* | Open **PowerShell** as administrator, type `wsl --update`, Enter, then restart the computer |
| The script says **Docker nu rulează** (Docker is not running) | Open Docker Desktop, wait for **Engine running**, then run the script again |
| *Port is already allocated* | Port 8000 is taken. See [Troubleshooting](INSTALLATION.md#14-troubleshooting) |
| The page does not open right after the computer starts | Wait a minute and reload the page |
| Everything works, but a search takes almost a minute | Normal on a computer without a graphics card. See [Performance](INSTALLATION.md#7-performance) |

Other problems: [Troubleshooting](INSTALLATION.md#14-troubleshooting).
