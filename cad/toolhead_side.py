"""EXPERIMENT (omar, 2026-12-12): side-fan toolhead. Nothing at the rear.

  left  : 4010 heatsink fan on the LEFT side, blowing +X through the CR-10 heatsink fins; the M12 probe sits outboard of it.
  right : 5015 blower on the RIGHT side, intake facing IN, so it breathes the heatsink exhaust (the 4010 helps it a little).
          A hex-grille front lets the right plenum take extra air / spill the surplus.
  duct  : the E34M1 Dual Horns are kept unchanged from Y -20 forward (the outlets, so the air that reaches the nozzle
          is the same); their rear legs (Y > -20) are replaced by a low manifold behind the Volcano that a short channel
          from the blower outlet feeds from the right.

Same installed frame as toolhead_own.py (X0 = nozzle, Y0 = beam centre, Z0 = beam bottom). Nozzle unchanged.
Parts (CC BY-NC-SA 4.0; the horn outlets are from E34M1 / EVA 3 by Jonathan Harper, CC BY-NC-SA 4.0):
  side_plate   own_plate without the rear duct inserts, + 2 inserts for the shroud's top tabs
  side_shroud  heatsink box + left fan plenum (4010 face) + right blower plenum + hex front + probe clamp
  side_duct    blower outlet channel + manifold + Dual Horns cut at Y -20
Usage: python3 cad/toolhead_side.py -> stl/toolhead_side/
"""
import json
import math
import os
import sys

import manifold3d as m3
import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toolhead_own as O
from toolhead_own import (T, P, NX, NY, HS_FRONT, HS_BACK, PLATE_Y0, FIT, box, xcyl, ycyl, zcyl, union, load_e34m1,
                          to_trimesh, drop_to_bed, _clean, insert_y, insert_z, check_single, sb)
from mercury_toolhead import from_trimesh

OUT = os.path.join(T.ROOT, "stl", "toolhead_side")
hull = m3.Manifold.batch_hull
WALL = 1.6
HW = 10.25                                    # heatsink pocket half width (heatsink X +-10)
HS_Z = (P.hs_z0, P.hs_z1)                     # -3.5 .. 23.5
REAR_IN = -30.1                               # plenum inner rear face (plate front face is -28.64; 0.3 fit + 1.16 wall)
REAR_OUT = PLATE_Y0 - FIT                     # -28.94
GRAB_X = 25.0                                 # belt grabbers reach X +-25 (Y -28.5..-21.4, Z -5.2..25.1)
BELT_Y = -21.58                               # belts' front face (Z 2..18, |X| > 25)

# 4010 (left): body X -37..-27, centred Y -42.5 (its rear edge stays in front of the belts), Z 10 (heatsink centre)
F_X0, F_X1 = -37.0, -27.0
F_YC, F_ZC = -42.5, 10.0
F_FACE = (-27.0, -25.3)                       # mounting face (0.3 clear of the grabbers at X -25)
# 5015 (right): disc in the YZ plane, X 26..41, intake face toward -X, outlet down at the rear corner
B_X0 = 26.0
B_YMAX = -22.6
B_ZMIN = 0.0
# probe: outboard of the 4010, in front of the X-joints (they reach Y -40.6 at the X stop)
PRB_X, PRB_Y = -44.0, -51.0                   # ring outer at X -53: 1 mm off the front towers at the -X / front corner
PRB_RING_Z = (-19.0, -11.0)                   # above the Y frame (Z -19.85) and under the fan (Z -10)
DUCT_CUT_Y = -20.0
MAN_Y = (DUCT_CUT_Y - 1.5, -11.0)             # manifold (outer) Y range behind the cut
MAN_Z = (-28.0, -2.6)
DCOL = (4.0, -17.0)                           # duct screw columns at X +-4, Y -17 (M3x30 up into the plate)


def blower():
    """Reference 5015, turned so its intake (the E34M1 rear-facing side) faces -X and the outlet points down at the rear."""
    bl = from_trimesh(trimesh.load(os.path.join(T.E34M1_DIR, "installed", "ref_5015_blower.stl")))
    r = bl.rotate([0, 0, 90])                 # (x, y) -> (-y, x): ref +Y face (intake) -> -X; ref +X (outlet side) -> +Y
    b = r.bounding_box()
    return r.translate([B_X0 - b[0], B_YMAX - b[4], B_ZMIN - b[2]])


