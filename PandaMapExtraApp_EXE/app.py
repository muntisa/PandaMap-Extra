#!/usr/bin/env python
"""PandaMap-Extra ver. 1 - Docking interaction visualization (local web app).

A dependency-free (Python standard library only) web UI around the existing
PandaMap-Extra command-line workflow. It does not modify any project file:

* it runs the same commands as ``generate_all.bat`` /
  ``generate_all_three-letter.bat`` (14 groups, pose 1), parameterised by
  the chosen residue notation and by ligand 2 acting as the comparison
  ligand for the difference maps when present;
* it then runs ``Extra/sequence_track_compare.py`` when >= 2 ligands are
  given, and ``Extra/render_interactions.py`` on the exported PyMOL scene.

Everything is written to the user-selected working folder. Run it with the
project virtual environment, e.g.::

    .venv\\Scripts\\python.exe pandamap_extra_app\\app.py

and open http://127.0.0.1:8765 in a browser.
"""

from __future__ import annotations

import json
import os
import shlex
import shutil
import subprocess
import sys
import threading
import webbrowser
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

APP_DIR = Path(__file__).resolve().parent
ROOT = APP_DIR.parent
HOST, PORT = "127.0.0.1", 8765

# Frozen (PyInstaller onefile) support: the same EXE re-invokes itself as the
# PandaMap CLI (--pm-cli), as a Python-script runner for the bundled Extra/
# scripts (--pm-run), for the merge snippet (--pm-merge), for the browse
# dialog (--pm-browse) and as headless PyMOL (-cq <scene.pml>). This keeps
# the EXE fully self-contained: no external Python/PandaMap/PyMOL needed.
FROZEN = bool(getattr(sys, "frozen", False))
MEIPASS = Path(sys._MEIPASS) if FROZEN else None  # type: ignore[attr-defined]

VENV_PY = ROOT / ".venv" / "Scripts" / "python.exe"
VENV_PANDAMAP = ROOT / ".venv" / "Scripts" / "pandamap.exe"
PY = "__PY__"                # sentinel, resolved in resolve_argv()
PANDAMAP = "__PANDAMAP__"    # sentinel, resolved in resolve_argv()
EXTRA = (MEIPASS / "Extra") if FROZEN else (ROOT / "Extra")


def resolve_argv(argv: list[str]) -> list[str]:
    """Map sentinel command tokens to real argv (venv or frozen self)."""
    if not argv:
        return argv
    if argv[0] == "__PANDAMAP__":
        if FROZEN:
            return [sys.executable, "--pm-cli", *argv[1:]]
        exe = str(VENV_PANDAMAP) if VENV_PANDAMAP.exists() else "pandamap"
        return [exe, *argv[1:]]
    if argv[0] == "__PY__":
        if FROZEN:
            if len(argv) > 1 and argv[1] == "-c":  # merge snippet -> --pm-merge <rec> <lig> <pose> <out>
                return [sys.executable, "--pm-merge", *argv[3:]]
            return [sys.executable, "--pm-run", *argv[1:]]
        exe = str(VENV_PY) if VENV_PY.exists() else sys.executable
        return [exe, *argv[1:]]
    return argv
JOURNAL = "nature"  # fixed in v1, as in generate_all*.bat

# Output-folder suffixes of generate_all*.bat, relative to the notation prefix.
SUFFIXES = [
    "", "_extra", "_section_atlas", "_difference", "_3d", "_cinema",
    "_campaign", "_biophys", "_energy", "_medchem", "_movies",
    "_publication", "_exports", "_styles",
]

# --------------------------------------------------------------------------- #
# Job state
# --------------------------------------------------------------------------- #
class Job:
    def __init__(self) -> None:
        self.lock = threading.Lock()
        self.reset()

    def reset(self) -> None:
        with self.lock:
            self.state = "idle"          # idle|running|done|done_with_errors|error
            self.message = ""
            self.steps: list[dict] = []  # {label, status: pending|running|ok|failed|skipped, detail}
            self.current_command = ""
            self.log: deque[str] = deque(maxlen=400)
            self.failed = 0
            self.total = 0
            self.done_count = 0
            self.working = ""

    def snapshot(self) -> dict:
        with self.lock:
            return {
                "state": self.state, "message": self.message,
                "steps": [dict(s) for s in self.steps],
                "current_command": self.current_command,
                "log": list(self.log),
                "failed": self.failed, "total": self.total,
                "done_count": self.done_count, "working": self.working,
            }

    def log_line(self, line: str) -> None:
        with self.lock:
            self.log.append(line.rstrip())

    def set_step(self, idx: int, status: str, detail: str = "") -> None:
        with self.lock:
            self.steps[idx]["status"] = status
            if detail:
                self.steps[idx]["detail"] = detail
            if status in ("ok", "failed", "skipped"):
                self.done_count = sum(
                    1 for s in self.steps if s["status"] in ("ok", "failed", "skipped"))


