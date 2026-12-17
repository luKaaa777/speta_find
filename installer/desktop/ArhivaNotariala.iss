; Arhiva Notarială: the desktop program's installer (Inno Setup 6.4 or newer). No Docker.
; Built by .github/workflows/release.yml, from the repository root:
;   pyinstaller --noconfirm installer/desktop/ArhivaNotariala.spec   (-> dist\ArhivaNotariala)
;   the Tesseract program and its language data in installer\desktop\tesseract
;   iscc /DAppVersion=X.Y.Z[-rc.N] /DFileVersion=X.Y.Z installer\desktop\ArhivaNotariala.iss
;
; Installs for the current Windows user only, in %LOCALAPPDATA%\Programs\ArhivaNotariala: no
; administrator prompt, which also lets the program install its own updates silently. What the
; program keeps (index copy, settings, models, an optional .env) is in %LOCALAPPDATA%\ArhivaNotariala
; and the spețe are in the archive folder: installing, updating and uninstalling never touch either.
;
; Also, when needed: Microsoft Edge WebView2 (the window), Ollama (the local language model), and
; removing the older Docker version of the app (its spețe, backups and .env stay where they are).
; /PORNESTE=1 starts the program when done (used by automatic updates).
; /FARAEXTRA=1 skips the downloads and the Docker version (used by the release workflow's test).

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#ifndef FileVersion
  #define FileVersion AppVersion
#endif
#define AppName "Arhiva Notarială"
#define AppExe "ArhivaNotariala.exe"
#define RepoUrl "https://github.com/luKaaa777/speta_find"
#define OllamaUrl "https://ollama.com/download/OllamaSetup.exe"
#define WebView2Url "https://go.microsoft.com/fwlink/p/?LinkId=2124703"

[Setup]
AppId={{9E3F6A2B-41C8-4D7E-B5A0-7C2D18E4F963}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=luKaaa777
AppPublisherURL={#RepoUrl}
AppSupportURL={#RepoUrl}/blob/master/docs/DESCARCARE.md
VersionInfoVersion={#FileVersion}
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\ArhivaNotariala
DisableDirPage=yes
DisableProgramGroupPage=yes
ArchitecturesAllowed=x64os
ArchitecturesInstallIn64BitMode=x64os
MinVersion=10.0.17763
LicenseFile=..\LICENSE.txt
OutputDir=Output
OutputBaseFilename=ArhivaNotariala-Setup
SetupIconFile=..\arhiva.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppName}
WizardStyle=modern
Compression=lzma2/max
SolidCompression=yes
; The search model (1,1 GB) and the language model (about 3 GB) are downloaded at the first start.
ExtraDiskSpaceRequired=6442450944
CloseApplications=force
RestartApplications=no
SetupLogging=yes

[Languages]
Name: "ro"; MessagesFile: "..\Romanian.isl"

[Messages]
WelcomeLabel2=Programul instalează [name] pe acest calculator, pentru utilizatorul Windows curent.%n%nCalculatorul trebuie să fie conectat la internet: la prima pornire se descarcă modelul de căutare și modelul de limbaj.
FinishedLabel=[name] a fost instalată.%n%nPorniți-o cu scurtătura [name] de pe Desktop. La prima pornire se descarcă modelele (aproximativ 4 GB); căutarea după cuvinte funcționează imediat. Versiunile noi se instalează singure.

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

[Tasks]
Name: "ollama"; Description: "Instalează Ollama, pentru modelul de limbaj local (descărcare de aproximativ 1 GB)"; Check: NeedOllama
Name: "faradocker"; Description: "Dezinstalează versiunea veche, cu Docker (spețele, copiile de siguranță și setările rămân; Windows cere o confirmare)"; Check: DockerVersionPresent

[InstallDelete]
; The previous version's program files, so nothing outdated is left among the new ones.
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "..\..\dist\ArhivaNotariala\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "tesseract\*"; DestDir: "{app}\tesseract"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; Comment: "Arhiva Notarială: căutare în spețe"
Name: "{autoprograms}\{#AppName}"; Filename: "{app}\{#AppExe}"; Comment: "Arhiva Notarială: căutare în spețe"

[Run]
Filename: "{app}\{#AppExe}"; Description: "Pornește Arhiva Notarială acum"; Flags: postinstall nowait skipifsilent
Filename: "{app}\{#AppExe}"; Flags: nowait; Check: StartAfterUpdate

[Code]
function SkipExtras: Boolean;
begin
  Result := ExpandConstant('{param:FARAEXTRA|0}') = '1';
end;

function StartAfterUpdate: Boolean;
begin
  Result := ExpandConstant('{param:PORNESTE|0}') = '1';
end;

function NeedOllama: Boolean;
begin
  Result := (not SkipExtras) and (not StartAfterUpdate) and
    (not FileExists(ExpandConstant('{localappdata}\Programs\Ollama\ollama.exe')));
end;

function DockerVersionPresent: Boolean;
begin
  Result := (not SkipExtras) and FileExists(ExpandConstant('{sd}\ArhivaNotariala\unins000.exe'));
end;

function HasWebView2(Root: Integer; const Key: String): Boolean;
var
  Version: String;
begin
  Result := RegQueryStringValue(Root, Key, 'pv', Version) and (Version <> '') and (Version <> '0.0.0.0');
end;

function NeedWebView2: Boolean;
begin
  Result := (not SkipExtras) and
    (not HasWebView2(HKLM, 'SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}')) and
    (not HasWebView2(HKCU, 'Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}'));
end;

procedure Status(const Text: String);
begin
  WizardForm.StatusLabel.Caption := Text;
  WizardForm.ProgressGauge.Style := npbstMarquee;
end;

{ Downloads Url to the temporary folder and runs it; False when either step fails. }
function DownloadAndRun(const Url, FileName, Params, What: String): Boolean;
var
  Code: Integer;
begin
  Result := False;
  Status('Se descarcă ' + What + '...');
  try
    DownloadTemporaryFile(Url, FileName, '', nil);
  except
    Log('Download failed: ' + GetExceptionMessage);
    Exit;
  end;
  Status('Se instalează ' + What + '...');
  Result := Exec(ExpandConstant('{tmp}\' + FileName), Params, '', SW_HIDE, ewWaitUntilTerminated, Code) and (Code = 0);
  if not Result then
    Log(What + ' installer exit code: ' + IntToStr(Code));
end;

{ The Docker version's open archive, so that the new program opens the same one (read by app/desktop.py). }
procedure SaveDockerArchive;
var
  Dir: String;
  Code: Integer;
begin
  Dir := ExpandConstant('{localappdata}\ArhivaNotariala');
  ForceDirectories(Dir);
  Exec(ExpandConstant('{sys}\curl.exe'), '-s -m 5 -o "' + Dir + '\docker-arhiva.json" http://127.0.0.1:8000/api/archive',
    '', SW_HIDE, ewWaitUntilTerminated, Code);
end;

procedure RemoveDockerVersion;
var
  Code: Integer;
begin
  Status('Se dezinstalează versiunea cu Docker...');
  SaveDockerArchive;
  { That version was installed for all users: Windows asks for an administrator's confirmation. }
  if not ShellExec('runas', ExpandConstant('{sd}\ArhivaNotariala\unins000.exe'), '/SILENT /SUPPRESSMSGBOXES /NORESTART',
    '', SW_SHOW, ewWaitUntilTerminated, Code) then
    SuppressibleMsgBox('Versiunea cu Docker nu a fost dezinstalată. O puteți dezinstala oricând din ' +
      'Setări Windows > Aplicații. Spețele ei se deschid și în programul nou.', mbInformation, MB_OK, IDOK);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if (CurStep = ssInstall) and WizardIsTaskSelected('faradocker') then
    RemoveDockerVersion;
  if CurStep = ssPostInstall then
  begin
    if NeedWebView2 and not DownloadAndRun('{#WebView2Url}', 'MicrosoftEdgeWebview2Setup.exe', '/silent /install', 'Microsoft Edge WebView2') then
      SuppressibleMsgBox('Microsoft Edge WebView2, de care fereastra aplicației are nevoie, nu a putut fi instalat. ' +
        'Instalați-l de la https://developer.microsoft.com/microsoft-edge/webview2/ și porniți din nou aplicația.',
        mbError, MB_OK, IDOK);
    if WizardIsTaskSelected('ollama') and not DownloadAndRun('{#OllamaUrl}', 'OllamaSetup.exe', '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART /SP-', 'Ollama') then
      SuppressibleMsgBox('Ollama nu a putut fi instalat. Aplicația funcționează și fără el (căutare după cuvinte ' +
        'și sens, sau un model online din Setări); Ollama se poate instala oricând de la https://ollama.com.',
        mbInformation, MB_OK, IDOK);
    WizardForm.ProgressGauge.Style := npbstNormal;
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
begin
  if CurUninstallStep = usPostUninstall then
    SuppressibleMsgBox('Arhiva Notarială a fost dezinstalată.' + #13#10#13#10 +
      'Spețele au rămas în folderul arhivei (de obicei Documente\Arhiva Notarială sau pe NAS), iar setările și ' +
      'indexul acestui calculator în ' + ExpandConstant('{localappdata}\ArhivaNotariala') + '. La o nouă instalare ' +
      'sunt folosite din nou.', mbInformation, MB_OK, IDOK);
end;