def blower_outlet():
    """Outlet rectangle at the blower's bottom (from the reference: 20 x 15 mm at the outlet end)."""
    b = blower().bounding_box()
    return (b[0], b[3], b[4] - 20.0, b[4], b[2])          # x0, x1, y0, y1, z


def hex_cuts_y(x0, x1, z0, z1, y0, y1, af=6.0, web=1.6):
    """Honeycomb through-cuts (axis Y) filling the rectangle x0..x1, z0..z1."""
    r = af / math.sqrt(3.0)
    px, pz = af + web, (af + web) * math.sqrt(3.0) / 2.0
    cuts = []
    row = 0
    z = z0 + r
    while z + r <= z1:
        x = x0 + af / 2.0 + (px / 2.0 if row % 2 else 0.0)
        while x + af / 2.0 <= x1:
            c = m3.Manifold.cylinder(y1 - y0, r, r, 6).rotate([-90, 0, 0]).translate([x, y0, z])
            cuts.append(c)
            x += px
        z += pz
        row += 1
    return cuts


# ----------------------------------------------------------------------------------------------- plate
def build_plate():
    deck = box(-22.0, 22.0, -20.2, 16.6, 33.0, 43.0)
    front = box(-22.0, 22.0, PLATE_Y0, -13.5, O.Z_BOT, 43.0)
    M = union([deck, front]) - O._grow(load_e34m1("e34m1_belt_grabbers"), FIT)
    cuts = []
    for x, y in O.CARR_HOLES:
        cuts += [zcyl(x, y, 30.0, 44.0, P.M3_CLEAR_D), zcyl(x, y, 37.0, 44.0, 6.4)]
    for sx in (-1, 1):
        cuts += insert_y(sx * P.HS_BOLT_X, P.hs_bolt_z, PLATE_Y0, +1)       # heatsink bolts (now M3x20, they clamp the shroud)
        cuts += insert_y(sx * 17.0, 39.0, PLATE_Y0, +1)                     # shroud top tabs (M3x8 along +Y)
        cuts += insert_z(sx * DCOL[0], DCOL[1], O.Z_BOT, +1)                     # duct (M3x30 from below through its sealed columns)
    return check_single(M - union(cuts), "plate")


# ----------------------------------------------------------------------------------------------- shroud
def plenum_voids():
    win_z = (HS_Z[0] + 0.3, HS_Z[1] - 0.3)
    hs_win_l = box(-HW - 0.3, -HW + 0.01, HS_FRONT + 0.2, REAR_IN, *win_z)
    hs_win_r = box(HW - 0.01, HW + 0.3, HS_FRONT + 0.2, REAR_IN, *win_z)
    fy0, fy1 = F_YC - 18.0, F_YC + 18.0
    fz0, fz1 = F_ZC - 18.0, F_ZC + 18.0
    left = union([hull([hs_win_l, box(F_FACE[1] - 0.01, F_FACE[1], fy0, REAR_IN, fz0, fz1)]),
                  box(F_FACE[0] - 0.5, F_FACE[1] + 0.01, fy0, fy1, fz0, fz1) ^
                  m3.Manifold.cylinder(3.0, 18.5, 18.5, 64).rotate([0, 90, 0]).translate([F_FACE[0] - 0.5, F_YC, F_ZC]).hull()])
    b = blower().bounding_box()
    by0, bz0, bz1 = b[1] + 3.0, b[2] + 3.0, b[5] - 3.0
    right = hull([hs_win_r, box(B_X0 - 0.01, B_X0 + 0.01, by0, REAR_IN, bz0, bz1)])
    return left, right


