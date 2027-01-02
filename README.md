<h1 align="center">PandaMap-Extra</h1>

<p align="center">
  <b>P</b>rotein <b>AND</b> lig<b>A</b>nd interaction <b>MAP</b>per-<b>Extra</b> features:<br>
  extended workflow, summaries and examples.
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License: MIT"></a>
  <a href=".opencode/agents/pandamap-extra.md"><img src="https://img.shields.io/badge/AI%20agent-ready-blueviolet" alt="AI agent ready"></a>
  <a href=".opencode/skills/pandamap-extra-tools/SKILL.md"><img src="https://img.shields.io/badge/OpenCode%20skill-Extra%20tools-9c6ade" alt="OpenCode skill: Extra tools"></a>
  <a href="#web-app"><img src="https://img.shields.io/badge/web%20app-local%20UI-0f766e" alt="Web app: local UI"></a>
  <a href="#windows-exe-app"><img src="https://img.shields.io/badge/Windows%20EXE-single%20file-0078D6" alt="Windows EXE: single file"></a>
  <a href="https://github.com/pritampanda15/PandaMap"><img src="https://img.shields.io/badge/based%20on-PandaMap%204.15.0-informational" alt="Based on PandaMap 4.15.0"></a>
    <a href="https://doi.org/10.5281/zenodo.25570664"><img src="https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25570664-blue" alt="DOI: 10.5281/zenodo.25570664"></a>
</p>

