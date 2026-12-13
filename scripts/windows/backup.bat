@echo off
rem Face o copie de siguranta in folderul backups: arhivele de pe acest calculator (folderul
rem arhive) si setarile aplicatiei. O arhiva de pe NAS se salveaza pe NAS (vedeti
rem docs\INSTALARE.md). Aplicatia este oprita cateva secunde, ca si copia sa fie completa.
title Arhiva Notariala - copie de siguranta
call "%~dp0_comun.bat" :setari
call "%~dp0_comun.bat" :verifica_docker || goto esec
call "%~dp0_comun.bat" :marca_timp
if not exist "backups" mkdir "backups"
set "FISIER=arhiva-%MARCA%.tar.gz"

echo Se opreste aplicatia pentru copiere...
docker compose stop app >nul
echo Se copiaza arhiva in backups\%FISIER% ...
docker compose run --rm --no-deps -T -v "%CD%\backups:/backups" --entrypoint tar app -czf "/backups/%FISIER%" -C / app/data arhive/local
set "REZULTAT=%errorlevel%"
docker compose start app >nul

if not "%REZULTAT%"=="0" goto esec
echo.
echo Copie de siguranta creata: backups\%FISIER%
echo Pastrati o copie si in afara acestui calculator (disc extern, stocare criptata).
if not defined FARA_PAUZA pause
exit /b 0

:esec
echo.
echo EROARE: copia de siguranta nu a reusit.
if not defined FARA_PAUZA pause
exit /b 1
