"""Extract PandaMap's scientific interpretation from generated text reports.

By default only the output folders of the current run are summarized, i.e.
every top-level ``pandamap_oneletter*`` directory under the project root.
Explicit folders can be passed on the command line instead:

    .venv\\Scripts\\python.exe Extra\\summarize_interpretation.py [output_dir ...]

For every ``*_report.txt`` in those folders this script pulls out:

  * the header facts (structure, ligand, pose, score, composition, contacts)
  * the ``KEY FINDINGS`` section
  * the ``VALIDATION`` checks and verdict

and writes a plain-text ``interpretation_summary.txt`` into each report's own
folder, plus one consolidated ``pandamap_interpretation_summary.txt`` in the
project root.  It uses only the standard library and the local interpreter.
"""

from pathlib import Path
import re
import sys

ROOT = Path.cwd()
OUTPUT_NAME = "interpretation_summary.txt"
COMBINED_NAME = "pandamap_interpretation_summary.txt"
OUTPUT_PREFIX = "pandamap_oneletter"
BOX_CHARS = ("╭", "│", "╰")


def is_section_header(line):
    """PandaMap section headings look like '  KEY FINDINGS ─────'."""
    stripped = line.strip()
    return ("─" in stripped and stripped.count("─") >= 5
            and not stripped.startswith(BOX_CHARS))


def read_report(path):
    return path.read_text(encoding="utf-8", errors="replace").splitlines()


def header_facts(lines):
    facts = []
    for line in lines:
        stripped = line.strip()
        if is_section_header(line):
            break
        if not stripped or stripped.startswith(BOX_CHARS):
            continue
        if stripped.startswith(("PandaMap", "Protein")):
            continue
        facts.append(stripped)
    return facts[:8]


def section(lines, title):
    start = None
    for i, line in enumerate(lines):
        if is_section_header(line) and re.match(rf"^\s*{re.escape(title)}\b", line):
            start = i + 1
            break
    if start is None:
        return []
    out = []
    for line in lines[start:]:
        if is_section_header(line):
            break
        stripped = line.strip()
        if stripped:
            out.append(stripped)
    return out


def display_path(path):
    try:
        return str(Path(path).relative_to(ROOT))
    except ValueError:
        return str(path)


def build_block(report):
    lines = read_report(report)
    folder = report.parent.name or str(report.parent)
    out = ["=" * 78, f"OUTPUT SET : {folder}", f"Report     : {display_path(report)}", ""]
    facts = header_facts(lines)
    if facts:
        out.append("HEADER")
        out += [f"  {f}" for f in facts]
        out.append("")
    findings = section(lines, "KEY FINDINGS")
    if findings:
        out.append("KEY FINDINGS")
        out += [f"  {f}" for f in findings]
        out.append("")
    validation = section(lines, "VALIDATION")
    if validation:
        out.append("VALIDATION")
        out += [f"  {v}" for v in validation]
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def output_dirs(explicit):
    if explicit:
        return [Path(p) for p in explicit]
    return sorted(path for path in ROOT.iterdir()
                  if path.is_dir() and path.name.startswith(OUTPUT_PREFIX))


def collect_reports(dirs):
    reports = []
    for folder in dirs:
        if not folder.is_dir():
            print("Skipping missing output folder:", display_path(folder))
            continue
        reports.extend(sorted(folder.rglob("*_report.txt")))
    return reports


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    dirs = output_dirs(argv)
    reports = collect_reports(dirs)
    if not reports:
        print("No PandaMap *_report.txt files found in",
              ", ".join(display_path(d) for d in dirs) or display_path(ROOT))
        return

    blocks = []
    by_folder = {}
    for report in reports:
        block = build_block(report)
        blocks.append(block)
        by_folder.setdefault(report.parent, []).append(block)

    for folder, folder_blocks in sorted(by_folder.items()):
        per_folder = folder / OUTPUT_NAME
        per_folder.write_text(
            "AUTOMATED INTERPRETATION (PandaMap)\n\n" + "\n".join(folder_blocks),
            encoding="utf-8")
        print("Wrote", display_path(per_folder))

    combined = ROOT / COMBINED_NAME
    combined.write_text(
        "AUTOMATED INTERPRETATION SUMMARY\n"
        "Extracted from PandaMap text reports (KEY FINDINGS + VALIDATION).\n"
        "This grades the evidence for a pose, not the potency of a compound.\n\n"
        + "\n".join(blocks),
        encoding="utf-8")
    print("Wrote", combined.name, f"({len(reports)} output sets)")


if __name__ == "__main__":
    main()
