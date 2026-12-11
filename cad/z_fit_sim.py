"""Z fit simulation: sweeps the bed through its whole travel and checks every moving Z part against everything fixed.

Moving (rides with the bed): both bed holders, LM8LUU, brass nuts + M3 heads, 2020 bed beams (along X), bed caps, springs,
knobs, bed screws, bed plate. Fixed: rods, lead screws, top and bottom rod holders, lead-screw top holders, couplers,
motor mounts + motors, the frame's 2020s (side, front/back, uprights). Pairs that are meant to touch (rod in LM8LUU,
lead screw in the brass nut) are skipped; the rod and lead screw are checked against the printed holder instead.

For each Z (0 = bed top at the nozzle, every 2 mm to Klipper's position_max, then on to the first contact) it reports
any overlap (exact mesh booleans, manifold3d) and the closest gaps at Z = 0 and Z = position_max.
Usage: for v in 300 200; do DARDEXY_VARIANT=$v python3 cad/z_fit_sim.py; done   (writes sim/z_fit[_200].json)
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import manifold3d as m3
import trimesh
from scipy.spatial import cKDTree
import variants as V
import z_axis as Z

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
v = V.active()
ZT = Z.Z_TOP_UNDERSIDE                    # top-local z = 0
ZBOT = Z.Z_TOP_UNDERSIDE - Z.H_FRAME      # bottom-local z = 0 (top of the bottom side 2020)
ZC0 = Z.NOZZLE_Z - Z.BED_ABOVE_ARM - Z.ARM_RISE   # bed-holder z = 0 with the bed top at the nozzle
FY_IN = (V.BASE["frame_y_out"] - v["dy"] - 40.0) / 2.0   # frame inner half-length in Y
YC = Z.Y_BED_CENTER
BED = v["bed_plate_mm"][0]
KNOB_D = Z.KNOB_D
SCREW_L = 55.0                            # M4x55 (200 build: M3x55)
cfg = open(os.path.join(ROOT, v["klipper_cfg"])).read()
ZMAX = float(re.search(r"\[stepper_z\][^\[]*?position_max:\s*([\d.]+)", cfg, re.S).group(1))


def mirror(m, s):
    """Left side (s = -1) is the right side rotated 180 deg about Z: (u, y) -> (u, -y); same local u."""
    return m if s > 0 else m.scale([1, -1, 1])


def side_parts(s):
    A, R = Z.AXIS_U, Z.ROD_DY
    mov, fix = {}, {}
    zc = ZC0
    mov["bed holder"] = Z.bed_holder().translate([0, 0, zc])
    mov["bed beams (2020, along X)"] = Z.bed_beams().translate([0, 0, zc])
    rt = zc + Z.RAIL_TOP
    hw = []
    for dy in (-R, R):
        hw += [Z.bed_cap().translate([Z.BED_HOLE_U, dy, rt])]                                          # cap on the beam
        hw += [Z.zcyl(Z.BED_HOLE_U, dy, rt + Z.CAP_T, rt + Z.CAP_T + 10.0, 9.0)]                      # spring
        hw += [Z.zcyl(Z.BED_HOLE_U, dy, rt + Z.BED_ABOVE_ARM - SCREW_L, rt + Z.BED_ABOVE_ARM - 3, 4.0)]  # screw shank below the bed
        fl = rt - Z.RAIL_W - Z.HB_PAD_T                                                                # cradle floor underside
        hw += [Z.zcyl(Z.BED_HOLE_U, dy, fl - 10.0, fl - 0.5, KNOB_D)]                                  # thumb-nut in the recess
    mov["bed hardware (caps, springs, screws, knobs)"] = m3.Manifold.batch_boolean(hw, m3.OpType.Add)
    nut = Z.zcyl(A, 0, zc + Z.HB_NUT_Z - Z.NUT_FLANGE, zc + Z.HB_NUT_Z, 22.0)          # flange (the body is inside the holder)
    for k in range(4):
        a = np.radians(45 + 90 * k)
        nut += Z.zcyl(A + 8 * np.cos(a), 8 * np.sin(a), zc + Z.HB_NUT_Z - Z.NUT_FLANGE - 3.0, zc + Z.HB_NUT_Z - Z.NUT_FLANGE, 5.5)
    mov["brass nut + M3 heads"] = nut
    # fixed
    for dy in (-R, R):
        fix[f"top rod holder y{dy:+.0f}"] = Z.rod_holder().translate([0, dy, ZT])
        fix[f"bottom rod holder y{dy:+.0f}"] = Z.rod_holder().translate([0, dy, ZBOT - 20.0])
        fix[f"rod y{dy:+.0f}"] = Z.zcyl(A, dy, ZBOT - 52.0, ZT - 6.5, Z.ROD_D)
    fix["lead-screw top holder"] = Z.screw_top_holder().translate([0, 0, ZT])
    fix["lead screw"] = Z.zcyl(A, 0, ZBOT + Z.COUPLER_TOP - 12.0, ZT - 14.0, 8.0)
    fix["coupler"] = Z.zcyl(A, 0, ZBOT - 19.0, ZBOT + Z.COUPLER_TOP, 19.0)
    fix["motor mount + motor"] = Z.motor_mount().translate([0, 0, ZBOT]) + Z.box(A - 21.15, A + 21.15, -21.15, 21.15, ZBOT + Z.MOTOR_SHELF[0] - Z.NEMA_L, ZBOT + Z.MOTOR_SHELF[0])
    yf0, yf1 = -FY_IN - YC, FY_IN - YC                    # local y of the front / rear inner faces
    fr = [Z.box(-20, 0, yf0 - 20, yf1 + 20, ZT, ZT + 20), Z.box(-20, 0, yf0, yf1, ZBOT - 20, ZBOT)]   # side 2020s, top + bottom
    for y0 in (yf0 - 20, yf1):
        fr += [Z.box(-20, Z.X_INNER, y0, y0 + 20, ZT, ZT + 20), Z.box(-20, Z.X_INNER, y0, y0 + 20, ZBOT - 20, ZBOT),   # X members (to the centre)
               Z.box(-20, 0, y0, y0 + 20, ZBOT - 20, ZT)]                                                            # upright
    fix["frame 2020s"] = m3.Manifold.batch_boolean(fr, m3.OpType.Add)
    return {f"{k} ({'R' if s > 0 else 'L'})": mirror(m, s) for k, m in mov.items()}, \
           {f"{k} ({'R' if s > 0 else 'L'})": mirror(m, s) for k, m in fix.items()}


# both sides in the right side's local frame: the left side is the mirror image in y and sits 2 * X_INNER - u away,
# so a left part can only meet a right part through the bed (checked separately below)
mov_R, fix_R = side_parts(1)
bed = Z.box(Z.X_INNER - BED / 2, Z.X_INNER + BED / 2, -BED / 2, BED / 2, ZC0 + Z.RAIL_TOP + Z.BED_ABOVE_ARM - 3.0, ZC0 + Z.RAIL_TOP + Z.BED_ABOVE_ARM)
mov_R["bed plate"] = bed            # bed spans both sides: u from X_INNER - BED/2 (centre at u = X_INNER)
SKIP = {("brass nut + M3 heads (R)", "lead screw (R)")}


def vol(m):
    return m.volume() if hasattr(m, "volume") else m.get_volume()


def overlaps(dz):
    hits = []
    for mn, mm in mov_R.items():
        mt = mm.translate([0, 0, -dz])
        for fn, fm in fix_R.items():
            if (mn, fn) in SKIP:
                continue
            iv = vol(mt ^ fm)
            if iv > 1e-3:
                hits.append((mn, fn, round(iv, 2)))
    return hits


def gaps(dz, n=60000):
    """Closest surface distance per moving part to anything fixed (sampled, ~0.5 mm)."""
    fpts = {fn: trimesh.sample.sample_surface(Z.tm(fm), n, seed=1)[0] for fn, fm in fix_R.items()}
    out = {}
    for mn, mm in mov_R.items():
        t = Z.tm(mm.translate([0, 0, -dz]))
        tree = cKDTree(trimesh.sample.sample_surface(t, n, seed=2)[0])
        thru = mn.startswith("bed holder")       # rods and lead screw pass through its bores (radial gaps printed below)
        best = min(((tree.query(p)[0].min(), fn) for fn, p in fpts.items()
                    if (mn, fn) not in SKIP and not (thru and fn.startswith(("rod ", "lead screw")))))
        out[mn] = (round(float(best[0]), 1), best[1])
    return out


bed_top0 = ZC0 + Z.RAIL_TOP + Z.BED_ABOVE_ARM
print(f"variant {V.name()}: bed top at Z=0 is {bed_top0:.2f} (nozzle {Z.NOZZLE_Z}); Klipper position_max {ZMAX:g}")
assert abs(bed_top0 - Z.NOZZLE_Z) < 1e-6, "bed does not reach the nozzle"
bad = []
zs = list(np.arange(0.0, ZMAX, 2.0)) + [ZMAX]
for dz in zs:
    h = overlaps(dz)
    if h:
        bad.append((dz, h))
print(f"sweep 0..{ZMAX:g} mm in 2 mm steps ({len(zs)} positions): " + ("NO CONTACT" if not bad else f"CONTACT at {len(bad)} positions"))
for dz, h in bad[:5]:
    print(f"  Z {dz:g}: {h}")
# first contact below position_max
lo = (bad[0][0] - 2.0) if bad else ZMAX
while not overlaps(lo + 1.0) and lo < ZMAX + 200:
    lo += 1.0
limit = lo
first = overlaps(lo + 1.0)
print(f"first contact going down: Z {limit + 1:g} ({first[0][0]} vs {first[0][1]}); margin below position_max {limit - ZMAX:.0f} mm")
g0, g1 = gaps(0.0), gaps(ZMAX)
print("closest gaps (mm)       at Z=0                              at Z=max")
for k in mov_R:
    print(f"  {k:52s} {g0[k][0]:5.1f} {g0[k][1]:28s} {g1[k][0]:5.1f} {g1[k][1]}")
print(f"  rods / lead screw pass through the holder: radial gap {(Z.LM8LUU_D + 0.15 - Z.ROD_D) / 2:.2f} mm (rod in the LM8LUU bore, "
      f"no contact), {(Z.NUT_HOLE_D - 8.0) / 2:.2f} mm (lead screw in the nut hole)")
# moving vs moving: bed hardware and the bed plate against the holder (they ride together)
ht = Z.tm(mov_R["bed holder (R)"])
hp = cKDTree(trimesh.sample.sample_surface(ht, 80000, seed=3)[0])
inner = {}
for mn in ("bed hardware (caps, springs, screws, knobs) (R)", "bed plate"):
    iv = vol(mov_R[mn] ^ mov_R["bed holder (R)"])
    d = hp.query(trimesh.sample.sample_surface(Z.tm(mov_R[mn]), 80000, seed=4)[0])[0].min()
    inner[mn] = round(float(d), 1)
    print(f"  {mn} vs bed holder: {'OVERLAP ' + str(round(iv, 1)) if iv > 1e-3 else 'no contact'}, closest {d:.1f} mm")
    bad += [("riding", [(mn, "bed holder", iv)])] if iv > 1e-3 else []
ok = not bad
out = {"variant": V.name(), "position_max": ZMAX, "contact_free_sweep": ok, "first_contact_z": limit + 1,
       "first_contact": first[0][:2], "gaps_z0": g0, "gaps_zmax": g1, "riding_gaps_to_holder": inner}
p = os.path.join(ROOT, "sim", "z_fit" + V.suffix() + ".json")
json.dump(out, open(p, "w"), indent=1)
print("PASS" if ok else "FAIL", "->", os.path.relpath(p, ROOT))
sys.exit(0 if ok else 1)