JOB = Job()

# --------------------------------------------------------------------------- #
# Step plan: mirrors generate_all*.bat, then the Extra/ scripts
# --------------------------------------------------------------------------- #
def build_steps(cfg: dict) -> list[dict]:
    """Each step: label + list of argv lists (run in order, stop on failure)."""
    notation = cfg["notation"]                       # one-letter|three-letter
    prefix = "pandamap_oneletter" if notation == "one-letter" else "pandamap_threeletter"
    rec, lig1 = cfg["receptor"], cfg["ligands"][0]
    lig2 = cfg["ligands"][1] if len(cfg["ligands"]) > 1 else None
    work = Path(cfg["working"])
    base = [PANDAMAP, "--protein", str(rec), "--ligand", str(lig1),
            "--pose", "1", "--residue-notation", notation]

    def out(suffix: str) -> str:
        return f"{prefix}{suffix}"

    steps: list[dict] = [
        {"label": "Pose list and scores", "cmds": [[
            PANDAMAP, "--protein", str(rec), "--ligand", str(lig1),
            "--list-ligands"]], "stdout_file": "pandamap_pose_list.txt"},
        {"label": "Base diagrams, report, CSV/JSON and five-panel figure", "cmds": [
            base + ["--outdir", out(""), "--report", "--score", "--csv", "--json", "--plots"]]},
        {"label": "Extra diagrams (pharmacophore, contour, chord, matrix, sequence, flow, geometry, hydration)", "cmds": [
            base + ["--diagrams", "pharmacophore", "contour", "chord", "matrix",
                    "sequence", "flow", "geometry", "hydration", "--outdir", out("_extra")]]},
        {"label": "Tomographic section and orthographic atlas", "cmds": [
            base + ["--diagrams", "section", "atlas", "--outdir", out("_section_atlas")]]},
    ]

    if lig2:
        compare_pdb = work / (Path(lig2).stem + ".pdb")
        steps.append({"label": f"Difference map vs {Path(lig2).name} (merged complex + ΔΔE)", "cmds": [
            [PY, "-c",
             "import sys; from pandamap.structure_io import merge_protein_ligand; "
             "merge_protein_ligand(sys.argv[1], sys.argv[2], pose=int(sys.argv[3]), output_pdb=sys.argv[4])",
             str(rec), str(lig2), "1", str(compare_pdb)],
            [PANDAMAP, "--protein", str(rec), "--ligand", str(lig1), "--pose", "1",
             "--residue-notation", notation, "--compare", str(compare_pdb),
             "--diagrams", "none", "--diff-energy", "--outdir", out("_difference")],
        ]})
    else:
        steps.append({"label": "Difference map (needs a second ligand)", "cmds": [],
                      "skip_reason": "Only one ligand given."})

    steps += [
        {"label": "Interactive 3D viewer (3Dmol.js, offline)", "cmds": [
            base + ["--3d", "--3d-offline", "--outdir", out("_3d")]]},
        {"label": "Three.js cinema viewer", "cmds": [
            base + ["--cinema", "--outdir", out("_cinema")]]},
        {"label": "Docking campaign: all poses + SAR landscape", "cmds": [
            [PANDAMAP, "--protein", str(rec), "--ligand", str(lig1), "--all-poses",
             "--residue-notation", notation, "--outdir", out("_campaign")]]},
        {"label": "Biophysics diagrams (ESP, tunnel, wiring)", "cmds": [
            base + ["--diagrams", "esp", "tunnel", "wiring", "--outdir", out("_biophys")]]},
        {"label": "Energy decomposition, lattice and SAR spectrum", "cmds": [
            base + ["--diagrams", "energy", "lattice", "spectrum", "--outdir", out("_energy")]]},
        {"label": "Med-chem diagrams (growth, strain, selectivity, Mollweide)", "cmds": [
            base + ["--diagrams", "growth", "strain", "selectivity", "mollweide",
                    "--outdir", out("_medchem")]]},
        {"label": "Strata / peel / X-ray plates and movies", "cmds": [
            base + ["--diagrams", "strata", "peel", "xray", "--strata-movie",
                    "--peel-movie", "--xray-movie", "--outdir", out("_movies")]]},
        {"label": "Publication plate (PNG + SVG) and caption", "cmds": [
            base + ["--pub-figure", "--journal", JOURNAL, "--outdir", out("_publication")],
            base + ["--pub-figure", f"{out('_publication')}\\publication_plate.svg",
                    "--journal", JOURNAL, "--outdir", out("_publication")]]},
        {"label": "Validation report and exports (network, Vega, Plotly, TikZ, ChimeraX, PyMOL)", "cmds": [
            base + ["--diagrams", "none", "--report", "--export", "network", "vega",
                    "plotly", "tikz", "chimerax", "pymol", "--outdir", out("_exports")]]},
        {"label": "Dark style / QC variant of the modern diagram", "cmds": [
            base + ["--diagrams", "modern", "--color-scheme", "dark", "--pocket-contour",
                    "--show-nearby", "--strict-hbond-geometry", "--outdir", out("_styles")]]},
        {"label": "Automated interpretation summaries", "cmds": [
            [PY, str(EXTRA / "summarize_interpretation.py")]
            + [out(s) for s in SUFFIXES]]},
    ]

    if len(cfg["ligands"]) > 1:
        seq_out = "sequence_compare_" + "_".join(
            [Path(rec).stem] + [Path(p).stem for p in cfg["ligands"]])
        steps.append({"label": f"Sequence-track comparison ({len(cfg['ligands'])} ligands)", "cmds": [[
            PY, str(EXTRA / "sequence_track_compare.py"),
            *[str(p) for p in cfg["ligands"]],
            "--receptor", str(rec), "--pose", "1",
            "--notation", notation, "--outdir", seq_out]]})
    else:
        steps.append({"label": "Sequence-track comparison (needs ≥ 2 ligands)", "cmds": [],
                      "skip_reason": "Only one ligand given."})

    steps.append({"label": "PyMOL interaction renders", "cmds": [], "dynamic": "render",
                  "notation": notation, "prefix": prefix})
    return steps