> ✨ **PandaMap-Extra** is an extension of
> [**PandaMap v4.15.0**](https://github.com/pritampanda15/PandaMap) (upstream
> commit `c0eb87f`). It adds **one-letter residue notation**, a **Vina/GNINA
> PDBQT reader fix**, **ligand display names taken from the file name**,
> **automated interpretation summaries**, a **three-ligand sequence-track
> comparison** and **headless PyMOL scene rendering**. Everything runs with the
> local `.venv`. It also ships a local **OpenCode AI agent**, a **project
> skill**, a **local web app** ([Web app](#web-app)) and its **single-file
> Windows EXE** ([Windows EXE app](#windows-exe-app)), so an AI assistant
> can install the bundled patched version, regenerate the documented
> examples, and run or customize the `Extra/`
> helper scripts on request.
>
> The worked example is the vitamin D receptor **`VDR.pdbqt`** with the three
> docked ligands **`L1.pdbqt`**, **`L2.pdbqt`** and **`L3.pdbqt`**, all in
> [`example/`](example/).

> **💡 Development note:** the PandaMap-Extra extension in this repository was
> created with [OpenCode](https://opencode.ai) using the free models.

PandaMap reads a protein–ligand complex (PDB, mmCIF or PDBQT) — or a **separate
protein receptor and docked ligand file** (`.pdbqt`, `.sdf`/`.mol` V2000 & V3000,
`.mol2`, `.pdb`, `.cif`) — finds the contacts between the ligand and the
protein, and writes figures and tables you can put straight into a paper or a
pipeline. It needs only NumPy, Matplotlib, BioPython and Requests, and runs from
the command line or from Python.

---

## 📋 Contents

- [🧪 Example dataset](#example-dataset)
- [⚙️ Installation](#installation)
- [🚀 Quick start](#quick-start)
- [🤖 Using the local OpenCode agent](#using-the-local-opencode-agent)
- [📦 What you get](#what-you-get)
- [🎨 The core diagrams](#the-core-diagrams)
- [📝 Text report and automated interpretation summary](#text-report-and-automated-interpretation-summary)
- [🔤 One-letter amino-acid notation](#one-letter-amino-acid-notation)
- [🧬 Sequence-track comparison (two or three ligands)](#sequence-track-comparison-two-or-three-ligands)
- [🖼️ Rendering PyMOL interaction scenes](#rendering-pymol-interaction-scenes)
- [🩹 PDBQT reader fix and ligand display names](#pdbqt-reader-fix-and-ligand-display-names)
- [📁 Modified files in PandaMap-Extra](#modified-files-in-pandamap-extra)
- [🧩 Diagram suites](#diagram-suites)
- [▶️ Reproducing everything](#reproducing-everything)
- [🌐 Web app](#web-app)
- [🪟 Windows EXE app](#windows-exe-app)
- [💻 Command-line reference](#command-line-reference)
- [🐍 Python API](#python-api)
- [🔍 How interactions are detected](#how-interactions-are-detected)
- [🧮 Interaction score](#interaction-score)
- [🛠️ Troubleshooting](#troubleshooting)
- [📚 Citation](#citation)
- [🤝 Acknowledgments](#acknowledgments)
- [⚖️ License](#license)

---

## Example dataset

All example inputs and outputs live in [`example/`](example). This README uses
only these four PDBQT files:

| File | Role | Pose 1 Vina score |
|---|---|---:|
| [`VDR.pdbqt`](example/VDR.pdbqt) | Receptor — vitamin D receptor | — |
| [`L1.pdbqt`](example/L1.pdbqt) | Ligand L1 | −8.445 kcal/mol |
| [`L2.pdbqt`](example/L2.pdbqt) | Ligand L2 | −7.349 kcal/mol |
| [`L3.pdbqt`](example/L3.pdbqt) | Ligand L3 | −6.937 kcal/mol |

`L1`, `L2` and `L3` are multi-pose Vina-style docking results; every command
below uses **pose 1** unless stated otherwise. The three ligand files store a
generic residue name (`UNL`) and bare element symbols (`C`, `O`, `H`) as every
atom name, which is exactly the input style that the reader fix described below
handles.

---

## Installation

```powershell
# from the project root
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install ".\PandaMap[full]"
```

`[full]` adds the optional `rich` and `py3Dmol` extras. Then install the pinned
dependencies from `requirements.txt` (including `pymol-open-source` for headless
PyMOL scene rendering):

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\pandamap.exe --help
```

Two optional tools improve the output; PandaMap works without either:

| Optional | What it adds | Install |
|---|---|---|
| RDKit | Chemically accurate 2D ligand layout (otherwise a projection of the 3D pose); needed for `--diagrams rdkit` | `conda install -c conda-forge rdkit` or `pip install rdkit` |
| DSSP | More accurate solvent accessibility (otherwise a built-in estimate) | `brew install dssp` (macOS), `sudo apt-get install dssp` (Linux) |

> **⚠️ Keep `PandaMap/` and reinstall from it.** Reinstalling from the upstream
> GitHub URL would restore the unpatched reader. If the venv is recreated, run
> `pip install --force-reinstall --no-deps .\PandaMap` again.

---

## Quick start

Run from the project root with the local interpreter:

```powershell
# Three diagrams (modern 2D, classic, 3D contacts) for L1
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1

# Add a text report, score breakdown, CSV/JSON and the five-panel summary figure
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --outdir example\pandamap_oneletter `
    --report --score --csv --json --plots

# One-letter labels everywhere, plus the extra diagram styles
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --diagrams pharmacophore contour chord matrix sequence flow geometry hydration `
    --outdir example\pandamap_oneletter_extra

# Compare L1 (pose 1) with L2 (pose 1): difference map + ΔΔE autopsy
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --compare example\L2.pdb --diagrams none --diff-energy `
    --outdir example\pandamap_oneletter_difference

# Three-ligand sequence-track comparison for L1, L2 and L3
.\.venv\Scripts\python.exe Extra\sequence_track_compare.py example\L1.pdbqt example\L2.pdbqt example\L3.pdbqt `
    --receptor example\VDR.pdbqt --outdir example\sequence_compare_VDR_L1_L2_L3

# Two-ligand comparison with three-letter residue labels (VDR + L1 / L2)
.\.venv\Scripts\python.exe Extra\sequence_track_compare.py example\L1.pdbqt example\L2.pdbqt `
    --receptor example\VDR.pdbqt --notation three-letter `
    --outdir example\sequence_compare_VDR_L1_L2
```

`--compare` needs a fully merged complex. `generate_all.bat` builds it from the
comparison PDBQT with PandaMap's `merge_protein_ligand()` helper
(`L2.pdbqt` → `L2.pdb`); a bare multi-pose PDBQT cannot be passed to `--compare`.

---

## Using the local OpenCode agent

The repository ships a local agent for [OpenCode](https://opencode.ai) at
[`.opencode/agents/pandamap-extra.md`](.opencode/agents/pandamap-extra.md). It
already knows how this project is installed (local `.venv` +
`requirements.txt`) and how to regenerate the outputs in this README, so you can
ask for them in plain language instead of copying commands.

**✅ Prerequisites:** OpenCode installed, this folder opened as the project, and
Windows with PowerShell.

**🧭 How to use it**

1. Open the project in OpenCode.
2. Select **`pandamap-extra`** in the agent selector, or mention it in your
   prompt: `Use the pandamap-extra agent to install the project`.
3. Ask for what you need, for example:
   - `Install PandaMap-Extra in .venv and verify the CLI.`
   - `Install the project and regenerate every example output.`
   - `Only rerun the three-ligand sequence comparison.`
4. Approve the shell commands if OpenCode asks for permission.

**🛠️ What the agent does**

- Creates `.venv` if it is missing, upgrades pip, installs the bundled
  `.\PandaMap[full]` source, then `pip install -r requirements.txt`, and checks
  `pandamap.exe --help`.
- Runs [`generate_all.bat`](generate_all.bat) (the 14 steps →
  `example\pandamap_oneletter*` folders, pose list and interpretation summaries)
  and [`run_sequence_compare.bat`](run_sequence_compare.bat) (the three-ligand
  comparison in `example\sequence_compare_VDR_L1_L2_L3\`).
- Verifies the expected folders/files and reports failed steps instead of
  claiming success.

**🧩 Companion skill**

The repository also ships a project skill at
[`.opencode/skills/pandamap-extra-tools/SKILL.md`](.opencode/skills/pandamap-extra-tools/SKILL.md).
OpenCode advertises it automatically for tasks involving the three `Extra/`
scripts, so you can ask for a custom PyMOL render, three-ligand comparison or
interpretation summary from any agent without switching to `pandamap-extra`.

**🚀 Example: testing the `Extra/` tools with the Build agent**

Select **Build** in the agent selector and paste this prompt. Naming
`@pandamap-extra-tools` loads the skill explicitly; the task wording also
matches its description, so Build discovers it automatically:

```text
@pandamap-extra-tools

Using the PandaMap-Extra Extra/ tools, test the three-ligand sequence-track comparison (sequence_track_compare.py), headless PyMOL interaction rendering (render_interactions.py), and automated interpretation summary (summarize_interpretation.py) with example\L1.pdbqt, L2.pdbqt, L3.pdbqt and example\VDR.pdbqt, writing all outputs into example\test_skill.
```

Build then runs the three helpers with the local `.venv` and pose 1, writing the
comparison CSVs and figure, the PyMOL renders and modified scenes, and the
interpretation summaries into `example\test_skill`.

**📌 Notes**

- It always uses the bundled `PandaMap/` clone and never reinstalls PandaMap
  from the upstream URL, so the PDBQT reader fix and the one-letter notation are
  preserved.
- `generate_all.bat` deletes the previous `pandamap_oneletter*` folders in
  `example\` before writing new ones; the three-letter variant
  [`generate_all_three-letter.bat`](generate_all_three-letter.bat) does the same
  for `pandamap_threeletter*`.
- The same instructions work without OpenCode: follow
  [Installation](#installation) and [Reproducing everything](#reproducing-everything)
  manually.

---

## What you get

For an input ligand called `L1`, files are written to the current directory, or
to the folder given with `--outdir`:

| Option | File | Contents |
|---|---|---|
| *(default)* | `VDR_L1_interactions.png` | Modern 2D diagram |
| *(default)* | `VDR_L1_interactions_classic.png` | Classic diagram |
| *(default)* | `VDR_L1_interactions_3d.png` | 3D contact view |
| `--report` | `VDR_L1_interactions_report.txt` | Text report |
| `--validate` | *(section in the text report)* | Validity checks on the contact pattern: clashes, H-bond geometry, ligand order, burial, unsatisfied polar atoms, model confidence |
| `--plots` | `VDR_L1_interactions_report.png` | Five-panel summary figure, including the 2D map |
| `--pub-figure` | `VDR_L1_interactions_pub_nature.png` | Journal-ready 4-panel Publication Plate + manuscript caption |
| `--csv` | `VDR_L1_interactions.csv` | One row per contact |
| `--json` | `VDR_L1_interactions.json` | The whole analysis as JSON |
| `--3d` / `--3d-offline` | `VDR_L1_3d_visualization.html` | Interactive 3Dmol.js viewer (offline variant embeds the library) |
| `--cinema` | `VDR_L1_interactions_cinema.html` | Standalone Three.js PBR Cinema Viewer |
| `--score` | *(printed)* | Empirical interaction score and its breakdown |
| `--diagrams ...` | `VDR_L1_interactions_<style>.png` (+ `.html`) | Any of the extra diagram styles |
| `--compare other.pdb` | `VDR_L1_vs_other_difference.png` | Complex-vs-complex difference diagram |
| `--diff-energy` | `VDR_L1_vs_other_diff_energy.png` | Dual-complex ΔΔE & steric volume-delta autopsy |
| `--export ...` | `_network.html`, `_tikz.tex`, `_chimerax.cxc`, `_pymol.pml`, `_vega.vl.json`, `_plotly.json` | Editable / interactive exports |

The real files from the example run are in
[`example/pandamap_oneletter/`](example/pandamap_oneletter) and the other
`example/pandamap_oneletter_*` folders.

---

## The core diagrams

| Modern 2D (`VDR_L1_interactions.png`) | Classic (`..._classic.png`) | 3D contacts (`..._3d.png`) |
|:---:|:---:|:---:|
| <a href="example/pandamap_oneletter/VDR_L1_interactions.png"><img src="example/pandamap_oneletter/VDR_L1_interactions.png" width="270"></a> | <a href="example/pandamap_oneletter/VDR_L1_interactions_classic.png"><img src="example/pandamap_oneletter/VDR_L1_interactions_classic.png" width="270"></a> | <a href="example/pandamap_oneletter/VDR_L1_interactions_3d.png"><img src="example/pandamap_oneletter/VDR_L1_interactions_3d.png" width="270"></a> |
| Residues sit next to the ligand atoms they contact | The original PandaMap layout | Which atom of each residue touches the ligand |

**Modern 2D.** Each residue is placed beside the part of the ligand it
contacts, so lines stay short. Boxes are coloured by residue type
(hydrophobic, polar, positive, negative), a blue outline marks solvent-accessible
residues, and hydrogen-bond distances are printed.

**Classic.** Residues evenly spaced on a circle, with haloes for solvent
accessibility.

**3D contacts.** The ligand is drawn as 3D sticks with each contacting residue
as a transparent stick model around it. The residue atom that makes each
contact is a solid sphere labelled with its atom name. Residues are moved
outwards so nothing overlaps, so line lengths are not to scale; the printed
distances are the real ones.

All diagrams come in five colour schemes (`--color-scheme`): `default`,
`colorblind` (Okabe–Ito), `monochrome`, `dark` and `publication`, or your own
colours from a JSON file. The dark-style variant for this example is
[`example/pandamap_oneletter_styles/VDR_L1_interactions.png`](example/pandamap_oneletter_styles/VDR_L1_interactions.png).

---

## Text report and automated interpretation summary

### 📝 The text report (`--report`)

An 80-column UTF-8 report with a header card, overview, **KEY FINDINGS**
written as sentences, an interaction profile, one table per interaction type,
the ligand N/O atoms, a per-residue table and the detection cutoffs. This is
the real report for VDR + L1, shortened here (one-letter labels; see
[`example/pandamap_oneletter/VDR_L1_interactions_report.txt`](example/pandamap_oneletter/VDR_L1_interactions_report.txt)):

```
╭──────────────────────────────────────────────────────────────────────────────╮
│ PandaMap · Protein–ligand interaction report                                 │
│ VDR.pdbqt · L1 L:999                            PandaMap 4.15.0 · 2026-12-23 │
╰──────────────────────────────────────────────────────────────────────────────╯

  Structure      VDR.pdbqt
  Ligand file    L1.pdbqt (pose 1, -8.45 kcal/mol)
  Ligand         L1 · chain L · residue 999
  Composition    28 heavy atoms (C27 O) · 3 rings (0 aromatic)
  Binding site   4 residues in chain A · 1 solvent-exposed
  Contacts       5 across 3 interaction types

 KEY FINDINGS ──────────────────────────────────────────────────────────────────
  • 1 hydrogen bond: K315 NZ···O at 3.13 Å (moderate, side chain).
  • Largest share: hydrophobic contacts, 4 of 5 (80 %); then polar (1).
  • Most contacts: F316 (2).
  • 1 contact outside the typical distance range: hydrophobic L393 CD2···C12
    3.11 Å.

 INTERACTION PROFILE ───────────────────────────────────────────────────────────
  Type                      n   Share                      Closest     Mean
  Hydrogen bonds            1   ███▋                 20%    3.13 Å  3.13 Å
  Alkyl-π interactions      1   ███▋                 20%    4.23 Å  4.23 Å
  Hydrophobic contacts      3   ██████████▊          60%    3.11 Å  3.38 Å

 HYDROGEN BONDS · 1 ────────────────────────────────────────────────────────────
   #  Residue      Atom     Ligand  Distance  Donor    Grade     Note
   1  K315         NZ   sc  O         3.13 Å  protein  moderate  angle 157°

 HYDROPHOBIC CONTACTS · 3 ──────────────────────────────────────────────────────
   #  Residue      Atom     Ligand  Distance  Note
   1  L393         CD2  sc  C12       3.11 Å  short (typical ≥ 3.3 Å)
   2  F316         CA   bb  C22       3.46 Å
   3  P312         CB   sc  C12       3.57 Å

 RESIDUES · 4 ──────────────────────────────────────────────────────────────────
  Residue      Class         n   Closest  Exposed  Contacts
  F316         hydrophobic   2    3.46 Å  ·        alkyl-π, hydrophobic
  L393         hydrophobic   1    3.11 Å  ·        hydrophobic
  K315         positive      1    3.13 Å  yes      H-bond
  P312         hydrophobic   1    3.57 Å  ·        hydrophobic
```

### 🧾 Automated interpretation summary

PandaMap reports already contain a **KEY FINDINGS** section (and a
**VALIDATION** section when `--validate` or a validation-enabled run is used).
[`Extra/summarize_interpretation.py`](Extra/summarize_interpretation.py)
extracts exactly those sections from the `*_report.txt` files of the current
run, so the numbers and caveats are not lost in a folder of figures.

```powershell
# every top-level pandamap_oneletter* output folder (the default)
.\.venv\Scripts\python.exe Extra\summarize_interpretation.py

# or explicit folders
.\.venv\Scripts\python.exe Extra\summarize_interpretation.py example\pandamap_oneletter example\pandamap_oneletter_exports
```

It writes:

- `interpretation_summary.txt` inside each output folder that has a report
  (header facts, KEY FINDINGS, and VALIDATION checks/verdict when present);
- `pandamap_interpretation_summary.txt` in the working directory, combining
  every set of the run.

The combined summary for the example is
[`example/pandamap_interpretation_summary.txt`](example/pandamap_interpretation_summary.txt);
the per-folder file is
[`example/pandamap_oneletter/interpretation_summary.txt`](example/pandamap_oneletter/interpretation_summary.txt).

The summary is a **geometric/empirical** statement: it grades the evidence for
a pose, not the potency of a compound. `generate_all.bat` deletes the previous
run's `pandamap_oneletter*` folders first, so stale reports can never leak into
the summary, and it calls the script automatically at the end.

---

## One-letter amino-acid notation

New flag in PandaMap-Extra:

```
--residue-notation {three-letter,one-letter}
```

- Default is `three-letter`: output is identical to unmodified PandaMap. To
  generate the whole 14-step output set with three-letter labels, use
  [`generate_all_three-letter.bat`](generate_all_three-letter.bat), which writes
  to `pandamap_threeletter*` folders (see
  [Reproducing everything](#reproducing-everything)).
- `one-letter` renders residue labels as **`Y295`** instead of `TYR 295` — the
  one-letter code directly followed by the number, with no chain suffix.
- Only **human-facing display strings** change. Input files, ligand names
  (`L1`, `LIG`), waters and internal chemistry keys (`PHE`, `TYR`, `TRP`, …) are
  untouched, so atom selection and 3Dmol.js `resn` selectors keep working.

The JSON export follows the same setting, which is why the example JSON stores
residues as `"F"`, `"K"`, `"L"`, `"P"` rather than `"PHE"`, `"LYS"`, `"LEU"`,
`"PRO"` (see
[`example/pandamap_oneletter/VDR_L1_interactions.json`](example/pandamap_oneletter/VDR_L1_interactions.json)).
The matching machine-readable table is
[`VDR_L1_interactions.csv`](example/pandamap_oneletter/VDR_L1_interactions.csv).

Every figure in `example/pandamap_oneletter*` was generated with
`--residue-notation one-letter`, for example:

```powershell
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --outdir example\pandamap_oneletter `
    --report --score --csv --json --plots
```

| One-letter modern diagram | One-letter five-panel summary |
|:---:|:---:|
| <a href="example/pandamap_oneletter/VDR_L1_interactions.png"><img src="example/pandamap_oneletter/VDR_L1_interactions.png" width="380"></a> | <a href="example/pandamap_oneletter/VDR_L1_interactions_report.png"><img src="example/pandamap_oneletter/VDR_L1_interactions_report.png" width="380"></a> |

The five-panel summary is written by `--plots` and includes the 2D map, contacts
by type, contact distances, the residue profile and the score contribution.

---

## Sequence-track comparison (two or three ligands)

[`Extra/sequence_track_compare.py`](Extra/sequence_track_compare.py) compares
the interactions of **two or more ligands docked into the same receptor**. For each
ligand it runs PandaMap's `HybridProtLigMapper` + `detect_interactions()`
(PandaMap is only imported — nothing in it is modified), writes the contacts as
CSV, and draws a single figure with **one shared protein-sequence row** and
**one interaction row per ligand** underneath. Residues shared by several
ligands and ligand-specific residues can therefore be compared at a glance.
Non-contacting stretches are collapsed (`// 72 aa`) exactly like PandaMap's own
sequence track.

```powershell
.\.venv\Scripts\python.exe Extra\sequence_track_compare.py example\L1.pdbqt example\L2.pdbqt example\L3.pdbqt `
    --receptor example\VDR.pdbqt --outdir example\sequence_compare_VDR_L1_L2_L3
```

Optional flags:

| Flag | Default | Meaning |
|---|---|---|
| `--receptor` | `receptor.pdbqt` | Receptor PDBQT/PDB file |
| `--pose` | `1` | 1-based pose analysed in each ligand file |
| `--outdir` | `sequence_compare_<ligand names>` | Output folder |
| `--notation` | `three-letter` | Label style for the rotated residue labels: `three-letter` (`PRO 312`) or `one-letter` (`P312`); the shared sequence row always uses one-letter amino-acid characters |
| `--figure` | auto | Output PNG filename; by default `<receptor>_<ligand1>_<ligand2>_interactions_sequence.png` for two ligands, `sequence_track_comparison.png` for three or more |
| `--dpi` | `300` | Figure resolution |
| `--title` | auto | Override the figure title |

<p align="center">
  <a href="example/sequence_compare_VDR_L1_L2_L3/sequence_track_comparison.png"><img src="example/sequence_compare_VDR_L1_L2_L3/sequence_track_comparison.png" alt="Sequence-track comparison for VDR with ligands L1, L2 and L3" width="860"></a>
  <br>
  <sub><b>Three-ligand sequence-track comparison</b> for <code>VDR.pdbqt</code> with <code>L1</code>, <code>L2</code> and <code>L3</code> (pose 1). One shared sequence row; one interaction row per ligand, labelled with its Vina score; dots are stacked when a residue has several interaction types.</sub>
</p>

The output folder
[`example/sequence_compare_VDR_L1_L2_L3/`](example/sequence_compare_VDR_L1_L2_L3)
contains:

| File | Content |
|---|---|
| [`L1_interactions.csv`](example/sequence_compare_VDR_L1_L2_L3/L1_interactions.csv), [`L2_interactions.csv`](example/sequence_compare_VDR_L1_L2_L3/L2_interactions.csv), [`L3_interactions.csv`](example/sequence_compare_VDR_L1_L2_L3/L3_interactions.csv) | One row per receptor contact: type, label, residue (three- and one-letter), chain, number, protein/ligand atom, element, distance, Vina score |
| [`all_ligands_interactions.csv`](example/sequence_compare_VDR_L1_L2_L3/all_ligands_interactions.csv) | The three tables combined, with a `ligand` column |
| [`sequence_track_comparison.png`](example/sequence_compare_VDR_L1_L2_L3/sequence_track_comparison.png) | The figure shown above |

For the VDR example the comparison finds **5, 2 and 3 interactions on 4, 2 and
3 residues** for L1, L2 and L3:

| Ligand | Vina score | Contacts | Residues | Interaction types |
|---|---:|---:|---:|---|
| L1 | −8.445 | 5 | 4 | P312 (hydrophobic), K315 (H-bond), F316 (alkyl-π + hydrophobic), L393 (hydrophobic) |
| L2 | −7.349 | 2 | 2 | F153 (alkyl-π), Y236 (alkyl-π) |
| L3 | −6.937 | 3 | 3 | M284, V297, I314 (all hydrophobic) |

In this particular example the three ligands contact disjoint residue sets.
Because PandaMap's default palette reuses a few colours (for example carbon–π
and hydrophobic are both gray), the script resolves duplicates so every
interaction type has a distinct colour. The CSVs are written as UTF-8 with BOM
so Excel shows `π`/`–` correctly (pandas reads them normally too).

### Comparing two ligands with three-letter labels

Pass just two ligand files for a two-row comparison; `--notation three-letter`
(the default) prints three-letter residue names above the shared one-letter
sequence row:

```powershell
.\.venv\Scripts\python.exe Extra\sequence_track_compare.py example\L1.pdbqt example\L2.pdbqt `
    --receptor example\VDR.pdbqt --notation three-letter `
    --outdir example\sequence_compare_VDR_L1_L2
```

<p align="center">
  <a href="example/sequence_compare_VDR_L1_L2/VDR_L1_L2_interactions_sequence.png"><img src="example/sequence_compare_VDR_L1_L2/VDR_L1_L2_interactions_sequence.png" alt="Two-ligand sequence-track comparison for VDR with ligands L1 and L2, three-letter labels" width="860"></a>
  <br>
  <sub><b>Two-ligand sequence-track comparison</b> (<code>VDR.pdbqt</code> with <code>L1</code> and <code>L2</code>, pose 1): three-letter contact labels (<code>PHE 153</code>, <code>TYR 236</code>, <code>PRO 312</code>, <code>LYS 315</code>, <code>PHE 316</code>, <code>LEU 393</code>) over a one-letter sequence row. L1 makes 5 contacts on 4 residues; L2 makes 2 contacts on 2 residues. Use <code>--notation one-letter</code> for <code>P312</code>-style labels, or <code>--figure NAME.png</code> for a different filename.</sub>
</p>

The output folder
[`example/sequence_compare_VDR_L1_L2/`](example/sequence_compare_VDR_L1_L2)
contains [`L1_interactions.csv`](example/sequence_compare_VDR_L1_L2/L1_interactions.csv),
[`L2_interactions.csv`](example/sequence_compare_VDR_L1_L2/L2_interactions.csv),
[`all_ligands_interactions.csv`](example/sequence_compare_VDR_L1_L2/all_ligands_interactions.csv)
and [`VDR_L1_L2_interactions_sequence.png`](example/sequence_compare_VDR_L1_L2/VDR_L1_L2_interactions_sequence.png).

### 🧰 Ready-made BAT for the VDR example

[`run_sequence_compare.bat`](run_sequence_compare.bat) runs the comparison on
the files in `example\` without typing the full command:

```bat
run_sequence_compare.bat [output_folder]
```

It uses `example\VDR.pdbqt` as the receptor and `example\L1.pdbqt`,
`L2.pdbqt`, `L3.pdbqt` as the three ligands (pose 1 of each). A relative output
folder is created inside `example\`; an absolute path is used as is; the default
is `example\sequence_compare_VDR_L1_L2_L3`. The script checks the local
`.venv`, the comparison script and all four input files before running, and
returns a non-zero exit code if the comparison fails.

---

## Rendering PyMOL interaction scenes

[`Extra/render_interactions.py`](Extra/render_interactions.py) renders a
PandaMap PyMOL scene (`*_pymol.pml`, such as the `--export pymol` output in
`example\pandamap_oneletter_exports\`) to PNG with the local headless
**open-source PyMOL** (`pymol-open-source`, pinned in `requirements.txt`). It
writes two 2000×1500 images at 300 dpi by default:

- the **interaction view** — residue labels and contact dashes, zoomed out by a
  configurable buffer around the ligand; labels are given a white outline,
  lifted towards the viewer in camera space and connected back to each residue
  by thin leader lines so they are not hidden behind the structure;
- the **plain view** — only the cartoon target and the ligand, with everything
  interaction-related (labels, `distance` dashes, pseudoatoms, site sticks)
  removed.

The original `.pml` is never modified: the scene's own `png` command is
stripped, a `zoom <ligand>, <buffer>` is inserted after `orient`, its `load`
path is redirected to the complex PDB next to the scene when one exists, and a
copy named `<output-stem>_modified.pml` is written next to each PNG and used
for the render.

### 🧰 Ready-made BAT for the VDR example

[`run_render_interactions.bat`](run_render_interactions.bat) renders the
exported `VDR · L1` scene with `--oneletter` into
[`example/Render_Interactions/`](example/Render_Interactions):

```bat
run_render_interactions.bat
```

It runs:

```powershell
.\.venv\Scripts\python.exe Extra\render_interactions.py `
    --pml example\pandamap_oneletter_exports\VDR_L1_interactions_pymol.pml `
    --oneletter `
    --out example\Render_Interactions\VDR_L1_interactions_pymol_zoomout.png `
    --plain-out example\Render_Interactions\VDR_L1_interactions_pymol_plain.png
```

The BAT checks the local `.venv`, the script and the input scene before
running, and returns a non-zero exit code if PyMOL fails.

| Interaction view (`--oneletter`) | Plain target + ligand |
|:---:|:---:|
| <a href="example/Render_Interactions/VDR_L1_interactions_pymol_zoomout.png"><img src="example/Render_Interactions/VDR_L1_interactions_pymol_zoomout.png" width="420"></a> | <a href="example/Render_Interactions/VDR_L1_interactions_pymol_plain.png"><img src="example/Render_Interactions/VDR_L1_interactions_pymol_plain.png" width="420"></a> |
| Residue labels (`P 312`, `K 315`, `F 316`, `L 393`) and contact dashes | Cartoon receptor and sticks-only ligand |

### 🎛️ Arguments

| Argument | Default | Description |
|---|---|---|
| `--pml` | `receptor_ligand1_interactions_pymol.pml` | Input PyMOL scene to render. Its `png` command is ignored and its `load` path is redirected to a local copy of the complex PDB when one exists next to the scene. |
| `--zoom` | `8` | Zoom-out buffer in Angstroms around the ligand. Larger values show more of the surrounding protein; smaller values crop in tighter. |
| `--out` | `<pml-stem>_zoomout.png` | Output PNG path for the interaction view. Defaults to the input scene's name, e.g. `x.pml` → `x_zoomout.png`. Parent folders are created automatically, and the modified scene is saved alongside it. |
| `--plain-out` | `<pml-stem>_plain.png` | Output PNG path for the plain target+ligand view (no labels, no interaction dashes), e.g. `x.pml` → `x_plain.png`. |
| `--no-plain` | off | Skip the plain target+ligand image and render only the interaction view. |
| `--width` | `2000` | Output image width in pixels. |
| `--height` | `1500` | Output image height in pixels. |
| `--dpi` | `300` | Resolution recorded for the rendered image (affects ray-traced output size/quality). |
| `--oneletter` | off | Label residues with one-letter amino acid codes (`P 312`) instead of three-letter names (`PRO 312`), matching PandaMap-Extra's `--residue-notation one-letter`. |
| `--label-size` | `12` | Label font size in the interaction view. |
| `--label-offset` | `0 1.5 4` | Label offset in camera space (`X Y Z`, Angstroms). The Z value moves labels towards the viewer so they are drawn in front of the structure; X/Y shift them sideways/up. |
| `--pymol` | auto-detected | Path to the PyMOL executable. By default it uses `.venv\Scripts\pymol.exe` (checking the script folder and the project root), falling back to `pymol` on `PATH`. |
| `-h`, `--help` | – | Show the help message and exit. |

More examples:

```powershell
# Wider view
.\.venv\Scripts\python.exe Extra\render_interactions.py --zoom 15 --out wider.png

# Larger image, tighter view
.\.venv\Scripts\python.exe Extra\render_interactions.py --zoom 4 --width 3000 --height 2250

# Interaction view only, smaller labels shifted further towards the viewer
.\.venv\Scripts\python.exe Extra\render_interactions.py --no-plain --label-size 10 --label-offset 0 2 5
```

---

## PDBQT reader fix and ligand display names

### 🩹 Vina/GNINA PDBQT reader fixes (`structure_io.py`)

Vina/GNINA-style PDBQT files often repeat bare element symbols as atom names
and mix `HETATM` and `ATOM` records inside one ligand residue. BioPython
silently drops repeated atom names and splits mixed-record residues in two,
truncating the ligand.

The fixes in [`PandaMap/src/pandamap/structure_io.py`](PandaMap/src/pandamap/structure_io.py):

1. `_unique_pdbqt_atom_name()` renames colliding atom names within a residue to
   `<element><serial>` (with a numeric suffix if needed), with the used-name set
   cleared at each `MODEL`.
2. `parse_pdbqt()` promotes `ATOM` lines to `HETATM` when their residue also has
   `HETATM` lines, so mixed record types stay in one residue.
3. `parse_pdbqt()` drops `ENDROOT` / `ENDBRANCH` / `TER` / `END` records from the
   temporary PDB (previously causing `Ignoring unrecognized record 'ENDROO'`
   warnings).
4. the patched package is reinstalled into the venv.

### 🏷️ Ligand display names

Docking files usually store a generic residue name (`LIG` / `UNL`) for every
atom. PandaMap-Extra uses the **file name without its extension** for all
human-facing labels instead:

| Input file | Name used in plots, reports and JSON |
|---|---|
| `L1.pdbqt` | `L1` |
| `L2.pdbqt` | `L2` |
| `L3.pdbqt` | `L3` |

The internal residue name is left untouched — it is still needed to select
atoms and for the 3Dmol.js `resn` selectors. In the example, `L1` is shown as
chain `L`, residue `999`, even though the PDBQT residue name is generic.

---

## Modified files in PandaMap-Extra

PandaMap-Extra is based on PandaMap `v4.15.0` (`c0eb87f`); the changes below are
relative to that version. No test files were modified.

### 🔤 Files containing the one-letter notation changes (20)

| File | Role in the one-letter feature |
|---|---|
| [`src/pandamap/figure_parts.py`](PandaMap/src/pandamap/figure_parts.py) | **Core:** `RESIDUE_NOTATION`, `set_residue_notation()`, `uses_one_letter()`, `residue_code_and_number()` and the updated `residue_label()` |
| [`src/pandamap/cli.py`](PandaMap/src/pandamap/cli.py) | New `--residue-notation` option and the `set_residue_notation()` call early in `main()` |
| [`src/pandamap/core.py`](PandaMap/src/pandamap/core.py) | Report / JSON residue names |
| [`src/pandamap/text_report.py`](PandaMap/src/pandamap/text_report.py) | Text-report labels |
| [`src/pandamap/validation.py`](PandaMap/src/pandamap/validation.py) | Validation output |
| [`src/pandamap/improved_interaction_detection.py`](PandaMap/src/pandamap/improved_interaction_detection.py) | Detailed interaction report |
| [`src/pandamap/diagram.py`](PandaMap/src/pandamap/diagram.py) | Main diagram labels (lazy import avoids a circular import with `figure_parts`) |
| [`src/pandamap/contact_plots.py`](PandaMap/src/pandamap/contact_plots.py) | Sequence / contact tracks |
| [`src/pandamap/report_figure.py`](PandaMap/src/pandamap/report_figure.py) | Report plate |
| [`src/pandamap/pub_figure.py`](PandaMap/src/pandamap/pub_figure.py) | Publication plate |
| [`src/pandamap/chord_diagram.py`](PandaMap/src/pandamap/chord_diagram.py) | Chord diagram |
| [`src/pandamap/cinema_view.py`](PandaMap/src/pandamap/cinema_view.py) | Cinema viewer |
| [`src/pandamap/create_3d_view.py`](PandaMap/src/pandamap/create_3d_view.py) | 3D viewers |
| [`src/pandamap/render_3d.py`](PandaMap/src/pandamap/render_3d.py) | 3D render |
| [`src/pandamap/difference_diagram.py`](PandaMap/src/pandamap/difference_diagram.py) | Difference diagram |
| [`src/pandamap/diff_energy.py`](PandaMap/src/pandamap/diff_energy.py) | ΔΔE plate |
| [`src/pandamap/ternary_map.py`](PandaMap/src/pandamap/ternary_map.py) | Ternary map |
| [`src/pandamap/covalent_map.py`](PandaMap/src/pandamap/covalent_map.py) | Covalent map |
| [`src/pandamap/occupancy_map.py`](PandaMap/src/pandamap/occupancy_map.py) | Occupancy map |
| [`src/pandamap/movie.py`](PandaMap/src/pandamap/movie.py) | Movie frames |

How the change is wired:

- `figure_parts.py` owns the notation state. `residue_label()` switches between
  `TYR 295` and `Y295`, and `residue_code_and_number()` exposes the parts to
  code that needs them separately.
- Every consumer asks the **live** `uses_one_letter()` function. A first attempt
  imported the value at module scope; modules loaded before the CLI setter kept
  a stale `three-letter` copy and the HTML viewers still showed `TYR 295`. The
  live function fixed that.
- The 3D viewer selection fields still use the real PDB residue names, because
  they must match the atoms in the structure; only labels and tooltips change.

### 📄 Other modified files

These are **not** part of the one-letter feature:

| File | Change |
|---|---|
| `confidence_map.py`, `escape_tunnel.py`, `esp_map.py`, `fragment_merge.py`, `metallo_map.py`, `pocket_strata.py`, `wiring_diagram.py` | Ligand display-name changes (file name instead of generic `LIG`/`UNL`) |
| `structure_io.py` | PDBQT atom-name uniquing and mixed `ATOM`/`HETATM` normalization (the reader fixes above) |

A few of the 20 one-letter files (for example `core.py`, `pub_figure.py`,
`report_figure.py`) also contain some of these ligand-name edits mixed in.

---

## Diagram suites

Every figure below is the real output for `VDR.pdbqt` + `L1.pdbqt` (pose 1,
one-letter labels) from the `example/` folder.

### 🧩 Pharmacophore, contour, chord, matrix, sequence, flow, geometry, hydration

```powershell
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter `
    --diagrams pharmacophore contour chord matrix sequence flow geometry hydration `
    --outdir example\pandamap_oneletter_extra
```

| Pharmacophore (`..._interactions.png`) | Pocket contour | Circos chord |
|:---:|:---:|:---:|
| <a href="example/pandamap_oneletter_extra/VDR_L1_interactions.png"><img src="example/pandamap_oneletter_extra/VDR_L1_interactions.png" width="270"></a> | <a href="example/pandamap_oneletter_extra/VDR_L1_interactions_contour.png"><img src="example/pandamap_oneletter_extra/VDR_L1_interactions_contour.png" width="270"></a> | <a href="example/pandamap_oneletter_extra/VDR_L1_interactions_chord.png"><img src="example/pandamap_oneletter_extra/VDR_L1_interactions_chord.png" width="270"></a> |
| LigandScout-style feature map | MOE-style pocket & solvent exposure | Static + offline interactive HTML |

| Contact matrix | Sequence track | Alluvial flow |
|:---:|:---:|:---:|
| <a href="example/pandamap_oneletter_extra/VDR_L1_interactions_matrix.png"><img src="example/pandamap_oneletter_extra/VDR_L1_interactions_matrix.png" width="270"></a> | <a href="example/pandamap_oneletter_extra/VDR_L1_interactions_sequence.png"><img src="example/pandamap_oneletter_extra/VDR_L1_interactions_sequence.png" width="270"></a> | <a href="example/pandamap_oneletter_extra/VDR_L1_interactions_flow.png"><img src="example/pandamap_oneletter_extra/VDR_L1_interactions_flow.png" width="270"></a> |
| Residue × ligand-atom bubbles | Binding residues on the primary sequence | Ligand part → type → residue |

| Geometry check | Hydration network | Interactive chord |
|:---:|:---:|:---:|
| <a href="example/pandamap_oneletter_extra/VDR_L1_interactions_geometry.png"><img src="example/pandamap_oneletter_extra/VDR_L1_interactions_geometry.png" width="270"></a> | <a href="example/pandamap_oneletter_extra/VDR_L1_interactions_hydration.png"><img src="example/pandamap_oneletter_extra/VDR_L1_interactions_hydration.png" width="270"></a> | [`VDR_L1_interactions_chord.html`](example/pandamap_oneletter_extra/VDR_L1_interactions_chord.html) |
| Distances vs. typical ranges | 1st/2nd-shell water network | Offline interactive page |

The first style in the list (`pharmacophore`) is written without a suffix; the
others get their style name appended.

### 🗺️ Tomographic section and 3-view atlas

Two zero-dependency 3D Connolly solvent-excluded-surface cross-section
blueprints, each with a self-contained offline `.html` explorer:

```powershell
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --diagrams section atlas `
    --outdir example\pandamap_oneletter_section_atlas
```

| Tomographic pocket cross-section | 3-view orthographic atlas |
|:---:|:---:|
| <a href="example/pandamap_oneletter_section_atlas/VDR_L1_interactions.png"><img src="example/pandamap_oneletter_section_atlas/VDR_L1_interactions.png" width="420"></a> | <a href="example/pandamap_oneletter_section_atlas/VDR_L1_interactions_atlas.png"><img src="example/pandamap_oneletter_section_atlas/VDR_L1_interactions_atlas.png" width="420"></a> |
| PCA ligand-plane SES slice, lifted front lid, 2 Å depth contours, 1:1 canyon profile ([HTML](example/pandamap_oneletter_section_atlas/VDR_L1_interactions.html)) | XY bathymetric plan + 1:1 YZ/XZ elevations + enclosure telemetry ([HTML](example/pandamap_oneletter_section_atlas/VDR_L1_interactions_atlas.html)) |

### ⚖️ Difference map and ΔΔE autopsy (L1 vs L2)

A difference map needs a second, fully merged complex. For the example,
`L2.pdbqt` pose 1 is merged with `VDR.pdbqt` into `L2.pdb`:

```powershell
.\.venv\Scripts\python.exe -c "from pandamap.structure_io import merge_protein_ligand; merge_protein_ligand('example/VDR.pdbqt', 'example/L2.pdbqt', ligand_resname='LIG', pose=1, output_pdb='example/L2.pdb')"

.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --compare example\L2.pdb --diagrams none --diff-energy `
    --outdir example\pandamap_oneletter_difference
```

| Difference diagram | ΔΔE + steric volume delta |
|:---:|:---:|
| <a href="example/pandamap_oneletter_difference/VDR_L1_vs_L2_difference.png"><img src="example/pandamap_oneletter_difference/VDR_L1_vs_L2_difference.png" width="420"></a> | <a href="example/pandamap_oneletter_difference/VDR_L1_vs_L2_diff_energy.png"><img src="example/pandamap_oneletter_difference/VDR_L1_vs_L2_diff_energy.png" width="420"></a> |
| Shared / L1-only / L2-only contacts on one layout | Per-atom and per-residue ΔΔE waterfall with cavity/steric volume change |

### 🎬 3D viewer and Three.js cinema

```powershell
# Self-contained 3Dmol.js viewer (3Dmol.js embedded, works offline)
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --3d --3d-offline --outdir example\pandamap_oneletter_3d

# Three.js PBR Cinema Viewer
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --cinema --outdir example\pandamap_oneletter_cinema
```

| 3Dmol viewer (`pandamap_oneletter_3d`) | Three.js cinema (`pandamap_oneletter_cinema`) |
|:---:|:---:|
| <a href="example/pandamap_oneletter_3d/VDR_L1_interactions_3d.png"><img src="example/pandamap_oneletter_3d/VDR_L1_interactions_3d.png" width="380"></a> | <a href="example/pandamap_oneletter_cinema/VDR_L1_interactions_3d.png"><img src="example/pandamap_oneletter_cinema/VDR_L1_interactions_3d.png" width="380"></a> |
| [interactive 3D viewer](example/pandamap_oneletter_3d/VDR_L1_3d_visualization.html) · [modern](example/pandamap_oneletter_3d/VDR_L1_interactions.png) · [classic](example/pandamap_oneletter_3d/VDR_L1_interactions_classic.png) | [cinema viewer](example/pandamap_oneletter_cinema/VDR_L1_interactions_cinema.html) · [modern](example/pandamap_oneletter_cinema/VDR_L1_interactions.png) · [classic](example/pandamap_oneletter_cinema/VDR_L1_interactions_classic.png) |

The `.html` files are the deliverables; the matching PNGs in those folders are
the static diagrams written by the same run.

### 📰 Publication plate

```powershell
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --pub-figure --journal nature `
    --outdir example\pandamap_oneletter_publication
```

<p align="center">
  <a href="example/pandamap_oneletter_publication/VDR_L1_interactions_pub_nature.png"><img src="example/pandamap_oneletter_publication/VDR_L1_interactions_pub_nature.png" alt="Nature double-column publication plate for VDR with L1" width="820"></a>
  <br>
  <sub><b>Publication plate</b> (<code>--pub-figure --journal nature</code>): 2D map with pocket contour, contact matrix, geometry validation and per-residue profile, plus an auto-generated caption (<a href="example/pandamap_oneletter_publication/VDR_L1_interactions_pub_nature_caption.txt">caption</a>). Editable vector version: <a href="example/pandamap_oneletter_publication/publication_plate.svg">publication_plate.svg</a> (<a href="example/pandamap_oneletter_publication/publication_plate_caption.txt">plate caption</a>).</sub>
</p>

The same run also writes the three standard diagrams into that folder:

| Modern 2D | Classic | 3D contacts |
|:---:|:---:|:---:|
| <a href="example/pandamap_oneletter_publication/VDR_L1_interactions.png"><img src="example/pandamap_oneletter_publication/VDR_L1_interactions.png" width="270"></a> | <a href="example/pandamap_oneletter_publication/VDR_L1_interactions_classic.png"><img src="example/pandamap_oneletter_publication/VDR_L1_interactions_classic.png" width="270"></a> | <a href="example/pandamap_oneletter_publication/VDR_L1_interactions_3d.png"><img src="example/pandamap_oneletter_publication/VDR_L1_interactions_3d.png" width="270"></a> |

Journal presets are exact double-column widths: `nature` 183×146 mm
(default), `jmc`/`acs` 178×142, `science` 175×140, `cell` 174×139. Give
`--pub-figure` a path ending in `.svg` or `.pdf` for vector output with editable
text.

### 📤 Exports

```powershell
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --diagrams none --report `
    --export network vega plotly tikz chimerax pymol `
    --outdir example\pandamap_oneletter_exports
```

Real exports in
[`example/pandamap_oneletter_exports/`](example/pandamap_oneletter_exports):

| Format | File |
|---|---|
| Offline draggable network | [`VDR_L1_interactions_network.html`](example/pandamap_oneletter_exports/VDR_L1_interactions_network.html) |
| Vega-Lite spec + page | [`VDR_L1_interactions_vega.vl.json`](example/pandamap_oneletter_exports/VDR_L1_interactions_vega.vl.json), [`VDR_L1_interactions_vega.html`](example/pandamap_oneletter_exports/VDR_L1_interactions_vega.html) |
| Plotly JSON + page | [`VDR_L1_interactions_plotly.json`](example/pandamap_oneletter_exports/VDR_L1_interactions_plotly.json), [`VDR_L1_interactions_plotly.html`](example/pandamap_oneletter_exports/VDR_L1_interactions_plotly.html) |
| LaTeX / TikZ | [`VDR_L1_interactions_tikz.tex`](example/pandamap_oneletter_exports/VDR_L1_interactions_tikz.tex) |
| ChimeraX scene | [`VDR_L1_interactions_chimerax.cxc`](example/pandamap_oneletter_exports/VDR_L1_interactions_chimerax.cxc) + [`..._chimerax_complex.pdb`](example/pandamap_oneletter_exports/VDR_L1_interactions_chimerax_complex.pdb) |
| PyMOL scene | [`VDR_L1_interactions_pymol.pml`](example/pandamap_oneletter_exports/VDR_L1_interactions_pymol.pml) + [`..._pymol_complex.pdb`](example/pandamap_oneletter_exports/VDR_L1_interactions_pymol_complex.pdb) |
| Text report | [`VDR_L1_interactions_report.txt`](example/pandamap_oneletter_exports/VDR_L1_interactions_report.txt) |
| Interpretation summary | [`interpretation_summary.txt`](example/pandamap_oneletter_exports/interpretation_summary.txt) |

Generating the scripts needs no extra software. The PyMOL scene can be rendered
headlessly to PNG with [`Extra/render_interactions.py`](#rendering-pymol-interaction-scenes)
(or [`run_render_interactions.bat`](run_render_interactions.bat)); rendering the
ChimeraX scene requires ChimeraX.

### 📊 Docking campaign and SAR landscape

```powershell
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt `
    --all-poses --residue-notation one-letter --outdir example\pandamap_oneletter_campaign
```

<p align="center">
  <a href="example/pandamap_oneletter_campaign/campaign_sar_landscape.png"><img src="example/pandamap_oneletter_campaign/campaign_sar_landscape.png" alt="Campaign SAR landscape for the L1 poses" width="820"></a>
  <br>
  <sub><b>Campaign SAR landscape</b> (<code>--all-poses</code>): hierarchically clustered pose × pocket-residue glyph matrix, docking score vs. <code>AtomicDockExplain</code> ΔE, and consensus anchor conservation. Per-pose diagrams are in <a href="example/pandamap_oneletter_campaign">the same folder</a>; combined tables are <a href="example/pandamap_oneletter_campaign/batch_summary.csv">batch_summary.csv</a> and <a href="example/pandamap_oneletter_campaign/batch_interactions.csv">batch_interactions.csv</a>.</sub>
</p>

| L1 pose 1 | L1 pose 2 | L1 pose 3 | L1 pose 4 |
|:---:|:---:|:---:|:---:|
| <a href="example/pandamap_oneletter_campaign/L1_pose1/L1_pose1_interactions.png"><img src="example/pandamap_oneletter_campaign/L1_pose1/L1_pose1_interactions.png" width="205"></a> | <a href="example/pandamap_oneletter_campaign/L1_pose2/L1_pose2_interactions.png"><img src="example/pandamap_oneletter_campaign/L1_pose2/L1_pose2_interactions.png" width="205"></a> | <a href="example/pandamap_oneletter_campaign/L1_pose3/L1_pose3_interactions.png"><img src="example/pandamap_oneletter_campaign/L1_pose3/L1_pose3_interactions.png" width="205"></a> | <a href="example/pandamap_oneletter_campaign/L1_pose4/L1_pose4_interactions.png"><img src="example/pandamap_oneletter_campaign/L1_pose4/L1_pose4_interactions.png" width="205"></a> |

### ⚡ Biophysics: ESP, escape tunnel, wiring

```powershell
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --diagrams esp tunnel wiring `
    --outdir example\pandamap_oneletter_biophys
```

| Electrostatic complementarity (`esp`) | Escape tunnel & bottleneck river | Secondary-structure wiring |
|:---:|:---:|:---:|
| <a href="example/pandamap_oneletter_biophys/VDR_L1_interactions.png"><img src="example/pandamap_oneletter_biophys/VDR_L1_interactions.png" width="285"></a> | <a href="example/pandamap_oneletter_biophys/VDR_L1_interactions_tunnel.png"><img src="example/pandamap_oneletter_biophys/VDR_L1_interactions_tunnel.png" width="285"></a> | <a href="example/pandamap_oneletter_biophys/VDR_L1_interactions_wiring.png"><img src="example/pandamap_oneletter_biophys/VDR_L1_interactions_wiring.png" width="285"></a> |
| Protein ESP + E-field lines & EC halos | 3D widest-path egress, wall polarity, gatekeeper residues | Motif clamp + second-shell salt bridges / H-bond relays |

The electrostatic complementarity plate and its sortable table are in
[`VDR_L1_interactions.html`](example/pandamap_oneletter_biophys/VDR_L1_interactions.html).

### 🔋 Energy attribution, LIGSITE lattice and SAR spectrum

```powershell
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --diagrams energy lattice spectrum `
    --outdir example\pandamap_oneletter_energy
```

| Atomic energy attribution (`..._interactions.png`) | Pocket-grid lattice | SAR spectrum |
|:---:|:---:|:---:|
| <a href="example/pandamap_oneletter_energy/VDR_L1_interactions.png"><img src="example/pandamap_oneletter_energy/VDR_L1_interactions.png" width="285"></a> | <a href="example/pandamap_oneletter_energy/VDR_L1_interactions_lattice.png"><img src="example/pandamap_oneletter_energy/VDR_L1_interactions_lattice.png" width="285"></a> | <a href="example/pandamap_oneletter_energy/VDR_L1_interactions_spectrum.png"><img src="example/pandamap_oneletter_energy/VDR_L1_interactions_spectrum.png" width="285"></a> |
| Additive per-atom & residue ΔE | 1 Å LIGSITE PSP cavity lattice | 5-track burial / growth / leverage / B-factor |

Interactive companions: [`VDR_L1_interactions.html`](example/pandamap_oneletter_energy/VDR_L1_interactions.html) (energy table) and [`VDR_L1_interactions_spectrum.html`](example/pandamap_oneletter_energy/VDR_L1_interactions_spectrum.html) (spectrum table).

### 💊 Medicinal chemistry overlays: growth, strain, selectivity, Mollweide

```powershell
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --diagrams growth strain selectivity mollweide `
    --outdir example\pandamap_oneletter_medchem
```

| Growth vectors & steric walls | Torsion strain & entropy |
|:---:|:---:|
| <a href="example/pandamap_oneletter_medchem/VDR_L1_interactions.png"><img src="example/pandamap_oneletter_medchem/VDR_L1_interactions.png" width="420"></a> | <a href="example/pandamap_oneletter_medchem/VDR_L1_interactions_strain.png"><img src="example/pandamap_oneletter_medchem/VDR_L1_interactions_strain.png" width="420"></a> |
| Emerald subpocket cones, solvent exits & hatched steric bumpers | CSD dihedral gauges + MD −TΔS |

| Selectivity & resistance | 360° Mollweide pocket |
|:---:|:---:|
| <a href="example/pandamap_oneletter_medchem/VDR_L1_interactions_selectivity.png"><img src="example/pandamap_oneletter_medchem/VDR_L1_interactions_selectivity.png" width="420"></a> | <a href="example/pandamap_oneletter_medchem/VDR_L1_interactions_mollweide.png"><img src="example/pandamap_oneletter_medchem/VDR_L1_interactions_mollweide.png" width="420"></a> |
| Family conservation & clinical variants | Equal-area 4π sr cavity globe |

Interactive companions: [`growth`](example/pandamap_oneletter_medchem/VDR_L1_interactions.html) · [`strain`](example/pandamap_oneletter_medchem/VDR_L1_interactions_strain.html) · [`selectivity`](example/pandamap_oneletter_medchem/VDR_L1_interactions_selectivity.html).

### 🎞️ Pocket stratigraphy, peel-back dome, X-ray tomography and GIF movies

```powershell
.\.venv\Scripts\pandamap.exe --protein example\VDR.pdbqt --ligand example\L1.pdbqt --pose 1 `
    --residue-notation one-letter --diagrams strata peel xray `
    --strata-movie --peel-movie --xray-movie `
    --outdir example\pandamap_oneletter_movies
```

| Stratigraphy explode | Peel-back dome | X-ray CT scan |
|:---:|:---:|:---:|
| <a href="example/pandamap_oneletter_movies/VDR_L1_interactions_strata_explode.gif"><img src="example/pandamap_oneletter_movies/VDR_L1_interactions_strata_explode.gif" width="270"></a> | <a href="example/pandamap_oneletter_movies/VDR_L1_interactions_peel_movie.gif"><img src="example/pandamap_oneletter_movies/VDR_L1_interactions_peel_movie.gif" width="270"></a> | <a href="example/pandamap_oneletter_movies/VDR_L1_interactions_xray_scan.gif"><img src="example/pandamap_oneletter_movies/VDR_L1_interactions_xray_scan.gif" width="270"></a> |
| Roof / ligand core / floor separation | Radial roof-collar peel | Live CT/MRI Z-plane sweep |

Static versions are [`strata`](example/pandamap_oneletter_movies/VDR_L1_interactions.png),
[`peel`](example/pandamap_oneletter_movies/VDR_L1_interactions_peel.png) and
[`xray`](example/pandamap_oneletter_movies/VDR_L1_interactions_xray.png); the
interactive [`strata` Explode Slider](example/pandamap_oneletter_movies/VDR_L1_interactions.html)
and [`xray` CT Z-plane scrubber](example/pandamap_oneletter_movies/VDR_L1_interactions_xray.html)
are the companion pages. The GIFs are generated with Pillow, so no
`ffmpeg` is required.

### 🧬 Three-ligand sequence comparison (VDR + L1 / L2 / L3)

<p align="center">
  <a href="example/sequence_compare_VDR_L1_L2_L3/sequence_track_comparison.png"><img src="example/sequence_compare_VDR_L1_L2_L3/sequence_track_comparison.png" alt="Sequence-track comparison for VDR with ligands L1, L2 and L3" width="860"></a>
  <br>
  <sub><b>Three-ligand sequence comparison</b> (<code>Extra\sequence_track_compare.py</code>): one shared VDR sequence row and one interaction row per ligand. L1, L2 and L3 make 5, 2 and 3 contacts on 4, 2 and 3 residues. Full CSVs are in <a href="example/sequence_compare_VDR_L1_L2_L3">sequence_compare_VDR_L1_L2_L3</a>; see <a href="#sequence-track-comparison-two-or-three-ligands">the dedicated section</a> for the script options.</sub>
</p>

### 🧬 Two-ligand sequence comparison (VDR + L1 / L2, three-letter labels)

<p align="center">
  <a href="example/sequence_compare_VDR_L1_L2/VDR_L1_L2_interactions_sequence.png"><img src="example/sequence_compare_VDR_L1_L2/VDR_L1_L2_interactions_sequence.png" alt="Two-ligand sequence-track comparison for VDR with ligands L1 and L2, three-letter labels" width="860"></a>
  <br>
  <sub><b>Two-ligand sequence comparison</b> (<code>Extra\sequence_track_compare.py</code> with two ligand files and <code>--notation three-letter</code>): three-letter contact labels over a one-letter shared sequence row. Full CSVs and the figure are in <a href="example/sequence_compare_VDR_L1_L2">sequence_compare_VDR_L1_L2</a>.</sub>
</p>

---

## Reproducing everything

[`generate_all.bat`](generate_all.bat) reproduces every output described here
with the local `.venv` (no external tools, no RDKit, DSSP or ffmpeg needed):

```bat
generate_all.bat [receptor.pdbqt] [ligand_poses.pdbqt] [comparison_ligand.pdbqt]
```

With no arguments it runs inside `example\` using `VDR.pdbqt` as the receptor,
`L1.pdbqt` as the main ligand and `L2.pdbqt` as the comparison ligand, and writes
every output into that folder. The optional third argument is a second docking
result against the same receptor; step 5 compares pose 1 of the main ligand with
pose `COMPARE_POSE` of that result. If it is omitted, step 5 prints a skip
message and the other 13 steps still run.

Editable variables at the top of the BAT:

| Variable | Default | Meaning |
|---|---|---|
| `NOTATION` | `one-letter` | Residue label style passed to every command (`three-letter` restores the original style) |
| `JOURNAL` | `nature` | Publication plate preset (`nature`, `jmc`, `acs`, `science`, `cell`) |
| `COMPARE_POSE` | `1` | Pose of the comparison ligand used to build the second complex |
| `PY` / `PANDAMAP` | `%~dp0.venv\Scripts\...` | Local interpreter and CLI |

The 14 steps and their output folders:

| # | Step | Output |
|---|---|---|
| 1 | Pose list and scores | `pandamap_pose_list.txt` |
| 2 | Base diagrams + report/CSV/JSON/plots | `pandamap_oneletter\` |
| 3 | 8 extra diagrams (chord PNG + HTML) | `pandamap_oneletter_extra\` |
| 4 | Section + atlas (PNG + HTML) | `pandamap_oneletter_section_atlas\` |
| 5 | Difference + ΔΔE map: L1 pose 1 vs L2 pose 1 | `pandamap_oneletter_difference\` |
| 6 | 3Dmol + Three.js cinema viewers | `pandamap_oneletter_3d\`, `pandamap_oneletter_cinema\` |
| 7 | All poses + campaign SAR landscape | `pandamap_oneletter_campaign\` |
| 8 | ESP / tunnel / wiring | `pandamap_oneletter_biophys\` |
| 9 | Energy / lattice / spectrum | `pandamap_oneletter_energy\` |
| 10 | Growth / strain / selectivity / Mollweide | `pandamap_oneletter_medchem\` |
| 11 | Strata / peel / X-ray plates + 3 GIF movies | `pandamap_oneletter_movies\` |
| 12 | Publication plate PNG + SVG + captions | `pandamap_oneletter_publication\` |
| 13 | Validation report + network/Vega/Plotly/TikZ/ChimeraX/PyMOL | `pandamap_oneletter_exports\` |
| 14 | Dark style + pocket contour + nearby + strict H-bond | `pandamap_oneletter_styles\` |

After step 14 the script calls `Extra\summarize_interpretation.py`, which writes
the interpretation summaries. To render the PyMOL scene exported in step 13,
run [`run_render_interactions.bat`](run_render_interactions.bat), which writes
the interaction and plain views with one-letter labels to
`example\Render_Interactions\`.

The pose list for the example is
[`example/pandamap_pose_list.txt`](example/pandamap_pose_list.txt):

```
Pose  Ligand  Atoms   Docking score
1     L1      29      -8.45 kcal/mol
2     L1      29      -8.22 kcal/mol
3     L1      29      -7.39 kcal/mol
4     L1      29      -7.38 kcal/mol
```

### Three-letter output set: `generate_all_three-letter.bat`

[`generate_all_three-letter.bat`](generate_all_three-letter.bat) runs the same 14
steps with `NOTATION=three-letter`, so residue labels keep their three-letter
names (`TYR 295` instead of `Y295`), and writes every output into
`pandamap_threeletter*` folders instead of `pandamap_oneletter*`:

```bat
generate_all_three-letter.bat [receptor.pdbqt] [ligand_poses.pdbqt] [comparison_ligand.pdbqt]
```

It takes the same arguments and editable variables as `generate_all.bat`
(`NOTATION=three-letter`, `JOURNAL=nature`, `COMPARE_POSE=1`) and defaults to
`example\VDR.pdbqt`, `L1.pdbqt` and `L2.pdbqt`. Its 14 output folders are the
same ones listed above with `oneletter` replaced by `threeletter`:

```
pandamap_threeletter\               pandamap_threeletter_extra\
pandamap_threeletter_section_atlas\ pandamap_threeletter_difference\
pandamap_threeletter_3d\            pandamap_threeletter_cinema\
pandamap_threeletter_campaign\      pandamap_threeletter_biophys\
pandamap_threeletter_energy\        pandamap_threeletter_medchem\
pandamap_threeletter_movies\        pandamap_threeletter_publication\
pandamap_threeletter_exports\       pandamap_threeletter_styles\
```

Before writing, it deletes the previous `pandamap_threeletter*` folders (the
`pandamap_oneletter*` folders are left untouched), and at the end it passes
those 14 folders explicitly to `Extra\summarize_interpretation.py`, whose
default without arguments is `pandamap_oneletter*`. Like `generate_all.bat`, it
writes `pandamap_pose_list.txt`, `pandamap_interpretation_summary.txt` and the
merged comparison complex (`L2.pdb`) in the working directory, so use a
different working folder if you want to keep both runs' shared files.

---

## Web app

**PandaMap-Extra ver. 1 — Docking interaction visualization** is a minimal
local web app for users who do not want to type commands. It lives in
[`pandamap_extra_app/`](pandamap_extra_app/) (`app.py`, `run_app.bat`,
`README.md`), uses only the Python standard library under the project
`.venv`, and does not modify any existing project file: it runs the same
commands as `generate_all.bat` / `generate_all_three-letter.bat` plus the
[`Extra/`](Extra) scripts, as subprocesses.

Launch it from the project root:

```powershell
.\pandamap_extra_app\run_app.bat
```

This starts a server at <http://127.0.0.1:8765> and opens it in your
browser (pass `--no-browser` or a port number to change that). The page asks
for only four things (pose 1 is always used):

| Input | Meaning |
|---|---|
| Working folder | Folder containing the input PDBQT files; all outputs are written there |
| Receptor | Receptor PDBQT file |
| Ligands 1–3 | Docked ligand PDBQT files; ligand 1 is required, 2 and 3 are optional |
| Amino-acid notation | One-letter (e.g. `Y295`) or three-letter (e.g. `TYR 295`) |

When a working folder is selected, its PDBQT files populate the receptor
and ligand dropdown lists — with **no file preselected**, so you choose each
one from the list (or with “Browse…”, a native Windows dialog). Once you
press **Run calculations**, the page shows a progress bar, the list of
commands being calculated with their status, the currently running command
and a live log; when it finishes it simply says so. It does not list output
files — check the working folder. Only one run at a time is allowed.

What it runs, in order:

1. All 14 step groups of `generate_all.bat` /
   `generate_all_three-letter.bat` (according to the chosen notation):
   pose list, base diagrams/report/CSV/JSON, extra diagram suites,
   section/atlas, difference map (ligand 2 vs ligand 1, merged complex +
   ΔΔE — skipped when only one ligand is given), 3D viewer, cinema viewer,
   docking campaign, biophysics, energy, med-chem, movies, publication
   plate (`nature` journal preset, as in the BAT files), validation report
   and exports, and the dark style/QC variant.
2. `Extra/summarize_interpretation.py` (the final BAT step).
3. `Extra/sequence_track_compare.py` when two or three ligands are given
   (nothing to compare with a single ligand), writing
   `sequence_compare_<receptor>_<ligands>\` in the working folder.
4. `Extra/render_interactions.py` on the exported PyMOL scene
   (`--oneletter` only for one-letter notation), writing the interaction
   and plain views to `Render_Interactions\`.

Like the BAT files, a new run first deletes the previous
`pandamap_oneletter*` / `pandamap_threeletter*` folders in the working
folder. The same app is also available as a single-file Windows EXE with
everything bundled inside (see [Windows EXE app](#windows-exe-app) below).
See [`pandamap_extra_app/README.md`](pandamap_extra_app/README.md) for
details.

---

## Windows EXE app

The web app above is also compiled into a **single-file Windows EXE**,
`PandaMap-Extra-v1.exe`, with
**everything inside and no external dependencies**: the web server, the
PandaMap package and its dependencies (NumPy, Matplotlib, BioPython, …),
the [`Extra/`](Extra) scripts and headless PyMOL are all bundled in the one
file (≈114 MB, PyInstaller `--onefile`). No Python installation, no `.venv`
and no project folder are needed — copy the EXE alone anywhere, double-click
it, and it opens the same page at <http://127.0.0.1:8765> (pass
`--no-browser` or a port number as the first argument to change that). The
inputs and outputs are identical to the [web app](#web-app): working
folder, receptor, 1–3 ligands, one-/three-letter notation, all results
written to the chosen working folder.

> **📥 Download:** the EXE (≈114 MB) exceeds GitHub's 100 MB per-file limit,
> so it is **not in this repository** — download `PandaMap-Extra-v1.exe` as
> an asset of release
> [v1.4.0](https://github.com/muntisa/PandaMap-Extra/releases/tag/v1.4.0).
> The source to rebuild it yourself is in
> [`PandaMapExtraApp_EXE/`](PandaMapExtraApp_EXE/) (see below).

Because it is a one-file build, the bundle is extracted to a temporary
folder on each launch (the first start takes a few seconds), and the EXE
re-invokes itself in hidden internal modes for each calculation step —
`--pm-cli` (PandaMap CLI), `--pm-run` (bundled `Extra/` scripts),
`--pm-merge` (comparison complex), `--pm-browse` (file dialogs) and `-cq`
(headless PyMOL rendering) — so no external tool is ever called.

To rebuild it (PyInstaller is installed in the project `.venv`):

```powershell
.\PandaMapExtraApp_EXE\build_exe.bat
```

The frozen-aware source is `PandaMapExtraApp_EXE/app.py` (a copy of
`pandamap_extra_app/app.py`, which remains the non-frozen web app); see
[`PandaMapExtraApp_EXE/README.md`](PandaMapExtraApp_EXE/README.md) for
details. Tested standalone (EXE alone in a neutral folder, VDR + L1/L2/L3,
one-letter): 18/18 steps, 0 failed, including the PyMOL renders.

---

## Command-line reference

```
pandamap [<structure_file> ...] [options]

Positional arguments:
  structure_file          PDB, mmCIF/CIF or PDBQT file. Several files, or a
                          folder, run in batch mode (optional when using --protein)

Receptor & ligand:
  -p, --protein FILE      Protein/receptor structure file (PDB, mmCIF/CIF, PDBQT)
                          when loading receptor and ligand from separate files
  -l, --ligand NAME|PATH  Ligand residue name (case-insensitive; default: auto-detect
                          largest non-solvent HETATM), OR path to a separate ligand
                          file/folder (.pdbqt, .sdf, .mol, .mol2, .pdb, .cif)
  --ligand-file FILE      Explicit separate ligand file or folder to merge with the
                          receptor (keeps --ligand free to override residue name)
  --pose N                1-based pose index for multi-pose separate ligand files
                          (.pdbqt, .sdf, .mol2, multi-MODEL .pdb; default: 1)
  --all-poses             Screen every pose in a multi-pose separate ligand file
                          in batch mode
  --chain ID              Chain of the ligand, when it occurs more than once
  --resnum N              Residue number of the ligand, when it occurs more than once
  --list-ligands          List candidate ligands (or docked poses + scores) and exit

Output location:
  -o, --output FILE       Main image path; the extension selects the format
                          (.png, .svg, .pdf)
  -O, --outdir DIR        Folder for all outputs (created if needed)
  -q, --quiet             Print only warnings and errors

Diagrams:
  -d, --diagrams STYLE [STYLE ...]
                          modern, classic, 3d, chord, hydration, contour,
                          pharmacophore, rdkit, matrix, sequence, flow,
                          geometry, section, atlas, mollweide, strata, peel,
                          xray, energy, lattice, spectrum, growth, strain,
                          selectivity, esp, tunnel, wiring, metallo, covalent,
                          ternary, confidence, all or none
                          (default: modern, classic and 3d for one structure,
                          modern in batch mode). The first is written to
                          --output; the others get a _<style> suffix
  --strata-movie [FILE]   Render a smooth looping animated GIF exploding and
                          closing the 3-Layer Pocket Stratigraphy
  --peel-movie [FILE]     Render a smooth looping animated GIF radially peeling
                          open and closing the Azimuthal Peel-Back Pocket Dome
  --xray-movie [FILE]     Render a smooth looping animated GIF sweeping a live
                          CT/MRI Z-plane from -4 Å through 0 Å to +4 Å
  --section-color MODE    Pocket-wall colouring for --diagrams section:
                          mineral_chemistry (default) or mineral
  --atlas-projection MODE Projection for --diagrams atlas: ortho (default) or
                          mollweide (360° equal-area spherical cavity map)
  --gist FILE             RustWater / GIST hydration-site thermodynamics file
                          (.json, .csv, .tsv, .pdb, or .dx) for hydration map
  --selectivity-data FILE Custom JSON of family conservation % and clinical
                          resistance mutations for --diagrams selectivity
  --uniprot ID            Optional UniProt accession for live resistance-variant
                          enrichment in --diagrams selectivity
  --no-pocket-hydrophobic Hide hydrophobic / alkyl-pi lines on section, atlas,
                          mollweide, strata, peel & xray
  --no-interactive        Skip companion interactive .html pages for chord,
                          section, atlas, strata, xray, energy, spectrum,
                          growth, strain, selectivity, and esp
  --smiles SMILES         Ligand SMILES bond-order template for --diagrams rdkit
  -e, --export FORMAT [...]
                          network (offline draggable HTML), cinema (Three.js
                          PBR Cinema Viewer HTML), tikz (LaTeX), chimerax
                          (.cxc), pymol (.pml), vega, plotly
  --compare FILE          Difference diagram against a second complex
  --diff-energy           Also draw Dual-Complex ΔΔE & Steric Volume-Delta
                          Autopsy plate when paired with --compare FILE
  --morph                 Draw Apo-to-Holo Induced-Fit Pocket Morph map when
                          paired with --compare APO_FILE (ligand-free apo ok)
  --merge                 Draw FBDD Fragment Merging & Linker-Vector Blueprint
                          when paired with --compare FRAG2_FILE
  --compare-ligand NAME   Optional ligand residue name inside --compare FILE
  --no-campaign-plot      Skip campaign_sar_landscape.png in batch / --all-poses
  --show-nearby           Also show binding-site residues that have no specific
                          interaction (modern diagram)
  --pocket-contour        Draw the smooth binding-pocket pharmacophore contour
                          envelope on the modern 2D diagram
  --plddt                 Overlay AlphaFold 3 / Boltz / Chai-1 pLDDT confidence
                          from structure B-factors onto the modern 2D diagram
  --confidence PATH       Overlay pLDDT, interface PAE, ipTM & pTM from an AF3
                          JSON, Boltz NPZ/JSON/dir, or Chai-1 scores NPZ
  -c, --color-scheme NAME Colours of the diagrams: default, colorblind,
                          monochrome, dark, publication, or a JSON file
  --no-3d-cues            Disable depth cues in the classic diagram
  --dpi DPI               Image resolution (default: 300)
  -t, --title TEXT        Custom diagram title

Reports and data:
  -r, --report            Plain-text interaction report
  --report-file FILE      Path for the text report
  --validate              Add the VALIDATION section to the text report
                          (implies --report; also lands in --json)
  --plots [FILE]          Five-panel summary figure built around the 2D map
                          (.png, .pdf or .svg)
  --pub-figure [FILE]     Journal-ready 4-panel Publication Plate + caption
  --journal PRESET        Column-width preset: nature, jmc, acs, science, cell
  --csv [FILE]            Every interaction as a CSV row
  --json [FILE]           The whole analysis as JSON (adds the interaction
                          score when --score is given)
  --score                 Print the empirical interaction score and its
                          breakdown (--deltaG is the older name)
  --residue-notation STYLE
                          Residue label style for every human-facing output:
                          three-letter (default, e.g. TYR 295) or one-letter
                          (e.g. Y295)

Interactive 3D viewers:
  --3d                    Write the interactive 3Dmol.js HTML viewer
  --3d-offline            The same, with 3Dmol.js embedded for offline use
  --3d-output FILE        Path for the 3Dmol.js HTML file
  --cinema                Write the standalone Three.js PBR Cinema Viewer HTML
                          (Floor/Roof split ribbons, live Roof Explode slider,
                          Retina residue labels, multi-pose animation)
  --cinema-output FILE    Path for the Cinema Viewer HTML file (implies --cinema)
  --width PX, --height PX Viewer size in pixels (default: 800 x 600)
  --no-surface            Hide the protein surface

Detection:
  --strict-halogens       Restrict halogen bonds to Cl/Br/I (see below)
  --strict-hbond-geometry Also apply the heavy-atom angular proxy to
                          structures without explicit hydrogens
  --water-distance-only   Accept water bridges on distances alone (no angle
                          test at the water)

MD trajectory / docking ensemble (Rust engine):
  -x, --traj FILE         MD trajectory file (OpenMM/CHARMM/NAMD .dcd, OpenMM
                          .h5/.hdf5, GROMACS .xtc, AMBER NetCDF .nc/.ncdf/.ncrst,
                          AMBER .mdcrd/.rst7) analysed with PDB, GRO, AMBER
                          PRMTOP/PARM7, or PDBQT topology
  --every INTERVAL        Render snapshot maps at a simulation time interval
                          (e.g. 1ns, 10ns, 500ps)
  --stride N              Render snapshots every Nth frame/pose (also runs
                          Rust analysis on multi-MODEL PDB / multi-pose PDBQT)
  --start TIME            Start of time window (e.g. 10ns, 5000ps)
  --end TIME              End of time window (e.g. 100ns, 50000ps)
  --dt-ps PS              Frame timestep in ps for multi-MODEL PDB/PDBQT
  --threads N             Worker threads for the Rust engine (0 = auto)
  --no-fingerprints       Skip writing trajectory_fingerprints.csv
  --no-timeline           Skip drawing trajectory_timeline.png
  --min-occupancy PCT     Minimum contact occupancy (%) shown on
                          trajectory_occupancy_map.png & trajectory_chord.png
                          (default: 10.0)
  --no-occupancy-map      Skip drawing trajectory_occupancy_map.png
  --no-chord              Skip drawing trajectory_chord.png / animated .html
  --no-microstates        Skip drawing trajectory_microstates.png (Markov
                          binding-mode microstates & φ contact correlation)
  --movie [FILE]          Render an animated 2D contact movie (.gif or .mp4;
                          default: <outdir>/trajectory_movie.gif)
  --chord-movie [FILE]    Render an animated MD chord movie (.gif or .mp4;
                          default: <outdir>/trajectory_chord_movie.gif)
  --movie-fps FPS         Frames per second for --movie / --chord-movie (default: 8)
  --movie-frames N        Maximum frames sampled for --movie / --chord-movie (default: 80)

Other:
  --debug                 Print the full traceback when an error occurs
  -v, --version           Show version
  -h, --help              Show help
```

### 📑 Batch mode

Give several files or a folder and PandaMap analyses each one, then writes two
combined tables to the output folder (`pandamap_batch` unless `--outdir` is
given):

| File | Contents |
|---|---|
| `batch_summary.csv` | One row per structure: ligand, number of contacts and residues, interaction score, and the count of each interaction type |
| `batch_interactions.csv` | One row per contact, with a `structure` column |
| `campaign_sar_landscape.png` | Hierarchically clustered pose × pocket-residue glyph matrix, docking score vs. `AtomicDockExplain` ΔE, and consensus anchor conservation (disable with `--no-campaign-plot`) |

```powershell
.\.venv\Scripts\pandamap.exe example\ --outdir example\screen --diagrams none
```

`--diagrams none` skips the images, which is much faster for screening. Each
structure's own outputs go into a sub-folder named after it. A structure that
fails is recorded in the summary with its error, and the run continues.

---

## Python API

```python
from pandamap import HybridProtLigMapper, list_ligands

print(list_ligands("example/VDR.pdbqt"))          # what ligands are in the file?

mapper = HybridProtLigMapper("example/VDR.pdbqt",
                             ligand_file="example/L1.pdbqt", ligand_pose=1)

# Everything in one call: the three diagrams and the text report
mapper.run_analysis(output_file="VDR_L1.png", generate_report=True,
                    report_file="VDR_L1_report.txt")
print(mapper.diagram_files)   # {'modern': ..., 'classic': ..., '3d': ...}

# Or step by step
mapper.detect_interactions()
mapper.visualize("VDR_L1_classic.png", style="classic")
mapper.visualize("VDR_L1_pharm.svg", style="pharmacophore")
mapper.visualize("VDR_L1_matrix.png", style="matrix")
mapper.export_interactions_csv("VDR_L1.csv")
mapper.export_interactions_json("VDR_L1.json")

# Summary figure and interaction score
mapper.generate_interaction_plots("VDR_L1_report.png")
result = mapper.interaction_score()
print(f"score {result['score']:.2f}: {result['interpretation']}")

# Raw contacts: BioPython atoms and residues
for itype, contacts in mapper.interactions.items():
    for c in contacts:
        print(itype, c["protein_residue"].resname, c["protein_atom"].get_name(),
              c["ligand_atom"].get_name(), round(c["distance"], 2))
```

Many structures at once (the Python form of batch mode):

```python
from pandamap import analyze_batch

result = analyze_batch(["example/"], output_dir="example/screen",
                       ligand_resname="LIG", diagrams=())   # no images: fastest
print(result["summary_csv"], result["interactions_csv"])
```

PandaMap prints nothing when used from Python. Its progress messages go to the
`pandamap` logger; to see them:

```python
import logging
logging.basicConfig(level=logging.INFO, format="%(message)s")
```

The upstream README documents many more APIs (trajectory analysis, exporters,
inference engines); the CLI reference and the diagram suites above apply
unchanged.

---

## How interactions are detected

PandaMap detects 15 interaction classes from distances and, where the
structure allows, angles:

| Interaction | Criterion | Reference |
|---|---|---|
| Hydrogen bond | 2.5–3.5 Å, D–H···A ≥ 100° | PLIP; Auffinger 2004 |
| Water bridge | ligand N/O ··· water ··· protein N/O, or through two waters; every leg 2.5–3.5 Å, angle at each water 71–140° (`--water-distance-only` drops the angle test) | PLIP |
| π–π stacking | 5.5 Å (atom–atom) | McGaughey 1998 |
| Hydrophobic | 4.0 Å | Bissantz 2010 |
| Ionic / salt bridge | 5.5 Å | Kumar & Nussinov 1999 |
| Halogen bond | 2.5–3.5 Å | Auffinger 2004 |
| Metal coordination | 2.8 Å | CSD surveys |
| Covalent | 1.2–2.1 Å, non-metal ligand atom | — |
| Repulsion | 4.0 Å | — |

Also detected: cation–π, π–cation, carbon–π, donor–π, amide–π and alkyl–π
contacts.

**🔎 Which contacts are reported.**

- *Hydrogen bonds, halogen bonds, metal coordination and covalent bonds* are
  reported per atom pair, so a residue can make more than one.
- *All other types* describe a group-level contact and are reported once per
  residue, at the closest atom pair.
- *No contact is listed twice.* A charge–charge contact is reported as ionic
  only, and a carbon–carbon pair is reported under the most specific class that
  fits: π–π stacking, then alkyl–π, then carbon–π, then hydrophobic.

**🧲 Metal ions.** A metal counts as a ligand interaction only when it is within
3 Å of a ligand atom, that is, when it bridges ligand and protein.

**💧 Solvent accessibility.** DSSP is used when installed; otherwise a built-in
geometric estimate. The result is the same on every run of the same file.

**✏️ Ligand drawing.** Structure files do not store bond orders, so double bonds
and aromatic rings are inferred from the 3D geometry. With RDKit installed the
2D layout comes from RDKit; without it the 3D pose is projected and tidied so
atoms do not overlap.

### 🔗 Hydrogen-bond geometry

- **Explicit hydrogens present:** the true D–H···A angle is measured and must
  exceed **100°** (PLIP's `HBOND_DON_ANGLE_MIN`).
- **No hydrogens (most X-ray structures):** distance only. A heavy-atom angular
  proxy is available via `--strict-hbond-geometry`, but it is off by default
  because without hydrogens it cannot tell donor from acceptor.

Each detected bond records `angle` and `angle_source` (`explicit_H` or
`heavy_atom`).

### ⚗️ Halogen bonds and fluorine

All four halogens — **F, Cl, Br and I** — are reported by default, matching
PLIP. Organic fluorine has a negligible σ-hole and is not a halogen-bond donor
in the strict Auffinger sense, so every halogen contact carries a
`halogen_element` field; `--strict-halogens` restricts detection to Cl/Br/I.

---

## Interaction score

`--score` (or `mapper.interaction_score()`) sums empirical per-interaction
weights, with one contribution per residue and type, a distance decay, and a
penalty for rotatable bonds. For VDR + L1:

```
--- Empirical interaction score ---
  Score: 3.13 (kcal/mol scale, not calibrated)
  Breakdown:
    hydrogen_bonds (n=1): -0.75
    hydrophobic (n=3): -0.86
    alkyl_pi (n=1): -0.17
    rotatable_bond_penalty (n=4): +2.00
----------------------------------
```

> **This is not a predicted binding free energy.** The weights are literature
> values that have not been fitted to measured affinities, and the sum does not
> track them. Use the score to compare poses or close analogues of the same
> ligand, and FEP, MM-GBSA or experiment for affinities.

`--deltaG` and `mapper.estimate_binding_affinity()` still work and return the
same number (also under the old key `dG_estimated`).

---

## Troubleshooting

- **"0 interactions detected" / only a few ligand atoms parsed from a PDBQT**:
  this is the Vina/GNINA duplicate atom names or mixed `ATOM`/`HETATM` records
  described [above](#pdbqt-reader-fix-and-ligand-display-names). Make sure you are
  running the patched `PandaMap/` clone
  (`pip install --force-reinstall --no-deps .\PandaMap`).
- **"Ligand 'XXX' not found"**: the message lists the ligands in the file; or run
  `--list-ligands`.
- **"No ligand (HETATM) found"**: the ligand must be stored as HETATM records.
- **Odd characters in a Windows console**: files are correct UTF-8; the console
  may show `?` for `Å`, `π` or `Δ`. Set `PYTHONUTF8=1` to fix the display.
- **Update notice**: PandaMap asks PyPI at most once a day whether a newer
  version exists. Set `PANDAMAP_NO_UPDATE_CHECK=1` to turn this off.
  (PandaMap-Extra is based on 4.15.0; upgrading PandaMap would replace these
  changes.)
- **`--compare` fails**: it needs a fully merged second complex, not a bare
  multi-pose PDBQT. Merge it first with `merge_protein_ligand()`.
- **PyMOL rendering fails / `pymol.exe` not found**: install the pinned
  dependencies with `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`
  (provides `pymol-open-source`), or pass `--pymol PATH` to
  `Extra\render_interactions.py`.
- **Anything else**: rerun with `--debug` for the full traceback.

---

## Citation

If you use PandaMap in your research, please cite the upstream work. If you use
the extra scripts, summaries or sequence-track comparison added in
PandaMap-Extra, please cite **PandaMap-Extra** as well.

```bibtex
@article{Panda2026PandaMap,
  author    = {Panda, Pritam Kumar},
  title     = {PandaMap: A Python Package for Comprehensive Visualization of
               Protein--Ligand Interaction Networks},
  journal   = {bioRxiv},
  year      = {2026},
  doi       = {10.64898/2026.08.06.743421},
  url       = {https://www.biorxiv.org/content/early/2026/08/09/2026.08.06.743421},
  publisher = {Cold Spring Harbor Laboratory}
}

@misc{Munteanu2026PandaMapExtra,
  author = {Munteanu, Cristian R.},
  title  = {PandaMap-Extra},
  year   = {2026},
  doi    = {10.5281/zenodo.25570664},
  orcid  = {0000-0002-5628-2268},
  url    = {https://github.com/muntisa/PandaMap-Extra},
  note   = {Modification of the original PandaMap,
            https://github.com/pritampanda15/PandaMap}
}
```

---

## Acknowledgments

### Programmer

- **Prof. Dr. Cristian R. Munteanu** — RNASA, CITIC, University of A Coruña,
  Spain · [ORCID: 0000-0002-5628-2268](https://orcid.org/0000-0002-5628-2268)

### Collaborators

- **Alejandro Pazos García** — PhD candidate at RNASA, CITIC, Computer Science
  Faculty, University of A Coruña (UDC), Spain
- **Dr. Iria Gómez-Touriño** — Professor at the University of Santiago de
  Compostela and PI of the
  [Immunity and Small Molecules Lab](https://cimus.usc.gal/es/grupo/immunity-and-small-molecules);
  affiliations: Centre for Research in Molecular Medicine and Chronic Diseases
  (CiMUS), University of Santiago de Compostela, and Santiago Health Research
  Institute Foundation (IDIS), Spain ·
  [ORCID: 0000-0001-6594-6110](https://orcid.org/0000-0001-6594-6110)
- **Lucía Mosquera Ferreiro** — PhD candidate at the Immunity and Small Molecules
  Lab; CiMUS, University of Santiago de Compostela and IDIS, Spain ·
  [ORCID: 0009-0009-6175-0829](https://orcid.org/0009-0009-6175-0829)
- **Ana Ramírez Iglesias** — PhD candidate at the Immunity and Small Molecules
  Lab; CiMUS, University of Santiago de Compostela and IDIS, Spain ·
  [ORCID: 0009-0002-9535-8138](https://orcid.org/0009-0002-9535-8138)

### Projects

PandaMap-Extra has been developed in the context of the following research
projects:

- **AMANTE-AI-Dock** — *Analyzing, Modelling and Testing the Chemical Risk of
  Synthetic Polymeric Materials - Artificial Intelligence-Enhanced Molecular
  Docking for Screening* (PID2025-175746OB-C32). Proyectos de Generación de
  Conocimiento, Convocatoria 2025 ([AEI call](https://www.aei.gob.es/convocatorias/buscador-convocatorias/proyectos-generacion-conocimiento-actuaciones-formacion-0/publicaciones)).
  IP: Cristian R. Munteanu
  ([ORCID: 0000-0002-5628-2268](https://orcid.org/0000-0002-5628-2268)).
- **Grant ED431C 2026/56** (Competitive Reference Groups, GRC), funded by
  Xunta de Galicia (Spain).
- **IMBIODIA** (`P225RT0026`) — *Red Iberoamericana de Multiómica e Inteligencia
  Artificial para la Identificación de Biomarcadores de Riesgo en Obesidad y
  Diabetes*.
  [CYTED – REDES](https://www.cyted.org/conteudo.php?idm=248&id_rede=589).
  Supervisor of the UDC group in the network: Cristian R. Munteanu.
- **Examining the role of self-metabolites as autoantigens in Type 1 Diabetes** —
  funded by [Breakthrough T1D](https://www.breakthrought1d.org/es/grants/spain/la-coruna/examining-the-role-of-self-metabolites-as-autoantigens-in-type-1-diabetes-self-mait1d/)
  (formerly JDRF, USA). IP: Prof. Iria Gómez-Touriño, CiMUS, Universidade de
  Santiago de Compostela; collaborator: Cristian R. Munteanu, RNASA, CITIC, UDC.

## License

MIT. See [LICENSE](LICENSE).
