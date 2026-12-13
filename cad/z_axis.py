"""Z axis for the HyperCube 300 V2 + Mercury One.1: one side shown, the other side uses the same parts
rotated 180 deg about Z (every part is symmetric in Y).

Per side, in one line along Y: 8 mm rod - TR8x8 lead screw - 8 mm rod, rods 209.4 mm apart (= the Flux 310 steel
carriage plate's bolt points; 200 build: 209 = the bed's hole spacing), screw in the middle. All on the inner face of the left/right
(Y-direction) 2020s, 30 mm in from that face (X = +-180; the 310 bed edge is at +-155).

Printed parts (one side; x2 for both sides):
  z_bottom_holder   x1  v6: 12 mm block on top of the bottom side 2020 (rectangle outline, zigzag truss inside), clip lip +
                        45-deg key on the 2020's inner face, 3x M5x12 + T-nut from the top (0.2 mm print bridges), 2 blind
                        rod pockets (4 mm floor), NEMA17 under it in a 3 mm recess (4x M3x10 from the top, 4 mm thread
                        in motor, Ø7.4 washer counterbores + 0.2 mm print bridges)
  z_top_holder      x1  v6: 18 mm block under the top side 2020, same layout with the 608ZZ pocket (45-deg cone + Ø10.5
                        through-bore above so the screw never jams); 3x M5x12 + T-nut from below (0.2 mm bridges).
                        The rods (370 mm / 200 build 290) are captured between the pockets (1.0 mm axial play)
  z_bed_holder      x1  300 build: bed holder v8. Two LM8LUU towers joined at the top by a 10 mm spine (TR8x8 brass
                        nut under it, 4x M3x12 upward into deep nut traps); one arm per tower runs inward to a flat
                        pad under the Flux 310 plate's carriage bolt at the narrow end of an outer slot (1x M5x16 +
                        fender washer + M5 nut per corner, zero drilling). 200 build: v7 (45-deg slotted pads under
                        the 214 plate's diagonal slots). M5x12 + nut pinch per tower. Prints upright at 45 deg with
                        snug supports under spine/pads.
  z_bed_carriage    x1  (reference, not printed) Flux Electronix steel Y-axis carriage plate (SKU 26737 for 310x310 /
                        SKU 26813 for 214x214), 2.5 mm (200: 3 mm assumed) steel X-plate with 4 bed-screw corners and slots;
                        M4x35 FHCS (200: M3x35 FHCS) down through bed, spring and plate into thumb nut underneath.
  frame_foot        x4  (whole frame) L-foot under each bottom corner, 2x M5x12 + T-nut, 65 mm high (the Z motors
                        hang 25 mm below the frame)

Local coordinates per part: u = distance inward from the frame's inner face (X = 210 - u on the right),
y along the frame side, z up. Top parts: z = 0 at the underside of the top 2020 (world Z = -39.85 in the
gantry model). Bottom parts: z = 0 at the top of the bottom 2020 (that 2020 spans z -20 .. 0).
The top holder stays below the top 2020's underside (the toolhead never goes below Z = -30.5) and within u <= 44
(the bed holder's arms above z = -7 stay at u >= 48.0).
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
BED_HOLE_Y = BED_HOLE / 2.0       # bed corner screws at y = +-BED_HOLE_Y from the lead screw
V8 = BED_HOLE > 220               # 300 build: bed holder v8 (bolts at the Flux 310 plate's slot ends); 200 build: v7
CAR_BOLT = 104.7                  # v8: M5 carriage bolts at (+-104.7, +-104.7) from the 310 plate's centre (outer slots' narrow ends)
ROD_DY = CAR_BOLT if V8 else BED_HOLE / 2.0   # rod to screw: v8 rods line up with the carriage bolts (209.4 apart); v7 = bed holes
Y_BED_CENTER = -17.8   # bed Y -167.8 .. 132.2 (Rev 20.1, 440 mm outer Y): front edge at the nozzle's front reach (README)
NOZZLE_Z = -30.5       # nozzle tip, gantry frame (Rev 19.1: E34M1, horns placed by their screw holes; Rev 18 was -44)
ARM_RISE = 13.5        # steel carriage plate top above holder z = 0 (ARM_RISE + BED_ABOVE_ARM = 26.5 -> unchanged ZC0)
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
HOLDER_U1_BOT, HOLDER_U1_TOP = 55.0, 44.0   # inner edges (bottom carries the motor; top stays <= 44 for the bed arms)
TRUSS_RIM, TRUSS_RIB = 6.0, 6.0
NEMA_SQ = 42.6
MOTOR_FACE = 3.0       # motor face (bottom-local z): sits 3 mm up in the bottom holder's recess (24 mm shaft -> z=27)
COUPLER_BOT = MOTOR_FACE + 12.0  # 5x8 coupler (25 mm) grips top 12 mm of the 24 mm motor shaft (z 15..40)
COUPLER_TOP = COUPLER_BOT + 25.0 # 40.0 (lead screw starts at z=28 -> 12 mm in coupler; leave room for 5 mm ball)
NUT_FLANGE = 3.5       # TR8 brass-nut flange under the bed holder's spine
FOOT_H = 65.0          # frame feet (v6: the Z motor bottom is 25 mm below the frame, 40 mm over the floor)
PLATE_T = 2.5 if V8 else 3.0   # Flux steel Y-axis carriage plate (310 plate drawing: 2.5 mm; 200 build keeps 3.0 until measured)
BED_ABOVE_ARM = 13.0   # bed top above carriage plate top: 10 mm compressed spring (worst case) + 3 mm bed plate
BED_SCREW_L = 35.0     # M4x35 FHCS (200: M3x35 FHCS): bed 3 + spring 10 + plate 3 = 16 mm, 19 mm spare for 8 mm thumb nut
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


PLATE_TOP = ARM_RISE         # steel carriage plate top (bed 13.0 mm above it: 10 mm compressed spring + 3 mm bed plate)
PLATE_Z = (PLATE_TOP - PLATE_T, PLATE_TOP)                  # 10.5 .. 13.5
BED_HOLE_U = X_INNER - BED_HOLE / 2.0                       # bed screw, inward from the frame: 90.0 (300) / 55.5 (200)
HB_ZB = -52.0                # holder bottom = LM8LUU bottom (towers -52..-7, 6.15 mm under top holder at Z 0)
HB_ZH = HB_ZB + LM8LUU_L     # -7.0: tower tops
HB_SPINE_T, HB_SPINE_W = 10.0, 16.0
HB_HOUS_D = LM8LUU_D + 8.0   # 23 mm towers (4 mm wall)
HB_PAD_T = 8.0               # flat mounting pad thickness under the steel carriage plate (z 2.5..10.5)
HB_PAD_W = 24.0              # pad width across the 45-deg diagonal arm
HB_NUT_Z = HB_ZH - HB_SPINE_T  # -17.0: TR8 brass-nut flange face under the spine
HB_PINCH_U = AXIS_U - 14.5
HOLDER_YE = ROD_DY + 13.0    # v6 holders' half-length along y
BED_SCREW = "M4" if BED_HOLE > 220 else "M3"                # 310 bed: M4 holes; 214 MK2b: M3
KNOB_D = 22.0 if V8 else 18.0                                # levelling thumb nut, straight under the steel plate (v8: 2.6 mm to the pad)
KNOB_H = 8.0                                                # thumb-nut height (checked in z_fit_sim)
M5_HEAD, M5_NUT_AF, M5_WASHER = 9.5, 8.1, 10.6

# Diagonal mounting pad & slot along the 45-deg arm inward from each corner bed-leveling hole (BED_HOLE_U, +-ROD_DY)
# toward bed center (X_INNER, 0). Clear of the leveling thumb nut and aligned with the Flux steel carriage arm slots.
SLOT_D0, SLOT_D1 = (24.0, 68.0) if BED_HOLE > 220 else (20.0, 56.0)     # steel carriage diagonal slot span
PAD_D0, PAD_D1 = (29.0, 59.0) if BED_HOLE > 220 else (23.0, 51.0)       # printed pad span along diagonal
PAD_SLOT_D0, PAD_SLOT_D1 = PAD_D0 + 5.0, PAD_D1 - 5.0                   # M5 adjustment slot (20 / 18 mm travel)
PAD_BOLT_D = (PAD_SLOT_D0 + PAD_SLOT_D1) / 2.0                          # nominal M5x16 bolt position along diagonal


def diag_pt(d, s=1):
    """Point at distance d inward along the 45-deg diagonal from corner hole (BED_HOLE_U, s*BED_HOLE_Y) toward (X_INNER, 0)."""
    k = d / math.sqrt(2.0)
    return BED_HOLE_U + k, s * (BED_HOLE_Y - k)


def bolt_pt(s=1):
    """Nominal M5 carriage bolt (u, y) on this side: v8 at the 310 plate's outer-slot narrow end, v7 mid-slot on the diagonal."""
    return (X_INNER - CAR_BOLT, s * CAR_BOLT) if V8 else diag_pt(PAD_BOLT_D, s)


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