def clean_previous(work: Path, notation: str, lig2_path: Path | None) -> None:
    prefix = "pandamap_oneletter" if notation == "one-letter" else "pandamap_threeletter"
    for suffix in SUFFIXES:
        target = work / f"{prefix}{suffix}"
        if target.is_dir():
            shutil.rmtree(target, ignore_errors=True)
    for name in ("pandamap_interpretation_summary.txt", "pandamap_pose_list.txt",
                 "compare_pose2.pdb", "compare_ligand_pose.pdb"):
        (work / name).unlink(missing_ok=True)
    if lig2_path:
        (work / (lig2_path.stem + ".pdb")).unlink(missing_ok=True)


def run_cmd(argv: list[str], work: Path, stdout_file: Path | None = None) -> int:
    argv = resolve_argv(argv)
    with JOB.lock:
        JOB.current_command = " ".join(shlex.quote(a) for a in argv)
    JOB.log_line("$ " + JOB.snapshot()["current_command"])
    env = {**os.environ, "PYTHONUTF8": "1", "PANDAMAP_NO_UPDATE_CHECK": "1"}
    try:
        proc = subprocess.Popen(argv, cwd=str(work), env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, encoding="utf-8", errors="replace")
    except OSError as exc:
        JOB.log_line(f"Could not start command: {exc}")
        return 1
    if stdout_file:
        with stdout_file.open("w", encoding="utf-8") as fh:
            for line in proc.stdout:
                fh.write(line)
        proc.wait()
        return proc.returncode
    for line in proc.stdout:
        JOB.log_line(line)
    return proc.wait()


def run_render_step(step: dict, cfg: dict) -> tuple[str, str]:
    """Render the PyMOL scene produced by the exports step."""
    work = Path(cfg["working"])
    exports = work / f"{step['prefix']}_exports"
    pmls = sorted(exports.glob("*_pymol.pml")) if exports.is_dir() else []
    if not pmls:
        return "failed", f"No *_pymol.pml scene found in {exports.name}."
    pml = pmls[0]
    render_dir = work / "Render_Interactions"
    argv = [PY, str(EXTRA / "render_interactions.py"), "--pml", str(pml),
            "--out", str(render_dir / f"{pml.stem}_zoomout.png"),
            "--plain-out", str(render_dir / f"{pml.stem}_plain.png")]
    if step["notation"] == "one-letter":
        argv.append("--oneletter")
    if FROZEN:  # this EXE doubles as headless PyMOL (see internal_main)
        argv += ["--pymol", sys.executable]
    rc = run_cmd(argv, work)
    return ("ok", "") if rc == 0 else ("failed", f"Exit code {rc}.")


