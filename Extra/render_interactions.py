#!/usr/bin/env python
"""Render a PandaMap PyMOL scene to PNG with a configurable zoom-out.

Reads a .pml scene, inserts a ``zoom`` with an Angstrom buffer after the
scene's ``orient`` command, strips the scene's own ``png`` command and
renders the result headlessly with the local PyMOL install. The original
scene is left untouched; a modified copy is written next to the output.

By default two images are produced: the interaction view (labels and
contact dashes) and a plain view showing only the target and the ligand.

Examples:
    python render_interactions.py
    python render_interactions.py --zoom 15 --out wider.png
    python render_interactions.py --oneletter
    python render_interactions.py --zoom 4 --width 3000 --height 2250
    python render_interactions.py --no-plain
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_PML = HERE / "receptor_ligand1_interactions_pymol.pml"

# Lines that belong to the interaction overlay (labels, contact dashes and
# their helper objects) and are dropped from the plain target+ligand view.
PLAIN_DROP_PREFIXES = (
    "label ", "distance ", "pseudoatom ", "hide labels",
    "group pm_contacts", "set dash_", "set label_",
)
PLAIN_DROP_TOKENS = (
    "pm_site", "pm_ring", "pm_contacts",
    "pm_carbon_pi", "pm_alkyl_pi", "pm_hydrophobic",
)


def find_pymol() -> Path:
    """Return the PyMOL executable from a local virtual environment."""
    # Extra/render_interactions.py: check both the script folder's .venv and
    # the project root's .venv (PandaMap-Extra keeps its venv at the root).
    for scripts in (HERE / ".venv" / "Scripts", HERE.parent / ".venv" / "Scripts"):
        for name in ("pymol.exe", "pymol.bat", "pymol"):
            candidate = scripts / name
            if candidate.exists():
                return candidate
    # Fall back to whatever is on PATH.
    return Path("pymol")


def pml_path(path: str | Path) -> str:
    """Format a path for a .pml command, quoting only when it has spaces."""
    text = str(path)
    return text if not any(char.isspace() for char in text) else f'"{text}"'


def scene_lines(
    pml: Path, oneletter: bool = False, base_dir: Path | None = None
) -> list[str]:
    """Return the scene's commands, with load path and labels adjusted.

    ``base_dir`` is the directory the generated scene runs from; relative load
    paths are computed against it so the scene contains no absolute paths.
    """
    run_dir = (base_dir or pml.parent).resolve()
    lines: list[str] = []
    for line in pml.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        lowered = stripped.lower()
        if lowered.startswith("png "):
            continue  # drop the scene's hard-coded output
        # Point the load command at a local copy of the complex if we have one.
        if lowered.startswith("load "):
            for token in stripped.replace('"', " ").split():
                candidate = Path(token)
                local = pml.parent / candidate.name
                if candidate.suffix.lower() in {".pdb", ".ent"} and local.exists():
                    rel = os.path.relpath(local, run_dir)
                    line = f"load {pml_path(rel)}, complex"
                    break
        # Use one-letter residue codes in labels when requested.
        if oneletter and lowered.startswith("label "):
            line = re.sub(r"\bresn\b", "oneletter", line)
        lines.append(line)
    return lines


def with_zoom(lines: list[str], zoom: float) -> list[str]:
    """Insert a ``zoom`` with an Angstrom buffer after the scene's orient."""
    out: list[str] = []
    has_orient = False
    for line in lines:
        out.append(line)
        stripped = line.strip()
        if stripped.lower().startswith("orient "):
            has_orient = True
            out.append(f"zoom {stripped.split(None, 1)[1]}, {zoom:g}")
    if not has_orient:
        out.append(f"zoom all, {zoom:g}")
    return out


def label_style(
    label_size: float, offset: tuple[float, float, float]
) -> list[str]:
    """Settings that lift labels off the structure and keep them readable."""
    x, y, z = offset
    return [
        "# label styling (appended last so it overrides the scene)",
        f"set label_size, {label_size:g}",
        "set label_outline_color, white",
        "set ray_label_specular, 0",
        f"set label_placement_offset, [{x:g}, {y:g}, {z:g}]",
        "set label_connector, 1",
        "set label_connector_color, grey50",
        "set label_connector_width, 1.5",
    ]


def build_scene(
    pml: Path,
    zoom: float,
    png_name: str,
    width: int,
    height: int,
    dpi: int,
    oneletter: bool = False,
    label_size: float = 12.0,
    label_offset: tuple[float, float, float] = (0.0, 1.5, 4.0),
    base_dir: Path | None = None,
) -> str:
    """Return the interaction-view .pml text."""
    lines = with_zoom(scene_lines(pml, oneletter, base_dir), zoom)
    lines.extend(label_style(label_size, label_offset))
    lines.append(
        f"png {png_name}, width={width}, height={height}, dpi={dpi}, ray=1"
    )
    return "\n".join(lines) + "\n"


