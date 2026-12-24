@echo off
rem ===========================================================================
rem  run_render_interactions.bat - render the PandaMap PyMOL interaction scene
rem  with Extra\render_interactions.py using one-letter residue labels.
rem
rem  Usage:
rem      run_render_interactions.bat
rem
rem  Input : example\pandamap_oneletter_exports\VDR_L1_interactions_pymol.pml
rem  Output: example\Render_Interactions\ (interaction view + plain
rem          target+ligand view, each with its generated *_modified.pml scene)
rem ===========================================================================
setlocal EnableExtensions

set "ROOT=%~dp0"
set "PY=%ROOT%.venv\Scripts\python.exe"
set "SCRIPT=%ROOT%Extra\render_interactions.py"
set "PML=%ROOT%example\pandamap_oneletter_exports\VDR_L1_interactions_pymol.pml"
set "OUTDIR=%ROOT%example\Render_Interactions"

if not exist "%PY%" (
    echo ERROR: local virtual environment not found: "%PY%"
    exit /b 1
)
if not exist "%SCRIPT%" (
    echo ERROR: renderer script not found: "%SCRIPT%"
    exit /b 1
)
if not exist "%PML%" (
    echo ERROR: PyMOL scene not found: "%PML%"
    echo Run generate_all.bat first to create the exports.
    exit /b 1
)

echo Scene   : %PML%
echo Output  : %OUTDIR%
echo Notation: one-letter
echo.

"%PY%" "%SCRIPT%" --pml "%PML%" --oneletter ^
    --out "%OUTDIR%\VDR_L1_interactions_pymol_zoomout.png" ^
    --plain-out "%OUTDIR%\VDR_L1_interactions_pymol_plain.png"
set "RC=%ERRORLEVEL%"

if not "%RC%"=="0" (
    echo.
    echo ERROR: PyMOL rendering failed with exit code %RC%.
    exit /b %RC%
)
echo.
echo Rendered images in: %OUTDIR%
endlocal
