@echo off
rem ===========================================================================
rem  generate_all_three-letter.bat - generate the complete PandaMap output set
rem  with three-letter residue notation for a docking result with AutoDock Vina /
rem  Smina / GNINA style PDBQT files.
rem
rem  Usage:
rem      generate_all_three-letter.bat [receptor.pdbqt] [ligand_poses.pdbqt] [comparison_ligand.pdbqt]
rem
rem  With no arguments it runs inside the "example" folder using VDR.pdbqt as the
rem  receptor, L1.pdbqt as the main ligand and L2.pdbqt as the comparison ligand,
rem  and writes every output into that folder.  With arguments it works on the
rem  files you pass instead.  The optional third argument is a SECOND docking
rem  result (e.g. the natural ligand redocked) against the same receptor; its
rem  pose COMPARE_POSE is merged with the receptor and compared with pose 1 of
rem  the main ligand in step 5.  Omit it to skip the difference maps.
rem  All outputs are written to the folders listed below (relative to the
rem  current working directory, i.e. the example folder in the no-argument run).
rem
rem  Edit NOTATION / JOURNAL below to change the residue label style and the
rem  journal preset used by the publication plate.
rem ===========================================================================
setlocal EnableExtensions

set "PY=%~dp0.venv\Scripts\python.exe"
set "PANDAMAP=%~dp0.venv\Scripts\pandamap.exe"
set "NOTATION=three-letter"
set "JOURNAL=nature"
set "COMPARE_POSE=1"

rem  No arguments: run in the example folder (VDR + L1, comparison L2) so both
rem  the inputs and all generated outputs live there.
set "EXAMPLE=%~dp0example"
if not "%~1"=="" goto :have_args
if not exist "%EXAMPLE%" (
    echo ERROR: example folder not found: "%EXAMPLE%"
    exit /b 1
)
cd /d "%EXAMPLE%"
:have_args

set "RECEPTOR=%~1"
if "%RECEPTOR%"=="" set "RECEPTOR=VDR.pdbqt"
set "LIGAND=%~2"
if "%LIGAND%"=="" set "LIGAND=L1.pdbqt"
set "COMPARE_LIGAND=%~3"
if "%~1"=="" if "%~2"=="" if "%~3"=="" set "COMPARE_LIGAND=L2.pdbqt"
rem The comparison complex keeps the original PDBQT base name, e.g.
rem natural_ligand_docking.pdbqt -> natural_ligand_docking.pdb
set "COMPARE_PDB="
if not "%COMPARE_LIGAND%"=="" for %%F in ("%COMPARE_LIGAND%") do set "COMPARE_PDB=%%~nF.pdb"

if not exist "%PY%" (
    echo ERROR: local virtual environment not found: "%PY%"
    echo Create it with: python -m venv .venv
    echo Then install PandaMap with: .venv\Scripts\python.exe -m pip install ".\PandaMap[full]"
    exit /b 1
)
if not exist "%RECEPTOR%" (
    echo ERROR: receptor file not found: "%RECEPTOR%"
    exit /b 1
)
if not exist "%LIGAND%" (
    echo ERROR: ligand file not found: "%LIGAND%"
    exit /b 1
)

rem ---------------------------------------------------------------------------
rem  Remove the previous run's output folders so every file (and the automated
rem  interpretation summary at the end) describes only this receptor/ligand set.
rem ---------------------------------------------------------------------------
for %%D in (
    pandamap_threeletter pandamap_threeletter_extra pandamap_threeletter_section_atlas
    pandamap_threeletter_difference pandamap_threeletter_3d pandamap_threeletter_cinema
    pandamap_threeletter_campaign pandamap_threeletter_biophys pandamap_threeletter_energy
    pandamap_threeletter_medchem pandamap_threeletter_movies pandamap_threeletter_publication
    pandamap_threeletter_exports pandamap_threeletter_styles
) do if exist "%%D" rd /s /q "%%D"
if exist pandamap_interpretation_summary.txt del pandamap_interpretation_summary.txt
if exist pandamap_pose_list.txt del pandamap_pose_list.txt

set "FAILED=0"
echo Receptor : %RECEPTOR%
echo Ligand   : %LIGAND%
if not "%COMPARE_LIGAND%"=="" echo Compare  : %COMPARE_LIGAND% (pose %COMPARE_POSE%)
echo Notation : %NOTATION%
echo Journal  : %JOURNAL%

echo.
echo [1/14] Pose list and scores
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --list-ligands > pandamap_pose_list.txt 2>&1 || set /a FAILED+=1

echo.
echo [2/14] Base diagrams, report, CSV/JSON and five-panel figure
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --outdir pandamap_threeletter --report --score --csv --json --plots || set /a FAILED+=1

echo.
echo [3/14] Pharmacophore / contour / chord / matrix / sequence / flow / geometry / hydration
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --diagrams pharmacophore contour chord matrix sequence flow geometry hydration --outdir pandamap_threeletter_extra || set /a FAILED+=1

echo.
echo [4/14] Tomographic pocket section and orthographic atlas
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --diagrams section atlas --outdir pandamap_threeletter_section_atlas || set /a FAILED+=1

