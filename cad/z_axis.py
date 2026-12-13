"""Z axis for the HyperCube 300 V2 + Mercury One.1: one side shown, the other side uses the same parts
rotated 180 deg about Z (every part is symmetric in Y).

Per side, in one line along Y: 8 mm rod - TR8x8 lead screw - 8 mm rod, rods 240 mm apart (= the 310 mm
bed's 240 x 240 mounting-hole spacing), screw in the middle. All on the inner face of the left/right
(Y-direction) 2020s, 30 mm in from that face (X = +-180; the 310 bed edge is at +-155).

Printed parts (one side; x2 for both sides):
  z_bottom_holder   x1  v6: 12 mm block on top of the bottom side 2020 (rectangle outline, zigzag truss inside), clip lip +
                        45-deg key on the 2020's inner face, 3x M5x12 + T-nut from the top (0.2 mm print bridges), 2 blind
                        rod pockets (4 mm floor), NEMA17 under it in a 3 mm recess (4x M3x10 from the top, 4 mm thread
                        in motor, Ø7.4 washer counterbores + 0.2 mm print bridges)
  z_top_holder      x1  v6: 18 mm block under the top side 2020, same layout with the 608ZZ pocket (45-deg cone + Ø10.5
                        through-bore above so the screw never jams); 3x M5x12 + T-nut from below (0.2 mm bridges).
                        The rods (370 mm / 200 build 290) are captured between the pockets (1.0 mm axial play)
  z_bed_holder      x1  bed holder v6: two LM8LUU towers joined at the top by a 10 mm spine (TR8x8 brass nut under it,
                        4x M3x12 upward into deep nut traps so tips stay 1.5 mm below spine top), towers 11 mm higher
                        than v5; each tower has a web to a cradle under that bearing's X beam (1x M5x12 + T-nut per
                        cheek; M5x12 + nut pinch per tower)
  z_bed_rail        x1  (reference, not printed) 2020 bed beam along X at y = +-ROD_DY: one per bearing line, 2 per
                        printer, shared by both holders: 324 mm (200 build: 224), 2x 4.5 mm holes for the bed screws
  z_bed_cap         x2  1.5 mm cap on the beam's top slot under each bed spring; M4x45 FHCS (200: M3x45 FHCS) down
                        through bed, spring, cap and beam into a thumb nut under the beam
  frame_foot        x4  (whole frame) L-foot under each bottom corner, 2x M5x12 + T-nut, 65 mm high (the Z motors
                        hang 25 mm below the frame)

Local coordinates per part: u = distance inward from the frame's inner face (X = 210 - u on the right),
y along the frame side, z up. Top parts: z = 0 at the underside of the top 2020 (world Z = -39.85 in the
gantry model). Bottom parts: z = 0 at the top of the bottom 2020 (that 2020 spans z -20 .. 0).
The top holder stays below the top 2020's underside (the toolhead never goes below Z = -30.5) and within u <= 44
(the bed holder's beam cradles start at u = 47.5).
"""
import math
import os
import manifold3d as m3
import numpy as np
import sys
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import variants as _variants

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "stl", "z_axis")
SEG = 72

