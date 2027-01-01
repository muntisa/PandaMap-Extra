# PandaMap-Extra ver. 1 — single-file Windows EXE

`PandaMap-Extra-v1.exe` (≈114 MB) is a self-contained PyInstaller one-file
build of the web app in `pandamap_extra_app/`. It bundles everything inside
the single EXE: the web server, the PandaMap package and its dependencies
(NumPy, Matplotlib, BioPython, …), the `Extra/` scripts
(`sequence_track_compare.py`, `summarize_interpretation.py`,
`render_interactions.py`) and headless PyMOL. **No Python installation, no
`.venv`, and no project folder are needed to run it** — copy the EXE alone
anywhere and double-click it; it opens http://127.0.0.1:8765 in the browser
(`--no-browser` or a port number as the first argument changes that).

## How it works without external tools

The EXE re-invokes itself in hidden internal modes so every calculation
step — which the app normally runs as subprocesses — stays inside the
bundle:

| Invocation | Purpose |
|---|---|
| `--pm-cli …` | PandaMap CLI (`pandamap.cli:main`) |
| `--pm-run <script.py> …` | Bundled `Extra/` scripts |
| `--pm-merge <receptor> <ligand> <pose> <out.pdb>` | Merge comparison complex |
| `--pm-browse <folder\|file> <initial>` | Native Windows (Tkinter) picker |
| `-cq <scene.pml>` | Headless PyMOL rendering (invoked by `render_interactions.py --pymol <this EXE>`) |

Because it is a one-file build, the bundle is extracted to a temporary
folder on each launch (first start takes a few seconds). The web-app UI,
inputs and outputs are identical to `pandamap_extra_app/`; results are
written to the working folder you choose in the page.

## Rebuilding

From the project root, with the project `.venv` (PyInstaller is installed
there):

```powershell
.\PandaMapExtraApp_EXE\build_exe.bat
```

`app.py` in this folder is the frozen-aware source (the original in
`pandamap_extra_app/app.py` remains the non-frozen web app). If the web app
changes, copy it over and re-apply the frozen support, or just rebuild from
the updated copy here.
