#!/usr/bin/env python
r"""
Sequence-track comparison of two or more ligands docked into the same receptor.

For each ligand PDBQT file the contacts with the receptor are detected with
PandaMap's ``HybridProtLigMapper`` (pose 1 by default).  The script then writes

* one CSV per ligand with every receptor contact, plus a combined CSV, and
* a single "Sequence track" figure: one shared protein-sequence row with the
  interactions of each ligand as a separate row underneath, so shared and
  ligand-specific binding residues can be compared at a glance.

PandaMap itself is only imported and used -- nothing in it is modified.

Usage (local virtual environment, from the project folder):

    .\.venv\Scripts\python.exe Extra\sequence_track_compare.py ^
        ligand1.pdbqt ligand2.pdbqt --receptor receptor.pdbqt

Optional flags: ``--receptor receptor.pdbqt`` (default), ``--pose N`` (default
1), ``--outdir FOLDER``, ``--notation {three-letter,one-letter}`` (default
three-letter), ``--figure FILE``, ``--dpi 300`` and ``--title "..."``.
"""
import argparse
import csv
import os
from collections import Counter

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from pandamap import HybridProtLigMapper
from pandamap.contact_plots import collapse_sequence
from pandamap.diagram import INTERACTION_STYLE
from pandamap.figure_parts import colours, one_letter, type_colour

# Stacking order of the interaction dots (PandaMap's own type order).
TYPE_ORDER = {t: i for i, t in enumerate(INTERACTION_STYLE)}

# PandaMap's default palette reuses a few colours for different types
# (carbon-pi and hydrophobic are both gray, pi-cation and cation-pi are both
# crimson).  These overrides keep its palette but make every type distinct.
COLOUR_OVERRIDES = {
    'carbon_pi': '#8B849A',   # muted violet-gray, instead of hydrophobic gray
    'cation_pi': '#0ca678',   # teal, instead of pi-cation crimson
}
FALLBACK_COLOURS = ['#ae3ec9', '#f08c00', '#d6336c', '#1971c2',
                    '#2b8a3e', '#c92a2a', '#087f5b', '#845ef7']


def interaction_colours(c):
    """Type -> colour, guaranteed unique for every interaction type."""
    out, used = {}, set()
    for itype in INTERACTION_STYLE:
        colour = COLOUR_OVERRIDES.get(itype, type_colour(c, itype))
        if colour.lower() in used:
            colour = next((alt for alt in FALLBACK_COLOURS
                           if alt.lower() not in used), colour)
        used.add(colour.lower())
        out[itype] = colour
    return out


# --------------------------------------------------------------------------- #
# Data collection
# --------------------------------------------------------------------------- #
def chain_id(residue):
    """Chain identifier of a residue (single space when the file has none)."""
    parent = residue.get_parent()
    chain = parent.id if parent is not None else ''
    return chain if chain else ' '


def collect_sequence(mappers):
    """chain -> {resnum: three-letter residue name} from the shared receptor."""
    seq = {}
    for atom in mappers[0].protein_atoms:
        res = atom.get_parent()
        seq.setdefault(chain_id(res), {})[res.id[1]] = res.resname.strip()
    return seq


def collect_hits(mappers):
    """One ``chain -> resnum -> [interaction types]`` map per ligand."""
    hits = []
    for mapper in mappers:
        per_ligand = {}
        for itype, contacts in mapper.interactions.items():
            for contact in contacts:
                res = contact.get('protein_residue')
                lig_atom = contact.get('ligand_atom')
                if res is None or lig_atom is None:
                    continue
                per_ligand.setdefault(chain_id(res), {}).setdefault(res.id[1], []).append(itype)
        hits.append(per_ligand)
    return hits


