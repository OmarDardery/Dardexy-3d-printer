"""BUILD TOOLHEAD (omar, 2026-12-12): 4-part hex-clamp toolhead. Replaces the box toolhead (cad/toolhead_box.py -> stl/legacy/box_toolhead/).

Four printed parts (12 heat-set inserts total: plate 5, clamp 2, cover 5):
  hex_plate  MGN12H top deck (4x M3x8 into Z=38.0 Ø7.4 counterbores) + front belt-backing wall at Y -20.20 with
             horizontal belt tracks and 5 heat-set inserts (4 corners + 1 center) for the hex clamp; X-stop faces at X +-22.
  hex_clamp  Hexagonal belt-clamp plate over the belts (tooth pockets + GT2 mating ribs) bolted with 1x M3x8 center
             screw (recessed behind the heatsink) + 4x M3x16 corner screws shared with the cover; 2 front inserts at
             (+-7, 19.5) hold the CR-10 heatsink (2x M3x16).
  hex_cover  Plain 40x50 3-sided box (X -20..20, Z -2..48, Y_F -49.5), open top and bottom, no internal shroud/funnel.
             Left: hex vents + flush M12 probe block (X -27.0, Y -35.64 -> Klipper offset -27.0 / -1.0; M3x16 + nut).
             Front: 4010 hole (D 37) + 2 diagonal inserts (2x M3x16), bottom arch above Volcano + driver access notches.
             Right: 5015 intake/vents + 1 upper-rear ear insert (1x M3x20) + 2 lower-front duct inserts (2x M3x8).
             Rear internal flanges share the 4x M3x16 clamp corner screws.
  hex_duct   Bambu-style hollow U-duct screwed to the right face (2x M3x8), top collar captures the 5015 outlet,
             sloped self-supporting riser feeds left/right arms and rear crossover around the nozzle tip.
             Rev B (2026-12-19): the real hotend sits 4.0 mm lower (tip Z -34.5); plenum lowered and made taller.

No E34M1 parts are printed in this toolhead (5015 reference STL is used read-only for clearances/ear positions).
Same installed frame as mercury_toolhead.py (X0 = nozzle, Y0 = beam centre, -Y front, Z0 = beam bottom).
Nozzle X/Y unchanged; tip Z is HEX_TIP_Z (-34.5), 4.0 mm below the shared P.NOZZLE_TIP_Z.
Usage: python3 cad/toolhead_hex.py -> stl/toolhead_hex/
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
from toolhead_own import (T, P, NX, NY, HS_FRONT, HS_BACK, FIT, box, xcyl, ycyl, zcyl, union,
                          to_trimesh, drop_to_bed, _clean, insert_y, check_single)
from mercury_toolhead import from_trimesh

OUT = os.path.join(T.ROOT, "stl", "toolhead_hex")
hull = m3.Manifold.batch_hull
INS_D, INS_DEPTH, TIP_D = P.M3_INSERT_D, 4.50, P.M3_TIP_D
HS_Z = (P.hs_z0, P.hs_z1)                      # -3.5 .. 23.5

# ---- Shared clamp / plate interface (belts run at Y -21.58 .. -20.20, Z 2..8 and 12..18)
PLATE_Y_FRONT = -20.20                         # just behind the belts
PLATE_Y_BACK = -13.50                          # 3.5 mm clear of X beam (Y -10..10), flush with carriage front (-13.5)
PLATE_Z0, PLATE_TOP = -6.0, 43.0
CLAMP_Y_FRONT = HS_BACK                        # -28.64: heatsink bolts directly to the clamp's front face
CLAMP_Y_BACK = -20.55                          # leaves 0.35 mm clamp gap behind belts/shoulders (-20.20..-20.45)
CLAMP_CORNERS = [(-14.0, 23.5), (14.0, 23.5), (-14.0, -2.0), (14.0, -2.0)]
CLAMP_CENTER = (0.0, 10.0)                     # between belt A (2..8) and belt B (12..18)
FLANGE_Y_FRONT = CLAMP_Y_FRONT - 3.20          # -31.84: 3.20 mm cover mounting flange (M3x16 -> -15.84 in plate)

# ---- 5015 blower on the right face (rotZ +90 -> intake faces -X, outlet down at rear)
B_X0 = 20.0
B_YMAX = -24.0                                 # keeps duct top collar (wall 1.5 + fit 0.3) in front of belts (Y -21.58)
B_ZMIN = 0.0
BLOWER_EAR = (B_YMAX - 4.50, B_ZMIN + 45.40)   # (-28.50, 45.40): measured upper-rear ear hole center on ref_5015_blower
BLOWER_INTAKE = (B_YMAX - 27.50, B_ZMIN + 25.41, 32.0)

# ---- 40x50 3-sided cover box (open top & bottom)
W = 2.0
X_L, X_R = -20.0, 20.0                         # 40 mm wide
Y_F = -49.5                                    # front outer face (4010 sits -59.5..-49.5)
Y_R = CLAMP_Y_FRONT - FIT                      # -28.94: open rear stops 0.3 mm shy of clamp
Z_B, Z_T = -2.0, 48.0                          # 50 mm tall
FAN_ZC = 22.0                                  # 4010 covers Z 2..42 (clears bottom corner driver notches at Z=-2)
FAN_HOLES = [(-16.0, FAN_ZC - 16.0), (16.0, FAN_ZC + 16.0)]

# ---- Flush M12 probe clamp on left face -> offset -27.0 / -1.0
PRB_X, PRB_Y = -27.0, -35.64
PRB_Z0, PRB_Z1 = -16.0, -2.0
PRB_PINCH_Y, PRB_PINCH_Z = -45.5, -9.0

# ---- Bambu-style U-duct on right face (2x M3x8)
DUCT_HOLES = [(-46.5, -9.0), (-39.5, -14.5)]   # (y, z) on X = 20.0 (clear of cover bottom-right driver and duct riser)

# ---- Real hotend height (measured 2026-12-19): the whole Volcano block + nozzle sit 4.0 mm lower than the shared
# P.NOZZLE_TIP_Z datum. Heatsink, cover, clamp and duct mount are unchanged; only the hex toolhead uses this value.
HEX_TIP_DROP = 4.0
HEX_TIP_Z = P.NOZZLE_TIP_Z - HEX_TIP_DROP      # -34.5
DUCT_Z0 = HEX_TIP_Z + 0.96                     # -33.54: plenum floor 0.96 mm above the nozzle tip


def blower():
    """Reference 5015 turned so its intake faces -X and its outlet points down at the rear."""
    bl = from_trimesh(trimesh.load(os.path.join(T.E34M1_DIR, "installed", "ref_5015_blower.stl")))
    r = bl.rotate([0, 0, 90])
    b = r.bounding_box()
    return r.translate([B_X0 - b[0], B_YMAX - b[4], B_ZMIN - b[2]])


def hex_cuts_x(y0, y1, z0, z1, x0, x1, af=6.0, web=1.8):
    """Self-supporting elongated honeycomb vents along X (apexes stretched 1.45x in +-Y -> <=45 deg in [90, 0, 0])."""
    r = af / math.sqrt(3.0)
    pz, py = af + web, (af + web) * math.sqrt(3.0) / 2.0 * 1.35
    cuts, col, y = [], 0, y0 + r * 1.45
    while y + r * 1.45 <= y1:
        z = z0 + af / 2.0 + (pz / 2.0 if col % 2 else 0.0)
        while z + af / 2.0 <= z1:
            cuts.append(m3.Manifold.cylinder(x1 - x0, r, r, 6).rotate([0, 90, 0]).rotate([90, 0, 0])
                        .scale([1.0, 1.45, 1.0]).translate([x0, y, z]))
            z += pz
        y += py
        col += 1
    return cuts


def tear_y(x, z, y0, y1, d, up_x=-1.0):
    """Horizontal hole along Y with 45 deg teardrop toward up_x (default -X = print-up for [0, 90, 0])."""
    dx0, dx1 = sorted([x + up_x * (d / 2.0 * math.sqrt(2.0) - 0.01), x + up_x * (d / 2.0 * math.sqrt(2.0))])
    return hull([ycyl(x, z, y0, y1, d), box(dx0, dx1, y0, y1, z - 0.01, z + 0.01)])


def tear_z(x, y, z0, z1, d, up_x=-1.0):
    """Horizontal hole along Z with 45 deg teardrop toward up_x (default -X = print-up for [0, 90, 0])."""
    dx0, dx1 = sorted([x + up_x * (d / 2.0 * math.sqrt(2.0) - 0.01), x + up_x * (d / 2.0 * math.sqrt(2.0))])
    return hull([zcyl(x, y, z0, z1, d), box(dx0, dx1, y - 0.01, y + 0.01, z0, z1)])


def tear_x(y, z, x0, x1, d, up_y=+1.0):
    """Horizontal hole along X with 45 deg teardrop toward up_y (default +Y = print-up for [90, 0, 0])."""
    dy0, dy1 = sorted([y + up_y * (d / 2.0 * math.sqrt(2.0) - 0.01), y + up_y * (d / 2.0 * math.sqrt(2.0))])
    return hull([xcyl(y, z, x0, x1, d), box(x0, x1, dy0, dy1, z - 0.01, z + 0.01)])


def tear_z_print90x(x, y, z0, z1, d):
    """Vertical Z hole that prints horizontally on fan face [90, 0, 0]: 45 deg apex toward +Y (print-up)."""
    return hull([zcyl(x, y, z0, z1, d),
                 box(x - 0.01, x + 0.01, y + d / 2.0 * math.sqrt(2.0) - 0.01, y + d / 2.0 * math.sqrt(2.0), z0, z1)])


# ----------------------------------------------------------------------------------------------- 1. hex_plate
def build_plate():
    deck = box(-22.0, 22.0, PLATE_Y_FRONT, 16.60, 33.0, PLATE_TOP)
    front = box(-22.0, 22.0, PLATE_Y_FRONT, PLATE_Y_BACK, PLATE_Z0, PLATE_TOP)
    # 0.25 mm horizontal belt-lane guide rails (self-align belts A=2..8 and B=12..18; clear of corner screws at Z=-2, 23.5)
    guides = [box(min(s * 4.0, s * 22.0), max(s * 4.0, s * 22.0), PLATE_Y_FRONT - 0.25, PLATE_Y_FRONT + 0.01, z0, z1)
              for s in (-1, 1) for z0, z1 in ((0.0, 1.80), (8.20, 11.80), (18.20, 20.0))]
    M = union([deck, front] + guides)
    cuts = []
    # Carriage M3x8: seat raised to Z=38.0 (5.0 mm plastic -> 3.0 mm thread in 3.5 mm blind MGN12H holes), Ø7.4 for washers
    for x, y in O.CARR_HOLES:
        cuts += [tear_z(x, y, 32.0, 44.0, P.M3_CLEAR_D, up_x=-1.0),
                 tear_z(x, y, 38.0, 44.0, 7.4, up_x=-1.0)]
    # 5 heat-set inserts on PLATE_Y_FRONT (-20.20) along +Y: 4 corners + 1 center (teardrop toward -X = print-up)
    for x, z in CLAMP_CORNERS + [CLAMP_CENTER]:
        cuts += [tear_y(x, z, PLATE_Y_FRONT - 0.5, PLATE_Y_FRONT + INS_DEPTH, INS_D, up_x=-1.0),
                 tear_y(x, z, PLATE_Y_FRONT + INS_DEPTH - 0.1, PLATE_Y_FRONT + INS_DEPTH + 1.5, TIP_D, up_x=-1.0)]
    return check_single(M - union(cuts), "hex_plate")


# ----------------------------------------------------------------------------------------------- 2. hex_clamp
def build_clamp():
    # X stays within +-19.8 so it clears X=20.0 blower/duct while gripping >= 7 GT2 teeth per belt end
    pts = [[-17.8, -6.0], [17.8, -6.0], [19.8, 11.0], [17.8, 28.0], [-17.8, 28.0], [-19.8, 11.0]]
    cs = m3.CrossSection([pts]).offset(-1.5, m3.JoinType.Round, 2, 32).offset(1.5, m3.JoinType.Round, 2, 32)
    hex_body = m3.Manifold.extrude(cs, CLAMP_Y_BACK - CLAMP_Y_FRONT).rotate([90, 0, 0]).translate([0, CLAMP_Y_BACK, 0])
    # Belt tooth pockets on rear face (+Y) for Belt A (Z 2..8) and Belt B (Z 12..18) on both sides (|X| >= 4.0)
    pocket_floor = -21.40                      # compresses 1.38 mm GT2 belt (-21.58..-20.20) by ~0.18 mm
    cuts = [box(min(s * 4.0, s * 20.5), max(s * 4.0, s * 20.5), pocket_floor, CLAMP_Y_BACK + 0.5, z0, z1)
            for s in (-1, 1) for z0, z1 in ((1.85, 8.15), (11.85, 18.15))]
    # Bottom-center relief over Volcano block + 1 mm sock (sock top Z -4.5, X +-6.75) -> >= 3.0 mm gap to Z=-1.5
    cuts.append(box(-8.5, 8.5, CLAMP_Y_FRONT - 0.5, CLAMP_Y_BACK + 0.5, -6.5, -1.5))
    M = hex_body - union(cuts)
    # 2.0 mm GT2 mating belt teeth rising from pocket_floor inside each belt channel (prints straight up in [90, 0, 0])
    teeth = []
    for s in (-1, 1):
        for z0, z1 in ((1.85, 8.15), (11.85, 18.15)):
            for x in np.arange(5.0, 19.1, 2.0):
                cx = s * float(x)
                teeth.append(box(cx - 0.45, cx + 0.45, pocket_floor - 0.1, pocket_floor + 0.65, z0, z1))
    M = union([M, union(teeth) ^ hex_body])
    holes = []
    # 4 corner clamp bores (M3x16 goes through cover flange + clamp into plate inserts)
    for x, z in CLAMP_CORNERS:
        holes.append(ycyl(x, z, CLAMP_Y_FRONT - 0.5, CLAMP_Y_BACK + 0.5, P.M3_CLEAR_D))
    # 1 center clamp bore (M3x8 flush in Ø6.4 counterbore behind heatsink -> 3.66 mm into plate center insert)
    cx, cz = CLAMP_CENTER
    holes += [ycyl(cx, cz, CLAMP_Y_FRONT - 0.5, CLAMP_Y_BACK + 0.5, P.M3_CLEAR_D),
              ycyl(cx, cz, CLAMP_Y_FRONT - 0.5, CLAMP_Y_FRONT + 4.10, 6.4)]
    # 2 heatsink inserts on front face (-28.64) along +Y (fits 12 mm and 10 mm CR-10 heatsinks, >= 1.0 mm from Belt B pocket)
    for sx in (-1, 1):
        holes += insert_y(sx * P.HS_BOLT_X, P.hs_bolt_z, CLAMP_Y_FRONT, +1, depth=INS_DEPTH, tip=1.65)
    return check_single(M - union(holes), "hex_clamp")


# ----------------------------------------------------------------------------------------------- 3. hex_cover
def build_cover():
    # Plain 40x50 3-sided box (open top & bottom, NO heatsink shroud/funnel)
    front_wall = box(X_L, X_R, Y_F, Y_F + W, Z_B, Z_T)
    left_wall = box(X_L, X_L + W, Y_F, Y_R, Z_B, Z_T)
    right_wall = box(X_R - W, X_R, Y_F, Y_R, Z_B, Z_T)
    # 4010 internal insert bosses (Y_F..-42.5)
    fan_bosses = [ycyl(x, z, Y_F, Y_F + W + 5.0, 8.0) for x, z in FAN_HOLES]
    # Rear mounting flanges share the 4x M3x16 clamp corner screws; 45 deg ramped forward into side walls (0 supports)
    flanges = [hull([box(*sorted([s * 17.8, s * 20.0]), -39.5, -39.49, -5.5, 27.5),
                     box(*sorted([s * 10.6, s * 18.2]), FLANGE_Y_FRONT, CLAMP_Y_FRONT, -5.5, 27.5)])
               for s in (-1, 1)]
    # Left wall flush M12 probe block (-27.0, -35.64), Y=-49.5..-27.6 (rear > -28.64 at X<=-20.5 clears hex_clamp)
    probe_ring = hull([zcyl(PRB_X, PRB_Y, PRB_Z0, PRB_Z1, 18.5) ^ box(-35.2, -18.0, Y_F, -27.6, PRB_Z0, PRB_Z1),
                       box(-35.2, -18.0, Y_F, -27.6, PRB_Z0, PRB_Z1),
                       box(-20.0, -18.0, Y_F, Y_R, PRB_Z1 - 0.01, 4.0)])
    # Right wall: 5015 upper-rear ear boss (1 insert at BLOWER_EAR) + lower-front duct block (2 inserts below Z=-5.5)
    ey, ez = BLOWER_EAR
    ear_boss = union([
        hull([box(18.0, 20.0, -36.5, Y_R, ez - 5.5, ez + 4.0),
              box(12.8, 20.0, -30.5, Y_R, ez - 4.0, ez + 4.0)]),
        box(12.8, 20.0, -30.5, -24.0, ez - 4.0, ez + 4.0),
    ])
    duct_boss = union([
        box(12.8, 20.0, Y_F, -35.0, -18.5, -5.5),
        box(18.0, 20.0, Y_F, Y_R, -6.0, Z_B + 0.1),    # keeps 2 mm side-wall web below Z_B without blocking (14,-2) driver
    ])
    M = union([front_wall, left_wall, right_wall, probe_ring, ear_boss, duct_boss] + fan_bosses + flanges)

    cuts = [
        ycyl(0.0, FAN_ZC, Y_F - 1.0, Y_F + W + 1.0, 37.0),                                   # 4010 fan aperture
        hull([box(-8.5, 8.5, Y_F - 1.0, Y_F + W + 1.0, Z_B - 0.5, -0.5),                     # Volcano front arch
              box(-6.5, 6.5, Y_F - 1.0, Y_F + W + 1.0, -0.5, 0.8)]),
        box(-22.0, 22.0, CLAMP_Y_FRONT, 20.0, -30.0, 44.0),                                  # rear face clear of hex_clamp (excl ear_boss Z>41.4)
    ]
    # Left & right wall self-supporting hex vents (matching honeycomb; right clears 5015 ear insert boss at ey, ez)
    cuts.append(union(hex_cuts_x(-47.5, Y_R - 1.5, 4.0, Z_T - 2.0, X_L - 1.0, X_L + W + 1.0)))
    right_hex = [h for h in hex_cuts_x(-47.5, Y_R - 1.5, 4.0, Z_T - 2.0, X_R - W - 0.5, X_R + 1.0)
                 if not (h.bounding_box()[4] > -35.5 and h.bounding_box()[5] > ez - 6.0)]
    if right_hex:
        cuts.append(union(right_hex))
    # Bottom corner driver-access notches through front wall only (Z=-2.0, clear below 4010 Z>=2)
    for sx in (-1, 1):
        cuts.append(ycyl(sx * 14.0, -2.0, Y_F - 1.0, Y_F + W + 1.0, 6.8))
    # Rear flange 4x clamp screws + flat Ø6.4 driver-head landings through any sloped flange transition ahead of -31.84
    for x, z in CLAMP_CORNERS:
        cuts += [ycyl(x, z, FLANGE_Y_FRONT - 1.0, CLAMP_Y_FRONT + 1.0, P.M3_CLEAR_D),
                 ycyl(x, z, -42.0, FLANGE_Y_FRONT + 0.05, 6.4)]
    # 4010 2x inserts on front face
    for x, z in FAN_HOLES:
        cuts += insert_y(x, z, Y_F, +1, depth=INS_DEPTH, tip=2.0)
    # 5015 1x insert in upper-rear ear boss (from X=20 inward along -X)
    cuts += [tear_x(ey, ez, X_R - INS_DEPTH, X_R + 0.5, INS_D),
             tear_x(ey, ez, X_R - INS_DEPTH - 1.6, X_R - INS_DEPTH + 0.1, TIP_D)]
    # Duct 2x inserts in lower-front duct boss (from X=20 inward along -X)
    for y, z in DUCT_HOLES:
        cuts += [tear_x(y, z, X_R - INS_DEPTH, X_R + 0.5, INS_D),
                 tear_x(y, z, X_R - INS_DEPTH - 1.6, X_R - INS_DEPTH + 0.1, TIP_D)]
    # Probe clamp bore (clears probe_body vertically up to Z+60 + teardrop along clamp ring), pinch slot, M3x16 + nut
    cuts += [zcyl(PRB_X, PRB_Y, PRB_Z0 - 1.0, 60.0, 12.3),
             tear_z_print90x(PRB_X, PRB_Y, PRB_Z0 - 1.0, PRB_Z1 + 1.0, 12.3),
             box(PRB_X - 0.6, PRB_X + 0.6, Y_F - 1.0, PRB_Y, PRB_Z0 - 1.0, PRB_Z1 + 1.0),
             tear_x(PRB_PINCH_Y, PRB_PINCH_Z, -37.0, -17.0, P.M3_CLEAR_D),
             m3.Manifold.cylinder(4.0, P.M3_NUT_PRESS_AF / math.sqrt(3.0), P.M3_NUT_PRESS_AF / math.sqrt(3.0), 6)
             .rotate([0, 90, 0]).rotate([30, 0, 0]).translate([-21.2, PRB_PINCH_Y, PRB_PINCH_Z])]
    return check_single(M - union(cuts), "hex_cover")


# ----------------------------------------------------------------------------------------------- 4. hex_duct
# Rev C (2026-12-19), designed from scratch around the real hotend (tip Z -34.5). Kept from rev A/B: the 2x M3x8
# mount on the cover's right face and the 5015 collar. Everything else is new:
#  - riser: a loft through rounded-rectangle stations (every face <= 45 deg) from the blower down into a lobe at
#    the right-rear corner of the U;
#  - U-plenum: one 2D footprint with rounded corners, arms that taper toward their dead ends (constant air speed
#    along each slot), and a 45 deg pitched roof made by insetting the footprint layer by layer (no supports);
#  - outlets: slots in the U's inner faces angled down at a spot below the tip, sized from the CFD runs.
DUCT_SLOT_ANGLE = 25.0                         # deg below horizontal
DUCT_SLOTS = {"left": 1.7, "right": 1.1, "rear": 1.3}   # slot heights (mm); see docs/toolhead_hex.md CFD
DUCT_SLOT_Y = (-43.0, -26.5)                   # side slot span
DUCT_SLOT_X = 8.0                              # rear slot half-width
DUCT_ARM_IN = 10.5                             # inner faces of the arms (block X +-6.75)
DUCT_REAR_IN = -23.5                           # inner face of the rear crossover (block rear Y -27.89)
DUCT_SPRING = -25.0                            # outer walls go vertical up to here, then a 45 deg roof
DUCT_DZ = 0.25                                 # roof layer step


def _footprint():
    """Outer 2D outline of the U-plenum (rounded corners, arms tapering to 6.5 mm at the front)."""
    a, r = DUCT_ARM_IN, DUCT_REAR_IN
    pts = [(-17.0, -45.0), (-a, -45.0), (-a, r), (a, r), (a, -45.0), (17.0, -45.0),
           (19.8, -24.0), (19.8, -13.5), (-19.8, -13.5), (-19.8, -24.0)]
    cs = m3.CrossSection([pts], m3.FillRule.NonZero) if hasattr(m3, "FillRule") else m3.CrossSection([pts])
    if cs.area() <= 0:
        cs = m3.CrossSection([pts[::-1]])
    return cs.offset(-2.5).offset(2.5).offset(1.5).offset(-1.5)     # round convex R2.5, concave R1.5


def _stack(cs_at, z0, z1):
    """Union of thin extrusions of cs_at(z) from z0 up to z1 (stops when the section vanishes)."""
    layers, z = [], z0
    while z < z1 - 1e-6:
        dz = min(DUCT_DZ, z1 - z)
        cs = cs_at(z + dz)
        if cs.is_empty() or cs.area() < 0.05:
            break
        layers.append(cs.extrude(dz).translate([0, 0, z]))
        z += dz
    return union(layers)


def _rr(x0, x1, y0, y1, z0, z1, r=2.0):
    """Rounded-rectangle slab (vertical edges rounded r)."""
    r = min(r, (x1 - x0) / 2 - 0.01, (y1 - y0) / 2 - 0.01)
    return hull([zcyl(x, y, z0, z1, 2 * r, 32) for x in (x0 + r, x1 - r) for y in (y0 + r, y1 - r)])


def _loft(stations, inset=0.0):
    """Hull consecutive rounded-rect stations (x0, x1, y0, y1, z), each 0.01 thick."""
    sl = [_rr(x0 + inset, x1 - inset, y0 + inset, y1 - inset, z - 0.01, z) for x0, x1, y0, y1, z in stations]
    return union([hull([a, b]) for a, b in zip(sl, sl[1:])])


def duct_ports():
    """Plug boxes for the duct's inlet and 3 outlet slots (used by the airtightness check)."""
    z0 = DUCT_Z0
    a = DUCT_ARM_IN
    return {
        "inlet": box(19.9, 36.0, -45.0, -23.0, -0.2, 2.5),
        "out_l": box(-a - 1.7, -a + 0.2, DUCT_SLOT_Y[0] - 0.5, DUCT_SLOT_Y[1] + 0.5, z0 + 0.1, z0 + 3.6),
        "out_r": box(a - 0.2, a + 1.7, DUCT_SLOT_Y[0] - 0.5, DUCT_SLOT_Y[1] + 0.5, z0 + 0.1, z0 + 3.6),
        "out_b": box(-DUCT_SLOT_X - 0.5, DUCT_SLOT_X + 0.5, DUCT_REAR_IN - 0.2, DUCT_REAR_IN + 1.7, z0 + 0.1, z0 + 3.6),
    }