def build_shroud():
    left_in, right_in = plenum_voids()
    # outer shells: hulls of grown boxes (manifold3d has no offset)
    fy0, fy1 = F_YC - 20.0, F_YC + 20.0
    fz0, fz1 = F_ZC - 20.0, F_ZC + 20.0
    hs_l = box(-HW - 0.3 - WALL, -HW, HS_FRONT - 1.4, REAR_OUT, HS_Z[0] - WALL, HS_Z[1] + WALL)
    hs_r = box(HW, HW + 0.3 + WALL, HS_FRONT - 1.4, REAR_OUT, HS_Z[0] - WALL, HS_Z[1] + WALL)
    L_out = union([hull([hs_l, box(F_FACE[1] - 0.01, F_FACE[1], fy0 + 0.5, REAR_OUT, fz0 + 0.5, fz1 - 0.5)]),
                   box(F_FACE[0], F_FACE[1], fy0, fy1, fz0, fz1)])
    b = blower().bounding_box()
    R_out = hull([hs_r, box(B_X0 - 0.01, B_X0, b[1], REAR_OUT, b[2], b[5])])
    # heatsink box: front wall (clamped by the 2 heatsink bolts) + roof; the plenums are its side walls
    hs_box = union([box(-HW - 0.3, HW + 0.3, HS_FRONT - 3.0, HS_FRONT, HS_Z[0] - WALL, HS_Z[1] + WALL),
                    box(-HW - 0.3, HW + 0.3, HS_FRONT - 3.0, REAR_OUT, HS_Z[1], HS_Z[1] + 5.5)])
    # front: hex-grille panel across the whole toolhead front (the look of omar's reference photo)
    fp_y0 = b[1] - 0.01
    front = box(F_FACE[0], b[3] - 2.0, fp_y0 - 1.8, fp_y0, -10.0, b[5])
    sides = union([box(F_FACE[0], F_FACE[0] + 1.6, fp_y0 - 1.8, fy0, -10.0, b[5]),        # close the front cavity's sides
                   box(-HW - 0.3, HW + 0.3, fp_y0 - 1.8, HS_FRONT, HS_Z[1] + 3.5, HS_Z[1] + 5.5)])   # its lid
    # top tabs to the plate (M3x8 into the plate front face, X +-17, Z 39)
    tabs = union([sb(s * 13.0, s * 21.0, PLATE_Y0 - 4.0, REAR_OUT, 35.0, 43.0) for s in (-1, 1)] +
                 [box(-21.0, 21.0, PLATE_Y0 - 4.0, PLATE_Y0 - 1.0, HS_Z[1], 43.0)])
    # probe clamp: ring around the M12 probe, arm under the 4010 into the left plenum's floor, pinch lugs toward -Y
    rz0, rz1 = PRB_RING_Z
    ring = zcyl(PRB_X, PRB_Y, rz0, rz1, 18.0)
    arm = union([hull([box(PRB_X, PRB_X + 1.0, PRB_Y - 5.0, PRB_Y + 5.0, rz0 + 1.0, -10.6),
                       box(-24.0, -15.0, PRB_Y - 5.0, PRB_Y + 5.0, -14.0, -10.6)]),
                 box(-25.3, -15.0, PRB_Y - 5.0, PRB_Y + 5.0, -14.0, -6.0)])
    lugs = box(PRB_X - 6.0, PRB_X + 6.0, PRB_Y - 15.5, PRB_Y - 8.0, rz0, rz1)
    M = union([L_out, R_out, hs_box, front, sides, tabs, ring, arm, lugs])
    M = M ^ box(-80, 80, -120, REAR_OUT, -40, 80)                                          # nothing behind the plate face
    M = M - box(-25.3, 25.3, -29.0, 0, -40, 80)                                            # keep 0.3 off the grabbers
    cuts = [left_in, right_in,
            box(-HW - 0.25, HW + 0.25, HS_FRONT - 0.25, REAR_OUT + 1.0, HS_Z[0] - 3.0, HS_Z[1] + 0.25),     # heatsink pocket
            zcyl(NX, NY, HS_Z[1] - 1.0, HS_Z[1] + 7.0, 16.0)]                              # heatsink's PTFE coupler
    # 4010: opening + 4 screw holes (self-tap M3 / 2.9 pilot, or M3x16 + nut), the fan sits outboard of the face
    cuts.append(xcyl(F_YC, F_ZC, F_FACE[0] - 1.0, F_FACE[1] + 1.0, 37.0))
    for dy in (-16.0, 16.0):
        for dz in (-16.0, 16.0):
            cuts.append(xcyl(F_YC + dy, F_ZC + dz, F_FACE[0] - 1.0, F_FACE[1] + 4.0, 2.9))
    # heatsink bolts: 3.4 through the front wall (their heads now clamp the shroud), driver bores through the grille panel
    for sx in (-1, 1):
        cuts.append(ycyl(sx * P.HS_BOLT_X, P.hs_bolt_z, HS_FRONT - 4.0, HS_FRONT + 0.5, P.M3_CLEAR_D))
        cuts.append(ycyl(sx * P.HS_BOLT_X, P.hs_bolt_z, fp_y0 - 3.0, HS_FRONT - 3.0, 6.5))
        cuts.append(ycyl(sx * 17.0, 39.0, PLATE_Y0 - 5.0, REAR_OUT + 0.5, P.M3_CLEAR_D))
        cuts.append(ycyl(sx * 17.0, 39.0, -80.0, PLATE_Y0 - 3.0, 6.5))
    # hex grille on the front panel: centre cavity and the right plenum front (the plenum's relief / extra intake)
    cuts += hex_cuts_y(-HW, b[3] - 4.0, -6.0, b[5] - 3.0, fp_y0 - 3.0, fp_y0 + 0.5)
    # probe: bore, slit toward -Y, pinch screw along X through the lugs
    cuts += [zcyl(PRB_X, PRB_Y, rz0 - 1.0, rz1 + 1.0, 12.3),
             box(PRB_X - 1.0, PRB_X + 1.0, PRB_Y - 16.0, PRB_Y - 5.0, rz0 - 1.0, rz1 + 1.0),
             xcyl(PRB_Y - 12.0, (rz0 + rz1) / 2.0, PRB_X - 7.0, PRB_X + 7.0, P.M3_CLEAR_D)]
    return check_single(M - union(cuts), "shroud")