def _hull(parts):
    return m3.Manifold.batch_hull(parts)


def _capsule_2d(p0, p1, w):
    """2D rounded bar (capsule) of width w between (u0, y0) and (u1, y1)."""
    return m3.CrossSection.batch_hull([_circ(p0[0], p0[1], w), _circ(p1[0], p1[1], w)])


def _bed_holder_v7():
    """Bed holder v7 (from scratch for the Flux steel Y-axis carriage plate, SKU 26737 / 26813).

    Dead-simple layout:
    - Two LM8LUU towers (z -52..-7) at (AXIS_U, +-ROD_DY) with outboard M5x12 + nut pinch ears.
    - One 10 mm spine (z -17..-7) joining the towers with the TR8x8 brass nut under it (4x M3x12 upward into deep traps).
    - Two gusseted arms rising from each tower to a flat 8 mm thick, 45-deg slotted pad (z 2.5..10.5) under the steel
      carriage plate's diagonal arm slots (1x M5x16 + fender washer + M5 nut per corner, zero drilling, ~20 mm radial
      adjustment). Clears top holder (u <= 44) and leveling thumb nuts cleanly. Prints upright at 45 deg.
    """
    A, R = AXIS_U, ROD_DY
    zb, zh = HB_ZB, HB_ZH
    zs = zh - HB_SPINE_T
    zp1 = PLATE_Z[0]                      # 10.5: top of printed pad (steel carriage plate rests directly on it)
    zp0 = zp1 - HB_PAD_T                  # 2.5: bottom of printed pad
    zm = (zb + zh) / 2.0

    # 1. Central spine + TR8x8 boss
    m = _ext_z(_smooth(_rect(A - HB_SPINE_W / 2, A + HB_SPINE_W / 2, -R, R) + _circ(A, 0, 26), 0, 10.0), zs, zh)

    # 2. LM8LUU towers + pinch ears + simple diagonal gusseted arms to the carriage-plate pads
    for s in (-1, 1):
        y = s * R
        m += zcyl(A, y, zb, zh, HB_HOUS_D)
        ear = _smooth(_rect(A - 19, A, y - 8, y + 8), 2.0, 0)
        side = _smooth(_cs([[A - 19, zm - 9], [A - 4, zm - 24], [A, zb], [A, zh], [A - 4, zm + 24], [A - 19, zm + 9]]), 2.0, 0)
        m += _ext_z(ear, zb, zh) ^ _ext_y(side, y - 9, y + 9)

        # Flat 45-deg mounting pad directly under the steel carriage plate's diagonal slot
        p0 = diag_pt(PAD_D0, s)
        p1 = diag_pt(PAD_D1, s)
        pad = _ext_z(_capsule_2d(p0, p1, HB_PAD_W), zp0, zp1)
        m += pad

        # Simple triangular gusset rib from the tower up to the inboard side of the pad (strictly u >= 48 above z=-7,
        # and strictly clear of the leveling thumb nut and the open nut-landing under the M5 slot).
        # Anchor the rib along the (-u, -s*y) side of the pad so the entire underside of the M5 slot stays open.
        # Unit normal pointing toward smaller u and smaller |y| (inboard in y, toward tower in u): (-1/sqrt2, -s/sqrt2)
        nu, ny_ = -1.0 / math.sqrt(2.0), -s / math.sqrt(2.0)
        # Rib top meets the pad's side edge at z = zp0..zp1 (shifted 8.5 mm off slot centerline so M5 nut/washer fits cleanly)
        r0 = (p0[0] + 7.5 * nu, p0[1] + 7.5 * ny_)
        r1 = (p1[0] + 7.5 * nu, p1[1] + 7.5 * ny_)
        # Lower knee at u = 49.0 (5 mm clear of top holder u <= 44.0) keeps everything above z=-7 at u >= 48
        knee_y = s * (R - 18.0)
        arm_low = _hull([
            zcyl(A + 4.0, y, zb, zh - 2.0, 14.0),
            zcyl(49.0, knee_y, zb + 14.0, zh - 2.0, 14.0),
        ])
        arm_up = _hull([
            zcyl(49.0, knee_y, zb + 14.0, zh - 2.0, 14.0),
            zcyl(r0[0], r0[1], zp0, zp1, 9.0),
            zcyl(r1[0], r1[1], zp0, zp1, 9.0),
        ])
        # Second compact web under the outer end of the pad for torsional stiffness (stays clear of slot & thumb nut)
        m += arm_low + arm_up

    # 3. Cutouts: LM8LUU bores + pinch slots + M5 pinch hardware + TR8x8 nut holes + diagonal M5 mounting slots
    for s in (-1, 1):
        y = s * R
        m -= zcyl(A, y, zb - 1, zh + 1, LM8LUU_D + 0.15)                     # LM8LUU bore
        m -= box(A - 25, A, y - 0.75, y + 0.75, zb - 1, zh + 1)              # pinch slot
        m -= _tear_y(HB_PINCH_U, y - 9, y + 9, zm, M5)                       # M5x12 pinch
        m -= _tear_y(HB_PINCH_U, y + 4, y + 9, zm, M5_HEAD)
        m -= m3.Manifold.cylinder(6, M5_NUT_AF / math.sqrt(3), M5_NUT_AF / math.sqrt(3), 6).rotate([0, 0, 30]) \
            .rotate([-90, 0, 0]).translate([HB_PINCH_U, y - 9, zm])           # nut trap (-y)
        # Diagonal M5 adjustment slot + open washer/nut clearance directly under the slot
        s0 = diag_pt(PAD_SLOT_D0, s)
        s1 = diag_pt(PAD_SLOT_D1, s)
        m -= _ext_z(_capsule_2d(s0, s1, M5), zp0 - 1.0, zp1 + 1.0)
        m -= _ext_z(_capsule_2d(s0, s1, 14.0), zp0 - 18.0, zp0)              # open underside for M5 washer + nut

    m -= zcyl(A, 0, zs - 1, zh + 1, NUT_HOLE_D)                               # TR8 nut body
    for k in range(4):
        a = math.radians(45 + 90 * k)
        u, yy = A + NUT_PCD / 2 * math.cos(a), NUT_PCD / 2 * math.sin(a)
        m -= zcyl(u, yy, zs - 1, zh + 1, M3)
        m -= zhex(u, yy, zh - 4.0, zh + 1, M3_NUT_AF)                         # deep trap: M3x12 engages full nut
    return m