def build_duct():
    """hex_duct rev C: rebuilt U duct for the real hotend (see the notes above DUCT_SLOT_ANGLE)."""
    Z0, W_D = DUCT_Z0, 1.6
    F = _footprint()
    zs_o, zs_i = DUCT_SPRING, DUCT_SPRING - 0.66          # 0.66 = keeps 1.6 mm wall normal to the 45 deg roof
    plen_o = _stack(lambda z: F.offset(-max(0.0, z - zs_o)), Z0, -15.0)
    plen_i = _stack(lambda z: F.offset(-W_D - max(0.0, z - zs_i)), Z0 + W_D, -15.0)

    # 5015 collar (unchanged): outlet frame X 20..35.3, Y -44.3..-23.7 at Z 0, 0.3 mm fit, 1.5 mm walls
    cx0, cx1 = B_X0, B_X0 + 15.3
    cy0, cy1 = B_YMAX - 20.0 - 0.3, B_YMAX + 0.3
    collar_outer = box(cx0, cx1 + 1.5, cy0 - 1.5, cy1 + 1.5, -0.5, 2.2)
    collar_inner = box(cx0 - 0.1, cx1, cy0, cy1, -0.02, 2.5)

    # Riser loft: collar -> narrowing throat (stays in front of the plate/belts above Z -6.5 and clear of both
    # duct-screw driver corridors) -> lobe over the U's right-rear corner, down to the plenum floor.
    st = [(20.0, 36.8, -45.8, -22.2, 0.0),
          (20.0, 35.5, -38.0, -22.2, -7.8),
          (20.0, 33.0, -34.0, -19.5, -15.0),
          (14.0, 29.0, -32.0, -15.0, -24.0),
          (14.0, 29.0, -32.0, -15.0, Z0 + 0.01)]
    riser_o = union([_loft(st), hull([box(20.0, 36.8, -45.8, -22.2, -0.51, 0.0),
                                      _rr(20.0, 35.5, -38.0, -22.2, -7.81, -7.8)])])   # sharp top under the collar
    st_i = [(x0, x1, y0, y1, z) for x0, x1, y0, y1, z in st]
    st_i[0] = (20.0 + W_D, 36.8 - W_D, -45.8 + W_D, -22.2 - W_D, 0.6)       # opens into the collar
    st_i[-1] = st_i[-1][:4] + (Z0 + W_D,)
    riser_i = union([_loft([(a + W_D, b - W_D, c + W_D, d - W_D, z) for a, b, c, d, z in st_i[1:]]),
                     hull([_rr(20.0 + W_D, 36.8 - W_D, -45.8 + W_D, -22.2 - W_D, -0.01, 0.6),
                           _rr(20.0 + W_D, 35.5 - W_D, -38.0 + W_D, -22.2 - W_D, -7.81, -7.8)])])

    # Mounting flange (as rev A/B): vertical strip at X 20..22.8 down to the floor, nothing at X < 20 above Z -19.5
    flange = union([
        hull([box(20.0, 22.8, y - 3.6, y + 3.6, z - 3.6, z + 3.6),
              box(20.0, 22.8, -44.0, -35.5, Z0, -21.0),
              box(16.0, 20.2, -43.5, -35.5, Z0, -23.0)])
        for y, z in DUCT_HOLES
    ]) - box(-20.0, 20.0, -52.0, -34.0, -19.5, 10.0)

    M = union([collar_outer, plen_o, riser_o, flange]) - collar_inner

    # Outlet slots: entry on the plenum floor, exit on the U's inner face, dropping at DUCT_SLOT_ANGLE
    t = math.tan(math.radians(DUCT_SLOT_ANGLE))
    a, rin = DUCT_ARM_IN, DUCT_REAR_IN
    e = W_D + 1.2                                              # channel length through the wall (+ lip into the void)
    slots = []
    for side, sx in (("left", -1), ("right", 1)):
        h = DUCT_SLOTS[side]
        lo = Z0 + W_D                                           # entry bottom = plenum floor
        ex_lo = lo - e * t
        slots.append(hull([box(*sorted([sx * (a + e), sx * (a + e - 0.1)]), *DUCT_SLOT_Y, lo, lo + h),
                           box(*sorted([sx * (a - 0.2), sx * (a + 0.01)]), *DUCT_SLOT_Y, ex_lo, ex_lo + h)]))
    h = DUCT_SLOTS["rear"]
    lo = Z0 + W_D
    ex_lo = lo - e * t
    slots.append(hull([box(-DUCT_SLOT_X, DUCT_SLOT_X, rin + e - 0.1, rin + e, lo, lo + h),
                       box(-DUCT_SLOT_X, DUCT_SLOT_X, rin - 0.2, rin + 0.01, ex_lo, ex_lo + h)]))

    holes = [plen_i, riser_i, collar_inner] + slots
    for y, z in DUCT_HOLES:
        holes += [T.teardrop_x(y, z, 19.5, 24.0, P.M3_CLEAR_D, up_z=+1.0),
                  xcyl(y, z, 22.8, 32.0, 6.4)]           # flat mounting seat at X=22.8 + driver access
    return check_single(M - union(holes), "hex_duct")