echo.
echo [5/14] Difference map: main ligand pose 1 vs comparison ligand pose %COMPARE_POSE%
rem Remove stale comparison complexes and difference plots from earlier runs
rem (old fixed names compare_pose2 / compare_ligand_pose) so the folder only
rem shows results for the current comparison ligand.
if exist "compare_pose2.pdb" del "compare_pose2.pdb"
if exist "compare_ligand_pose.pdb" del "compare_ligand_pose.pdb"
if exist "pandamap_threeletter_difference\*_vs_compare_*" del "pandamap_threeletter_difference\*_vs_compare_*"
if defined COMPARE_PDB if exist "%COMPARE_PDB%" del "%COMPARE_PDB%"
if "%COMPARE_LIGAND%"=="" (
    echo    Skipped: no comparison docking file was supplied as the third argument.
) else if not exist "%COMPARE_LIGAND%" (
    echo    Skipped: comparison file not found: "%COMPARE_LIGAND%"
) else (
    "%PY%" -c "import sys; from pandamap.structure_io import merge_protein_ligand; merge_protein_ligand(sys.argv[1], sys.argv[2], pose=int(sys.argv[3]), output_pdb=sys.argv[4])" "%RECEPTOR%" "%COMPARE_LIGAND%" "%COMPARE_POSE%" "%COMPARE_PDB%"
    if exist "%COMPARE_PDB%" (
        "%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --compare "%COMPARE_PDB%" --diagrams none --diff-energy --outdir pandamap_threeletter_difference || set /a FAILED+=1
    ) else (
        echo    Skipped: could not build the comparison complex.
    )
)

echo.
echo [6/14] Interactive 3D viewer (3Dmol.js, self-contained) and Three.js cinema viewer
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --3d --3d-offline --outdir pandamap_threeletter_3d || set /a FAILED+=1
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --cinema --outdir pandamap_threeletter_cinema || set /a FAILED+=1

echo.
echo [7/14] Docking campaign: all poses + campaign SAR landscape
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --all-poses --residue-notation %NOTATION% --outdir pandamap_threeletter_campaign || set /a FAILED+=1

echo.
echo [8/14] Biophysics: electrostatic complementarity, escape tunnel, secondary-structure wiring
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --diagrams esp tunnel wiring --outdir pandamap_threeletter_biophys || set /a FAILED+=1

echo.
echo [9/14] Energy decomposition, LIGSITE lattice and SAR spectrum
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --diagrams energy lattice spectrum --outdir pandamap_threeletter_energy || set /a FAILED+=1

echo.
echo [10/14] Growth vectors, torsion strain, selectivity and Mollweide pocket
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --diagrams growth strain selectivity mollweide --outdir pandamap_threeletter_medchem || set /a FAILED+=1

echo.
echo [11/14] Stratigraphy / peel-back dome / X-ray tomography plates and looping GIF movies
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --diagrams strata peel xray --strata-movie --peel-movie --xray-movie --outdir pandamap_threeletter_movies || set /a FAILED+=1

echo.
echo [12/14] Publication plate (PNG + SVG) and manuscript caption
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --pub-figure --journal %JOURNAL% --outdir pandamap_threeletter_publication || set /a FAILED+=1
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --pub-figure "pandamap_threeletter_publication\publication_plate.svg" --journal %JOURNAL% --outdir pandamap_threeletter_publication || set /a FAILED+=1

echo.
echo [13/14] Validation report and extra exports (network / Vega / Plotly / TikZ / ChimeraX / PyMOL)
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --diagrams none --report --export network vega plotly tikz chimerax pymol --outdir pandamap_threeletter_exports || set /a FAILED+=1

echo.
echo [14/14] Style / QC variant of the modern diagram
"%PANDAMAP%" --protein "%RECEPTOR%" --ligand "%LIGAND%" --pose 1 --residue-notation %NOTATION% --diagrams modern --color-scheme dark --pocket-contour --show-nearby --strict-hbond-geometry --outdir pandamap_threeletter_styles || set /a FAILED+=1

echo.
echo Final: automated interpretation summaries
rem Pass the three-letter folders explicitly: summarize_interpretation.py
rem defaults to pandamap_oneletter* when called without arguments.
"%PY%" "%~dp0Extra\summarize_interpretation.py" pandamap_threeletter pandamap_threeletter_extra pandamap_threeletter_section_atlas pandamap_threeletter_difference pandamap_threeletter_3d pandamap_threeletter_cinema pandamap_threeletter_campaign pandamap_threeletter_biophys pandamap_threeletter_energy pandamap_threeletter_medchem pandamap_threeletter_movies pandamap_threeletter_publication pandamap_threeletter_exports pandamap_threeletter_styles || set /a FAILED+=1

echo.
if "%FAILED%"=="0" (
    echo ==========================================================
    echo  All PandaMap outputs generated successfully.
) else (
    echo ==========================================================
    echo  Finished with %FAILED% failed commands - check the messages above.
)
echo  Pose list : pandamap_pose_list.txt
echo  Summaries : pandamap_interpretation_summary.txt
echo  Outputs   : pandamap_threeletter* folders
echo ==========================================================
endlocal
