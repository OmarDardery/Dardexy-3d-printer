"""BUILD TOOLHEAD v2 (omar, 2026-12-12): "box" toolhead with a hex belt clamp, an open 3-wall cover and a side-mounted duct.
It replaced rev 3 (toolhead_own.py, STLs in stl/legacy/rev3_toolhead/). v1 (closed box, E34M1 grabbers, duct screwed
up from below) is in git history (PR 49).

  plate  : MGN12H top deck + a front face that stops just behind the belts (Y -20.2). 5 inserts for the belt clamp.
  clamp  : hex plate over the belts, 5x M3 (left Z -1 / 10 / 21, right Z -1 / 21; belt A (Z 2..8) and belt B (Z 12..18)
           run between them). Toothed channels on its rear face hold the belt ends. The CR-10 heatsink bolts to its
           front (2 inserts). The cover's rear flanges share the top and bottom clamp screws.
  cover  : plain 3-wall box, 40 wide x 50 deep, open top and bottom, no shroud.
           front: 4010 (round hole + 2 diagonal inserts); left: grille + M12 probe block (held by the probe's own
           M12 nuts); right: 5015 intake hole, 1 insert + 1 peg for the blower ears, 2 inserts for the duct.
  duct   : Bambu-style: screws sideways onto the right face (2x M3x8). A plenum under the blower outlet feeds two
           legs that pass in front of and behind the Volcano block; their inner faces blow at the nozzle tip.
           Open on the left (probe side).

Same installed frame as toolhead_own.py (X0 = nozzle, Y0 = beam centre, -Y front, Z0 = beam bottom). Nozzle unchanged.
Heat-set inserts (M3): plate 5, clamp 2, cover 5 (fan 2, blower 1, duct 2) = 12.
Usage: python3 cad/toolhead_box.py -> stl/toolhead_box/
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
from toolhead_own import (T, P, NX, NY, HS_FRONT, HS_BACK, box, xcyl, ycyl, zcyl, union, to_trimesh, drop_to_bed,
                          _clean, insert_y, check_single)
from mercury_toolhead import from_trimesh

OUT = os.path.join(T.ROOT, "stl", "toolhead_box")
hull = m3.Manifold.batch_hull
W = 1.6                                       # cover wall
DW = 1.2                                      # duct wall
INS_D, INS_DEPTH, TIP_D = P.M3_INSERT_D, P.M3_INSERT_DEPTH, P.M3_TIP_D
HS_Z = (P.hs_z0, P.hs_z1)                     # -3.5 .. 23.5

# ---- belts / plate / clamp
BELT_Y0 = -20.2                               # plate front face = belts' rear face
BELT_Z = [(2.0, 8.0), (12.0, 18.0)]           # belt A (Z +5), belt B (Z +15), 6 mm GT2
CH_DEPTH = 1.1                                # belt channel depth in the clamp (1.38 belt -> 0.28 squeeze at the ribs)
CL_Y0, CL_Y1 = HS_BACK, BELT_Y0               # clamp Y -28.64 .. -20.2 (heatsink seats on its front)
CL_SCREWS = [(-18.0, -1.0), (-18.0, 10.0), (-18.0, 21.0), (18.0, -1.0), (18.0, 21.0)]   # 5 (omar): no middle screw on the right
CL_HEX = (32.0, 10.0, 17.0)                   # half width at the middle, centre Z, half height
PLATE_Z0, PLATE_TOP = -7.0, 43.0
# ---- cover
X_L, X_R = -20.0, 20.0
Y_F, Y_R = -78.64, HS_BACK                    # 50 deep, rear edges on the clamp
Z_B, Z_T = -22.0, 39.0
Y_FRAME, Z_BF = -64.75, -17.85               # ahead of Y -66.75 the nozzle's front limit puts the front 2020 top (Z -19.85) under the toolhead: stay 2 mm above it
FAN_ZC = 10.0                                 # 4010 centred on the heatsink
FAN_HOLES = [(-16.0, FAN_ZC - 16.0), (16.0, FAN_ZC + 16.0)]
TAB_Z = (-1.0, 21.0)                          # cover flanges share these clamp screws
# ---- blower (5015) on the right face, intake facing in, outlet down at the rear
B_X0, B_YMAX, B_ZMIN = X_R, -28.7, -13.0
# ---- duct (Bambu-style, on the right face)
DUCT_SCREWS = [(-49.0, -18.0), (-31.5, -18.0)]     # (Y, Z) M3x8 along -X into right-face inserts, through tubes in the plenum
D_Z0 = -29.8                                  # duct bottom (0.7 above the nozzle tip)
FL = dict(y0=-62.0, y1=-54.2)                 # front leg (outer): 4 mm ahead of the Volcano block for its leads
RL = dict(y0=-28.3, y1=-21.5)                 # rear leg (outer): 1.8 behind the block, behind the cover wall
PL = dict(x0=B_X0, x1=B_X0 + 17.0, y0=FL["y0"], y1=RL["y1"], z1=B_ZMIN)   # plenum under the blower (outer)
LEG_X0 = -8.0
# ---- probe (M12) block at the bottom of the left face
PRB_X, PRB_Y = -30.5, -36.0
PRB_BLOCK_Z = (-19.0, -12.0)                 # M12 nuts (5 thick, 17 AF) above and below; upper nut under the clamp
NUT_T, NUT_D = 5.0, 19.6


def blower():
    """Reference 5015 turned so its intake faces -X and its outlet points down at the rear."""
    bl = from_trimesh(trimesh.load(os.path.join(T.E34M1_DIR, "installed", "ref_5015_blower.stl")))
    r = bl.rotate([0, 0, 90])
    b = r.bounding_box()
    return r.translate([B_X0 - b[0], B_YMAX - b[4], B_ZMIN - b[2]])


def _blower_frame():
    yoff, zoff = B_YMAX - 12.0, B_ZMIN + 6.39
    return dict(intake=(-15.5 + yoff, 19.0 + zoff, 32.0),
                ears=[(B_YMAX - 47.51, B_ZMIN + 7.42), (B_YMAX - 4.5, B_ZMIN + 45.42)],   # ear holes (D 4.5, measured): [peg, insert]
                outlet=(-8.0 + yoff, 12.0 + yoff))


def hex_cuts_x(y0, y1, z0, z1, x0, x1, af=6.0, web=1.8):
    """Honeycomb through-cuts (axis X); corners point along +-Y (up when the cover prints on its fan face)."""
    r = af / math.sqrt(3.0)
    pz, py = af + web, (af + web) * math.sqrt(3.0) / 2.0
    cuts, col, y = [], 0, y0 + r
    while y + r <= y1:
        z = z0 + af / 2.0 + (pz / 2.0 if col % 2 else 0.0)
        while z + af / 2.0 <= z1:
            cuts.append(m3.Manifold.cylinder(x1 - x0, r, r, 6).rotate([0, 90, 0]).rotate([90, 0, 0]).translate([x0, y, z]))
            z += pz
        y += py
        col += 1
    return cuts


def tear_x(y, z, x0, x1, d):
    """Boss / hole along X with a 45 deg point toward -Y (down when the cover prints on its fan face)."""
    return hull([xcyl(y, z, x0, x1, d), box(x0, x1, y - d / 2.0 * math.sqrt(2.0) - 0.01, y - d / 2.0 * math.sqrt(2.0), z - 0.01, z + 0.01)])


def insert_x(y, z, x_face, direction, tip=2.5):
    a, b = x_face, x_face + direction * INS_DEPTH
    t = b - direction * 0.1, b + direction * tip
    return [xcyl(y, z, min(a, b) - (0.5 if direction > 0 else 0), max(a, b) + (0.5 if direction < 0 else 0), INS_D),
            xcyl(y, z, min(t), max(t), TIP_D)]


def hex_xz(y0, y1, grow=0.0):
    hw, zc, hh = CL_HEX
    hw, hh = hw + grow, hh + grow
    pts = [(hw, zc), (hw / 2, zc + hh), (-hw / 2, zc + hh), (-hw, zc), (-hw / 2, zc - hh), (hw / 2, zc - hh)]
    cs = m3.CrossSection([pts])                                         # sketch in (X, Z) CCW; rotate maps v -> Z, w -> -Y
    return m3.Manifold.extrude(cs, y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


# ----------------------------------------------------------------------------------------------- 1. plate
def build_plate():
    deck = box(-22.0, 22.0, BELT_Y0, 16.6, 33.0, PLATE_TOP)
    front = box(-22.0, 22.0, BELT_Y0, -13.5, PLATE_Z0, PLATE_TOP)
    cuts = []
    for x, y in O.CARR_HOLES:                                              # M3x8 down into the carriage
        cuts += [zcyl(x, y, 30.0, 44.0, P.M3_CLEAR_D), zcyl(x, y, 37.0, 44.0, 6.4)]
    for x, z in CL_SCREWS:
        cuts += insert_y(x, z, BELT_Y0, +1, tip=1.8)
    cuts.append(zcyl(NX, NY, 30.0, 44.0, 1.0) - zcyl(NX, NY, 30.0, 44.0, 1.0))                 # (PTFE passes in front)
    return check_single(union([deck, front]) - union(cuts), "plate")


# ----------------------------------------------------------------------------------------------- 2. clamp
def build_clamp():
    M = hex_xz(CL_Y0, CL_Y1)
    cuts = []
    for z0, z1 in BELT_Z:                                                  # toothed belt channels across the full width
        ch = box(-40, 40, CL_Y1 - CH_DEPTH, CL_Y1 + 0.1, z0 - 0.1, z1 + 0.1)
        ribs = union([box(x - 0.5, x + 0.5, CL_Y1 - CH_DEPTH - 0.1, CL_Y1 - 0.4, z0 - 0.2, z1 + 0.2)
                      for x in np.arange(-39.0, 40.0, 2.0)])                # GT2 pitch 2, ribs fill the tooth gaps
        cuts.append(ch - ribs)
    for x, z in CL_SCREWS:
        cuts.append(ycyl(x, z, CL_Y0 - 1.0, CL_Y1 + 1.0, P.M3_CLEAR_D))
    for sx in (-1, 1):
        cuts += insert_y(sx * P.HS_BOLT_X, P.hs_bolt_z, CL_Y0, +1, tip=1.5)   # heatsink M3x16 from the front
    return check_single(M - union(cuts), "clamp")


# ----------------------------------------------------------------------------------------------- 3. cover
def build_cover():
    bf = _blower_frame()
    iy, iz, idia = bf["intake"]
    (peg_y, peg_z), (ear_y, ear_z) = bf["ears"]
    walls = union([
        box(X_L, X_R, Y_F, Y_F + W, Z_B, Z_T),                              # front (4010)
        box(X_L, X_L + W, Y_F, Y_R, Z_B, Z_T),                              # left (grille + probe)
        box(X_R - W, X_R, Y_F, Y_R, Z_B, Z_T),                              # right (5015 + duct)
    ])
    # rear flanges on the clamp (3 mm, inward), with 45 deg gussets toward -Y so they print on the fan face
    tabs = []
    for sx in (-1, 1):
        for z in TAB_Z:
            xa, xb = sorted([sx * X_R, sx * 14.2])
            t = box(xa, xb, Y_R - 3.0, Y_R, z - 4.0, z + 4.0)
            g = box(*sorted([sx * X_R, sx * (X_R - W)]), Y_R - 3.0 - (X_R - W - 14.2), Y_R - 3.0, z - 4.0, z + 4.0)
            tabs.append(hull([t, g]))
    # 5015: insert boss (rear-top ear) and a peg (front-low ear), both along +X
    ear_boss = tear_x(ear_y, ear_z, X_R - 6.5, X_R, 8.0)
    peg = union([xcyl(peg_y, peg_z, X_R - 0.01, X_R + 5.5, 4.0), tear_x(peg_y, peg_z, X_R - 3.0, X_R, 7.0)])
    # fan inserts behind the front face; duct inserts behind the right face
    fbos = [ycyl(x, z, Y_F, Y_F + W + 5.5, 8.0) for x, z in FAN_HOLES]
    dbos = [tear_x(y, z, X_R - 6.5, X_R, 7.0) for y, z in DUCT_SCREWS]
    # probe block: a rectangle on the left face's outside, from the fan face back to the probe
    pz0, pz1 = PRB_BLOCK_Z
    blk = box(PRB_X - 8.0, X_L + 0.01, Y_F, PRB_Y + 7.4, pz0, pz1)   # rear end 1.25 behind the bore
    M = union([walls, blk, ear_boss, peg] + tabs + fbos + dbos)
    cuts = [ycyl(0.0, FAN_ZC, Y_F - 1.0, Y_F + W + 6.0, 37.0),                                # fan hole
            xcyl(iy, iz, X_R - W - 1.0, X_R + 1.0, idia),                                      # blower intake
            hull([zcyl(PRB_X, PRB_Y, pz0 - 1.0, pz1 + 1.0, 12.3),                              # probe bore (teardrop
                  box(PRB_X - 0.01, PRB_X + 0.01, PRB_Y - 8.7, PRB_Y - 8.69, pz0 - 1.0, pz1 + 1.0)])]   # toward -Y)
    # left grille, clear of the probe block and the flanges
    cuts.append(union(hex_cuts_x(Y_F + W + 3.0, Y_R - 9.0, pz1 + 2.0, Z_T - 3.0, X_L - 1.0, X_L + W + 1.0)))
    M = M - union(cuts)
    holes = []
    for x, z in FAN_HOLES:
        holes += insert_y(x, z, Y_F, +1)
    holes += insert_x(ear_y, ear_z, X_R, -1)
    for y, z in DUCT_SCREWS:
        holes += insert_x(y, z, X_R, -1)
    for x, z in CL_SCREWS:
        if z in TAB_Z:
            holes.append(ycyl(x, z, Y_R - 4.0, Y_R + 1.0, P.M3_CLEAR_D))
    M = (M - union(holes)) ^ box(-80, 80, Y_F, Y_R, -40, 80)
    M = M - box(-80, 80, Y_F - 1.0, Y_FRAME, -40.0, Z_BF)                  # front 2020 at the front limit
    return check_single(M, "cover")


# ----------------------------------------------------------------------------------------------- 4. duct
def _duct_solids(g):
    """Outer (g = 0) or inner (g = DW) duct volumes. g shrinks every face."""
    top_in = Z_B - 0.3                                           # under the cover's right wall
    pl = box(PL["x0"] + g, PL["x1"] - g, PL["y0"] + g, PL["y1"] - g, D_Z0 + g, PL["z1"] - g)
    legs = []
    for L, ztop in ((FL, -16.0), (RL, -9.0)):
        legs.append(box(LEG_X0 + g, PL["x0"] + 1.0 + g, L["y0"] + g, L["y1"] - g, D_Z0 + g, top_in - g))
        legs.append(box(LEG_X0 + g, X_R - W - 0.3 - g, L["y0"] + g, L["y1"] - g, D_Z0 + g, ztop - g))
    rear_up = box(X_R - W - 1.0, X_R, RL["y0"] + g, RL["y1"] - g, D_Z0 + g, -9.0 - g)   # rear leg: no wall above
    return union([pl, rear_up] + legs)


def build_duct():
    bf = _blower_frame()
    oy0, oy1 = bf["outlet"]
    outer = _duct_solids(0.0)
    inner = _duct_solids(DW)
    # screw tubes across the plenum: M3x8 seats 2.4 mm off the right face, head reached through the D6.2 bore from outside
    tubes = [xcyl(y, z, PL["x0"], PL["x1"], 7.2) for y, z in DUCT_SCREWS]
    collar = (box(PL["x0"], PL["x1"], oy0 - 1.6, oy1 + 1.6, PL["z1"] - 0.01, PL["z1"] + 2.0)
              - box(PL["x0"] - 1, PL["x1"] - 1.6, oy0 - 0.3, oy1 + 0.3, PL["z1"] - 1.0, PL["z1"] + 3.0))
    M = union([outer, collar])
    cuts = [inner - union(tubes),
            box(PL["x0"] + DW, PL["x1"] - DW, oy0, oy1, PL["z1"] - DW - 0.5, PL["z1"] + 0.5)]   # blower outlet
    # outlets: the legs' inner faces, low, aimed at the tip (top lip lowered)
    for L, yin in ((FL, FL["y1"]), (RL, RL["y0"])):
        cuts.append(box(-7.0, 7.0, min(yin - DW, yin) - 0.5, max(yin - DW, yin) + DW + 0.5, D_Z0 + DW, D_Z0 + DW + 3.2)
                    ^ box(-40, 40, L["y0"] - 1, L["y1"] + 1, -40, 0))
    M = union([M - union(cuts)] + tubes)
    holes = []
    for y, z in DUCT_SCREWS:
        holes += [xcyl(y, z, X_R - 1.0, PL["x1"] + 1.0, P.M3_CLEAR_D), xcyl(y, z, X_R + 2.4, PL["x1"] + 1.0, 6.2)]
    M = M - union(holes)
    return check_single(M, "duct")


# ----------------------------------------------------------------------------------------------- hardware + build
def hardware_box():
    return {
        "heatsink": box(-10, 10, HS_FRONT, HS_BACK, *HS_Z),
        "volcano_block": box(-5.75, 5.75, NY - 15.5, NY + 4.5, P.NOZZLE_TIP_Z + 5.0, P.NOZZLE_TIP_Z + 25.0),   # 11.5 x 20 x 20, cartridge end forward
        "nozzle": zcyl(NX, NY, P.NOZZLE_TIP_Z, P.NOZZLE_TIP_Z + 5.0, 8.0),
        "fan4010": box(-20, 20, Y_F - 10.0, Y_F, FAN_ZC - 20, FAN_ZC + 20),
        "blower5015": blower(),
        "carriage": box(-22.7, 22.7, -13.5, 13.5, 23.0, 33.0),
        "rail": box(-200, 200, -6, 6, 20.0, 28.0),
        "beam": box(-200, 200, -10, 10, 0.0, 20.0),
        "belts": union([box(-200, 200, CL_Y1 - 0.4, CL_Y1, z0, z1) for z0, z1 in BELT_Z]),   # backing; teeth sit between the ribs
        "ptfe": zcyl(NX, NY, HS_Z[1], 70.0, 4.0),
        "probe_body": zcyl(PRB_X, PRB_Y, P.NOZZLE_TIP_Z + P.PROBE_TIP_ABOVE_NOZZLE, P.NOZZLE_TIP_Z + P.PROBE_TIP_ABOVE_NOZZLE + 60.0, 12.0),
        "probe_nuts": union([zcyl(PRB_X, PRB_Y, PRB_BLOCK_Z[0] - NUT_T, PRB_BLOCK_Z[0], NUT_D),
                             zcyl(PRB_X, PRB_Y, PRB_BLOCK_Z[1], PRB_BLOCK_Z[1] + NUT_T, NUT_D)]),
    }


def _tm(M):
    t = _clean(to_trimesh(M))
    return t if t.is_watertight else to_trimesh(M)


# print orientations: plate on its side, clamp on its front face, cover on its fan face, duct upright (bottom on the bed)
ROT = {"box_plate": [0, 90, 0], "box_clamp": [90, 0, 0], "box_cover": [90, 0, 0], "box_duct": [0, 0, 0]}


def build_all(write=True):
    parts = {"box_plate": build_plate(), "box_clamp": build_clamp(), "box_cover": build_cover(), "box_duct": build_duct()}
    if not write:
        return parts
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".stl"):
            os.remove(os.path.join(OUT, f))
    info = {}
    for n, M in parts.items():
        ti = _tm(M); ti.export(os.path.join(OUT, f"{n}_installed.stl"))
        tp = _tm(drop_to_bed(M.rotate(ROT[n]))); tp.export(os.path.join(OUT, f"{n}.stl"))
        info[n] = {"vol_cm3": round(M.volume() / 1000, 2), "watertight": bool(tp.is_watertight),
                   "installed_bounds": ti.bounds.round(2).tolist(), "print_extents": tp.extents.round(1).tolist()}
        print(n, info[n])
    info["klipper_probe_offset"] = {"x_offset": PRB_X - NX, "y_offset": round(PRB_Y - NY, 2)}
    json.dump(info, open(os.path.join(OUT, "build_info.json"), "w"), indent=1)
    return parts


if __name__ == "__main__":
    build_all()