# ---- layout (mm)
AXIS_U = 30.0          # rod / screw axis, inward from the frame's inner face
_V = _variants.active()
BED_HOLE = _V["bed_hole_spacing_mm"]   # 240 (300 mm bed) / 209 (200 mm bed, MK2b 214 mm plate)
ROD_DY = BED_HOLE / 2.0           # rod to screw (rod spacing = bed hole spacing)
Y_BED_CENTER = -17.8   # bed Y -167.8 .. 132.2 (Rev 20.1, 440 mm outer Y): front edge at the nozzle's front reach (README)
NOZZLE_Z = -30.5       # nozzle tip, gantry frame (Rev 19.1: E34M1, horns placed by their screw holes; Rev 18 was -44)
ARM_RISE = 12.0        # bed-beam top above the holder's z = 0 (v5: ARM_RISE + BED_ABOVE_ARM = 26.5 keeps the beams where v4 had them)
X_INNER = (_variants.BASE["frame_x_out"] - _V["dx"] - 40.0) / 2.0   # 210 / 160 (frame inner half-width)
Z_TOP_UNDERSIDE = -39.85
UPRIGHT_L = _V["upright_mm"]   # Rev 21: full-height uprights (400 / 320 mm), floor to the underside of the top 2020
H_FRAME = UPRIGHT_L - 20.0     # underside of the top side 2020 to the top of the bottom side 2020 (380 / 300)
NEMA_L = 48.0          # longest Z motor body (hangs under the bottom holder, inside the frame)
# v6 holders: one bottom + one top block per side (rectangle outline, zigzag truss inside)
HB_TB, HB_TT = 12.0, 18.0      # bottom / top holder thickness
ROD_FLOOR, ROD_ROOF = 4.0, 5.0 # rod pocket floor / roof (pocket span H_FRAME - 9 = 371 / 291 -> 1.0 mm play for 370 / 290)
ROD_L = H_FRAME - 10.0         #: H_FRAME - 10 (370 / 290), captured between pockets (8 mm bottom, 13 mm top, 1.0 mm play)
LIP_T, LIP_H = 5.0, 20.0       # clip lip on the 2020's inner face
KEY_W, KEY_D = 5.6, 1.6        # key into the 2020's inner slot
HOLDER_U1_BOT, HOLDER_U1_TOP = 55.0, 44.0   # inner edges (bottom carries the motor; top stays <= 44 for the bed cradles)
TRUSS_RIM, TRUSS_RIB = 6.0, 6.0
NEMA_SQ = 42.6
MOTOR_FACE = 3.0       # motor face (bottom-local z): sits 3 mm up in the bottom holder's recess (24 mm shaft -> z=27)
COUPLER_BOT = MOTOR_FACE + 12.0  # 5x8 coupler (25 mm) grips top 12 mm of the 24 mm motor shaft (z 15..40)
COUPLER_TOP = COUPLER_BOT + 25.0 # 40.0 (lead screw starts at z=28 -> 12 mm in coupler; leave room for 5 mm ball)
NUT_FLANGE = 3.5       # TR8 brass-nut flange under the bed holder's tab
FOOT_H = 65.0          # frame feet (v6: the Z motor bottom is 25 mm below the frame, 40 mm over the floor)
CAP_T = 1.5            # z_bed_cap on the beam under each spring
BED_ABOVE_ARM = 13.0 + CAP_T   # bed top above the beam top: cap + 10 mm compressed spring (worst case) + 3 mm plate
BED_SCREW_L = 45.0     # M4x45 FHCS (200: M3x45 FHCS): bed 3 + spring 10 + cap 1.5 + beam 20 = 34.5, 10.5 mm for 8 mm thumb nut
# ---- hardware
ROD_D, LM8LUU_D, LM8LUU_L = 8.0, 15.0, 45.0
B608_D, B608_T = 22.0, 7.0
NEMA_HOLE, NEMA_BOSS = 31.0, 22.0
NUT_HOLE_D, NUT_PCD = 10.5, 16.0
M3, M5 = 3.4, 5.4
M3_NUT_AF = 5.6


def box(u0, u1, y0, y1, z0, z1):
    return m3.Manifold.cube([u1 - u0, y1 - y0, z1 - z0]).translate([u0, y0, z0])


def zcyl(u, y, z0, z1, d, seg=SEG):
    return m3.Manifold.cylinder(z1 - z0, d / 2, d / 2, seg).translate([u, y, z0])


def ucyl(u0, u1, y, z, d):
    return m3.Manifold.cylinder(u1 - u0, d / 2, d / 2, SEG).rotate([0, 90, 0]).translate([u0, y, z])


def ycyl(u, y0, y1, z, d):
    return m3.Manifold.cylinder(y1 - y0, d / 2, d / 2, SEG).rotate([-90, 0, 0]).translate([u, y0, z])


def yhex(u, y0, y1, z, af):
    """Hex nut pocket along Y, flats parallel to the YU plane."""
    return m3.Manifold.cylinder(y1 - y0, af / math.sqrt(3), af / math.sqrt(3), 6).rotate([0, 0, 30]) \
        .rotate([-90, 0, 0]).translate([u, y0, z])


