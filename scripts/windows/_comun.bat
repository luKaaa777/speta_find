@echo off
rem Functii comune pentru scripturile Arhiva Notariala (Windows). Nu se ruleaza direct.
rem Folosire: call "%~dp0_comun.bat" :eticheta

goto %1

:setari
rem Folderul principal al aplicatiei si adresa la care raspunde.
cd /d "%~dp0..\.."
if not exist "arhive" mkdir "arhive"
if not exist ".env" if exist ".env.example" copy ".env.example" ".env" >nul
set "PORT_APP=8000"
if exist ".env" (
  for /f "tokens=1,* delims==" %%a in ('findstr /b /c:"PORT=" ".env" 2^>nul') do set "PORT_APP=%%b"
)
set "ADRESA=http://127.0.0.1:%PORT_APP%"
if not defined MODEL set "MODEL=gemma3:4b"
exit /b 0

:verifica_docker
rem Imediat dupa instalarea Docker Desktop, PATH-ul acestei sesiuni nu il contine inca.
set "DOCKER_DESKTOP=%ProgramFiles%\Docker\Docker\Docker Desktop.exe"
where docker >nul 2>&1
if errorlevel 1 if exist "%ProgramFiles%\Docker\Docker\resources\bin\docker.exe" set "PATH=%ProgramFiles%\Docker\Docker\resources\bin;%PATH%"
where docker >nul 2>&1
if errorlevel 1 (
  echo.
  echo EROARE: Docker Desktop nu este instalat. Vedeti docs\INSTALARE.md, pasul 1.
  exit /b 1
)
docker info >nul 2>&1
if not errorlevel 1 goto docker_compose
rem Docker Desktop este instalat, dar nu ruleaza: il pornim si asteptam (doar daca nu
rem suntem rulati de programul de instalare, care nu trebuie sa porneasca Docker ca administrator).
if defined FARA_PORNIRE_DOCKER goto docker_oprit
if not exist "%DOCKER_DESKTOP%" goto docker_oprit
echo Se porneste Docker Desktop (poate dura unul-doua minute)...
start "" "%DOCKER_DESKTOP%"
set /a INCERCARI=0
:docker_bucla
timeout /t 3 /nobreak >nul
docker info >nul 2>&1
if not errorlevel 1 goto docker_compose
set /a INCERCARI+=1
if %INCERCARI% lss 100 goto docker_bucla
echo.
echo EROARE: Docker Desktop nu a pornit in 5 minute. Deschideti Docker Desktop din meniul
echo Start si urmati instructiunile din fereastra lui (de exemplu actualizarea WSL), apoi
echo porniti din nou Arhiva Notariala.
exit /b 1
:docker_oprit
echo.
echo EROARE: Docker Desktop nu ruleaza. Porniti Docker Desktop din meniul Start,
echo asteptati pana scrie "Engine running", apoi rulati din nou acest script.
exit /b 1
:docker_compose
docker compose version >nul 2>&1
if errorlevel 1 (
  echo.
  echo EROARE: Docker Compose lipseste. Actualizati Docker Desktop la o versiune recenta.
  exit /b 1
)
exit /b 0

:asteapta_aplicatia
echo Se asteapta pornirea aplicatiei (la prima pornire poate dura un minut)...
set /a INCERCARI=0
:asteapta_bucla
curl -fs -o nul "%ADRESA%/api/health" >nul 2>&1
if not errorlevel 1 (
  echo Aplicatia ruleaza la %ADRESA%
  exit /b 0
)
set /a INCERCARI+=1
if %INCERCARI% geq 150 (
  echo.
  echo EROARE: Aplicatia nu a pornit in 5 minute. Vedeti jurnalul cu: docker compose logs app
  exit /b 1
)
timeout /t 2 /nobreak >nul
goto asteapta_bucla

:asteapta_ollama
set /a INCERCARI=0
:ollama_bucla
docker compose exec -T ollama ollama list >nul 2>&1
if not errorlevel 1 exit /b 0
set /a INCERCARI+=1
if %INCERCARI% geq 60 (
  echo.
  echo EROARE: Serverul de modele ^(Ollama^) nu a pornit. Vedeti: docker compose logs ollama
  exit /b 1
)
timeout /t 2 /nobreak >nul
goto ollama_bucla

:asigura_modelul
rem La prima pornire (de exemplu dupa programul de instalare), descarca modelul local
rem implicit daca Ollama nu are inca niciun model. Numele modelelor contin ":".
call :asteapta_ollama || exit /b 1
docker compose exec -T ollama ollama list | findstr /c:":" >nul
if not errorlevel 1 exit /b 0
echo.
echo Se descarca modelul de limbaj %MODEL% (aproximativ 3,3 GB, o singura data)...
docker compose exec -T ollama ollama pull %MODEL% || exit /b 1
exit /b 0

:marca_timp
for /f "usebackq delims=" %%t in (`powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd_HH-mm"`) do set "MARCA=%%t"
exit /b 0