def keep_plain_line(line: str) -> bool:
    """True for lines that are not part of the interaction overlay."""
    stripped = line.strip()
    if not stripped:
        return True
    lowered = stripped.lower()
    if lowered.startswith(PLAIN_DROP_PREFIXES):
        return False
    return not any(token in lowered for token in PLAIN_DROP_TOKENS)


def build_plain_scene(
    pml: Path,
    zoom: float,
    png_name: str,
    width: int,
    height: int,
    dpi: int,
    base_dir: Path | None = None,
) -> str:
    """Return a .pml text that shows only the target and the ligand."""
    lines = [line for line in scene_lines(pml, base_dir=base_dir) if keep_plain_line(line)]
    lines = with_zoom(lines, zoom)
    lines.append(
        f"png {png_name}, width={width}, height={height}, dpi={dpi}, ray=1"
    )
    return "\n".join(lines) + "\n"


def png_name_for(out: Path) -> str:
    """Return a PNG name PyMOL can use without quoting problems."""
    if any(char.isspace() for char in out.name):
        return f".__pymol_render_{os.getpid()}.png"
    return out.name


def render(pymol: Path, out: Path, build: Callable[[str, Path], str]) -> int:
    """Write the generated scene next to ``out`` and run PyMOL on it."""
    png_name = png_name_for(out)
    png_tmp = out.parent / png_name
    before = png_tmp.stat().st_mtime_ns if png_tmp.is_file() else None

    # Keep the original scene: write the modified copy next to the output.
    scene_path = out.with_name(out.stem + "_modified.pml")
    scene_path.write_text(build(png_name, out.parent), encoding="utf-8")
    print(f"Wrote {scene_path}")

    cmd = [str(pymol), "-cq", str(scene_path)]
    print(f"Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=out.parent)

    after = png_tmp.stat().st_mtime_ns if png_tmp.is_file() else None
    if after is None or after == before:
        print(f"PyMOL did not write the expected image: {out}", file=sys.stderr)
        return result.returncode or 1
    if png_tmp != out:
        png_tmp.replace(out)
    if result.returncode != 0:
        print(f"PyMOL exited with code {result.returncode}", file=sys.stderr)
        return result.returncode
    print(f"Wrote {out}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pml", type=Path, default=DEFAULT_PML,
                        help="input PyMOL scene (.pml)")
    parser.add_argument("--zoom", type=float, default=8.0,
                        help="zoom-out buffer in Angstroms around the ligand "
                             "(default: 8)")
    parser.add_argument("--out", type=Path, default=None,
                        help="output PNG path for the interaction view "
                             "(default: <pml-stem>_zoomout.png)")
    parser.add_argument("--plain-out", type=Path, default=None,
                        help="output PNG path for the plain target+ligand view "
                             "(default: <pml-stem>_plain.png)")
    parser.add_argument("--no-plain", action="store_true",
                        help="skip the plain target+ligand image")
    parser.add_argument("--width", type=int, default=2000)
    parser.add_argument("--height", type=int, default=1500)
    parser.add_argument("--dpi", type=int, default=300)
    parser.add_argument("--oneletter", action="store_true",
                        help="label residues with one-letter codes instead of "
                             "three-letter names")
    parser.add_argument("--label-size", type=float, default=12.0,
                        help="label font size (default: 12)")
    parser.add_argument("--label-offset", type=float, nargs=3,
                        default=(0.0, 1.5, 4.0), metavar=("X", "Y", "Z"),
                        help="label offset in camera space, in Angstroms "
                             "(default: 0 1.5 4)")
    parser.add_argument("--pymol", type=Path, default=None,
                        help="PyMOL executable (default: auto-detect in .venv)")
    args = parser.parse_args(argv)

    pml = args.pml.resolve()
    if not pml.is_file():
        parser.error(f"scene not found: {pml}")

    # Default output names are based on the input scene's file name.
    out = args.out.resolve() if args.out else pml.with_name(pml.stem + "_zoomout.png")
    plain_out = (args.plain_out.resolve() if args.plain_out
                 else pml.with_name(pml.stem + "_plain.png"))

    jobs: list[tuple[Path, Callable[[str, Path], str]]] = [
        (out, lambda png, base: build_scene(
            pml, args.zoom, png, args.width, args.height, args.dpi,
            args.oneletter, args.label_size, tuple(args.label_offset), base)),
    ]
    if not args.no_plain:
        jobs.append((plain_out, lambda png, base: build_plain_scene(
            pml, args.zoom, png, args.width, args.height, args.dpi, base)))

    for out, _ in jobs:
        out.parent.mkdir(parents=True, exist_ok=True)

    pymol = args.pymol.resolve() if args.pymol else find_pymol()
    status = 0
    for out, build in jobs:
        code = render(pymol, out, build)
        if code:
            status = code
    return status


if __name__ == "__main__":
    raise SystemExit(main())
