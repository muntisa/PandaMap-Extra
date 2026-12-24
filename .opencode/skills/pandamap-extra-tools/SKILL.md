---
name: PandaMap-Extra Tools
description: Run, customize, and troubleshoot the PandaMap-Extra helper scripts in Extra/ — three-ligand sequence-track comparison (sequence_track_compare.py), headless PyMOL interaction rendering (render_interactions.py), and automated interpretation summaries (summarize_interpretation.py)
---

# PandaMap-Extra `Extra/` tools

Reusable instructions for the three standalone helpers in `Extra/`. Use this
whenever a task involves comparing ligands on a shared sequence track, rendering
a PyMOL `.pml` scene, or extracting KEY FINDINGS / VALIDATION summaries.

`README.md` is authoritative for full documentation; the sections
"Three-ligand sequence-track comparison", "Rendering PyMOL interaction scenes"
and "Text report and automated interpretation summary" give the complete flag
tables and example figures. For installing the project or regenerating *every*
README output end-to-end, use the `pandamap-extra` agent instead.

## Ground rules

- Work from the project root on Windows/PowerShell.
- Always use `.\.venv\Scripts\python.exe` (and `.\.venv\Scripts\pymol.exe` via
  auto-detection). Never use the global `python`, `pip` or `pandamap`.
- Install PandaMap **only from the bundled `.\PandaMap` clone**; reinstalling
  from PyPI/upstream undoes the PDBQT reader fix. `requirements.txt` is pinned.
- Use **pose 1** unless the user asks for another pose.
- Set `$env:PYTHONUTF8=1` if `Å`, `π` or `Δ` print as `?`, and
  `$env:PANDAMAP_NO_UPDATE_CHECK=1` to silence the update notice.
- Never delete input files in `example\` or user-created folders. Note that
  `generate_all.bat` *does* delete and rewrite the `example\pandamap_oneletter*`
  output folders before running.

## 1. Three-ligand sequence-track comparison

`Extra/sequence_track_compare.py` imports PandaMap's `HybridProtLigMapper` and
`detect_interactions()` (it does not modify PandaMap), writes one contact CSV per
ligand plus a combined CSV, and draws one shared sequence row with one
interaction row per ligand.

```powershell
.\.venv\Scripts\python.exe Extra\sequence_track_compare.py `
    example\L1.pdbqt example\L2.pdbqt example\L3.pdbqt `
    --receptor example\VDR.pdbqt --outdir example\sequence_compare_VDR_L1_L2_L3
```

Ready-made wrapper: `.\run_sequence_compare.bat [output_folder]` (uses
`example\VDR.pdbqt` and `L1`/`L2`/`L3`; a relative output folder goes inside
`example\`). It checks the venv, script and inputs and returns a non-zero exit
code on failure.

| Flag | Default | Meaning |
|---|---|---|
| `--receptor` | `receptor.pdbqt` | Receptor PDBQT/PDB file |
| `--pose` | `1` | 1-based pose analysed in every ligand file |
| `--outdir` | `sequence_compare_<ligands>` | Output folder |
| `--dpi` | `300` | Figure resolution |
| `--title` | auto | Override figure title |

Outputs: `<ligand>_interactions.csv`, `all_ligands_interactions.csv`,
`sequence_track_comparison.png`. CSVs are UTF-8 with BOM so Excel displays
`π`/`–` correctly. The script resolves duplicate interaction-type colours so
every type is distinct.

## 2. Headless PyMOL interaction rendering

`Extra/render_interactions.py` renders a PandaMap PyMOL scene (for example the
`--export pymol` output) with the pinned headless `pymol-open-source`. It
produces an interaction view (labels + contact dashes) and a plain
target+ligand view, 2000×1500 at 300 dpi by default.

```powershell
.\.venv\Scripts\python.exe Extra\render_interactions.py `
    --pml example\pandamap_oneletter_exports\VDR_L1_interactions_pymol.pml `
    --oneletter `
    --out example\Render_Interactions\VDR_L1_interactions_pymol_zoomout.png `
    --plain-out example\Render_Interactions\VDR_L1_interactions_pymol_plain.png
```

Ready-made wrapper: `.\run_render_interactions.bat` (renders the VDR/L1 export
with `--oneletter` into `example\Render_Interactions\`).

| Flag | Default | Meaning |
|---|---|---|
| `--pml` | `Extra/receptor_ligand1_interactions_pymol.pml` | Input scene |
| `--zoom` | `8` | Zoom-out buffer in Å around the ligand |
| `--out` | `<pml-stem>_zoomout.png` | Interaction-view PNG |
| `--plain-out` | `<pml-stem>_plain.png` | Plain target+ligand PNG |
| `--no-plain` | off | Skip the plain view |
| `--width` / `--height` / `--dpi` | `2000` / `1500` / `300` | Image size and DPI |
| `--oneletter` | off | One-letter residue labels (`P 312`), matching `--residue-notation one-letter` |
| `--label-size` | `12` | Label font size |
| `--label-offset` | `0 1.5 4` | Label offset in camera space (`X Y Z`, Å); Z lifts labels in front of the structure |
| `--pymol` | auto | PyMOL executable; auto-detects `.venv\Scripts\pymol.exe`, else `pymol` on `PATH` |

Key facts: the original `.pml` is never modified. The scene's own `png` command
is stripped, a `zoom <ligand>, <buffer>` is inserted after `orient`, its `load`
path is redirected to the complex PDB next to the scene when one exists, and a
`<output-stem>_modified.pml` copy is written beside each PNG and used to render.

## 3. Automated interpretation summaries

`Extra/summarize_interpretation.py` extracts header facts, **KEY FINDINGS** and
**VALIDATION** from `*_report.txt` files, so the numbers and caveats stay with
the figures.

```powershell
# default: every top-level example\pandamap_oneletter* output folder in cwd
.\.venv\Scripts\python.exe Extra\summarize_interpretation.py

# or explicit folders (recurses for *_report.txt)
.\.venv\Scripts\python.exe Extra\summarize_interpretation.py `
    example\pandamap_oneletter example\pandamap_oneletter_exports
```

Writes `interpretation_summary.txt` inside each folder that has a report and
`pandamap_interpretation_summary.txt` in the working directory. It uses only the
standard library. The summary is a geometric/empirical statement about pose
evidence, **not** a statement of compound potency. `generate_all.bat` calls this
script at the end after deleting old `pandamap_oneletter*` folders, so stale
reports cannot leak in.

## Common pitfalls

- **"0 interactions detected" / only 3 ligand atoms**: the bundled patched
  `.\PandaMap` is not installed; reinstall with
  `.\.venv\Scripts\python.exe -m pip install --force-reinstall --no-deps .\PandaMap`.
- **`--compare` fails**: `--compare` needs a fully merged complex, not a bare
  multi-pose PDBQT. Build it with `merge_protein_ligand()`
  (`L2.pdbqt` → `L2.pdb`; see `generate_all.bat`).
- **PyMOL not found**: install `requirements.txt` into `.venv`, or pass
  `--pymol <path>`.
- **BAT appears to succeed but outputs are missing**: BAT steps continue after
  a failure and print a failure count at the end; read the messages above that
  summary and check exit codes.
