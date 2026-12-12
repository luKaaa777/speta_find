@echo off
rem Porneste Arhiva Notariala si o deschide in browser.
title Arhiva Notariala - pornire
call "%~dp0_comun.bat" :setari
call "%~dp0_comun.bat" :verifica_docker || goto esec
echo Se porneste Arhiva Notariala...
docker compose up -d || goto esec
call "%~dp0_comun.bat" :asteapta_aplicatia || goto esec
start "" "%ADRESA%/"
exit /b 0

:esec
pause
exit /b 1