# ---- bed holder v8 (300 build): bolts straight to the Flux 310 plate (SKU 26737), measured from Flux's drawing
V8_PAD_D = 16.0              # pad round the carriage bolt (2.6 mm to a Ø22 thumb nut, 21.6 mm away on the diagonal)
V8_PAD_IN = 88.0             # the pad runs inward (toward the lead screw) to y = +-88, where the arm meets it
V8_BOLT_PLAY = 1.5           # M5 slot along u in the pad (+-1.5 mm for the frame width); the plate's Ø7.6 hole adds +-1.1
V8_ARM_W = 14.0
V8_KNEE = (49.0, 96.0)       # arm knee (u, |y|): u >= 48 above the tower tops keeps 4 mm from the top holder (u <= 44)
V8_ARM_END = (101.3, 88.0)   # arm top end under the pad, inboard of the M5 nut pocket


def _bed_holder_v8():
    """Bed holder v8 (300 build) for the Flux 310 steel carriage plate: the holes are where the plate needs them.

    - Two LM8LUU towers (z -52..-7) at (AXIS_U, +-104.7): the rods line up with the plate's carriage bolts, which sit at
      the narrow ends of its 4 outer teardrop slots, (+-104.7, +-104.7) from the plate centre (209.4 mm apart in Y;
      the bed's own M4 screws stay at +-120 and go through the plate's corner holes as before). M5x12 + nut pinch ears.
    - The same 10 mm spine and TR8x8 brass nut (4x M3x12 upward into deep traps) at y = 0.
    - One arm per tower, straight inward in u to a flat 8 mm pad under the bolt (u = X_INNER - 104.7 = 105.3): 1x M5x16 +
      fender washer down through the plate, M5 washer + nut under the pad in an open pocket. The pad's M5 hole is a
      +-1.5 mm slot along u. The arm stays inboard (|y| <= 103) of the corner thumb nut (Ø22 max) and the bed screw.
    """
    A, R = AXIS_U, ROD_DY
    zb, zh = HB_ZB, HB_ZH
    zs = zh - HB_SPINE_T
    zp1 = PLATE_Z[0]                      # 11.0: pad top = steel plate underside
    zp0 = zp1 - HB_PAD_T                  # 3.0
    zm = (zb + zh) / 2.0
    bu = X_INNER - CAR_BOLT
    w = V8_ARM_W

    m = _ext_z(_smooth(_rect(A - HB_SPINE_W / 2, A + HB_SPINE_W / 2, -R, R) + _circ(A, 0, 26), 0, 10.0), zs, zh)
    for s in (-1, 1):
        y = s * R
        m += zcyl(A, y, zb, zh, HB_HOUS_D)
        ear = _smooth(_rect(A - 19, A, y - 8, y + 8), 2.0, 0)
        side = _smooth(_cs([[A - 19, zm - 9], [A - 4, zm - 24], [A, zb], [A, zh], [A - 4, zm + 24], [A - 19, zm + 9]]), 2.0, 0)
        m += _ext_z(ear, zb, zh) ^ _ext_y(side, y - 9, y + 9)

        pad = m3.CrossSection.batch_hull([_circ(bu, y, V8_PAD_D), _circ(bu + V8_BOLT_PLAY, y, V8_PAD_D),
                                          _circ(bu, s * V8_PAD_IN, V8_PAD_D)])
        m += _ext_z(pad, zp0, zp1)
        ku, ky = V8_KNEE[0], s * V8_KNEE[1]
        eu, ey = V8_ARM_END[0], s * V8_ARM_END[1]
        knee = zcyl(ku, ky, zb + 14.0, zh - 2.0, w)
        m += _hull([zcyl(A + 4.0, y, zb, zh - 2.0, w), knee])
        m += _hull([knee, zcyl(eu, ey, zp0 - 6.0, zp1, w)])

    for s in (-1, 1):
        y = s * R
        m -= zcyl(A, y, zb - 1, zh + 1, LM8LUU_D + 0.15)                     # LM8LUU bore
        m -= box(A - 25, A, y - 0.75, y + 0.75, zb - 1, zh + 1)              # pinch slot
        m -= _tear_y(HB_PINCH_U, y - 9, y + 9, zm, M5)                       # M5x12 pinch
        m -= _tear_y(HB_PINCH_U, y + 4, y + 9, zm, M5_HEAD)
        m -= m3.Manifold.cylinder(6, M5_NUT_AF / math.sqrt(3), M5_NUT_AF / math.sqrt(3), 6).rotate([0, 0, 30]) \
            .rotate([-90, 0, 0]).translate([HB_PINCH_U, y - 9, zm])           # nut trap (-y)
        b0, b1 = (bu - V8_BOLT_PLAY, y), (bu + V8_BOLT_PLAY, y)
        m -= _ext_z(_capsule_2d(b0, b1, M5), zp0 - 1.0, zp1 + 1.0)            # M5x16 carriage bolt
        m -= _ext_z(_capsule_2d(b0, b1, 14.0), zp0 - 18.0, zp0)               # open pocket: M5 washer + nut, wrench

    m -= zcyl(A, 0, zs - 1, zh + 1, NUT_HOLE_D)                               # TR8 nut body
    for k in range(4):
        a = math.radians(45 + 90 * k)
        u, yy = A + NUT_PCD / 2 * math.cos(a), NUT_PCD / 2 * math.sin(a)
        m -= zcyl(u, yy, zs - 1, zh + 1, M3)
        m -= zhex(u, yy, zh - 4.0, zh + 1, M3_NUT_AF)
    return m


