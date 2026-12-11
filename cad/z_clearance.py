"""Z-axis clearance check for the bed holder + aluminium bed beams vs the top Z parts, both variants.

With the bed at the nozzle (highest position) the holder and the rail are closest to the top rod clamp and the lead-screw
top holder. Reports the minimum surface distance (sampled points, ~0.5 mm resolution) per pair; PASS needs >= 2.5 mm.
Usage: for v in 300 200; do DARDEXY_VARIANT=$v python3 cad/z_clearance.py; done
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import trimesh
from scipy.spatial import cKDTree
import variants
import z_axis as Z


def pts(name, fn, n=120000, ys=(0.0,)):
    t = Z.tm(Z.world_right(name, fn()))
    p = trimesh.sample.sample_surface(t, n, seed=1)[0]
    return np.vstack([p + [0, y, 0] for y in ys])


moving = {"bed holder": pts("z_bed_holder", Z.bed_holder), "bed beams": pts("z_bed_rail", Z.bed_beams)}
fixed = {"top rod clamp": pts("z_rod_holder", Z.rod_holder, ys=(-Z.ROD_DY, Z.ROD_DY)), "lead-screw top holder": pts("z_screw_top_holder", Z.screw_top_holder)}
print(f"variant {variants.name()}: X beams at y +-{Z.ROD_DY}, u {Z.RAIL_U0:.2f}..{Z.RAIL_U1:.2f} (cut {Z.RAIL_L:.0f}), top at holder z {Z.RAIL_TOP}")
ok = True
for mn, mp in moving.items():
    tree = cKDTree(mp)
    for fn_, fp in fixed.items():
        d = tree.query(fp)[0].min()
        print(f"  {mn} - {fn_}: {d:.1f} mm")
        ok &= d >= 2.5
print("PASS (>= 2.5 mm)" if ok else "FAIL")
sys.exit(0 if ok else 1)
