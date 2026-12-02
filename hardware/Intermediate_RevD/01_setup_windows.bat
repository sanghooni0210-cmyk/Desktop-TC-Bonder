@echo off
setlocal
cd /d "%~dp0"
py -3.12 -V || goto fail
if not exist ".venv\Scripts\python.exe" py -3.12 -m venv .venv || goto fail
".venv\Scripts\python.exe" -m pip install --upgrade pip || goto fail
".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto fail
".venv\Scripts\python.exe" -c "import cadquery, OCP, ezdxf, reportlab, numpy, vtk, trimesh, PIL; print('Imports OK:', cadquery.__version__)" || goto fail
echo Setup complete.
pause
exit /b 0
:fail
echo Setup failed. Install Python 3.12 x64 and check the error above.
pause
exit /b 1