def bed_holder():
    return _bed_holder_v8() if V8 else _bed_holder_v7()


def _bed_carriage_310():
    """Reference model (NOT printed) of the Flux 310 steel Y-axis carriage plate (SKU 26737), from Flux's dimensioned
    drawing (240 x 240 corner holes and 2.5 mm thickness dimensioned; the rest scaled, +-0.5 mm): 264 mm square X-plate,
    R12 corners round the M4 corner holes, V-shaped edges (60 deg, R30 at the waist, 139 mm across), 8 teardrop slots
    on the diagonals (outer: Ø15 at 106.5 to Ø7.6 at 148.1 from the centre; inner: mirrored about (60, 60)) and a grid
    of lightening holes. Centered at (u = X_INNER, y = 0)."""
    cx = X_INNER
    h = BED_HOLE / 2.0
    cs = m3.CrossSection.batch_hull([_circ(cx + a * h, b * h, 24.0) for a in (-1, 1) for b in (-1, 1)])
    t = 0.575                                                                # edge: |x| = 65 + 0.575 |y| (30 deg)
    for a in (-1, 1):
        for q in ((1, 0), (0, 1)):                                          # notch on the +-u and +-y edges
            pts = [(65.0, 0.0), (65.0 + t * 200, 200.0), (300.0, 200.0), (300.0, -200.0), (65.0 + t * 200, -200.0)]
            pts = [[cx + a * x, a * yy] if q[0] else [cx + a * yy, a * x] for x, yy in pts]
            if sum(p0[0] * p1[1] - p1[0] * p0[1] for p0, p1 in zip(pts, pts[1:] + pts[:1])) < 0:
                pts = pts[::-1]
            cs -= _cs(pts)
    cs = _smooth(cs, 0, 30.0)
    m = _ext_z(cs, PLATE_Z[0], PLATE_Z[1])
    z0, z1 = PLATE_Z[0] - 1, PLATE_Z[1] + 1
    for a in (-1, 1):
        for b in (-1, 1):
            m -= zcyl(cx + a * h, b * h, z0, z1, 4.5)                        # M4 bed screw
            def dp(d):
                return cx + a * d / math.sqrt(2.0), b * d / math.sqrt(2.0)
            for (d0, w0), (d1, w1) in (((106.5, 15.0), (148.1, 7.6)), ((63.2, 15.0), (21.6, 7.6))):
                m -= _ext_z(m3.CrossSection.batch_hull([_circ(*dp(d0), w0), _circ(*dp(d1), w1)]), z0, z1)
            m -= zcyl(cx + a * 60, b * 60, z0, z1, 7.0)
            m -= zcyl(cx + a * 60, b * 30, z0, z1, 5.0)
            m -= zcyl(cx + a * 30, 0, z0, z1, 5.0) if b > 0 else m3.Manifold()
        m -= zcyl(cx, a * 60, z0, z1, 7.0)
        m -= zcyl(cx, a * 30, z0, z1, 5.0)
    return m