def zhex(u, y, z0, z1, af):
    return m3.Manifold.cylinder(z1 - z0, af / math.sqrt(3), af / math.sqrt(3), 6).translate([u, y, z0])


HOLDER_YE = None   # set after ROD_DY is known (below)


def _seg2(p, q, w):
    return m3.CrossSection.batch_hull([m3.CrossSection.circle(w / 2, 32).translate(list(x)) for x in (p, q)])


def _holder_screw_y():
    return (-(ROD_DY - 30.0), 0.0, ROD_DY - 30.0)


def _truss_cut(u0, u1, pads, z0, z1):
    """Through-openings of a zigzag (Warren) truss inside a rectangle: a full-thickness rim, a pad round every hole and
    6 mm diagonals that alternate between the two long rims, with the outer nodes on the M5 pads. Openings under
    100 mm2 stay solid. Returns the solid to subtract."""
    ye = HOLDER_YE
    ua, ub = u0 + TRUSS_RIM, u1 - TRUSS_RIM
    yl = list(_holder_screw_y())
    ys = [-(ye - TRUSS_RIM)] + [v for a, b in zip(yl, yl[1:]) for v in (a, (a + b) / 2)] + [yl[-1], ye - TRUSS_RIM]
    pts = [(ub, ys[0])] + [((ua + 3 if k % 2 == 0 else ub), y) for k, y in enumerate(ys[1:-1])] + [(ub, ys[-1])]
    keep = [_seg2(p, q, TRUSS_RIB) for p, q in zip(pts, pts[1:])] + pads + \
        [_rect(-1.0, LIP_T + 1.0, -ye, ye)]   # solid band under the clip lip: the lip joins the block along its full length
    k = keep[0]
    for c in keep[1:]:
        k = k + c
    hole = _smooth(_rect(ua, ub, -ye + TRUSS_RIM, ye - TRUSS_RIM) - k, 2.0, 0.0)
    big = [c for c in hole.decompose() if c.area() > 100.0]
    out = big[0]
    for c in big[1:]:
        out = out + c
    return _ext_z(out, z0 - 1, z1 + 1)


def _clip_lip(z0, z1, zkey, chamfer_sign):
    """Lip on the 2020's inner face (u 0..5) with a <=5.6 mm key + 45-deg self-supporting chamfer on the bed side."""
    ye = HOLDER_YE
    kz0, kz1 = zkey - KEY_W / 2, zkey + KEY_W / 2
    if chamfer_sign > 0:    # bottom_holder prints [180, 0, 0] (+z is bed, -z is up): taper +z side inside 5.6 mm
        kpts = [[-KEY_D, kz0], [0.01, kz0], [0.01, kz1], [-KEY_D, kz1 - KEY_D]]
    else:                   # top_holder prints [0, 0, 0] (-z is bed, +z is up): taper -z side inside 5.6 mm
        kpts = [[-KEY_D, kz0 + KEY_D], [0.01, kz0], [0.01, kz1], [-KEY_D, kz1]]
    return box(0, LIP_T, -ye + 5, ye - 5, z0, z1) + _ext_y(_cs(kpts), -ye + 15, ye - 15)