# ----------------------------------------------------------------------------------------------- duct
def build_duct():
    """v2 (CFD v1 fed the manifold from its right end: the left horn got ~3x the right one's air). Now the blower channel
    drops OUTBOARD of the right horn (X 34.6..44, below Z -11 where the X-joints leave room), runs back into a rear
    crossover duct under the beam, and that duct feeds the front chamber at its CENTRE, so both horns see the same path."""
    horns = load_e34m1("e34m1_dual_horns")
    front = horns ^ box(-50, 50, -60, DUCT_CUT_Y, -40, 5)
    mz0, mz1 = MAN_Z
    W = WALL
    fc_y = (DUCT_CUT_Y, -11.4)                 # front chamber inner Y (horn openings in its front wall)
    rd_y = (-9.8, -3.0)                        # rear crossover duct inner Y (wall -11.4..-9.8 between them), under the beam
    ox0, ox1 = -34.5, 34.6                     # front chamber outer X
    cx0, cx1 = 34.6, 44.0                      # outboard channel outer X (inner 36.2..42.4)
    cz0, cz1 = mz0, -11.0                      # outboard channel outer Z (X-joints: free below Z -10 at the X stop)
    x0, x1, oy0, oy1, oz = blower_outlet()
    outer = [box(ox0, ox1, DUCT_CUT_Y - 1.5, rd_y[0], mz0, mz1),                           # front chamber
             box(-10.6, 37.5, fc_y[1], rd_y[1] + W, mz0, mz1),                               # crossover (X-joints at 39
             box(34.0, cx1, fc_y[1], rd_y[1] + W, mz0, cz1),                                 #  above Z -10 at the X stop)
             hull([box(x0, min(x1, 40.5), oy0, oy1, oz - 2.0, oz), box(cx0, 41.0, oy0 + 2.0, oy1, cz0 + 6.0, cz1)]),
             box(cx0, cx1, oy0 + 2.0, rd_y[1] + W, cz0, cz1)]
    inner = [box(ox0 + W, ox1 - W, fc_y[0], fc_y[1], mz0 + W, mz1 - W),
             box(-9.0, 37.5 - W, rd_y[0], rd_y[1], mz0 + W, mz1 - W),
             box(34.0, cx1 - W, rd_y[0], rd_y[1], mz0 + W, cz1 - W),
             hull([box(x0 + W, min(x1, 40.5) - W, oy0 + W, oy1 - W, oz - 2.5, oz + 0.5),
                   box(cx0 + W, 41.0 - W, oy0 + 2.0 + W, oy1 - W, cz0 + 6.0 + W, cz1 - W)]),
             box(cx0 + W, cx1 - W, oy0 + 2.0 + W, rd_y[1], cz0 + W, cz1 - W),
             box(-8.0, 8.0, fc_y[1] - 0.1, rd_y[0] + 0.1, mz0 + 3.0, mz1 - 3.0)]           # centre window: crossover -> chamber
    # 2 screw columns (M3x30 from below into the plate's inserts), sealed through the chamber, in front of the centre
    # window so they also split its jet to the two sides
    cols = [zcyl(s * DCOL[0], DCOL[1], mz0, O.Z_BOT - FIT, 6.0) for s in (-1, 1)]
    M = union([front] + outer)
    cuts = [union(inner) - union(cols)]
    for sx in (-1, 1):
        slab = front ^ box(*sorted([0.0, sx * 50.0]), DUCT_CUT_Y - 0.6, DUCT_CUT_Y, -40, 5)
        cross = slab.hull()
        ext = hull([cross.translate([0, -2.0, 0]), cross.translate([0, 3.0, 0])])
        cuts.append((ext - front) ^ box(-50, 50, DUCT_CUT_Y - 1.51, DUCT_CUT_Y + 2.0, -40, 5))
    M = union([M - union(cuts)] + cols)
    for s in (-1, 1):
        M = M - zcyl(s * DCOL[0], DCOL[1], mz0 - 1.0, O.Z_BOT, P.M3_CLEAR_D) - zcyl(s * DCOL[0], DCOL[1], mz0 - 1.0, mz0 + 3.0, 5.6)
    return check_single(M, "duct")


