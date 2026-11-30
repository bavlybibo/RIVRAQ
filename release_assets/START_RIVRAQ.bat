@echo off
setlocal EnableExtensions
title RIVRAQ - Scientific Evidence Continuum v0.19
cd /d "%~dp0"
echo.
echo   RIVRAQ / EVIDENCE SURVIVES THE DISCONNECT
echo   ------------------------------------------
echo   Local server. OS-selected free port. Offline-ready demo.
echo.
if exist ".rivraq-venv\Scripts\python.exe" goto check_deps
echo [1/3] Creating a private Python environment...
where py >nul 2>nul
if not errorlevel 1 (
    py -3 -m venv ".rivraq-venv"
) else (
    where python >nul 2>nul
    if errorlevel 1 goto no_python
    python -m venv ".rivraq-venv"
)
if errorlevel 1 goto failed
:check_deps
echo [2/3] Checking dependencies...
".rivraq-venv\Scripts\python.exe" -c "import fastapi, uvicorn, cryptography, geographiclib" >nul 2>nul
if not errorlevel 1 goto launch
".rivraq-venv\Scripts\python.exe" -m pip install -r "rivraq\requirements.txt"
if errorlevel 1 goto failed
:launch
echo [3/3] Starting and opening RIVRAQ...
".rivraq-venv\Scripts\python.exe" -m rivraq.launcher
if errorlevel 1 goto failed
exit /b 0
:no_python
echo Install Python 3.10+ from https://www.python.org/downloads/
echo Add Python to PATH, then retry.
pause
exit /b 1
:failed
echo Setup or server failed. Read the error above. Internet is needed for the first dependency install.
pause
exit /b 1