def bottom_holder():
    """Bottom-local (z = 0 on top of the bottom side 2020, which spans u -20..0, z -20..0). One 12 mm block per side on
    top of the 2020: 3x M5x12 down into T-nuts (0.2 mm print bridges), clip lip + 45-deg key, 2 blind rod pockets (4 mm
    floor), and NEMA17 in a 3 mm recess (4x M3x10 from top: 4 mm in motor, Ø7.4 counterbore + 0.2 mm bridges). Prints top face down."""
    A, R, ye, T = AXIS_U, ROD_DY, HOLDER_YE, HB_TB
    m = _ext_z(_smooth(_rect(-20, HOLDER_U1_BOT, -ye, ye), 5.0, 0), 0, T) + _clip_lip(-LIP_H, 0.01, -10.0, +1)
    pads = [_circ(-10, y, 18) for y in _holder_screw_y()] + [_circ(A, y, 22) for y in (-R, R)] + \
        [_smooth(_rect(A - NEMA_SQ / 2 - 4, HOLDER_U1_BOT, -NEMA_SQ / 2 - 4, NEMA_SQ / 2 + 4), 4, 0)]
    m -= _truss_cut(-20, HOLDER_U1_BOT, pads, 0, T)
    for y in _holder_screw_y():
        m -= zcyl(-10, y, -1, 5.8, M5)                              # 0.2 mm sacrificial bridge
        m -= zcyl(-10, y, 6.0, T + 1, 10.0)                        # M5x12 head, 6 mm of block under it
    for y in (-R, R):
        m -= zcyl(A, y, ROD_FLOOR, T + 1, ROD_D + 0.1)              # blind rod pocket (8 mm deep)
    m -= box(A - NEMA_SQ / 2, A + NEMA_SQ / 2, -NEMA_SQ / 2, NEMA_SQ / 2, -1, MOTOR_FACE)   # motor recess
    m -= zcyl(A, 0, -1, T + 1, 24.0)                                # coupler passes up through
    for du in (-1, 1):
        for dy in (-1, 1):
            u, y = A + du * NEMA_HOLE / 2, dy * NEMA_HOLE / 2
            m -= zcyl(u, y, -1, MOTOR_FACE + 5.8, M3)               # 0.2 mm bridge; 4.0 mm engagement into NEMA17
            m -= zcyl(u, y, MOTOR_FACE + 6.0, T + 1, 7.4)           # M3x10 head, 6 mm under head, fits M3 washer
    return m


def top_holder():
    """Top-local (z = 0 at the underside of the top side 2020, which spans u -20..0, z 0..20). One 18 mm block per side
    under the 2020: 3x M5x12 up into T-nuts (0.2 mm print bridges), clip lip + 45-deg key, 2 blind rod pockets (5 mm roof)
    and 608ZZ pocket with a 45-deg cone into a Ø10.5 through-bore. Prints underside down (lip up)."""
    A, R, ye, T = AXIS_U, ROD_DY, HOLDER_YE, HB_TT
    m = _ext_z(_smooth(_rect(-20, HOLDER_U1_TOP, -ye, ye), 5.0, 0), -T, 0) + _clip_lip(-0.01, LIP_H, 10.0, -1)
    pads = [_circ(-10, y, 18) for y in _holder_screw_y()] + [_circ(A, y, 22) for y in (-R, R)] + [_circ(A, 0, 34)]
    m -= _truss_cut(-20, HOLDER_U1_TOP, pads, -T, 0)
    for y in _holder_screw_y():
        m -= zcyl(-10, y, -5.8, 1, M5)                              # 0.2 mm sacrificial bridge
        m -= zcyl(-10, y, -T - 1, -6.0, 10.0)                      # M5x12 from below, 6 mm of block under the head
    for y in (-R, R):
        m -= zcyl(A, y, -T - 1, -ROD_ROOF, ROD_D + 0.1)             # blind rod pocket (13 mm deep)
    z_cone = -T + B608_T + 0.2
    m -= zcyl(A, 0, -T - 1, z_cone, B608_D + 0.05)                  # 608ZZ
    m -= m3.Manifold.cylinder(5.8, (B608_D + 0.05) / 2, 10.5 / 2, SEG).translate([A, 0, z_cone - 0.01])   # 45-deg cone
    m -= zcyl(A, 0, z_cone + 5.7, 1.0, 10.5)                        # Ø10.5 through-bore: screw can never jam
    return m


def z_rod():
    """Rod (bottom-local): from the bottom pocket's floor (4 mm), 1.0 mm short of the top pocket's roof (5 mm)."""
    return ROD_FLOOR, ROD_FLOOR + ROD_L


def lead_screw():
    """Lead screw (bottom-local): 12 mm into the coupler (z 28) .. 10 mm into top holder through 608 (z 372 -> 344 / 264)."""
    return COUPLER_TOP - 12.0, H_FRAME - HB_TT + 10.0


