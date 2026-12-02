@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (echo Run 01_setup_windows.bat first.& pause & exit /b 1)
".venv\Scripts\python.exe" source\verify_cad.py
set "RC=%ERRORLEVEL%"
echo Exit code: %RC%
pause
exit /b %RC%
