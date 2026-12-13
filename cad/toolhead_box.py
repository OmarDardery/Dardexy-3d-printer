"""BUILD TOOLHEAD (omar, 2026-12-12): 3-part "box" toolhead. It replaced rev 3 (toolhead_own.py, STLs now in stl/legacy/rev3_toolhead/).

  front : the 4010 (heatsink fan) on a plain front face: one round hole and 2 diagonal heat-set inserts.
          A funnel inside the box takes its air to the CR-10 heatsink's front face; the air leaves the fins at their rear half.
  right : the 5015 blower stands on the right face with its intake facing IN, so it breathes the heatsink's
          right-hand exhaust (the 4010 helps it a little). The belt grabbers (X +-25) put the blower 5.3 mm right of
          the 40 mm fan face, so the right wall is a 5.3 mm deep plenum.
  left  : a hex grille (the heatsink's left exhaust, and spare air for the blower over and under the funnel);
          the M12 probe clamp sits at the bottom of this face.
  duct  : the E34M1 Dual Horns are kept from Y -20 forward (the outlets, so the air at the nozzle keeps its aim).
          The blower outlet drops into a channel over the right horn, runs back into a crossover under the beam and
          comes down into a chamber at its CENTRE; the chamber feeds both horns (PR 48's lesson: end feeding starves
          the far horn).

Hardware: MGN12H, Mercury One.1 gantry, CR-10 heatsink + Volcano, M12 probe, 4010, 5015, bowden.
Heat-set inserts (M3): plate 6 (2 heatsink + 2 cover top + 2 cover bottom), cover 4 (2 fan + 2 duct) + 2 for the 5015.

Same installed frame as toolhead_own.py (X0 = nozzle, Y0 = beam centre, -Y front, Z0 = beam bottom). Nozzle unchanged.
Parts (CC BY-NC-SA 4.0; the horn outlets are from E34M1 / EVA 3 by Jonathan Harper, CC BY-NC-SA 4.0):
  box_plate  MGN12H top deck + front plate (heatsink, cover inserts, belt-grabber notches)
  box_cover  fan face + left hex face + right blower face + top + floor + funnel + probe clamp
  box_duct   blower channel + crossover + centre-fed chamber + Dual Horns cut at Y -20
Usage: python3 cad/toolhead_box.py -> stl/legacy/box_toolhead/   (SUPERSEDED by cad/toolhead_hex.py)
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
                          to_trimesh, drop_to_bed, _clean, insert_y, insert_z, check_single)
from mercury_toolhead import from_trimesh

OUT = os.path.join(T.ROOT, "stl", "legacy", "box_toolhead")
hull = m3.Manifold.batch_hull
W = 1.6                                       # wall
INS_D, INS_DEPTH, TIP_D = P.M3_INSERT_D, P.M3_INSERT_DEPTH, P.M3_TIP_D
HS_Z = (P.hs_z0, P.hs_z1)                     # -3.5 .. 23.5

# ---- blower (5015): intake toward -X, outlet down at the rear corner
B_X0 = 25.3                                   # 0.3 clear of the belt grabbers (X +-25.03 down to Y -21.4)
B_YMAX = -22.6                                # in front of the belts (Y -21.58)
B_ZMIN = 0.0
# ---- cover box
X_L, X_R = -20.0, B_X0                        # outer faces (fan face X -20..20 + the right plenum)
Y_F = -75.5                                   # front face (outer); inner face Y_F + W = -73.9 = blower front
Y_R = PLATE_Y0 - FIT                          # -28.94: the box's open rear
Z_B, Z_T = -2.0, 49.0                         # floor bottom (4.3 over the Volcano block's front strip), top
FAN_ZC = 18.0                                 # 4010 centre (X 0)
FAN_HOLES = [(-16.0, FAN_ZC - 16.0), (16.0, FAN_ZC + 16.0)]       # 2 diagonal inserts
FUN_Z0 = Z_B + W                              # funnel inner bottom (the heatsink's lowest 1.1 mm sit in the floor cut-out)
COVER_TOP_SCREWS = [(-15.0, -23.5), (15.0, -23.5)]               # M3x8 down into the plate top (Z 43)
COVER_BOT_SCREWS = [(-15.0, -25.5), (15.0, -25.5)]               # M3x8 up into the plate bottom (Z -1.2)
PLATE_TOP, PLATE_BOT = 43.0, O.Z_BOT
DUCT_POSTS = [(-14.5, -49.0), (14.5, -49.0)]                     # M3x20 up into cover-floor inserts
# ---- probe (M12) at the bottom of the left face
PRB_X, PRB_Y = -28.0, -55.0
PRB_RING_Z = (-18.0, -6.0)
PRB_OD = 18.5
# ---- duct
CUT_Y = -20.0
CH = dict(x=34.5, y0=CUT_Y - 1.3, y1=6.0, z0=-28.0, z1=-11.0)    # chamber (outer); its top wall is the crossover floor
XO = dict(x0=-11.6, x1=37.0, z0=-12.5, z1=-1.5)                  # crossover (outer), same Y as the chamber
WIN = (-8.0, 6.0, -12.0, 0.0)                                    # centre window crossover -> chamber (x0, x1, y0, y1)


def blower():
    """Reference 5015 turned so its intake faces -X and its outlet points down at the rear."""
    bl = from_trimesh(trimesh.load(os.path.join(T.E34M1_DIR, "installed", "ref_5015_blower.stl")))
    r = bl.rotate([0, 0, 90])
    b = r.bounding_box()
    return r.translate([B_X0 - b[0], B_YMAX - b[4], B_ZMIN - b[2]])


def _blower_frame():
    """Blower features from the reference (ref x -> Y, ref z -> Z after the turn)."""
    yoff = B_YMAX - 12.0
    zoff = B_ZMIN + 6.39
    return dict(intake=(-15.5 + yoff, 19.0 + zoff, 32.0),
                ears=[(-36.0 + yoff, -1.0 + zoff), (7.0 + yoff, 40.0 + zoff)],
                outlet=(-8.0 + yoff, 12.0 + yoff))


def hex_cuts_x(y0, y1, z0, z1, x0, x1, af=6.0, web=1.8):
    """Honeycomb through-cuts (axis X) filling y0..y1, z0..z1. Corners point along +-Y, which is up when the cover
    prints on its fan face, so every hole is self-supporting."""
    r = af / math.sqrt(3.0)
    pz, py = af + web, (af + web) * math.sqrt(3.0) / 2.0
    cuts, col, y = [], 0, y0 + r
    while y + r <= y1:
        z = z0 + af / 2.0 + (pz / 2.0 if col % 2 else 0.0)
        while z + af / 2.0 <= z1:
            cuts.append(m3.Manifold.cylinder(x1 - x0, r, r, 6).rotate([0, 90, 0]).rotate([90, 0, 0])
                        .translate([x0, y, z]))
            z += pz
        y += py
        col += 1
    return cuts


def tear_x(y, z, x0, x1, d):
    """Boss / hole along X with a 45 deg point toward -Y (down when the cover prints on its fan face)."""
    return hull([xcyl(y, z, x0, x1, d), box(x0, x1, y - d / 2.0 * math.sqrt(2.0) - 0.01, y - d / 2.0 * math.sqrt(2.0), z - 0.01, z + 0.01)])


def tear_z(x, y, z0, z1, d):
    return hull([zcyl(x, y, z0, z1, d), box(x - 0.01, x + 0.01, y - d / 2.0 * math.sqrt(2.0) - 0.01, y - d / 2.0 * math.sqrt(2.0), z0, z1)])


# ----------------------------------------------------------------------------------------------- 1. plate
def build_plate():
    deck = box(-22.0, 22.0, -20.2, 16.6, 33.0, PLATE_TOP)
    front = box(-22.0, 22.0, PLATE_Y0, -13.5, PLATE_BOT, PLATE_TOP)
    M = union([deck, front]) - O._grow(load_e34m1("e34m1_belt_grabbers"), FIT)
    cuts = []
    for x, y in O.CARR_HOLES:                                              # M3x8 down into the carriage
        cuts += [zcyl(x, y, 30.0, 44.0, P.M3_CLEAR_D), zcyl(x, y, 37.0, 44.0, 6.4)]
    for sx in (-1, 1):
        cuts += insert_y(sx * P.HS_BOLT_X, P.hs_bolt_z, PLATE_Y0, +1)       # heatsink: M3x16 from the front
    for x, y in COVER_TOP_SCREWS:
        cuts += insert_z(x, y, PLATE_TOP, -1)
    for x, y in COVER_BOT_SCREWS:
        cuts += insert_z(x, y, PLATE_BOT, +1)
    return check_single(M - union(cuts), "plate")


# ----------------------------------------------------------------------------------------------- 2. cover
def funnel(grow=0.0):
    """Fan disc (D 37) at the front face -> heatsink front rectangle."""
    g = grow
    disc = ycyl(0.0, FAN_ZC, Y_F + W - 0.01, Y_F + W + 0.5, 37.0 + 2 * g)
    rect = box(-10.25 - g, 10.25 + g, HS_FRONT - 0.6, HS_FRONT - 0.3, FUN_Z0 - g, HS_Z[1] + g)
    return hull([disc, rect])


def build_cover():
    bf = _blower_frame()
    iy, iz, idia = bf["intake"]
    shell = union([
        box(X_L, X_R, Y_F, Y_F + W, Z_B, Z_T),                              # fan face
        box(X_L, X_L + W, Y_F, Y_R, Z_B, Z_T),                              # left (hex) face
        box(X_R - W, X_R, Y_F, Y_R, Z_B, Z_T),                              # right (blower) face
        box(X_L, X_R, Y_F, Y_R, Z_T - W, Z_T),                              # top
        box(X_L, X_R, Y_F, Y_R, Z_B, Z_B + W),                              # floor
        hull([box(X_L, 20.0, Y_R - 1.6, Y_R, PLATE_TOP, Z_T),                # rear strip above the plate, 45 deg
              box(X_L, 20.0, Y_R - 1.6 - (Z_T - W - PLATE_TOP), Y_R, Z_T - W, Z_T)]),   # underside (prints on the fan face)
        box(X_L, 20.0, Y_R, -19.5, PLATE_TOP + 0.0, PLATE_TOP + 3.2),       # top flange on the plate
    ])
    flange_b = union([hull([box(*sorted([s * 11.0, s * 18.9]), -32.0, -22.0, Z_B - 0.01, Z_B),
                            box(*sorted([s * 11.0, s * 18.9]), -32.0 + (Z_B - PLATE_BOT + 3.2), -22.0, PLATE_BOT - 3.2, Z_B)])
                      for s in (-1, 1)])
    fun_o = funnel(1.2) ^ box(X_L, X_R, Y_F, HS_FRONT, Z_B, Z_T)
    sleeve = union([box(*sorted([s * 10.25, s * 11.85]), HS_FRONT - 0.6, -36.0, FUN_Z0, HS_Z[1] + 1.6) for s in (-1, 1)]
                   + [box(-11.85, 11.85, HS_FRONT - 0.6, -37.0, HS_Z[1] + 0.25, HS_Z[1] + 1.85)])
    # 5015 ear bosses (inserts along -X from the right face)
    bosses = [tear_x(y, z, X_R - 6.5, X_R, 8.0) for y, z in bf["ears"]]
    # fan inserts: bosses behind the front face
    fbos = [ycyl(x, z, Y_F, Y_F + W + 5.5, 8.0) for x, z in FAN_HOLES]
    # duct-post inserts: bosses on the floor
    dbos = [tear_z(x, y, Z_B, Z_B + W + 5.5, 8.0) for x, y in DUCT_POSTS]
    # probe clamp: ring, web to the floor/left face, pinch lugs toward -Y
    rz0, rz1 = PRB_RING_Z
    ring = zcyl(PRB_X, PRB_Y, rz0, rz1, PRB_OD)
    web = hull([box(PRB_X - 2.0, PRB_X + 2.0, Y_F, PRB_Y + 0.5, rz0 + 2.0, rz1),               # runs to the fan face:
                box(X_L, X_L + 4.0, Y_F, PRB_Y + 0.5, Z_B, Z_B + 0.01),                         # the clamp prints
                box(X_L, X_L + 4.0, Y_F, PRB_Y + 0.5, rz0 + 2.0, rz1)])                         # standing on the bed
    lugs = box(PRB_X - 6.0, PRB_X + 6.0, Y_F, PRB_Y - 8.0, rz0, rz1)
    M = union([shell, flange_b, fun_o, sleeve, ring, web, lugs])
    cuts = [funnel(0.0),
            ycyl(0.0, FAN_ZC, Y_F - 1.0, Y_F + W + 0.5, 37.0),                                 # the fan hole
            box(-10.25, 10.25, HS_FRONT - 0.3, Y_R + 1.0, Z_B - 1.0, HS_Z[1] + 0.25),          # heatsink pocket + floor cut
            zcyl(NX, NY, PLATE_TOP - 1.0, Z_T + 1.0, 7.0),                                         # PTFE
            xcyl(iy, iz, X_R - W - 1.0, X_R + 1.0, idia)]                                      # blower intake
    # left face honeycomb (not through the funnel; not behind the probe web)
    hexes = union(hex_cuts_x(-66.0, Y_R - 2.0, Z_B + W + 1.5, Z_T - W - 1.5, X_L - 1.0, X_L + W + 1.0))
    cuts.append(hexes - fun_o - box(X_L - 2, X_L + 5, PRB_Y - 10.5, PRB_Y + 2.5, Z_B - 1, Z_B + W + 4.0))
    M = M - union(cuts)
    M = union([M] + bosses + fbos + dbos) - union([funnel(0.0) - union(dbos)])
    holes = []
    for x, z in FAN_HOLES:
        holes += insert_y(x, z, Y_F, +1)
    for y, z in bf["ears"]:
        holes += [xcyl(y, z, X_R - INS_DEPTH, X_R + 0.5, INS_D), xcyl(y, z, X_R - INS_DEPTH - 2.5, X_R - INS_DEPTH + 0.1, TIP_D)]
    for x, y in DUCT_POSTS:
        holes += insert_z(x, y, Z_B, +1)
    for x, y in COVER_TOP_SCREWS:
        holes += [zcyl(x, y, PLATE_TOP - 1.0, PLATE_TOP + 4.0, P.M3_CLEAR_D)]
    for x, y in COVER_BOT_SCREWS:
        holes += [zcyl(x, y, PLATE_BOT - 4.0, PLATE_BOT + 1.0, P.M3_CLEAR_D)]
    holes += [zcyl(PRB_X, PRB_Y, rz0 - 1.0, 60.0, 12.3),
              hull([zcyl(PRB_X, PRB_Y, rz0 - 1.0, rz1 + 1.0, 12.3), box(PRB_X - 0.01, PRB_X + 0.01, PRB_Y + 8.69, PRB_Y + 8.7, rz0 - 1.0, rz1 + 1.0)]),
              box(PRB_X - 1.0, PRB_X + 1.0, PRB_Y - 16.0, PRB_Y - 5.0, rz0 - 1.0, rz1 + 1.0),
              xcyl(PRB_Y - 12.0, (rz0 + rz1) / 2.0, PRB_X - 7.0, PRB_X + 7.0, P.M3_CLEAR_D)]
    M = M - union(holes)
    M = (M ^ box(-80, 80, Y_F, 80, -40, 80)) - box(-80, 80, Y_R, 80, -40, PLATE_TOP)                                      # nothing behind the plate face below its top
    return check_single(M, "cover")


# ----------------------------------------------------------------------------------------------- 3. duct
def build_duct():
    horns = load_e34m1("e34m1_dual_horns")
    front = horns ^ box(-50, 50, -60, CUT_Y, -40, 5)
    bf = _blower_frame()
    oy0, oy1 = bf["outlet"]
    # chamber (lower) + crossover (upper)
    ch_o = box(-CH["x"], CH["x"], CH["y0"], CH["y1"], CH["z0"], CH["z1"])
    ch_i = box(-CH["x"] + W, CH["x"] - W, CUT_Y, CH["y1"] - W, CH["z0"] + W, CH["z1"] - 1.5)
    xo_o = box(XO["x0"], XO["x1"], CH["y0"], CH["y1"], XO["z0"], XO["z1"])
    xo_i = box(XO["x0"] + W, XO["x1"] - W, CUT_Y, CH["y1"] - W, CH["z1"], XO["z1"] - W)
    # inlet channel: blower outlet (Z 0) -> over the right horn -> crossover's right end
    # sloped floor, 1.0+ mm over the right horn's top everywhere (horn top -18.5 at Y -38 ... -11.0 at Y -20.5);
    # full blower width (X 25.3..40.6) up to the blower's rear (Y -22.6), then a neck X <= 37 (X-joints) into the crossover
    in_o = union([hull([box(B_X0, B_X0 + 15.3, oy0 - W, oy0 - W + 1.0, -17.6, B_ZMIN),
                        box(B_X0, B_X0 + 15.3, oy1 - 1.0, oy1, -12.4, B_ZMIN)]),
                  box(B_X0, XO["x1"], oy1 - 1.0, CH["y0"], -11.4, B_ZMIN)])
    # void: a closed channel (roof Z -1.6) + a throat open only under the blower's outlet
    in_i = union([hull([box(B_X0 + W, B_X0 + 15.3 - W, oy0, oy0 + 1.0, -16.0, B_ZMIN - W),
                        box(B_X0 + W, B_X0 + 15.3 - W, oy1 - 2.6, oy1 - 1.6, -10.8, B_ZMIN - W)]),
                  box(B_X0 + W, XO["x1"] - W, oy1 - 2.6, CUT_Y + 0.5, -9.8, B_ZMIN - W),
                  box(B_X0 + W, B_X0 + 15.3 - W, oy0, oy1 - 0.8, -6.0, B_ZMIN + 0.5)])
    in_i = union([in_i, box(B_X0 + W, XO["x1"] - W, CUT_Y - 0.5, CUT_Y + 2.0, CH["z1"], -9.0)])
    in_o = in_o - (front ^ box(0, 50, -60, CUT_Y, -40, 5)).hull()          # never into the right horn
    collar = (box(B_X0 + 1.6, B_X0 + 15.3, oy0 - W, -21.8, B_ZMIN, B_ZMIN + 3.0)       # front / rear lips locate
              - box(B_X0, B_X0 + 16.0, oy0 - 0.3, oy1 + 0.3, B_ZMIN - 0.1, B_ZMIN + 3.1))  # the blower's outlet
    # front posts to the cover floor (M3x20 from below), bridged to the horn tips
    posts, post_cuts = [], []
    for x, y in DUCT_POSTS:
        s = 1 if x > 0 else -1
        posts.append(zcyl(x, y, -25.0, Z_B - 0.3, 7.0))
        posts.append(box(*sorted([x - s * 2.0, s * 18.5]), y, -41.6, -26.5, -23.0))      # onto the horn tip's front wall
        post_cuts += [zcyl(x, y, -26.0, Z_B, P.M3_CLEAR_D), zcyl(x, y, -26.0, -21.0, 6.0)]
    M = union([front, ch_o, xo_o, in_o, collar] + posts)
    cuts = [ch_i, xo_i, in_i,
            box(WIN[0], WIN[1], WIN[2], WIN[3], CH["z1"] - 2.0, CH["z1"] + 0.5)]       # centre window
    # open the horn cut faces into the chamber (only below the chamber's roof)
    for sx in (-1, 1):
        slab = front ^ box(*sorted([0.0, sx * 50.0]), CUT_Y - 0.6, CUT_Y, -40, 5)
        cross = slab.hull()
        ext = hull([cross.translate([0, -2.0, 0]), cross.translate([0, 3.0, 0])])
        cuts.append(((ext - front) ^ box(-50, 50, CH["y0"] - 0.01, CUT_Y + 2.0, -40, CH["z1"] - 1.5)))
    M = M - union(cuts)
    # keep the horns' own passages: re-cut the parts of the horns the new walls filled? (none: walls are behind CUT_Y)
    M = M - union(post_cuts)
    return check_single(M, "duct")


# ----------------------------------------------------------------------------------------------- hardware + build
def hardware_box():
    return {
        "heatsink": box(-10, 10, HS_FRONT, HS_BACK, *HS_Z),
        "volcano_block": box(-10, 10, NY - 10, NY + 10, -23.0, -5.5),
        "fan4010": box(-20, 20, Y_F - 10.0, Y_F, FAN_ZC - 20, FAN_ZC + 20),
        "blower5015": blower(),
        "carriage": box(-22.7, 22.7, -13.5, 13.5, 23.0, 33.0),
        "rail": box(-200, 200, -6, 6, 20.0, 28.0),
        "beam": box(-200, 200, -10, 10, 0.0, 20.0),
        "belts": union([box(min(s * 25.0, s * 200), max(s * 25.0, s * 200), -21.58, -20.2, z, z + 6.0) for s in (-1, 1) for z in (2.0, 12.0)]),
        "grabbers": load_e34m1("e34m1_belt_grabbers"),
        "ptfe": zcyl(NX, NY, HS_Z[1], 70.0, 4.0),
        "probe_body": zcyl(PRB_X, PRB_Y, P.NOZZLE_TIP_Z + P.PROBE_TIP_ABOVE_NOZZLE, P.NOZZLE_TIP_Z + P.PROBE_TIP_ABOVE_NOZZLE + 72.0, 12.0),
    }


def _tm(M):
    t = _clean(to_trimesh(M))
    return t if t.is_watertight else to_trimesh(M)


ROT = {"box_plate": [0, 90, 0], "box_cover": [90, 0, 0], "box_duct": [-90, 0, 0]}   # cover on its fan face, duct on its rear face


def build_all(write=True):
    parts = {"box_plate": build_plate(), "box_cover": build_cover(), "box_duct": build_duct()}
    if not write:
        return parts
    os.makedirs(OUT, exist_ok=True)
    info = {}
    for n, M in parts.items():
        M = M.simplify(0.1 if n == "box_duct" else 1e-3)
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