RAIL_W = 20.0                # 2020 bed beams: along X, one per bearing line (y = +-ROD_DY), shared by both holders
RAIL_TOP = ARM_RISE          # beam top (bed 14.5 mm above it: 1.5 mm cap + 10 mm spring + 3 mm plate)
RAIL_Z = (RAIL_TOP - RAIL_W, RAIL_TOP)
BED_HOLE_U = X_INNER - BED_HOLE / 2.0                       # bed screw, inward from the frame: 90 (300) / 55.5 (200)
HB_U_FREE = 47.5             # cradle starts here: past the top rod clamp (u 44) + 2.5 mm + rounding
HB_GAP = 0.25
RAIL_L = math.floor(2 * (X_INNER - HB_U_FREE - HB_GAP))      # beam cut length: 324 (300) / 224 (200)
RAIL_U0 = X_INNER - RAIL_L / 2.0                            # beam end, in this side's u (the beam runs to the other side)
RAIL_U1 = X_INNER + RAIL_L / 2.0
YOKE_Y = ROD_DY              # beams sit on the bearing lines (= the bed-hole lines)
HB_ZB = -52.0                # holder bottom = LM8LUU bottom (v6: towers -7, tops 5.5 mm under the top holder at Z 0)
HB_ZH = HB_ZB + LM8LUU_L     # -7: tower tops
HB_SPINE_T, HB_SPINE_W = 10.0, 16.0
HB_HOUS_D = LM8LUU_D + 8.0   # 23 mm towers (4 mm wall)
HB_PAD_T = 8.0               # cradle floor under the beam
HB_CHEEK_T = 6.0
HB_WEB_W = 16.0              # 45 deg web under each cradle
HB_NUT_Z = HB_ZH - HB_SPINE_T  # TR8 brass-nut flange face: under the spine, which now sits on top of the towers (v5)
HB_PINCH_U = AXIS_U - 14.5
HOLDER_YE = ROD_DY + 13.0    # v6 holders' half-length along y
HB_BEAM_BOLT_Z = RAIL_Z[0] + RAIL_W / 2
BED_SCREW = "M4" if BED_HOLE > 220 else "M3"                # 310 bed: M4 holes; 214 MK2b: M3
KNOB_D = 30.0 if BED_SCREW == "M4" else 18.0             # levelling thumb nut, straight under the beam (max diameter)
KNOB_H = 8.0                                               # thumb-nut height (checked in z_fit_sim)
HB_CRADLE_L = 26.0
_kc = KNOB_D / 2 + 1.5                                     # cradle stays clear of the thumb nut, on whichever side has room
if BED_HOLE_U - _kc - HB_U_FREE >= HB_CRADLE_L:
    HB_C0, HB_C1 = HB_U_FREE, BED_HOLE_U - _kc             # 300: cradle inboard of the bed screw (47.5..73.5)
else:
    HB_C0, HB_C1 = BED_HOLE_U + _kc, BED_HOLE_U + _kc + HB_CRADLE_L   # 200: cradle outboard of it (66.5..92.5)
HB_ARM_U1 = HB_C1
M5_HEAD, M5_NUT_AF, M5_WASHER = 9.5, 8.1, 10.6


# 2D helpers for the bed holder (rounded outlines)
def _cs(pts):
    return m3.CrossSection([pts])


def _rect(u0, u1, y0, y1):
    return _cs([[u0, y0], [u1, y0], [u1, y1], [u0, y1]])


def _circ(u, y, d):
    return m3.CrossSection.circle(d / 2, SEG).translate([u, y])


def _smooth(cs, r_convex, r_concave):
    J = m3.JoinType.Round
    if r_concave:
        cs = cs.offset(r_concave, J, 2, SEG).offset(-r_concave, J, 2, SEG)
    if r_convex:
        cs = cs.offset(-r_convex, J, 2, SEG).offset(r_convex, J, 2, SEG)
    return cs


def _ext_z(cs, z0, z1):
    return m3.Manifold.extrude(cs, z1 - z0).translate([0, 0, z0])


