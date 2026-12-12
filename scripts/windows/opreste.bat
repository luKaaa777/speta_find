@echo off
rem Opreste Arhiva Notariala. Datele raman neatinse; porniti din nou cu porneste.bat.
title Arhiva Notariala - oprire
call "%~dp0_comun.bat" :setari
call "%~dp0_comun.bat" :verifica_docker || goto esec
echo Se opreste Arhiva Notariala...
docker compose stop || goto esec
echo Aplicatia este oprita. Pentru a o porni din nou: porneste.bat
pause
exit /b 0

:esec
pause
exit /b 1
