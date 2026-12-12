@echo off
rem Instaleaza Arhiva Notariala: construieste aplicatia, descarca modelul local de limbaj,
rem porneste totul si creeaza o scurtatura pe Desktop. Se poate rula din nou oricand.
title Arhiva Notariala - instalare
call "%~dp0_comun.bat" :setari
call "%~dp0_comun.bat" :verifica_docker || goto esec

if not exist ".env" (
  copy ".env.example" ".env" >nul
  echo Am creat fisierul de configurare .env
)

echo.
echo === Se construieste aplicatia (prima data: 10-30 de minute, necesita internet) ===
docker compose up -d --build || goto esec

echo.
echo === Se verifica modelul local de limbaj %MODEL% ===
call "%~dp0_comun.bat" :asteapta_ollama || goto esec
docker compose exec -T ollama ollama list | findstr /b /c:"%MODEL% " >nul
if errorlevel 1 (
  echo Se descarca modelul %MODEL% - aproximativ 3,3 GB, o singura data...
  docker compose exec -T ollama ollama pull %MODEL% || goto esec
) else (
  echo Modelul %MODEL% este deja descarcat.
)

echo.
call "%~dp0_comun.bat" :asteapta_aplicatia || goto esec

rem Scurtatura pe Desktop (si cand Desktopul este mutat in OneDrive).
for /f "usebackq delims=" %%d in (`powershell -NoProfile -Command "[Environment]::GetFolderPath('Desktop')"`) do set "DESKTOP=%%d"
if defined DESKTOP (
  > "%DESKTOP%\Arhiva Notariala.url" (
    echo [InternetShortcut]
    echo URL=%ADRESA%/
  )
  echo Scurtatura "Arhiva Notariala" a fost creata pe Desktop.
)

echo.
echo ==========================================================================
echo  Instalare incheiata. Arhiva Notariala este la %ADRESA%
echo  Aplicatia porneste automat odata cu Docker Desktop.
echo  Ghidul de utilizare: docs\GHID-UTILIZARE.md
echo ==========================================================================
start "" "%ADRESA%/"
pause
exit /b 0

:esec
echo.
echo Instalarea nu s-a incheiat. Cititi mesajul de mai sus si docs\INSTALARE.md,
echo sectiunea "Probleme frecvente".
pause
exit /b 1
