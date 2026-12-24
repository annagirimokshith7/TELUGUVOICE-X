@echo off
setlocal
cd /d "%~dp0\.."
call "%~dp0bootstrap.bat" --update %*
set "result=%errorlevel%"
endlocal & exit /b %result%
