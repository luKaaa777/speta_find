; Arhiva Notarială: Windows installer of the Docker version (Inno Setup 6.4 or newer).
; The desktop program, without Docker, has its own installer: installer\desktop\ArhivaNotariala.iss.
; Built by .github/workflows/release.yml, from the repository root:
;   python installer/prepare.py --image ghcr.io/lukaaa777/speta_find:X.Y.Z
;   iscc /DAppVersion=X.Y.Z[-rc.N] /DFileVersion=X.Y.Z installer\ArhivaNotariala.iss
;
; What it does: installs Docker Desktop if it is missing (then asks for a restart), copies the
; app's files (a docker-compose.yml that pulls the published image, the Windows scripts, the
; documentation) to C:\ArhivaNotariala and creates the shortcuts. The desktop shortcut runs
; scripts\windows\porneste.bat, which starts Docker Desktop if needed, downloads the app and
; the language model the first time, and opens the app. Running a newer Setup.exe updates the
; app, after a backup. Uninstalling keeps the spețe (arhive) and the backups.
; /NODOCKER=1 skips everything that needs Docker (used by the release workflow's smoke test).

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
; Windows' file version must be numeric: 1.2.0 for 1.2.0-rc.1.
#ifndef FileVersion
  #define FileVersion AppVersion
#endif
#define AppName "Arhiva Notarială"
#define DockerUrl "https://desktop.docker.com/win/main/amd64/Docker%20Desktop%20Installer.exe"
#define RepoUrl "https://github.com/luKaaa777/speta_find"

[Setup]
AppId={{5B8E2C1A-7F43-4C2B-9E61-2D8A4F0C3B17}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=luKaaa777
AppPublisherURL={#RepoUrl}
AppSupportURL={#RepoUrl}/blob/master/docs/DESCARCARE.md
VersionInfoVersion={#FileVersion}
DefaultDirName={sd}\ArhivaNotariala
DisableDirPage=auto
DisableProgramGroupPage=yes
UsePreviousAppDir=yes
PrivilegesRequired=admin
ArchitecturesAllowed=x64os
ArchitecturesInstallIn64BitMode=x64os
; Docker Desktop needs Windows 10 22H2 or newer.
MinVersion=10.0.19045
LicenseFile=LICENSE.txt
OutputDir=Output
OutputBaseFilename=ArhivaNotariala-Docker-Setup
SetupIconFile=arhiva.ico
UninstallDisplayIcon={app}\arhiva.ico
UninstallDisplayName={#AppName}
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
; The app and the language model are downloaded at the first start: about 7 GB, 20 GB with room to grow.
ExtraDiskSpaceRequired=21474836480
CloseApplications=no
SetupLogging=yes

[Languages]
Name: "ro"; MessagesFile: "Romanian.isl"

[Messages]
WelcomeLabel2=Programul instalează [name] pe acest calculator.%n%nDacă este nevoie, instalează și Docker Desktop, programul gratuit în care rulează aplicația. Calculatorul trebuie să fie conectat la internet.
FinishedLabel=[name] a fost instalată.%n%nPorniți-o cu scurtătura [name] de pe Desktop. Prima pornire descarcă aplicația și modelul de limbaj (aproximativ 7 GB) și poate dura 15–30 de minute: nu închideți fereastra neagră care arată progresul.
FinishedRestartLabel=Pentru a termina instalarea Docker Desktop, calculatorul trebuie repornit.%n%nDupă repornire, faceți dublu-clic pe scurtătura [name] de pe Desktop. Prima pornire descarcă aplicația și modelul de limbaj (aproximativ 7 GB) și poate dura 15–30 de minute.%n%nReporniți acum?

; Messages added in Inno Setup 6.5+ that Romanian.isl (written for 6.1) does not have yet.
ArchiveIncorrectPassword=Parola este greșită
ArchiveIsCorrupted=Arhiva este deteriorată
ArchiveUnsupportedFormat=Formatul arhivei nu este suportat
ButtonStopExtraction=&Oprește dezarhivarea
DownloadingLabel2=Se descarcă fișierele...
ErrorDownloading=A apărut o eroare la descărcarea unui fișier:
ErrorExtracting=A apărut o eroare la dezarhivare:
ErrorExtractionAborted=Dezarhivarea a fost oprită
ErrorExtractionFailed=Dezarhivarea a eșuat: %1
ExtractingLabel=Se dezarhivează fișierele...
RetryCancelCancel=Anulează
RetryCancelRetry=&Încearcă din nou
RetryCancelSelectAction=Alegeți o acțiune
SourceVerificationFailed=Verificarea fișierului sursă a eșuat: %1
StatusDownloadFiles=Se descarcă fișierele...
StopExtraction=Sigur doriți să opriți dezarhivarea?
VerificationFileHashIncorrect=Amprenta fișierului este greșită
VerificationFileNameIncorrect=Numele fișierului este greșit
VerificationFileSizeIncorrect=Mărimea fișierului este greșită
VerificationFileTagIncorrect=Eticheta fișierului este greșită
VerificationKeyNotFound=Fișierul de semnătură „%1” folosește o cheie necunoscută
VerificationSignatureDoesntExist=Fișierul de semnătură „%1” nu există
VerificationSignatureInvalid=Fișierul de semnătură „%1” nu este valid

[Dirs]
Name: "{app}"; Permissions: users-modify
Name: "{app}\arhive"; Flags: uninsneveruninstall
Name: "{app}\backups"; Flags: uninsneveruninstall

[Files]
Source: "build\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "arhiva.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\scripts\windows\porneste.bat"; WorkingDir: "{app}"; IconFilename: "{app}\arhiva.ico"; Comment: "Pornește Arhiva Notarială și o deschide în browser"
Name: "{autoprograms}\{#AppName}\{#AppName}"; Filename: "{app}\scripts\windows\porneste.bat"; WorkingDir: "{app}"; IconFilename: "{app}\arhiva.ico"; Comment: "Pornește Arhiva Notarială și o deschide în browser"
Name: "{autoprograms}\{#AppName}\Copie de siguranță"; Filename: "{app}\scripts\windows\backup.bat"; WorkingDir: "{app}"
Name: "{autoprograms}\{#AppName}\Oprește Arhiva Notarială"; Filename: "{app}\scripts\windows\opreste.bat"; WorkingDir: "{app}"
Name: "{autoprograms}\{#AppName}\Folderul cu spețe"; Filename: "{app}\arhive"
Name: "{autoprograms}\{#AppName}\Ghid de utilizare"; Filename: "{#RepoUrl}/blob/master/docs/GHID-UTILIZARE.md"
Name: "{autoprograms}\{#AppName}\Dezinstalare"; Filename: "{uninstallexe}"

[Run]
Filename: "{cmd}"; Parameters: "/c ""{app}\scripts\windows\porneste.bat"""; WorkingDir: "{app}"; Description: "Pornește Arhiva Notarială acum"; Flags: postinstall nowait skipifsilent runasoriginaluser; Check: not DockerJustInstalled

[UninstallRun]
; Stops the app; the data volume, the spețe and the backups are kept.
Filename: "{cmd}"; Parameters: "/c docker compose down"; WorkingDir: "{app}"; Flags: runhidden waituntilterminated; RunOnceId: "OpresteAplicatia"

[Code]
var
  DownloadPage: TDownloadWizardPage;
  DockerJustInstalledFlag: Boolean;

function SkipDocker: Boolean;
begin
  Result := ExpandConstant('{param:NODOCKER|0}') = '1';
end;

function DockerInstalled: Boolean;
begin
  Result := FileExists(ExpandConstant('{commonpf64}\Docker\Docker\Docker Desktop.exe'));
end;

function NeedDocker: Boolean;
begin
  Result := (not SkipDocker) and (not DockerInstalled);
end;

function DockerJustInstalled: Boolean;
begin
  Result := DockerJustInstalledFlag;
end;

function NeedRestart: Boolean;
begin
  Result := DockerJustInstalledFlag;
end;

procedure InitializeWizard;
begin
  DownloadPage := CreateDownloadPage('Se descarcă Docker Desktop',
    'Docker Desktop este programul gratuit în care rulează Arhiva Notarială (aproximativ 600 MB).', nil);
end;

function UpdateReadyMemo(Space, NewLine, MemoUserInfoInfo, MemoDirInfo, MemoTypeInfo,
  MemoComponentsInfo, MemoGroupInfo, MemoTasksInfo: String): String;
begin
  Result := MemoDirInfo;
  if NeedDocker then
    Result := Result + NewLine + NewLine +
      'Se descarcă și se instalează și Docker Desktop (aproximativ 600 MB). La final, calculatorul trebuie repornit.';
  Result := Result + NewLine + NewLine +
    'La prima pornire, Arhiva Notarială descarcă aplicația și modelul de limbaj (aproximativ 7 GB).';
end;

function NextButtonClick(CurPageID: Integer): Boolean;
begin
  Result := True;
  if (CurPageID = wpReady) and NeedDocker then
  begin
    DownloadPage.Clear;
    DownloadPage.Add('{#DockerUrl}', 'DockerDesktopInstaller.exe', '');
    DownloadPage.Show;
    try
      try
        DownloadPage.Download;
      except
        if not DownloadPage.AbortedByUser then
          SuppressibleMsgBox('Docker Desktop nu a putut fi descărcat: ' + GetExceptionMessage + #13#10#13#10 +
            'Verificați conexiunea la internet și încercați din nou.', mbCriticalError, MB_OK, IDOK);
        Result := False;
      end;
    finally
      DownloadPage.Hide;
    end;
  end;
end;

{ Runs a command line through cmd.exe in the app folder and returns its exit code (-1 if it could not run). }
function RunInApp(const CommandLine: String; Show: Integer): Integer;
var
  Code: Integer;
begin
  if Exec(ExpandConstant('{cmd}'), '/c "' + CommandLine + '"', ExpandConstant('{app}'), Show,
    ewWaitUntilTerminated, Code) then
    Result := Code
  else
    Result := -1;
end;

{ Before an update: a backup with the installed version's own script. }
function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Ask: Boolean;
begin
  Result := '';
  if SkipDocker or not FileExists(ExpandConstant('{app}\docker-compose.yml')) then
    Exit;
  Ask := False;
  if RunInApp('docker info >nul 2>&1', SW_HIDE) <> 0 then
    Ask := True
  else if RunInApp('docker compose ps -a --services 2>nul | findstr /x app >nul', SW_HIDE) = 0 then
    { FARA_PORNIRE_DOCKER: the installer runs as administrator and must not start Docker Desktop. }
    Ask := RunInApp('set FARA_PAUZA=1&& set FARA_PORNIRE_DOCKER=1&& call "' +
      ExpandConstant('{app}\scripts\windows\backup.bat') + '"', SW_SHOW) <> 0;
  if Ask then
    if SuppressibleMsgBox('Nu s-a putut face o copie de siguranță înainte de actualizare (de obicei pentru că Docker Desktop nu rulează).' + #13#10#13#10 + 'Spețele din folderul arhivei nu sunt atinse de actualizare. Continuați fără copie de siguranță?',
      mbConfirmation, MB_YESNO, IDYES) = IDNO then
      Result := 'Actualizarea a fost oprită. Porniți Docker Desktop, așteptați „Engine running” și rulați din nou programul de instalare.';
end;

procedure InstallDocker;
var
  Code: Integer;
begin
  WizardForm.StatusLabel.Caption := 'Se instalează Docker Desktop. Durează câteva minute...';
  WizardForm.ProgressGauge.Style := npbstMarquee;
  try
    if Exec(ExpandConstant('{tmp}\DockerDesktopInstaller.exe'), 'install --quiet --accept-license --backend=wsl-2',
      '', SW_HIDE, ewWaitUntilTerminated, Code) and ((Code = 0) or (Code = 3010)) then
      DockerJustInstalledFlag := True
    else
      SuppressibleMsgBox('Docker Desktop nu a putut fi instalat (cod ' + IntToStr(Code) + ').' + #13#10#13#10 +
        'Arhiva Notarială se instalează în continuare. Instalați Docker Desktop de la ' +
        'https://www.docker.com/products/docker-desktop/, reporniți calculatorul, apoi porniți ' +
        'Arhiva Notarială din scurtătura de pe Desktop.', mbError, MB_OK, IDOK);
  finally
    WizardForm.ProgressGauge.Style := npbstNormal;
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep = ssInstall) and NeedDocker then
    InstallDocker;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if (CurUninstallStep = usPostUninstall) and DirExists(ExpandConstant('{app}\arhive')) then
    SuppressibleMsgBox('Arhiva Notarială a fost dezinstalată.' + #13#10#13#10 +
      'Spețele au rămas în folderul ' + ExpandConstant('{app}\arhive') + ', iar copiile de siguranță în ' +
      ExpandConstant('{app}\backups') + '. Ștergeți aceste foldere doar dacă nu mai aveți nevoie de ele.',
      mbInformation, MB_OK, IDOK);
end;