def run_job(cfg: dict) -> None:
    work = Path(cfg["working"])
    steps = build_steps(cfg)
    with JOB.lock:
        JOB.steps = [{"label": s["label"], "status": "pending", "detail": ""}
                     for s in steps]
        JOB.total = len(steps)
        JOB.state = "running"
        JOB.working = str(work)
    lig2 = Path(cfg["ligands"][1]) if len(cfg["ligands"]) > 1 else None
    clean_previous(work, cfg["notation"], lig2)
    for idx, step in enumerate(steps):
        if step.get("cmds") == [] and step.get("dynamic") != "render":
            JOB.set_step(idx, "skipped", step.get("skip_reason", ""))
            JOB.log_line(f"[skip] {step['label']} — {step.get('skip_reason', '')}")
            continue
        JOB.set_step(idx, "running")
        JOB.log_line(f"\n[{idx + 1}/{len(steps)}] {step['label']}")
        if step.get("dynamic") == "render":
            status, detail = run_render_step(step, cfg)
        else:
            status, detail = "ok", ""
            for argv in step["cmds"]:
                stdout_file = (work / step["stdout_file"]) if step.get("stdout_file") else None
                rc = run_cmd(argv, work, stdout_file)
                if rc != 0:
                    status, detail = "failed", f"Exit code {rc}."
                    break
        JOB.set_step(idx, status, detail)
        if status == "failed":
            with JOB.lock:
                JOB.failed += 1
            JOB.log_line(f"[failed] {step['label']} {detail}")
        else:
            JOB.log_line(f"[ok] {step['label']}")
    with JOB.lock:
        JOB.current_command = ""
        JOB.state = "done" if JOB.failed == 0 else "done_with_errors"
        JOB.message = ("All calculations finished. Results are in the working folder."
                       if JOB.failed == 0 else
                       f"Finished with {JOB.failed} failed step(s) — see the log above.")


# --------------------------------------------------------------------------- #
# Validation
# --------------------------------------------------------------------------- #
def resolve(work: Path, value: str) -> Path:
    p = Path(value.strip().strip('"'))
    return p if p.is_absolute() else work / p


def validate(payload: dict) -> tuple[dict | None, str]:
    work_raw = (payload.get("working") or "").strip().strip('"')
    if not work_raw:
        return None, "Choose a working folder first."
    work = Path(work_raw).expanduser()
    if not work.is_dir():
        return None, f"Working folder not found: {work}"
    work = work.resolve()

    rec_raw = (payload.get("receptor") or "").strip()
    if not rec_raw:
        return None, "Select the receptor PDBQT file."
    receptor = resolve(work, rec_raw)
    if receptor.suffix.lower() != ".pdbqt" or not receptor.is_file():
        return None, f"Receptor PDBQT not found: {receptor}"

    ligands_raw = [str(x).strip() for x in payload.get("ligands") or [] if str(x).strip()]
    if not ligands_raw:
        return None, "Select at least one docking-output PDBQT file (Vina multi-pose)."
    if len(ligands_raw) > 3:
        return None, "Select at most three ligands."
    ligands = []
    for raw in ligands_raw:
        p = resolve(work, raw)
        if p.suffix.lower() != ".pdbqt" or not p.is_file():
            return None, f"Docking-output PDBQT not found: {p}"
        ligands.append(p.resolve())
    if len({str(p).lower() for p in ligands}) != len(ligands):
        return None, "Docking-output files must be different from each other."
    if receptor.resolve() in ligands:
        return None, "The receptor cannot also be a ligand."

    notation = payload.get("notation")
    if notation not in ("one-letter", "three-letter"):
        return None, "Choose one-letter or three-letter notation."
    if not FROZEN and not VENV_PANDAMAP.exists() and shutil.which("pandamap") is None:
        return None, "PandaMap CLI not found. Install the project first (see README)."
    for script in ("summarize_interpretation.py", "sequence_track_compare.py",
                   "render_interactions.py"):
        if not (EXTRA / script).is_file():
            return None, f"Missing Extra script: {script}"
    return {"working": str(work), "receptor": str(receptor.resolve()),
            "ligands": [str(p) for p in ligands], "notation": notation}, ""


# --------------------------------------------------------------------------- #
# Native browse dialog (run in a child process so Tk owns the main thread)
# --------------------------------------------------------------------------- #
BROWSE_SCRIPT = """
import sys, tkinter as tk
from tkinter import filedialog
root = tk.Tk(); root.withdraw(); root.attributes("-topmost", True)
kind, initial = sys.argv[1], sys.argv[2]
if kind == "folder":
    print(filedialog.askdirectory(title="Working folder", initialdir=initial or ".") or "")
else:
    print(filedialog.askopenfilename(title="Select PDBQT file", initialdir=initial or ".",
          filetypes=[("PDBQT files", "*.pdbqt"), ("All files", "*.*")]) or "")
root.destroy()
"""