def build_layout(seq, hits, merge=6, pad=2, gap=3, chain_gap=4):
    """Collapse non-contacting stretches and assign x positions (PandaMap style).

    Returns ``xpos`` (chain, resnum) -> x, ``gaps`` of collapsed stretches,
    ``spans`` per chain and the total width.
    """
    chains = [ch for ch in seq if any(ch in h for h in hits)]
    union = {ch: sorted({n for h in hits for n in h.get(ch, {})}) for ch in chains}
    xpos, gaps, spans = {}, [], []
    x = 0
    for chain in chains:
        runs = collapse_sequence(union[chain], merge=merge)
        if not runs:
            continue
        if spans:
            x += chain_gap
        start = x
        for k, (first, last) in enumerate(runs):
            if k:
                hidden = max(0, (first - pad) - (runs[k - 1][1] + pad) - 1)
                gaps.append((x + gap / 2 - 0.5, hidden, chain))
                x += gap
            for n in range(first - pad, last + pad + 1):
                xpos[(chain, n)] = x
                x += 1
        spans.append((chain, start, x))
    return xpos, gaps, spans, x


# --------------------------------------------------------------------------- #
# CSV export
# --------------------------------------------------------------------------- #
CSV_FIELDS = ['ligand', 'pose', 'docking_score', 'interaction_type',
              'interaction_label', 'protein_residue', 'protein_residue_one_letter',
              'protein_resnum', 'protein_chain', 'protein_atom', 'ligand_atom',
              'ligand_element', 'distance_A']


def contact_rows(mapper, name, pose):
    """One dict per receptor contact, sorted by chain, residue, type, distance."""
    rows = []
    for itype, contacts in mapper.interactions.items():
        for contact in contacts:
            res = contact.get('protein_residue')
            prot_atom = contact.get('protein_atom')
            lig_atom = contact.get('ligand_atom')
            if res is None or lig_atom is None:
                continue
            chain = chain_id(res)
            rows.append({
                'ligand': name,
                'pose': pose,
                'docking_score': (round(float(mapper.docking_score), 3)
                                  if mapper.docking_score is not None else ''),
                'interaction_type': itype,
                'interaction_label': INTERACTION_STYLE.get(itype, (itype,))[0],
                'protein_residue': res.resname.strip(),
                'protein_residue_one_letter': one_letter(res.resname),
                'protein_resnum': res.id[1],
                'protein_chain': chain.strip(),
                'protein_atom': prot_atom.get_name().strip() if prot_atom is not None else '',
                'ligand_atom': lig_atom.get_name().strip(),
                'ligand_element': (lig_atom.element or '').strip().capitalize(),
                'distance_A': round(float(contact['distance']), 2),
            })
    rows.sort(key=lambda r: (r['protein_chain'], r['protein_resnum'],
                             TYPE_ORDER.get(r['interaction_type'], 99), r['distance_A']))
    return rows


