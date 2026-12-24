@echo off
setlocal
cd /d "%~dp0\.."
if not exist ".venv\Scripts\python.exe" (
  echo Run scripts\bootstrap.bat first.
  exit /b 1
)
if not exist "frontend\node_modules" (
  echo Run scripts\bootstrap.bat first.
  exit /b 1
)
set "VITE_API_URL=http://127.0.0.1:8000"
start "TELUGUVOICE-X API" cmd /k ".venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload"
start "TELUGUVOICE-X Dashboard" cmd /k "npm --prefix frontend run dev"
echo API: http://127.0.0.1:8000/docs
echo Dashboard: http://127.0.0.1:5173
endlocal