# ----------------------------------------------------------------------------------------------- hardware + build
def hardware_hex():
    return {
        "heatsink": box(-10.0, 10.0, HS_FRONT, HS_BACK, *HS_Z),
        # real front-clocked Volcano + 1 mm sock, 4.0 mm lower than the shared datum (measured 2026-12-19)
        "volcano_block": box(-6.75, 6.75, -49.89, -27.89, -26.5 - HEX_TIP_DROP, -4.5 - HEX_TIP_DROP),
        "nozzle": zcyl(NX, NY, HEX_TIP_Z, HEX_TIP_Z + 5.0, 7.0),
        "fan4010": box(-20.0, 20.0, Y_F - 10.0, Y_F, FAN_ZC - 20.0, FAN_ZC + 20.0),
        "blower5015": blower(),
        "carriage": box(-22.7, 22.7, -13.5, 13.5, 23.0, 33.0),
        "rail": box(-200.0, 200.0, -6.0, 6.0, 20.0, 28.0),
        "beam": box(-200.0, 200.0, -10.0, 10.0, 0.0, 20.0),
        "belts": union([box(min(s * 22.0, s * 200.0), max(s * 22.0, s * 200.0), -21.58, -20.20, z, z + 6.0)
                        for s in (-1, 1) for z in (2.0, 12.0)]),
        "ptfe": zcyl(NX, NY, HS_Z[1], 70.0, 4.0),
        "probe_body": zcyl(PRB_X, PRB_Y, HEX_TIP_Z + P.PROBE_TIP_ABOVE_NOZZLE,
                           HEX_TIP_Z + P.PROBE_TIP_ABOVE_NOZZLE + 72.0, 12.0),
    }


