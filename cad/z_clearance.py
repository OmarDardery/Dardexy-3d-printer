"""Z-axis clearance check for the bed holder + aluminium bed beams vs the top Z parts, both variants.

With the bed at the nozzle (highest position) the holder and the rail are closest to the top holder (v6). Reports the minimum surface distance (sampled points, ~0.5 mm resolution) per pair; PASS needs >= 2.5 mm.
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


def brass_nut_assy():
    A = Z.AXIS_U
    zn = Z.HB_NUT_Z
    m = Z.zcyl(A, 0, zn - Z.NUT_FLANGE, zn, 22.0) + Z.zcyl(A, 0, zn, zn + 11.5, 10.2)
    for k in range(4):
        a = np.radians(45 + 90 * k)
        u_s, y_s = A + (Z.NUT_PCD / 2) * np.cos(a), (Z.NUT_PCD / 2) * np.sin(a)
        m += Z.zcyl(u_s, y_s, zn - Z.NUT_FLANGE - 3.0, zn - Z.NUT_FLANGE + 12.0, 3.0)
        m += Z.zcyl(u_s, y_s, zn - Z.NUT_FLANGE - 3.0, zn - Z.NUT_FLANGE, 5.5)
    return m


moving = {
    "bed holder": pts("z_bed_holder", Z.bed_holder),
    "steel carriage": pts("z_bed_carriage", Z.bed_carriage),
    "brass nut": pts("z_bed_holder", brass_nut_assy),
}
fixed = {"top holder": pts("z_top_holder", Z.top_holder)}
print(f"variant {variants.name()}: steel carriage plate (Flux {'26737' if Z.BED_HOLE > 220 else '26813'}), top at holder z {Z.PLATE_TOP}")
ok = True
for mn, mp in moving.items():
    tree = cKDTree(mp)
    for fn_, fp in fixed.items():
        d = tree.query(fp)[0].min()
        print(f"  {mn} - {fn_}: {d:.1f} mm")
        ok &= d >= 2.5
# v7 open rod holes: the longest rod / lead screw (ROD_POKE_MAX above the top holder) vs the toolhead passing over them
from mercury_toolhead import ToolheadParams as _THP
_TP = _THP()
col = Z.X_INNER - Z.AXIS_U - (Z.ROD_D + 0.1) / 2 - _TP.X_STOP_NOZZLE_X   # toolhead x (nozzle frame) over the column edge
lows = []
for f in ("hex_cover", "hex_duct", "hex_plate", "hex_clamp"):
    t = trimesh.load(os.path.join(Z.ROOT, "stl", "toolhead_hex", f + "_installed.stl"))
    for sg in (-1, 1):           # +X stop: right side over the right rods; -X stop: left side over the left rods
        v = t.vertices[sg * t.vertices[:, 0] >= col]
        if len(v):
            lows.append(v[:, 2].min())
    # faces crossing the column edge are covered: the sampled surface below
    p = trimesh.sample.sample_surface(t, 200000, seed=1)[0]
    for sg in (-1, 1):
        q = p[sg * p[:, 0] >= col]
        if len(q):
            lows.append(q[:, 2].min())
gap = min(lows) - (Z.Z_TOP_UNDERSIDE + Z.ROD_POKE_MAX)
print(f"  toolhead over the rods/screw - longest rod ({Z.ROD_L_MAX:.0f}) top: {gap:.1f} mm")
ok &= gap >= 1.5
print("PASS (>= 2.5 mm, rod top >= 1.5 mm)" if ok else "FAIL")
sys.exit(0 if ok else 1)
