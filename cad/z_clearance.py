"""Z-axis clearance check for the bed arm vs the top Z parts, both variants.

With the bed at the nozzle (highest position) the arm pad is closest to the top rod clamp and the lead-screw top
holder. Reports the x-gap (inward, bounding boxes over the overlapping z range) per variant.
Usage: for v in 300 200; do DARDEXY_VARIANT=$v python3 cad/z_clearance.py; done
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import variants
import z_axis as Z

def box(name, fn):
    return np.array(Z.world_right(name, fn()).bounding_box()).reshape(2, 3)

arm = box("z_bed_arm", Z.bed_arm)
parts = {"top rod clamp": box("z_rod_holder", Z.rod_holder), "lead-screw top holder": box("z_screw_top_holder", Z.screw_top_holder)}
print(f"variant {variants.name()}: arm u {Z.X_INNER - arm[1][0]:.1f}..{Z.X_INNER - arm[0][0]:.1f}, top z {arm[1][2]:.1f}")
ok = True
for n, b in parts.items():
    zov = min(arm[1][2], b[1][2]) - max(arm[0][2], b[0][2])
    gap = b[0][0] - arm[1][0]                       # holder inner face x - arm outer x
    print(f"  {n}: z overlap {zov:.1f} mm, lateral gap {gap:.1f} mm")
    ok &= (zov <= 0) or gap >= 3.0
print("PASS (>= 3 mm)" if ok else "FAIL")
sys.exit(0 if ok else 1)
