# PandaMap-Extra ver. 1 — Docking interaction visualization (web app)

A minimal local web UI over the existing PandaMap-Extra command-line workflow.
It does not modify any project file; it only runs the existing commands with
the project `.venv` interpreter.

## Run

```powershell
.\pandamap_extra_app\run_app.bat
```

or directly:

```powershell
.\.venv\Scripts\python.exe pandamap_extra_app\app.py
```

Then open <http://127.0.0.1:8765> (a browser window opens automatically;
use `--no-browser` or pass a port number to change that).
The app uses only the Python standard library — no extra packages to install.

## Inputs

- **Working folder** — folder containing the input PDBQT files; all outputs
  are generated there.
- **Receptor** — one PDBQT file.
- **Ligands 1–3** — PDBQT files; ligand 1 is required, 2 and 3 are optional.
- **Amino-acid notation** — one-letter or three-letter.

When a working folder is selected, its PDBQT files populate the receptor
and ligand dropdown lists — with no file preselected; you choose each one
from the list (or with “Browse…”, a native Windows dialog on this machine).

## What it runs (pose 1)

1. All 14 groups of `generate_all.bat` / `generate_all_three-letter.bat`,
   according to the chosen notation. With ≥ 2 ligands, ligand 2 is the
   comparison ligand for the difference map (merged complex + ΔΔE), exactly
   as in the BAT files; with 1 ligand that step is skipped.
2. `Extra/summarize_interpretation.py` (already the final BAT step).
3. `Extra/sequence_track_compare.py` when ≥ 2 ligands are given.
4. `Extra/render_interactions.py` on the exported PyMOL scene
   (`--oneletter` only for one-letter notation), writing to
   `Render_Interactions/` in the working folder.

While running, the page shows a progress bar, the list of commands with
their status, the currently running command, and a live log. When it
finishes it simply says so — check the working folder for the outputs.
Only one run at a time is allowed.

## Future EXE packaging (not done yet)

`app.py` is a single stdlib-only file, so it can be frozen later with
PyInstaller, e.g. `pyinstaller --onefile pandamap_extra_app\app.py`.
The frozen app would still need the project `.venv` (PandaMap CLI, PyMOL
and the `Extra/` scripts) next to it, because those are invoked as
subprocesses from the project root (one level above `app.py`).
