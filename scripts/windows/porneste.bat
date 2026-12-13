@echo off
rem Porneste Arhiva Notariala (si Docker Desktop, daca este nevoie) si o deschide in browser.
rem Scurtatura de pe Desktop creata de programul de instalare ruleaza acest script.
title Arhiva Notariala - pornire
call "%~dp0_comun.bat" :setari
call "%~dp0_comun.bat" :verifica_docker || goto esec
echo Se porneste Arhiva Notariala...
rem La prima pornire se descarca aplicatia si modelul de limbaj (cativa GB); dupa aceea,
rem pornirea dureaza cateva secunde.
docker compose up -d || goto esec
call "%~dp0_comun.bat" :asigura_modelul || goto esec
call "%~dp0_comun.bat" :asteapta_aplicatia || goto esec
start "" "%ADRESA%/"
exit /b 0

:esec
echo.
echo Arhiva Notariala nu a pornit. Cititi mesajul de mai sus; ajutor in docs\INSTALARE.md,
echo sectiunea "Probleme frecvente".
pause
exit /b 1
