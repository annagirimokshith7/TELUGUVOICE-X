@echo off
setlocal
cd /d "%~dp0\.."
python --version >nul 2>&1
if errorlevel 1 (
  echo Python is required. Install Python 3.11 or newer.
  exit /b 1
)
node --version >nul 2>&1
if errorlevel 1 (
  echo Node.js is required. Install Node.js 22.22.2 or newer.
  exit /b 1
)
python scripts/bootstrap.py %*
set "result=%errorlevel%"
endlocal & exit /b %result%
