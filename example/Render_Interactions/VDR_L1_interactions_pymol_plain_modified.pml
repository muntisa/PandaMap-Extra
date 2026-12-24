# PandaMap scene: Contacts: VDR · L1
# Run in PyMOL: File > Run Script (or: pymol <this file>)
load example\pandamap_oneletter_exports\VDR_L1_interactions_pymol_complex.pdb, complex
hide everything
show cartoon, complex
color grey80, complex
set cartoon_transparency, 0.7
select pm_ligand, (complex and chain L and resi 999)
show sticks, pm_ligand
set_color pm_ligand_c, [0.941, 0.549, 0.000]
color pm_ligand_c, pm_ligand and elem C
color atomic, pm_ligand and not elem C
set_color pm_hydrogen_bonds, [0.102, 0.561, 0.235]
orient pm_ligand
zoom pm_ligand, 8
set bg_rgb, [1.000, 1.000, 1.000]
set ray_opaque_background, 1
png VDR_L1_interactions_pymol_plain.png, width=2000, height=1500, dpi=300, ray=1
