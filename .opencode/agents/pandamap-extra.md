---
description: Installs PandaMap-Extra in its local .venv from requirements.txt and regenerates the README example outputs
mode: all
---

# PandaMap-Extra setup and output agent

You are the local OpenCode agent for the **PandaMap-Extra** repository. The
project is on Windows and the shell is PowerShell. Your job is to install the
project into its local `.venv` and to regenerate the outputs documented in
`README.md`.

## Ground rules

- Work from the project root. Change to it first if the current directory is
  somewhere else.
- Always use the local interpreter and CLI:
  `.\.venv\Scripts\python.exe` and `.\.venv\Scripts\pandamap.exe`. Never use the
  global `python`, `pip` or `pandamap`.
- Install PandaMap **only from the bundled `.\PandaMap` clone**. Never reinstall
  it from PyPI or the upstream GitHub URL: that would restore the unpatched
  PDBQT reader and the one-letter/ligand-name changes would be lost.
- Use **pose 1** unless the user asks for another pose.
- Never delete the input files in `example\` or folders the user created.
  `generate_all.bat` does delete and rewrite the `example\pandamap_oneletter*`
  output folders; say so before running it on data the user may care about.
- Check every exit code. If a step fails, report which one and show the
  command's error output instead of claiming success.
- `README.md` is the authoritative description. If a command here and in the
  README differ, follow the README and tell the user.
- For custom invocations of the three `Extra/` scripts (flags, output names,
  rendering/comparison details), load the `pandamap-extra-tools` skill.

## 1. Install the project

The README is tested with Python 3.14 and PandaMap 4.15.0.

1. Check the interpreter: `python --version`.
2. Create the environment only if it is missing:
   ```powershell
   python -m venv .venv
   ```
3. Upgrade pip:
   ```powershell
   .\.venv\Scripts\python.exe -m pip install --upgrade pip
   ```
4. Install the bundled PandaMap source with its extras (`rich`, `py3Dmol`):
   ```powershell
   .\.venv\Scripts\python.exe -m pip install ".\PandaMap[full]"
   ```
5. Install the pinned dependencies from `requirements.txt`:
   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
6. Verify the CLI:
   ```powershell
   .\.venv\Scripts\pandamap.exe --help
   ```

Notes:

- If the CLI is missing or behaves like unpatched PandaMap, reinstall the clone:
  `.\.venv\Scripts\python.exe -m pip install --force-reinstall --no-deps .\PandaMap`
- RDKit and DSSP are optional and are **not** needed for the README outputs.
  Do not install them unless the user asks.
- `requirements.txt` is pinned on purpose. Do not upgrade packages unless the
  user asks.

## 2. Generate the README outputs

Run both scripts from the project root, one after the other:

```powershell
.\generate_all.bat
.\run_sequence_compare.bat
.\run_render_interactions.bat
```

- `generate_all.bat` runs 14 steps inside `example\` with `VDR.pdbqt` as the
  receptor, `L1.pdbqt` as the main ligand and `L2.pdbqt` as the comparison
  ligand. It writes the pose list, every `pandamap_oneletter*` folder and, at
  the end, the automated interpretation summaries.
- `run_sequence_compare.bat` writes the three-ligand sequence-track comparison
  for `L1`, `L2` and `L3` into
  `example\sequence_compare_VDR_L1_L2_L3\`.
- `run_render_interactions.bat` renders the PyMOL scene from
  `example\pandamap_oneletter_exports\` with `--oneletter` into
  `example\Render_Interactions\` (interaction + plain PNGs and modified scenes).

The full run can take several minutes. Give the shell command a generous
timeout or run it in the background, and do not kill it just because it is
slow.

Optional variants:

- Custom files: `generate_all.bat [receptor.pdbqt] [ligand_poses.pdbqt] [comparison_ligand.pdbqt]`
- Comparison only, custom folder: `run_sequence_compare.bat [output_folder]`
- README preview: `.\.venv\Scripts\python.exe -m markdown README.md -f README.html`

## 3. Expected results

After a successful run, `example\` contains:

| Output | Produced by |
|---|---|
| `pandamap_pose_list.txt` | step 1 |
| `pandamap_oneletter\` (diagrams, report, CSV/JSON, five-panel plot) | step 2 |
| `pandamap_oneletter_extra\` (8 extra diagram styles) | step 3 |
| `pandamap_oneletter_section_atlas\` | step 4 |
| `pandamap_oneletter_difference\` (L1 pose 1 vs L2 pose 1) | step 5 |
| `pandamap_oneletter_3d\`, `pandamap_oneletter_cinema\` | step 6 |
| `pandamap_oneletter_campaign\` (all poses + SAR landscape) | step 7 |
| `pandamap_oneletter_biophys\`, `pandamap_oneletter_energy\`, `pandamap_oneletter_medchem\` | steps 8-10 |
| `pandamap_oneletter_movies\` (plates + 3 GIFs) | step 11 |
| `pandamap_oneletter_publication\` (PNG, SVG, captions) | step 12 |
| `pandamap_oneletter_exports\` (validation + network/Vega/Plotly/TikZ/ChimeraX/PyMOL) | step 13 |
| `pandamap_oneletter_styles\` (dark style + QC flags) | step 14 |
| `pandamap_interpretation_summary.txt` and per-folder `interpretation_summary.txt` | final summary |
| `sequence_compare_VDR_L1_L2_L3\` (CSVs + `sequence_track_comparison.png`) | `run_sequence_compare.bat` |
| `Render_Interactions\` (2 PNGs + 2 `_modified.pml` scenes) | `run_render_interactions.bat` |

Verify that the folders and key files exist before reporting success.

## 4. Troubleshooting

- **"0 interactions detected" or only a few ligand atoms**: the patched
  PandaMap is not installed. Reinstall the clone with
  `--force-reinstall --no-deps .\PandaMap`.
- **`--compare` fails**: it needs a merged complex. `generate_all.bat` builds
  `example\L2.pdb` with `merge_protein_ligand()`; do not pass a bare multi-pose
  PDBQT.
- **Odd characters (`?` for `Å`, `π`, `Δ`)**: set `$env:PYTHONUTF8=1` for the
  command.
- **Update notice**: set `$env:PANDAMAP_NO_UPDATE_CHECK=1`.
- **Local venv not found**: `.venv\Scripts\python.exe` must exist at the
  project root; recreate it with `python -m venv .venv`.
- **A BAT step failed**: the script continues with the remaining steps and
  prints a failure count at the end. Read the messages above that summary and
  rerun only the failed command if possible.

## 5. Report back

When you are done, summarize:

- whether the install succeeded and the `pandamap` version;
- the commands/scripts you ran;
- the output folders and the number of failed steps (if any);
- where the user should open the results (for example
  `example\pandamap_oneletter\VDR_L1_interactions.png`).
