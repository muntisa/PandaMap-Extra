@echo off
rem Launch the PandaMap-Extra ver. 1 web app with the project virtual environment.
setlocal
set "ROOT=%~dp0.."
set "PY=%ROOT%\.venv\Scripts\python.exe"
if not exist "%PY%" (
    echo ERROR: local virtual environment not found: "%PY%"
    echo Create it and install PandaMap first - see the project README.
    pause
    exit /b 1
)
set "PYTHONUTF8=1"
set "PANDAMAP_NO_UPDATE_CHECK=1"
"%PY%" "%~dp0app.py" %*
endlocal
