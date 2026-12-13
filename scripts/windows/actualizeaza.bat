@echo off
rem Actualizeaza Arhiva Notariala la versiunea din acest folder (sau, pentru o copie
rem descarcata cu git, la cea mai noua versiune). Face mai intai o copie de siguranta.
title Arhiva Notariala - actualizare
call "%~dp0_comun.bat" :setari
call "%~dp0_comun.bat" :verifica_docker || goto esec

if exist ".git" (
  where git >nul 2>&1
  if not errorlevel 1 (
    echo Se descarca cea mai noua versiune...
    git pull --ff-only || goto esec
  )
)

docker compose ps --status running --services 2>nul | findstr /x "app" >nul
if not errorlevel 1 (
  echo Copie de siguranta inainte de actualizare...
  set "FARA_PAUZA=1"
  call "%~dp0backup.bat" || goto esec
  call "%~dp0_comun.bat" :setari
)

if exist "Dockerfile" (
  echo Se reconstruieste aplicatia...
  docker compose up -d --build || goto esec
) else (
  rem Instalat cu programul de instalare: imaginea se descarca, nu se construieste.
  echo Se descarca aplicatia...
  docker compose pull || goto esec
  docker compose up -d || goto esec
)
rem Stergem doar imaginile vechi ale acestei aplicatii, nu si pe ale altor programe.
docker image prune -f --filter "label=ro.arhiva-notariala=1" >nul 2>&1
call "%~dp0_comun.bat" :asteapta_aplicatia || goto esec
echo.
echo Actualizare incheiata.
pause
exit /b 0

:esec
echo.
echo Actualizarea nu s-a incheiat. Cititi mesajul de mai sus.
pause
exit /b 1
