@echo off
rem Inlocuieste arhiva curenta cu o copie de siguranta din folderul backups.
rem Arhiva curenta este salvata mai intai automat in backups.
title Arhiva Notariala - restaurare
call "%~dp0_comun.bat" :setari
call "%~dp0_comun.bat" :verifica_docker || goto esec

if not exist "backups\*.tar.gz" (
  echo Nu exista copii de siguranta in folderul backups.
  echo Copiati acolo fisierul .tar.gz de restaurat si rulati din nou acest script.
  goto esec
)

echo Copii de siguranta disponibile in folderul backups:
echo.
dir /b /o-d "backups\*.tar.gz"
echo.
set "NUME="
set /p "NUME=Scrieti (sau copiati) numele copiei de restaurat: "
if not defined NUME goto anulat
if not exist "backups\%NUME%" (
  echo Fisierul backups\%NUME% nu exista.
  goto esec
)

echo.
echo ATENTIE: arhiva curenta va fi inlocuita cu %NUME%.
echo (Inainte de asta se face automat o copie de siguranta a arhivei curente.)
set "CONFIRMARE="
set /p "CONFIRMARE=Scrieti DA pentru a continua: "
if not "%CONFIRMARE%"=="DA" goto anulat

set "FARA_PAUZA=1"
call "%~dp0backup.bat" || goto esec
call "%~dp0_comun.bat" :setari

echo Se opreste aplicatia...
docker compose stop app >nul
echo Se restaureaza %NUME% ...
docker compose run --rm --no-deps -T --user 0 -v "%CD%\backups:/restaurare:ro" --entrypoint sh app -c "set -e; tar -tzf \"/restaurare/$1\" >/tmp/continut; find /app/data /arhive/local -mindepth 1 -delete; if grep -q '^app/data/' /tmp/continut; then tar -xzf \"/restaurare/$1\" -C /; else tar -xzf \"/restaurare/$1\" -C /app/data; fi; chown -R 1000:1000 /app/data /arhive/local" sh "%NUME%"
set "REZULTAT=%errorlevel%"
docker compose start app >nul
if not "%REZULTAT%"=="0" goto esec

call "%~dp0_comun.bat" :asteapta_aplicatia
echo.
echo Restaurare incheiata.
pause
exit /b 0

:anulat
echo Anulat. Nu s-a schimbat nimic.
pause
exit /b 0

:esec
echo.
echo EROARE: restaurarea nu a reusit. Arhiva curenta a fost salvata in backups inainte.
pause
exit /b 1