def browse_dialog(kind: str, initial: str) -> str:
    """Tkinter dialog in-process (only used by the frozen child, --pm-browse)."""
    import tkinter as tk
    from tkinter import filedialog
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    if kind == "folder":
        picked = filedialog.askdirectory(title="Working folder", initialdir=initial or ".")
    else:
        picked = filedialog.askopenfilename(
            title="Select PDBQT file", initialdir=initial or ".",
            filetypes=[("PDBQT files", "*.pdbqt"), ("All files", "*.*")])
    root.destroy()
    return picked or ""


def browse(kind: str, initial: str) -> str:
    try:
        env_py = sys.executable
        if FROZEN:
            cmd = [env_py, "--pm-browse", kind, initial or ""]
        else:
            exe = str(VENV_PY) if VENV_PY.exists() else env_py
            cmd = [exe, "-c", BROWSE_SCRIPT, kind, initial or ""]
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        return out.stdout.strip()
    except Exception:
        return ""

# --------------------------------------------------------------------------- #
# HTTP server + UI
# --------------------------------------------------------------------------- #
PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>PandaMap-Extra ver. 1 — Docking interaction visualization</title>
<style>
:root{--bg:#eef1ef;--panel:#ffffff;--ink:#15211c;--muted:#64736c;--line:#d7ded9;
--accent:#0f766e;--accent-dark:#0b5f58;--ok:#16794c;--bad:#b3261e;--warn:#9a6a00;
--mono:Consolas,"Cascadia Mono",monospace;--sans:"Segoe UI",system-ui,sans-serif}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--sans)}
main{max-width:880px;margin:0 auto;padding:28px 18px 48px}
header{margin-bottom:18px}
.eyebrow{font-family:var(--mono);font-size:12px;letter-spacing:.12em;text-transform:uppercase;color:var(--accent)}
h1{font-size:28px;margin:6px 0 4px;font-weight:650}
.sub{color:var(--muted);font-size:14px;margin:0}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:18px;margin-top:16px}
.field{margin-bottom:16px}
label{display:block;font-size:13px;font-weight:600;margin-bottom:6px}
.hint{font-size:12px;color:var(--muted);font-weight:400;margin-top:4px}
.row{display:flex;gap:8px}
.row input,.row select{flex:1;min-width:0}
input[type=text],select{font:inherit;font-size:14px;padding:9px 10px;border:1px solid var(--line);
border-radius:6px;background:#fff;color:var(--ink);width:100%}
input:focus,select:focus,button:focus-visible{outline:2px solid var(--accent);outline-offset:1px}
button{font:inherit;font-size:14px;border-radius:6px;border:1px solid var(--line);
background:#fff;color:var(--ink);padding:9px 14px;cursor:pointer;white-space:nowrap}
button:hover{border-color:var(--accent)}
button.primary{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:600;padding:12px 22px}
button.primary:hover{background:var(--accent-dark)}
button:disabled{opacity:.5;cursor:wait}
.radio{display:flex;gap:10px}
.radio label{border:1px solid var(--line);border-radius:8px;padding:10px 14px;cursor:pointer;font-weight:500;margin:0;flex:1}
.radio input{accent-color:var(--accent);margin-right:6px}
.radio label:has(input:checked){border-color:var(--accent);background:#eef7f5}
.error{display:none;background:#fdecea;border:1px solid #f3c1bc;color:var(--bad);
border-radius:8px;padding:10px 14px;font-size:14px;margin-top:14px}
#progressCard{display:none}
.bar{height:10px;background:#e3e9e5;border-radius:5px;overflow:hidden;margin:10px 0 6px}
.bar>div{height:100%;width:0;background:var(--accent);transition:width .4s}
.statusline{font-size:14px}
.cmd{font-family:var(--mono);font-size:12px;background:#0f1713;color:#c8e6d5;border-radius:6px;
padding:8px 10px;margin-top:10px;overflow-x:auto;white-space:nowrap}
ol.steps{list-style:none;margin:14px 0 0;padding:0}
ol.steps li{display:flex;gap:10px;padding:7px 0;border-top:1px solid var(--line);font-size:14px;align-items:baseline}
.ic{font-family:var(--mono);width:22px;flex:none;text-align:center}
.st-pending{color:var(--muted)} .st-running{color:var(--accent)} .st-ok{color:var(--ok)}
.st-failed{color:var(--bad)} .st-skipped{color:var(--warn)}
.detail{color:var(--muted);font-size:12px}
.log{font-family:var(--mono);font-size:12px;background:#0f1713;color:#c8e6d5;border-radius:6px;
padding:10px;height:180px;overflow:auto;margin-top:14px;white-space:pre-wrap}
.done-msg{display:none;margin-top:14px;padding:12px 14px;border-radius:8px;font-size:15px}
.done-ok{background:#e6f4ec;border:1px solid #a9d8bc;color:var(--ok)}
.done-err{background:#fdf3e3;border:1px solid #ecd9a8;color:var(--warn)}
footer{color:var(--muted);font-size:12px;margin-top:18px}
.about{font-size:13px;color:var(--muted)}
.about h2{font-size:13px;color:var(--ink);margin:0 0 6px;font-weight:600}
.about p{margin:0 0 6px;line-height:1.5}
.about a{color:var(--accent)}
</style></head><body><main>
<header>
<div class="eyebrow">PandaMap-Extra ver. 1</div>
<h1>Docking interaction visualization</h1>
<p class="sub">Receptor + 1–3 Vina docking outputs (multi-pose PDBQT; pose 1 is analysed). Results are written to the working folder.</p>
</header>

<form id="form" class="card">
<div class="field"><label for="working">Working folder
<div class="hint">Folder containing your PDBQT files; all outputs are generated here.</div></label>
<div class="row"><input type="text" id="working" placeholder="C:\path\to\folder" autocomplete="off">
<button type="button" id="browseWorking">Browse…</button></div></div>

<div class="field"><label for="receptor">Receptor (PDBQT)</label>
<div class="row"><select id="receptor"><option value="">— select a file —</option></select>
<button type="button" data-browse="receptor">Browse…</button></div></div>

<div class="field"><label for="lig1">Docking output ligand 1 (PDBQT) <span class="hint">— required; main docking result (pose 1 used)</span></label>
<div class="row"><select id="lig1"><option value="">— select a file —</option></select>
<button type="button" data-browse="lig1">Browse…</button></div></div>

<div class="field"><label for="lig2">Docking output ligand 2 (PDBQT) <span class="hint">— optional; also used for the difference map (pose 1)</span></label>
<div class="row"><select id="lig2"><option value="">— none —</option></select>
<button type="button" data-browse="lig2">Browse…</button></div></div>

<div class="field"><label for="lig3">Docking output ligand 3 (PDBQT) <span class="hint">— optional</span></label>
<div class="row"><select id="lig3"><option value="">— none —</option></select>
<button type="button" data-browse="lig3">Browse…</button></div></div>

<div class="field"><label>Amino-acid notation</label>
<div class="radio">
<label><input type="radio" name="notation" value="one-letter" checked>One-letter <span class="hint">(e.g. Y295)</span></label>
<label><input type="radio" name="notation" value="three-letter">Three-letter <span class="hint">(e.g. TYR 295)</span></label>
</div></div>

<button class="primary" id="runBtn" type="submit">Run calculations</button>
<div class="error" id="formError" role="alert"></div>
</form>

<section class="card" id="progressCard">
<div class="statusline" id="statusLine">Preparing…</div>
<div class="bar"><div id="barFill"></div></div>
<div class="cmd" id="currentCmd" style="display:none"></div>
<ol class="steps" id="steps"></ol>
<div class="done-msg" id="doneMsg"></div>
<div class="log" id="log"></div>
</section>

<section class="card about">
<h2>About</h2>
<p>Created by <b>Cristian R. Munteanu</b>, RNASA, CITIC, University of A Coruña, Spain.
Project: <a href="https://github.com/muntisa/PandaMap-Extra" target="_blank" rel="noopener">github.com/muntisa/PandaMap-Extra</a>.
This tool is an extension of <a href="https://github.com/pritampanda15/PandaMap" target="_blank" rel="noopener">PandaMap v4.15.0</a>.</p>
<p>Developed within the scientific project “AMANTE-AI-Dock — Analyzing, Modelling and Testing the Chemical Risk of Synthetic Polymeric Materials - Artificial Intelligence-Enhanced Molecular Docking for Screening. Proyectos de Generación de Conocimiento, Convocatoria 2025.”</p>
</section>

<section class="card about">
<h2>Citation</h2>
<p><b>Panda, Pritam Kumar (2026).</b> PandaMap: A Python Package for Comprehensive Visualization of Protein–Ligand Interaction Networks. <i>bioRxiv</i>. DOI: <a href="https://doi.org/10.64898/2026.08.06.743421" target="_blank" rel="noopener">10.64898/2026.08.06.743421</a> · <a href="https://www.biorxiv.org/content/early/2026/08/09/2026.08.06.743421" target="_blank" rel="noopener">biorxiv.org</a></p>
<p><b>Munteanu, Cristian R. (2026).</b> PandaMap-Extra. Zenodo. DOI: <a href="https://doi.org/10.5281/zenodo.25570664" target="_blank" rel="noopener">10.5281/zenodo.25570664</a> · ORCID: <a href="https://orcid.org/0000-0002-5628-2268" target="_blank" rel="noopener">0000-0002-5628-2268</a> · <a href="https://github.com/muntisa/PandaMap-Extra" target="_blank" rel="noopener">github.com/muntisa/PandaMap-Extra</a> (modification of the original <a href="https://github.com/pritampanda15/PandaMap" target="_blank" rel="noopener">PandaMap</a>)</p>
</section>

<footer>Runs the full PandaMap-Extra workflow (pose 1): all diagrams, reports, exports, interpretation summaries,
sequence-track comparison (2–3 ligands) and PyMOL renders. This page does not list output files — check your working folder when it finishes.</footer>
</main>
<script>
const $=id=>document.getElementById(id);
const selIds=["receptor","lig1","lig2","lig3"];
let pollTimer=null;
function showError(m){const e=$("formError");e.textContent=m;e.style.display="block";}
function hideError(){$("formError").style.display="none";}
// Populate (but never preselect) the receptor/ligand lists with the PDBQT
// files found in the working folder; the user chooses from the list.
function fillSelect(id,files){
  const el=$(id), cur=el.value;
  el.innerHTML="";
  const first=document.createElement("option");
  first.value=""; first.textContent=(id==="receptor"||id==="lig1")?"— select a file —":"— none —";
  el.appendChild(first);
  files.forEach(f=>{const o=document.createElement("option");o.value=f;o.textContent=f;el.appendChild(o);});
  // Keep a previously chosen absolute path (from Browse…) if still present.
  if(cur&&[...el.options].some(o=>o.value===cur)) el.value=cur;
  else el.value="";  // no default selection
}
async function scan(){
  const folder=$("working").value.trim();
  if(!folder) return;
  try{
    const r=await fetch("/api/scan?folder="+encodeURIComponent(folder));
    const d=await r.json();
    if(d.error){showError(d.error);return;}
    hideError();
    selIds.forEach(id=>fillSelect(id,d.files));
  }catch(e){showError("Could not read the working folder.")}
}
$("working").addEventListener("change",scan);
$("browseWorking").addEventListener("click",async()=>{
  const r=await fetch("/api/browse",{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({kind:"folder",initial:$("working").value})});
  const d=await r.json();
  if(d.path){$("working").value=d.path;scan();}
});
document.querySelectorAll("[data-browse]").forEach(btn=>btn.addEventListener("click",async()=>{
  const target=btn.dataset.browse;
  const r=await fetch("/api/browse",{method:"POST",headers:{"Content-Type":"application/json"},
    body:JSON.stringify({kind:"file",initial:$("working").value})});
  const d=await r.json();
  if(d.path){
    const el=$(target), opt=document.createElement("option");
    opt.value=d.path; opt.textContent=d.path; el.appendChild(opt); el.value=d.path;
  }
}));
const ICON={pending:"·",running:"▸",ok:"✓",failed:"✗",skipped:"–"};
function renderStatus(s){
  if(!s.steps.length) return;
  $("progressCard").style.display="block";
  const pct=s.total?Math.round(100*s.done_count/s.total):0;
  $("barFill").style.width=pct+"%";
  $("statusLine").textContent=
    s.state==="running"?`Calculating step ${Math.min(s.done_count+1,s.total)} of ${s.total}… (${pct}%)`:
    s.state==="done"||s.state==="done_with_errors"?`Finished — ${s.done_count} of ${s.total} steps (${s.failed} failed).`:
    "Preparing…";
  const cmd=$("currentCmd");
  if(s.current_command){cmd.style.display="block";cmd.textContent=s.current_command;}
  else cmd.style.display="none";
  $("steps").innerHTML=s.steps.map(st=>
    `<li><span class="ic st-${st.status}">${ICON[st.status]||"·"}</span><span>${st.label}`+
    (st.detail?` <span class="detail">(${st.detail})</span>`:"")+`</span></li>`).join("");
  const log=$("log"); log.textContent=s.log.join("\n"); log.scrollTop=log.scrollHeight;
  const done=$("doneMsg");
  if(s.state==="done"||s.state==="done_with_errors"){
    done.style.display="block"; done.className="done-msg "+(s.failed?"done-err":"done-ok");
    done.textContent=s.message+"  Working folder: "+s.working;
    $("runBtn").disabled=false; clearInterval(pollTimer); pollTimer=null;
  }
}
$("form").addEventListener("submit",async ev=>{
  ev.preventDefault(); hideError();
  const payload={working:$("working").value.trim(),receptor:$("receptor").value,
    ligands:["lig1","lig2","lig3"].map(id=>$(id).value).filter(Boolean),
    notation:document.querySelector('input[name=notation]:checked').value};
  $("runBtn").disabled=true;
  try{
    const r=await fetch("/api/run",{method:"POST",headers:{"Content-Type":"application/json"},
      body:JSON.stringify(payload)});
    const d=await r.json();
    if(!r.ok){showError(d.error||"Could not start.");$("runBtn").disabled=false;return;}
    $("progressCard").style.display="block"; $("doneMsg").style.display="none";
    $("steps").innerHTML=""; $("log").textContent=""; $("barFill").style.width="0%";
    if(pollTimer) clearInterval(pollTimer);
    pollTimer=setInterval(async()=>{
      const s=await (await fetch("/api/status")).json(); renderStatus(s);
    },1000);
  }catch(e){showError("Could not reach the local app.");$("runBtn").disabled=false;}
});
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):  # keep console quiet-ish
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def send_json(self, obj, code=200):
        body = json.dumps(obj).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/":
            body = PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        elif parsed.path == "/api/scan":
            folder = (parse_qs(parsed.query).get("folder") or [""])[0]
            p = Path(folder.strip().strip('"'))
            if not p.is_dir():
                self.send_json({"error": f"Working folder not found: {p}"}, 400)
                return
            files = sorted(f.name for f in p.glob("*.pdbqt"))
            files += sorted(f.name for f in p.glob("*.PDBQT")
                            if f.name not in files)
            self.send_json({"files": files})
        elif parsed.path == "/api/status":
            self.send_json(JOB.snapshot())
        else:
            self.send_json({"error": "Not found"}, 404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        try:
            payload = json.loads(self.rfile.read(length) or b"{}")
        except Exception:
            self.send_json({"error": "Invalid request."}, 400)
            return
        if self.path == "/api/browse":
            kind = "folder" if payload.get("kind") == "folder" else "file"
            self.send_json({"path": browse(kind, str(payload.get("initial") or ""))})
        elif self.path == "/api/run":
            if JOB.snapshot()["state"] == "running":
                self.send_json({"error": "Calculations are already running."}, 409)
                return
            cfg, err = validate(payload)
            if err:
                self.send_json({"error": err}, 400)
                return
            JOB.reset()
            threading.Thread(target=run_job, args=(cfg,), daemon=True).start()
            self.send_json({"ok": True})
        else:
            self.send_json({"error": "Not found"}, 404)


def internal_main(argv: list[str]) -> int:
    """Frozen self-invocation modes (see resolve_argv). Returns exit code."""
    mode = argv[1]
    if mode == "--pm-cli":
        from pandamap.cli import main as pm_main
        sys.argv = [argv[0], *argv[2:]]
        pm_main()
        return 0
    if mode == "--pm-run":
        import runpy
        sys.argv = [argv[2], *argv[3:]]
        runpy.run_path(argv[2], run_name="__main__")
        return 0
    if mode == "--pm-merge":
        from pandamap.structure_io import merge_protein_ligand
        merge_protein_ligand(argv[2], argv[3], pose=int(argv[4]), output_pdb=argv[5])
        return 0
    if mode == "--pm-browse":
        print(browse_dialog(argv[2], argv[3] if len(argv) > 3 else ""))
        return 0
    if mode == "-cq":  # invoked as headless PyMOL: <exe> -cq <scene.pml>
        import pymol
        pymol.finish_launching(["pymol", "-cq"])
        from pymol import cmd
        cmd.do(Path(argv[2]).read_text(encoding="utf-8"))
        cmd.quit()
        return 0
    return 2


def main() -> None:
    if len(sys.argv) > 1 and (sys.argv[1].startswith("--pm-") or sys.argv[1] == "-cq"):
        raise SystemExit(internal_main(sys.argv))
    port = PORT
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    server = ThreadingHTTPServer((HOST, port), Handler)
    url = f"http://{HOST}:{port}/"
    print(f"PandaMap-Extra ver. 1 running at {url}  (Ctrl+C to stop)")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.6, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
