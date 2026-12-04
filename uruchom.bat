@echo off
chcp 65001 >nul
setlocal EnableExtensions
cd /d "%~dp0"
title YT MP3 Downloader (by MatiMajefffa) - uruchamianie

set "WG=winget install -e --silent --accept-package-agreements --accept-source-agreements"

rem ============================================================
rem  1. Programy systemowe: Python, FFmpeg, Deno (przez winget)
rem ============================================================
call :has_python || (
    echo [1/3] Brak Pythona - instaluje automatycznie, to moze potrwac kilka minut...
    call :need_winget || goto :fail
    %WG% --id Python.Python.3.12 --scope user
    call :refresh_path
    call :has_python || (
        echo [BLAD] Python zainstalowany, ale system jeszcze go nie widzi.
        echo        Uruchom komputer ponownie i kliknij uruchom.bat jeszcze raz.
        goto :fail
    )
)

where ffmpeg >nul 2>nul || (
    echo [2/3] Brak FFmpeg - instaluje automatycznie...
    call :need_winget || goto :fail
    %WG% --id Gyan.FFmpeg
    call :refresh_path
)

where deno >nul 2>nul || (
    echo [3/3] Brak Deno - instaluje automatycznie...
    call :need_winget || goto :fail
    %WG% --id DenoLand.Deno
    call :refresh_path
)

rem ============================================================
rem  2. Srodowisko Pythona i biblioteki (yt-dlp)
rem ============================================================
if not exist ".venv\Scripts\python.exe" (
    echo Przygotowuje srodowisko aplikacji ^(tylko przy pierwszym uruchomieniu^)...
    python -m venv .venv || (echo [BLAD] Nie udalo sie utworzyc srodowiska. & goto :fail)
)

echo Sprawdzam i aktualizuje biblioteki...
".venv\Scripts\python.exe" -m pip install -q --disable-pip-version-check --upgrade -r requirements.txt
if errorlevel 1 (
    echo [BLAD] Nie udalo sie pobrac bibliotek. Sprawdz polaczenie z internetem.
    goto :fail
)

rem ============================================================
rem  3. Start aplikacji
rem ============================================================
start "" ".venv\Scripts\pythonw.exe" main.py
exit /b 0


rem ------------------------------------------------------------ funkcje
:has_python
rem "where python" nie wystarczy - Windows ma falszywy python.exe otwierajacy Sklep
python -c "import sys, tkinter; sys.exit(0 if sys.version_info >= (3, 10) else 1)" >nul 2>nul
exit /b %errorlevel%

:need_winget
where winget >nul 2>nul && exit /b 0
echo [BLAD] Brak programu winget ^(Instalator aplikacji^).
echo        Zaktualizuj "Instalator aplikacji" ze Sklepu Microsoft
echo        albo zainstaluj recznie: Python ^(python.org^), FFmpeg ^(ffmpeg.org^), Deno ^(deno.com^).
exit /b 1

:refresh_path
rem wczytuje aktualny PATH z rejestru, zeby nowo zainstalowane programy byly widoczne od razu
for /f "usebackq delims=" %%P in (`powershell -NoProfile -Command "[Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User')"`) do set "PATH=%%P"
exit /b 0

:fail
echo.
pause
exit /b 1
