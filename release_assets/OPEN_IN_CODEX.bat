@echo off
setlocal
set "RIVRAQ_CODEX_FOLDER=%~dp0rivraq"
if not exist "%RIVRAQ_CODEX_FOLDER%\AGENTS.md" (
  echo RIVRAQ project not found. Extract the complete ZIP first.
  pause
  exit /b 2
)
where codex >nul 2>nul
if errorlevel 1 (
  echo Codex CLI is not installed. Open the rivraq folder using the Codex app or IDE extension.
  pause
  exit /b 127
)
cd /d "%RIVRAQ_CODEX_FOLDER%"
codex
if errorlevel 1 pause