def bed_carriage():
    return _bed_carriage_310() if V8 else _bed_carriage_v7()


def _bed_carriage_v7():
    """Reference model (NOT printed) of the Flux Electronix steel Y-axis carriage plate (SKU 26737 / 26813).

    3 mm black steel X-shaped plate centered at (u = X_INNER, y = 0), spanning z = PLATE_Z (10.5..13.5), with 4 corner
    bed-leveling screw holes at (+-BED_HOLE/2, +-BED_HOLE/2) and 4 elongated diagonal arm slots.
    """
    cx = X_INNER
    hub = 54.0 if BED_HOLE > 220 else 44.0
    tip_r = 11.0 if BED_HOLE > 220 else 8.5
    hole_d = 4.5 if BED_HOLE > 220 else 3.4
    slot_w = 12.0 if BED_HOLE > 220 else 10.0

    cs = _smooth(_rect(cx - hub, cx + hub, -hub, hub), 10.0, 0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cu, cy = cx + sx * (BED_HOLE / 2.0), sy * BED_HOLE_Y
            arm = m3.CrossSection.batch_hull([_circ(cx, 0, hub * 1.15), _circ(cu, cy, tip_r * 2.0)])
            cs = cs + arm
    m = _ext_z(cs, PLATE_Z[0], PLATE_Z[1])
    for sx in (-1, 1):
        for sy in (-1, 1):
            cu, cy = cx + sx * (BED_HOLE / 2.0), sy * BED_HOLE_Y
            m -= zcyl(cu, cy, PLATE_Z[0] - 1, PLATE_Z[1] + 1, hole_d)
            # Diagonal cutout slot running from corner hole inward toward (cx, 0)
            k0, k1 = SLOT_D0 / math.sqrt(2.0), SLOT_D1 / math.sqrt(2.0)
            p0 = (cu - sx * k0, cy - sy * k0)
            p1 = (cu - sx * k1, cy - sy * k1)
            m -= _ext_z(_capsule_2d(p0, p1, slot_w), PLATE_Z[0] - 1, PLATE_Z[1] + 1)
    return m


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
    "z_bed_holder": (bed_holder, [0, 0, 45]),             # upright, towers on the bed (snug supports under spine/arms); 45 deg fits 256 mm X1C plate
    "frame_foot": (frame_foot, [0, 0, 0]),
}