def _ext_y(cs, y0, y1):
    """(u, z) outline extruded along y from y0 to y1."""
    return m3.Manifold.extrude(cs, y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def _tear_y(u, y0, y1, z, d, down=False):
    """Hole along y with a 45 deg teardrop point (up in print; the holder prints upside down, so down=True)."""
    r = d / 2
    pts = [[r * math.cos(a), r * math.sin(a)] for a in (i * 2 * math.pi / 64 for i in range(64)) if not (math.radians(45) < a < math.radians(135))]
    pts.append([0, r * math.sqrt(2)])
    pts.sort(key=lambda p: math.atan2(p[1], p[0]))
    if down:
        pts = [[x, -zz] for x, zz in pts][::-1]
    return _ext_y(_cs(pts).translate([u, z]), y0, y1)


def _ext_u(cs, u0, u1):
    """(y, z) outline extruded along u from u0 to u1."""
    return m3.Manifold.extrude(cs, u1 - u0).rotate([90, 0, 0]).rotate([0, 0, 90]).translate([u0, 0, 0])


def bed_holder():
    """Bed holder v5, one per side. Two LM8LUU towers (z -63..-18) joined at the TOP by a 10 mm spine (z -28..-18); the
    TR8 brass nut hangs under the spine (4x M3x20 upward, nuts on top), so the holder can run 35 mm lower than v4. From
    the foot of each tower a 16 mm web rises to a cradle under that bearing line's 2020 X beam: an 8 mm floor and two
    6 mm cheeks (1x M5x12 + T-nut each, into the beam's side slots). The cradle sits beside the bed screw, so the
    levelling thumb nut bears straight on the beam's underside (M4x40: bed, spring, z_bed_cap, beam, nut). One M5x12 +
    nut pinches each tower from the side. Everything above z -18 stays at u >= 47.5 (top rod clamps). Prints upright;
    the spine needs supports under it."""
    A, R = AXIS_U, ROD_DY
    zb, zh = HB_ZB, HB_ZH
    zs = zh - HB_SPINE_T
    zp0, zp1 = RAIL_Z[0] - HB_PAD_T, RAIL_Z[0]
    c0, c1 = HB_C0, HB_C1
    hw = RAIL_W / 2 + HB_GAP + HB_CHEEK_T
    m = _ext_z(_smooth(_rect(A - HB_SPINE_W / 2, A + HB_SPINE_W / 2, -R, R) + _circ(A, 0, 26), 0, 10.0), zs, zh)
    zm = (zb + zh) / 2
    for s in (-1, 1):
        y = s * R
        m += zcyl(A, y, zb, zh, HB_HOUS_D)
        ear = _smooth(_rect(A - 19, A, y - 8, y + 8), 2.0, 0)
        side = _smooth(_cs([[A - 19, zm - 9], [A - 4, zm - 24], [A, zb], [A, zh], [A - 4, zm + 24], [A - 19, zm + 9]]), 2.0, 0)
        m += _ext_z(ear, zb, zh) ^ _ext_y(side, y - 9, y + 9)
        zw = zh - 2 if HB_C0 < BED_HOLE_U else min(zh - 2, RAIL_Z[0] - KNOB_H - 4.0)   # 200: web stays under the thumb nut
        web = _smooth(_cs([[A, zb], [A + HB_HOUS_D / 2, zb], [c1, zp0], [c1, zp1], [c0, zp1],
                           [c0, zw], [A, zw]]), 2.0, 6.0)
        m += _ext_y(web, y - HB_WEB_W / 2, y + HB_WEB_W / 2)
        box_ = _smooth(_cs([[c0, zp0], [c1, zp0], [c1, RAIL_Z[0] + 17.0], [c0, RAIL_Z[0] + 17.0]]), 2.0, 0)
        cradle = _ext_y(box_, y - hw, y + hw) - box(c0 - 1, c1 + 1, y - RAIL_W / 2 - HB_GAP, y + RAIL_W / 2 + HB_GAP, RAIL_Z[0], 40)
        vee = _cs([[y - HB_WEB_W / 2, zp0], [y + HB_WEB_W / 2, zp0], [y + hw, zp0 + hw - HB_WEB_W / 2], [y + hw, 40],
                   [y - hw, 40], [y - hw, zp0 + hw - HB_WEB_W / 2]])
        m += cradle ^ _ext_u(vee, c0 - 1, c1 + 1)
    for s in (-1, 1):
        y = s * R
        m -= zcyl(A, y, zb - 1, zh + 1, LM8LUU_D + 0.15)                     # LM8LUU bore
        m -= box(A - 25, A, y - 0.75, y + 0.75, zb - 1, zh + 1)              # pinch slot
        m -= _tear_y(HB_PINCH_U, y - 9, y + 9, zm, M5)                       # M5x12 pinch
        m -= _tear_y(HB_PINCH_U, y + 4, y + 9, zm, M5_HEAD)
        m -= m3.Manifold.cylinder(6, M5_NUT_AF / math.sqrt(3), M5_NUT_AF / math.sqrt(3), 6).rotate([0, 0, 30]) \
            .rotate([-90, 0, 0]).translate([HB_PINCH_U, y - 9, zm])           # nut trap (-y)
        uc = (c0 + c1) / 2
        for sy in (-1, 1):                                                  # beam clamp: 1x M5 per cheek, teardrop
            y0, y1 = (y + RAIL_W / 2, y + hw + 1) if sy > 0 else (y - hw - 1, y - RAIL_W / 2)
            m -= _tear_y(uc, y0, y1, HB_BEAM_BOLT_Z, M5)
    m -= zcyl(A, 0, zs - 1, zh + 1, NUT_HOLE_D)                               # TR8 nut body
    for k in range(4):
        a = math.radians(45 + 90 * k)
        u, yy = A + NUT_PCD / 2 * math.cos(a), NUT_PCD / 2 * math.sin(a)
        m -= zcyl(u, yy, zs - 1, zh + 1, M3)
        m -= zhex(u, yy, zh - 4.0, zh + 1, M3_NUT_AF)                         # deep trap: M3x12 engages full nut & stays 1.5 mm below spine top
    return m


def bed_cap():
    """1.5 mm cap on the beam's top face at each bed screw: the spring sits on it instead of the open slot. A 5.8 mm key
    drops into the slot (keeps it square); 4.5 mm bore. Thin so an M4x45 FHCS (200: M3x45 FHCS) gives 10.5 mm for the thumb nut.
    Local: centred on the screw, z = 0 on the beam."""
    m = box(-7, 7, -RAIL_W / 2, RAIL_W / 2, 0, CAP_T) + box(-6, 6, -2.9, 2.9, -1.6, 0.01)   # 14 mm: clears the top rod clamp on the 200 build
    return m - zcyl(0, 0, -2, CAP_T + 1, 4.5)


def bed_rail():
    """One 2020 bed beam (cut from stock, not printed), in this side's local frame: along u from RAIL_U0 to RAIL_U1 (it
    crosses to the other side) at y = +ROD_DY, with the two 4.5 mm bed-screw holes drilled through both walls."""
    m = box(RAIL_U0, RAIL_U1, ROD_DY - RAIL_W / 2, ROD_DY + RAIL_W / 2, RAIL_Z[0], RAIL_Z[1])
    for u in (BED_HOLE_U, 2 * X_INNER - BED_HOLE_U):
        m -= zcyl(u, ROD_DY, RAIL_Z[0] - 1, RAIL_Z[1] + 1, 4.5)
    return m


def bed_beams():
    """Both beams (y = +-ROD_DY) in the right side's local frame."""
    b = bed_rail()
    return b + b.translate([0, -2 * ROD_DY, 0])


def frame_foot():
    """L-foot under a bottom frame corner (outer corner at u=y=0), FOOT_H high; screws into the bottom slots.
    The M5x12 goes in from below through a long counterbore (7 mm of foot under the head)."""
    h, arm, w = FOOT_H, 48.0, 20.0
    m = box(0, arm, 0, w, 0, h) + box(0, w, 0, arm, 0, h)
    m += m3.Manifold.extrude(m3.CrossSection([[[w - 0.01, w - 0.01], [w + 14, w - 0.01], [w - 0.01, w + 14]]]), h)  # inner fillet
    for (u, y) in ((34.0, 10.0), (10.0, 34.0)):
        m -= zcyl(u, y, h - 6.8, h + 1, M5)
        m -= zcyl(u, y, -1, h - 7.0, 9.5)                                   # head counterbore (from below) + 0.2 mm bridge
    m -= zcyl(-6, -6, -1, h + 1, 30)                                         # rounded outer corner
    return m


# --------------------------------------------------------------------------- export
def tm(m):
    mm = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))