def _tm(M):
    t = _clean(to_trimesh(M))
    return t if t.is_watertight else to_trimesh(M)


ROT = {
    "hex_plate": [0, 90, 0],
    "hex_clamp": [90, 0, 0],
    "hex_cover": [90, 0, 0],
    "hex_duct": [0, 0, 0],
}


def build_all(write=True):
    parts = {
        "hex_plate": build_plate(),
        "hex_clamp": build_clamp(),
        "hex_cover": build_cover(),
        "hex_duct": build_duct(),
    }
    if not write:
        return parts
    os.makedirs(OUT, exist_ok=True)
    info = {}
    for n, M in parts.items():
        M = M.simplify(1e-2 if n == "hex_duct" else 1e-3)
        ti = _tm(M)
        ti.export(os.path.join(OUT, f"{n}_installed.stl"))
        tp = _tm(drop_to_bed(M.rotate(ROT[n])))
        tp.export(os.path.join(OUT, f"{n}.stl"))
        info[n] = {
            "vol_cm3": round(M.volume() / 1000, 2),
            "watertight": bool(tp.is_watertight),
            "installed_bounds": ti.bounds.round(2).tolist(),
            "print_extents": tp.extents.round(1).tolist(),
        }
        print(n, info[n])
    info["klipper_probe_offset"] = {"x_offset": round(PRB_X - NX, 2), "y_offset": round(PRB_Y - NY, 2)}
    with open(os.path.join(OUT, "build_info.json"), "w") as f:
        json.dump(info, f, indent=1)
    return parts


if __name__ == "__main__":
    build_all()
