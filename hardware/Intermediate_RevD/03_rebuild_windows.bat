@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (echo Run 01_setup_windows.bat first.& pause & exit /b 1)
echo This regenerates original STEP, PDF, DXF, PNG, GLB and geometry_check.json.
choice /C YN /M "Continue"
if errorlevel 2 exit /b 0
if not exist drawings mkdir drawings
if not exist images mkdir images
".venv\Scripts\python.exe" source\build_cad.py || goto fail
".venv\Scripts\python.exe" source\build_drawings.py || goto fail
".venv\Scripts\python.exe" source\render_models.py || goto fail
echo Rebuild complete.
pause
exit /b 0
:fail
echo Rebuild stopped. Check the error above.
pause
exit /b 1