def drop(t):
    t.apply_translation([-t.bounds[:, 0].mean(), -t.bounds[:, 1].mean(), -t.bounds[0, 2]])
    return t


PRINT = {   # name -> (builder, rotation for printing [deg about x, y, z])
    "z_bottom_holder": (bottom_holder, [180, 0, 0]),     # top face on the bed, lip up
    "z_top_holder": (top_holder, [0, 0, 0]),              # underside on the bed (608 + rod pockets open onto it), lip up
    "z_bed_holder": (bed_holder, [0, 0, 45]),             # upright, towers on the bed (support under the spine); 45 deg fits the 256 mm X1C plate
    "z_bed_cap": (bed_cap, [180, 0, 0]),                  # flat top on the bed, key up
    "frame_foot": (frame_foot, [0, 0, 0]),
}


def world_right(name, m):
    """Installed pose on the right side (X = 210 - u), print-Z for the bed at the nozzle (Z = 0 print height)."""
    mir = m.scale([-1, 1, 1]).translate([X_INNER, Y_BED_CENTER, 0])
    if name in ("z_bed_holder", "z_bed_rail"):
        return mir.translate([0, 0, NOZZLE_Z - BED_ABOVE_ARM - ARM_RISE])
    return mir.translate([0, 0, Z_TOP_UNDERSIDE])


