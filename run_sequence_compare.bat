@echo off
rem ===========================================================================
rem  run_sequence_compare.bat - compare three docking poses on the VDR
rem  receptor with Extra\sequence_track_compare.py.
rem
rem  Usage:
rem      run_sequence_compare.bat [output_folder]
rem
rem  Runs on example\VDR.pdbqt with example\L1.pdbqt, L2.pdbqt and L3.pdbqt.
rem  A relative output folder is created inside the example folder (where the
rem  input files live); an absolute path is used as is.  With no argument the
rem  output goes to example\sequence_compare_VDR_L1_L2_L3.
rem ===========================================================================
setlocal EnableExtensions

set "PY=%~dp0.venv\Scripts\python.exe"
set "SCRIPT=%~dp0Extra\sequence_track_compare.py"
set "DATA=%~dp0example"
set "OUTDIR=%~1"
if "%OUTDIR%"=="" set "OUTDIR=sequence_compare_VDR_L1_L2_L3"

if not exist "%PY%" (
    echo ERROR: local virtual environment not found: "%PY%"
    exit /b 1
)
if not exist "%SCRIPT%" (
    echo ERROR: sequence comparison script not found: "%SCRIPT%"
    exit /b 1
)
if not exist "%DATA%\VDR.pdbqt" (
    echo ERROR: receptor file not found: "%DATA%\VDR.pdbqt"
    exit /b 1
)
if not exist "%DATA%\L1.pdbqt" (
    echo ERROR: ligand file not found: "%DATA%\L1.pdbqt"
    exit /b 1
)
if not exist "%DATA%\L2.pdbqt" (
    echo ERROR: ligand file not found: "%DATA%\L2.pdbqt"
    exit /b 1
)
if not exist "%DATA%\L3.pdbqt" (
    echo ERROR: ligand file not found: "%DATA%\L3.pdbqt"
    exit /b 1
)

echo Receptor : %DATA%\VDR.pdbqt
echo Ligands  : L1.pdbqt, L2.pdbqt, L3.pdbqt
echo Output   : %OUTDIR%
echo.

pushd "%DATA%"
"%PY%" "%SCRIPT%" L1.pdbqt L2.pdbqt L3.pdbqt --receptor VDR.pdbqt --outdir "%OUTDIR%"
set "RC=%ERRORLEVEL%"
popd

if not "%RC%"=="0" (
    echo.
    echo ERROR: sequence comparison failed with exit code %RC%.
    exit /b %RC%
)
echo.
echo Sequence comparison finished: %OUTDIR%
endlocal
