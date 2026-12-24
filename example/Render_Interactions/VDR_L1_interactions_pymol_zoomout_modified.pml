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
select pm_site, (complex and chain A and resi 312) or (complex and chain A and resi 315) or (complex and chain A and resi 316) or (complex and chain A and resi 393)
show sticks, pm_site
color grey60, pm_site and elem C
color atomic, pm_site and not elem C
label pm_site and name CA, "%s %s" % (oneletter, resi)
set label_size, 18
set_color pm_hydrogen_bonds, [0.102, 0.561, 0.235]
set_color pm_alkyl_pi, [0.298, 0.498, 0.690]
set_color pm_hydrophobic, [0.525, 0.557, 0.588]
set dash_gap, 0.35
set dash_radius, 0.06
set dash_round_ends, 1
set label_color, black
distance pm_hydrogen_bonds_1, (complex and chain L and resi 999 and name O), (complex and chain A and resi 315 and name NZ)
set dash_color, pm_hydrogen_bonds, pm_hydrogen_bonds_1
hide labels, pm_hydrogen_bonds_1
pseudoatom pm_ring1, pos=[19.47, 34.04, 44.8]
show spheres, pm_ring1
set sphere_scale, 0.25, pm_ring1
color grey50, pm_ring1
distance pm_alkyl_pi_2, pm_ring1, (complex and chain A and resi 316 and name CD1)
set dash_color, pm_alkyl_pi, pm_alkyl_pi_2
hide labels, pm_alkyl_pi_2
distance pm_hydrophobic_3, (complex and chain L and resi 999 and name C12), (complex and chain A and resi 393 and name CD2)
set dash_color, pm_hydrophobic, pm_hydrophobic_3
hide labels, pm_hydrophobic_3
distance pm_hydrophobic_4, (complex and chain L and resi 999 and name C12), (complex and chain A and resi 312 and name CB)
set dash_color, pm_hydrophobic, pm_hydrophobic_4
hide labels, pm_hydrophobic_4
distance pm_hydrophobic_5, (complex and chain L and resi 999 and name C22), (complex and chain A and resi 316 and name CA)
set dash_color, pm_hydrophobic, pm_hydrophobic_5
hide labels, pm_hydrophobic_5
group pm_contacts, pm_*_*
orient pm_ligand
zoom pm_ligand, 8
set bg_rgb, [1.000, 1.000, 1.000]
set ray_opaque_background, 1
# label styling (appended last so it overrides the scene)
set label_size, 12
set label_outline_color, white
set ray_label_specular, 0
set label_placement_offset, [0, 1.5, 4]
set label_connector, 1
set label_connector_color, grey50
set label_connector_width, 1.5
png VDR_L1_interactions_pymol_zoomout.png, width=2000, height=1500, dpi=300, ray=1