def world_right(name, m):
    """Installed pose on the right side (X = 210 - u), print-Z for the bed at the nozzle (Z = 0 print height)."""
    mir = m.scale([-1, 1, 1]).translate([X_INNER, Y_BED_CENTER, 0])
    if name in ("z_bed_holder", "z_bed_carriage"):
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
        bed_from_side=X_INNER - bed, bed_from_front=scr_f - bed, bed_from_rear=scr_r - bed,
    )


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, (fn, rot) in PRINT.items():
        if _variants.name() != "300" and name not in ("z_bed_holder", "z_bottom_holder", "z_top_holder"):
            continue   # feet print identically in the 200 variant (stl/z_axis/frame_foot.stl)
        t = drop(tm(fn().rotate(rot)))
        assert t.is_watertight and t.is_volume and len(t.split()) == 1, name
        t.export(os.path.join(OUT, name + _variants.suffix() + ".stl"))
        print(f"{name:20s} {t.extents.round(1)} mm  {t.volume / 1000:6.2f} cm3")
    car = tm(bed_carriage())
    assert car.is_watertight, "bed carriage"
    car.apply_translation(-car.bounds[0])
    car.export(os.path.join(OUT, "z_bed_carriage" + _variants.suffix() + ".stl"))
    print(f"z_bed_carriage (steel plate, do not print) {car.extents.round(1)} mm")
    r0, r1 = z_rod()
    s0, s1 = lead_screw()
    print(f"rods {ROD_L:.0f} (z {r0:.0f}..{r1:.0f} over the bottom 2020, 8 mm bottom / 13 mm top pocket, 1 mm play), lead screw ~{s1 - s0:.0f}; "
          f"motor bottom {NEMA_L - MOTOR_FACE - 20:.0f} below the frame, feet {FOOT_H:.0f}. Z travel: run cad/z_fit_sim.py")
    print("Placement from the frame inner faces (mm):", {k: round(v, 1) for k, v in placement().items()})