def write_csv(path, rows):
    # utf-8-sig: the interaction labels contain 'π' and '–'; the BOM makes
    # Excel on Windows display them correctly (pandas reads it fine too).
    with open(path, 'w', newline='', encoding='utf-8-sig') as fh:
        writer = csv.DictWriter(fh, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return path


# --------------------------------------------------------------------------- #
# Figure
# --------------------------------------------------------------------------- #
def _themed(c):
    return plt.rc_context({'text.color': c['text'], 'axes.labelcolor': c['text'],
                           'xtick.color': c['text'], 'ytick.color': c['text'],
                           'axes.edgecolor': c['muted'], 'axes.facecolor': c['paper'],
                           'figure.facecolor': c['paper']})


def residue_label(resname, resnum, notation):
    """Rotated label above a contact: 'PRO 312' or 'P312'."""
    name = str(resname).strip()
    if notation == 'one-letter' and one_letter(name) != 'X':
        return f"{one_letter(name)}{resnum}"
    return f"{name} {resnum}"


def draw_sequence_comparison(mappers, names, scores, output_file,
                             title='Sequence track', dpi=300, theme=None,
                             notation='three-letter'):
    """Shared sequence row + one interaction row per ligand.  Returns the path.

    The shared sequence row always uses one-letter amino-acid characters; the
    rotated labels over contacting residues follow ``notation``.
    """
    c = colours(theme)
    colour_of = interaction_colours(c)
    seq = collect_sequence(mappers)
    hits = collect_hits(mappers)
    xpos, gaps, spans, width = build_layout(seq, hits)

    all_types = {t for h in hits for by_res in h.values()
                 for types in by_res.values() for t in types}
    handles = [Line2D([], [], marker='o', ls='', ms=8, color=colour_of[t],
                      label=INTERACTION_STYLE[t][0])
               for t in INTERACTION_STYLE if t in all_types]

    max_stack = max([1] + [len(set(types)) for h in hits for by_res in h.values()
                           for types in by_res.values()])
    stack_h = 0.30 * max_stack
    row_gap = 0.55 + stack_h
    first_y = -1.05 - stack_h
    last_y = first_y - (len(mappers) - 1) * row_gap
    three = notation != 'one-letter'
    y_min, y_max = last_y - 0.9, 2.3 if three else 1.7
    height_units = y_max - y_min

    unit = 0.22
    fig_w = min(28.0, max(10.0, unit * max(width, 20) + 1.4))
    fig_h = max(3.6, unit * height_units + 1.5)

    with _themed(c):
        fig, ax = plt.subplots(figsize=(fig_w, fig_h))
        if not xpos:
            ax.text(0.5, 0.5, 'No interactions detected', ha='center', va='center',
                    fontsize=12, color=c['muted'], transform=ax.transAxes)
            ax.axis('off')
            fig.savefig(output_file, dpi=dpi, facecolor=c['paper'], bbox_inches='tight')
            plt.close(fig)
            return output_file

        # ---- shared protein sequence row ------------------------------------
        for (chain, n), px in xpos.items():
            if n not in seq.get(chain, {}):
                continue
            hit = any(n in h.get(chain, {}) for h in hits)
            ax.text(px, 0, one_letter(seq[chain][n]), ha='center', va='center',
                    fontsize=10, family='monospace',
                    color=c['text'] if hit else c['muted'],
                    alpha=1 if hit else 0.6, fontweight='bold' if hit else 'normal')

        # residue labels above the sequence (once, shared by all ligands)
        for chain in seq:
            for n in sorted({n for h in hits for n in h.get(chain, {})}):
                if (chain, n) not in xpos:
                    continue
                ax.text(xpos[(chain, n)], 0.55,
                        residue_label(seq[chain].get(n, 'X'), n, notation),
                        rotation=90, ha='center', va='bottom', fontsize=8.5,
                        color=c['text'])

        # collapsed non-contacting stretches
        for px, hidden, _chain in gaps:
            ax.text(px, 0, '//', ha='center', va='center', fontsize=11, color=c['muted'])
            ax.text(px, -0.45, f'{hidden} aa', ha='center', va='center',
                    fontsize=7.5, color=c['muted'])

        # chain labels only when the receptor has more than one chain
        if len(spans) > 1:
            for chain, start, _end in spans:
                ax.text(start, 1.85 if three else 1.25,
                        f"Chain {chain.strip() or '·'}", ha='left',
                        va='center', fontsize=9, color=c['muted'], fontweight='bold')

        # ---- one interaction row per ligand --------------------------------
        for li, (mapper, name, score, per_ligand) in enumerate(
                zip(mappers, names, scores, hits)):
            y0 = first_y - li * row_gap
            ax.plot([0, max(width - 1, 0)], [y0, y0], color=c['muted'], lw=0.6,
                    alpha=0.35, zorder=0)
            ax.text(-0.6, y0 + stack_h / 2, name, ha='right', va='center',
                    fontsize=10.5, fontweight='bold', color=c['text'])
            if score is not None:
                ax.text(-0.6, y0 + stack_h / 2 - 0.34, f"{score:.2f} kcal/mol",
                        ha='right', va='center', fontsize=8, color=c['muted'])
            for chain, by_res in per_ligand.items():
                for n, types in by_res.items():
                    if (chain, n) not in xpos:
                        continue
                    px = xpos[(chain, n)]
                    counts = Counter(types)
                    ordered = sorted(counts, key=lambda t: TYPE_ORDER.get(t, 99))
                    ax.plot([px, px], [y0 + 0.12, y0 + 0.28 + 0.30 * len(ordered)],
                            color=c['muted'], lw=0.9, alpha=0.5, zorder=1)
                    for k, itype in enumerate(ordered):
                        ax.scatter(px, y0 + 0.34 + 0.30 * k,
                                   s=min(150, 60 + 22 * (counts[itype] - 1)),
                                   color=colour_of[itype], zorder=3,
                                   edgecolors=c['paper'], linewidths=0.6)

        left = -max(4.5, 0.075 * width)
        ax.set_xlim(left, max(width - 0.2, 1))
        ax.set_ylim(y_min, y_max)
        ax.axis('off')

        fig.suptitle(title, fontsize=16, color=c['title'],
                     y=1 - 0.3 / fig.get_figheight())
        if handles:
            fig.legend(handles=handles, loc='lower center', ncol=8, frameon=False,
                       fontsize=10, labelcolor=c['title'],
                       bbox_to_anchor=(0.5, 0.04 / fig.get_figheight()))
        fig.savefig(output_file, dpi=dpi, facecolor=c['paper'], bbox_inches='tight')
        plt.close(fig)
    return output_file


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main(argv=None):
    parser = argparse.ArgumentParser(
        description='Compare the sequence-track interactions of two or more ligands '
                    'docked into the same receptor (pose 1 by default).')
    parser.add_argument('ligands', nargs='+', help='ligand PDBQT/PDB files (at least two)')
    parser.add_argument('--receptor', default='receptor.pdbqt',
                        help='receptor PDBQT/PDB file (default: receptor.pdbqt)')
    parser.add_argument('--pose', type=int, default=1,
                        help='ligand pose to analyse, 1-based (default: 1)')
    parser.add_argument('--outdir', default=None,
                        help='output folder (default: sequence_compare_<ligands>)')
    parser.add_argument('--notation', choices=('three-letter', 'one-letter'),
                        default='three-letter',
                        help='residue label style for rotated contact labels '
                             '(default: three-letter); the shared sequence row '
                             'always uses one-letter characters')
    parser.add_argument('--figure', default=None,
                        help='output PNG filename (default: '
                             '<receptor>_<ligand1>_<ligand2>_interactions_sequence.png '
                             'for two ligands, sequence_track_comparison.png otherwise)')
    parser.add_argument('--dpi', type=int, default=300, help='figure resolution (default: 300)')
    parser.add_argument('--title', default=None, help='override the figure title')
    args = parser.parse_args(argv)

    ligands = args.ligands
    if len(ligands) < 2:
        parser.error('at least two ligand files are required')
    if not os.path.isfile(args.receptor):
        parser.error(f"receptor file not found: {args.receptor}")
    for path in ligands:
        if not os.path.isfile(path):
            parser.error(f"ligand file not found: {path}")

    names = [os.path.splitext(os.path.basename(p))[0] for p in ligands]
    outdir = args.outdir or 'sequence_compare_' + '_'.join(names)
    os.makedirs(outdir, exist_ok=True)

    mappers, scores, all_rows = [], [], []
    for path, name in zip(ligands, names):
        mapper = HybridProtLigMapper(args.receptor, ligand_file=path,
                                     ligand_pose=args.pose)
        mapper.detect_interactions()
        mappers.append(mapper)
        scores.append(mapper.docking_score)
        rows = contact_rows(mapper, name, args.pose)
        all_rows.extend(rows)

        csv_path = os.path.join(outdir, f'{name}_interactions.csv')
        write_csv(csv_path, rows)
        by_type = Counter(r['interaction_type'] for r in rows)
        residues = {(r['protein_chain'], r['protein_resnum']) for r in rows}
        print(f"{name}: {len(rows)} interactions with {len(residues)} residues "
              f"({', '.join(f'{k} {v}' for k, v in sorted(by_type.items()))})")
        print(f"  -> {csv_path}")

    combined = os.path.join(outdir, 'all_ligands_interactions.csv')
    write_csv(combined, all_rows)
    print(f"combined contacts -> {combined}")

    receptor_name = os.path.splitext(os.path.basename(args.receptor))[0]
    title = args.title or 'Sequence track: ' + ' · '.join([receptor_name] + names)
    if args.figure:
        png = (os.path.join(outdir, args.figure)
               if not os.path.dirname(args.figure) else args.figure)
    elif len(ligands) == 2:
        png = os.path.join(outdir, f"{receptor_name}_{names[0]}_{names[1]}_interactions_sequence.png")
    else:
        png = os.path.join(outdir, 'sequence_track_comparison.png')
    draw_sequence_comparison(mappers, names, scores, png, title=title, dpi=args.dpi,
                             notation=args.notation)
    print(f"figure -> {png}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
