@echo off
rem Rebuild the single-file PandaMap-Extra v1 EXE from this folder's app.py
rem (frozen-aware copy of pandamap_extra_app\app.py) using the project .venv.
setlocal
set "ROOT=%~dp0.."
set "PY=%ROOT%\.venv\Scripts\python.exe"
if not exist "%PY%" (
    echo ERROR: local virtual environment not found: "%PY%"
    pause
    exit /b 1
)
set "PYTHONUTF8=1"
"%PY%" -m PyInstaller --onefile --clean --noconfirm --name PandaMap-Extra-v1 ^
    --distpath "%~dp0" --workpath "%~dp0build\work" --specpath "%~dp0build" ^
    --add-data "%ROOT%\Extra;Extra" --collect-all pandamap --collect-all pymol ^
    "%~dp0app.py"
echo.
echo Built: %~dp0PandaMap-Extra-v1.exe
endlocal
