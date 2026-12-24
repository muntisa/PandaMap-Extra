# AGENTS.md

Instructions for AI coding agents working on **PandaMap-Extra**.

PandaMap-Extra extends PandaMap 4.15.0 with one-letter residue notation, a
Vina/GNINA PDBQT reader fix, ligand display names from file names, automated
interpretation summaries and a three-ligand sequence-track comparison. The
project is on Windows and the shell is PowerShell.

`README.md` is the authoritative documentation; read it before changing
behaviour or commands.

## Environment and install

Use the local virtual environment at the project root. Never use the global
`python`, `pip` or `pandamap`.

```powershell
python -m venv .venv                                                  # only if .venv is missing
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install ".\PandaMap[full]"
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\pandamap.exe --help
```

- Install PandaMap **only from the bundled `.\PandaMap` clone**. Never
  reinstall it from PyPI or the upstream GitHub URL: that undoes the PDBQT
  reader fix and the one-letter/ligand-name changes.
- If the CLI is missing or behaves like unpatched PandaMap:
  `.\.venv\Scripts\python.exe -m pip install --force-reinstall --no-deps .\PandaMap`
- `requirements.txt` is pinned on purpose. Do not upgrade packages unless asked.
- RDKit and DSSP are optional and are not needed for the README outputs.

## Generate the README outputs

From the project root:

```powershell
.\generate_all.bat
.\run_sequence_compare.bat
.\run_render_interactions.bat
```

- `generate_all.bat` runs 14 steps in `example\` with `VDR.pdbqt`, `L1.pdbqt`
  and the comparison ligand `L2.pdbqt`, writing `pandamap_pose_list.txt`, the
  `pandamap_oneletter*` folders and the interpretation summaries.
- `run_sequence_compare.bat` writes the three-ligand comparison for L1/L2/L3 to
  `example\sequence_compare_VDR_L1_L2_L3\`.
- `run_render_interactions.bat` renders the exported PyMOL scene with
  `Extra\render_interactions.py --oneletter` to `example\Render_Interactions\`
  (requires `pymol-open-source` from `requirements.txt`).
- The full run takes several minutes. Use a generous timeout and do not kill it
  just because it is slow.
- `generate_all.bat` deletes the previous `pandamap_oneletter*` folders in
  `example\` before writing. Do not delete the input files or user folders.

Custom files:
`generate_all.bat [receptor.pdbqt] [ligand_poses.pdbqt] [comparison_ligand.pdbqt]`

## Working rules

- Use **pose 1** unless the user asks for another pose.
- `--compare` needs a fully merged complex, not a bare multi-pose PDBQT;
  `generate_all.bat` builds `example\L2.pdb` with `merge_protein_ligand()`.
- Check exit codes. A BAT run can finish with failed steps: it prints a failure
  count at the end, so read the messages above the summary.
- Set `$env:PYTHONUTF8=1` if the console shows `?` for `Å`, `π` or `Δ`.
- Set `$env:PANDAMAP_NO_UPDATE_CHECK=1` to silence the update notice.
- Keep changes consistent with the surrounding code and do not modify the
  upstream test files without a reason.

## OpenCode

The repository ships a dedicated OpenCode agent at
`.opencode/agents/pandamap-extra.md`; it follows the same install and
generation workflow. See the "Using the local OpenCode agent" section of
`README.md`.
