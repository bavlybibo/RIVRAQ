@echo off
setlocal EnableExtensions
title RIVRAQ - Read-only Judge Preview
cd /d "%~dp0"
where py >nul 2>nul
if not errorlevel 1 (
    py -3 -m rivraq.demo.launcher
) else (
    where python >nul 2>nul
    if errorlevel 1 goto missing
    python -m rivraq.demo.launcher
)
if errorlevel 1 pause
exit /b %errorlevel%
:missing
echo Please install Python 3.10 or newer to run this local preview.
pause
exit /b 1