def placement():
    """Where to fix each Z part, measured from the frame's INNER faces (mm), so no positioning jigs are needed.
    Front = -Y. Both sides are identical (the left side is the right side turned 180 deg; the rods sit symmetric
    about the screw). Part edges are the printed parts' outer faces along Y."""
    fy_in = (_variants.BASE["frame_y_out"] - _V["dy"] - 40.0) / 2.0
    scr_f, scr_r = fy_in + Y_BED_CENTER, fy_in - Y_BED_CENTER        # lead screw from the front / rear inner face
    bed = _V["bed_plate_mm"][0] / 2.0
    return dict(
        axis_from_side=AXIS_U,
        screw_from_front=scr_f, screw_from_rear=scr_r,
        front_rod_from_front=scr_f - ROD_DY, rear_rod_from_rear=scr_r - ROD_DY,
        holder_front_edge=scr_f - HOLDER_YE, holder_rear_edge=scr_r - HOLDER_YE,   # bottom + top holder (same length)
        beam_end_from_side=X_INNER - RAIL_L / 2.0,
        bed_from_side=X_INNER - bed, bed_from_front=scr_f - bed, bed_from_rear=scr_r - bed,
    )


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, (fn, rot) in PRINT.items():
        if _variants.name() != "300" and name not in ("z_bed_holder", "z_bottom_holder", "z_top_holder"):
            continue   # caps and feet print identically in the 200 variant (stl/z_axis/*.stl)
        t = drop(tm(fn().rotate(rot)))
        assert t.is_watertight and t.is_volume and len(t.split()) == 1, name
        t.export(os.path.join(OUT, name + _variants.suffix() + ".stl"))
        print(f"{name:20s} {t.extents.round(1)} mm  {t.volume / 1000:6.2f} cm3")
    rail = tm(bed_rail())
    assert rail.is_watertight, "bed rail"
    rail.apply_translation(-rail.bounds[0])
    rail.export(os.path.join(OUT, "z_bed_rail" + _variants.suffix() + ".stl"))
    print(f"z_bed_rail (aluminium, do not print) {rail.extents.round(1)} mm")
    r0, r1 = z_rod()
    s0, s1 = lead_screw()
    print(f"rods {ROD_L:.0f} (z {r0:.0f}..{r1:.0f} over the bottom 2020, 8 mm bottom / 13 mm top pocket, 1 mm play), lead screw ~{s1 - s0:.0f}; "
          f"motor bottom {NEMA_L - MOTOR_FACE - 20:.0f} below the frame, feet {FOOT_H:.0f}. Z travel: run cad/z_fit_sim.py")
    print("Placement from the frame inner faces (mm):", {k: round(v, 1) for k, v in placement().items()})