def hardware_side():
    hw = {
        "heatsink": box(-10, 10, HS_FRONT, HS_BACK, *HS_Z),
        "volcano_block": box(-10, 10, NY - 10, NY + 10, -23.0, -5.5),
        "fan4010": box(F_X0, F_X1, F_YC - 20, F_YC + 20, F_ZC - 20, F_ZC + 20),
        "blower5015": blower(),
        "carriage": box(-22.7, 22.7, -13.5, 13.5, 23.0, 33.0),
        "rail": box(-200, 200, -6, 6, 20.0, 28.0),
        "beam": box(-200, 200, -10, 10, 0.0, 20.0),
        "belts": union([box(min(s * 25.0, s * 200), max(s * 25.0, s * 200), -21.58, -20.2, z, z + 6.0) for s in (-1, 1) for z in (2.0, 12.0)]),
        "grabbers": load_e34m1("e34m1_belt_grabbers"),
        "ptfe": zcyl(NX, NY, HS_Z[1], 60.0, 4.0),
        "probe_body": zcyl(PRB_X, PRB_Y, P.NOZZLE_TIP_Z + P.PROBE_TIP_ABOVE_NOZZLE, P.NOZZLE_TIP_Z + P.PROBE_TIP_ABOVE_NOZZLE + 72.0, 12.0),
    }
    return hw


def _tm(M):
    """trimesh export; _clean's vertex merge can break the thin horn walls, so fall back to the raw mesh."""
    t = _clean(to_trimesh(M))
    return t if t.is_watertight else to_trimesh(M)


def build_all(write=True):
    parts = {"side_plate": build_plate(), "side_shroud": build_shroud(), "side_duct": build_duct()}
    if not write:
        return parts
    os.makedirs(OUT, exist_ok=True)
    rot = {"side_plate": [0, 90, 0], "side_shroud": [90, 0, 0], "side_duct": [-90, 0, 0]}   # duct: on its flat rear face (1332 mm2 on the bed)
    info = {}
    for n, M in parts.items():
        M = M.simplify(0.1 if n == "side_duct" else 1e-3)   # duct: weld the E34M1 horns' near-duplicate vertices so the
        ti = _tm(M)                                          # float32 STL stays watertight (volume unchanged to 0.001 cm3); ti.export(os.path.join(OUT, f"{n}_installed.stl"))
        tp = _tm(drop_to_bed(M.rotate(rot[n]))); tp.export(os.path.join(OUT, f"{n}.stl"))
        info[n] = {"vol_cm3": round(M.volume() / 1000, 2), "watertight": bool(tp.is_watertight),
                   "installed_bounds": ti.bounds.round(2).tolist(), "print_extents": tp.extents.round(1).tolist()}
        print(n, info[n])
    json.dump(info, open(os.path.join(OUT, "build_info.json"), "w"), indent=1)
    return parts


if __name__ == "__main__":
    build_all()
