"""Z axis for the HyperCube 300 V2 + Mercury One.1: one side shown, the other side uses the same parts
rotated 180 deg about Z (every part is symmetric in Y).

Per side, in one line along Y: 8 mm rod - TR8x8 lead screw - 8 mm rod, rods 209.4 mm apart (= the Flux 310 steel
carriage plate's bolt points; 200 build: 177 = the Flux 214 plate's bolt points), screw in the middle. All on the inner face of the left/right
(Y-direction) 2020s, 30 mm in from that face (X = +-180; the 310 bed edge is at +-155).

Printed parts (one side; x2 for both sides):
  z_bottom_holder   x1  v6: 12 mm block on top of the bottom side 2020 (rectangle outline, zigzag truss inside), clip lip +
                        45-deg key on the 2020's inner face, 3x M5x12 + T-nut from the top (0.2 mm print bridges), 2 blind
                        rod pockets (4 mm floor), NEMA17 under it in a 3 mm recess (4x M3x10 from the top, 4 mm thread
                        in motor, Ø7.4 washer counterbores + 0.2 mm print bridges)
  z_top_holder      x1  v7: 18 mm block under the top side 2020, same layout with the 608ZZ pocket (45-deg cone + Ø10.5
                        through-bore above so the screw never jams); 3x M5x12 + T-nut from below (0.2 mm bridges).
                        Open (through) rod holes with 0.8 mm lead-in chamfers: rods drop in from above after both
                        holders are bolted, any length 368..384 (200: 288..304) fits; 1x M3 pinch screw per rod
                        from the holder's end (M3x10 / 200: M3x8) into an M3 nut dropped into a slot from the top
  z_rod_spacers     set 1, 2 and 3 mm Ø7.6 discs (4 of each, 1-3 rim notches) for the bottom pockets under a rod cut
                        too short (down to 365 / 285)
  z_bed_holder      x1  bed holder v9 (both builds): one flat 12 mm plate, the same thickness everywhere, its top face
                        against the Flux steel plate's underside. Each LM8LUU is gripped only over its top 10.5 mm (bore
                        from below under a 1.5 mm lip; slit + M3x16 pinch ear) and hangs below the plate. TR8x8 brass
                        nut under the plate on the screw axis (4x M3x12 up into 6 mm nut traps). One arm per bearing runs
                        inward to a flat pad under the plate's carriage bolt (1x M5x25, 200 build M4x25, + fender washer
                        + washer + nut). Prints flat, top face down, no supports; both fit one plate.
  z_bed_carriage    x1  (reference, not printed) Flux Electronix steel Y-axis carriage plate (SKU 26737 for 310x310 /
                        SKU 26813 for 214x214), 2.5 mm (214 plate: 3 mm assumed) steel X-plate with 4 bed-screw corners and slots;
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
BIG = BED_HOLE > 220              # 300 build (Flux 310 plate) vs 200 build (Flux 214 plate)
# Bed holder v8: carriage bolts at the narrow ends of the steel plate's 4 outer teardrop slots, (+-CAR_BOLT, +-CAR_BOLT)
# from the plate centre (scaled from Flux's drawings, +-0.5 mm): 310 plate M5 at 104.7, 214 plate M4 at 88.5.
CAR_BOLT = 104.7 if BIG else 88.5
ROD_DY = CAR_BOLT                 # rods line up with the carriage bolts: 209.4 (300) / 177 (200) mm apart in Y
Y_BED_CENTER = -17.8   # bed Y -167.8 .. 132.2 (Rev 20.1, 440 mm outer Y): front edge at the nozzle's front reach (README)
NOZZLE_Z = -30.5       # nozzle tip, gantry frame (Rev 19.1: E34M1, horns placed by their screw holes; Rev 18 was -44)
ARM_RISE = 13.5        # steel carriage plate top above holder z = 0 (ARM_RISE + BED_ABOVE_ARM = 26.5 -> unchanged ZC0)
X_INNER = (_variants.BASE["frame_x_out"] - _V["dx"] - 40.0) / 2.0   # 210 / 160 (frame inner half-width)
Z_TOP_UNDERSIDE = -39.85
UPRIGHT_L = _V["upright_mm"]   # Rev 21: full-height uprights (400 / 320 mm), floor to the underside of the top 2020
H_FRAME = UPRIGHT_L - 20.0     # underside of the top side 2020 to the top of the bottom side 2020 (380 / 300)
NEMA_L = 48.0          # longest Z motor body (hangs under the bottom holder, inside the frame)
# v6 holders: one bottom + one top block per side (rectangle outline, zigzag truss inside)
HB_TB, HB_TT = 12.0, 12.0      # bottom / top holder thickness (top v7: 18 -> 12 so the flat v9 bed holder reaches the nozzle)
ROD_FLOOR = 4.0                # bottom-holder rod pocket floor (8 mm deep pocket); the top holder's rod holes are open (v7)
ROD_ENGAGE_MIN = 8.0           # least rod length inside the 18 mm top holder
ROD_POKE_MAX = 8.0             # most rod length above the top holder's top face (the hex_duct passes over the rods at the
                               # +X stop with its lowest point 9.7 mm above that face: checked in cad/z_clearance.py)
ROD_L_MIN = H_FRAME - ROD_FLOOR - ROD_ENGAGE_MIN   # 368 / 288
ROD_L_MAX = H_FRAME - ROD_FLOOR + ROD_POKE_MAX     # 384 / 304
ROD_L = H_FRAME - 5.0          # nominal cut (375 / 295): rod top 1 mm under the top face, 17 mm engagement
SPACERS = (1.0, 2.0, 3.0)      # z_rod_spacers: bottom-pocket discs for short rods (>= 5 mm stays in the bottom pocket)
PINCH_Z = -6.5                 # M3 pinch screw axis (top-local), 2.5 mm under the shortest rod's top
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
PLATE_T = 2.5 if BIG else 3.0  # Flux steel Y-axis carriage plate (310 plate drawing: 2.5 mm; 214 plate: 3.0 assumed, not dimensioned)
BED_ABOVE_ARM = 25.0   # bed top above carriage plate top: the springs lift the bed about an inch (omar). The flat v9 holder
                       # needs >= 20.9 here to reach the nozzle with 2 mm under the top holder: measure and set yours
BED_SCREW_L = 40.0     # M4x40 FHCS (200: M3x40): bed 3 + gap 22 + plate 2.5 = 27.5 mm, 12.5 mm left for the 8 mm thumb nut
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
TOP_CORNER_R = 12.0  # 200: rounded inner corners on the top holder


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
    and 608ZZ pocket with a 45-deg cone into a Ø10.5 through-bore. v7: the rod holes go straight through (0.8 mm
    lead-in chamfers both ends) and each rod is held by an M3 pinch screw along y from the holder's end into an M3 nut
    dropped into a slot from the top face. Prints underside down (lip up)."""
    A, R, ye, T = AXIS_U, ROD_DY, HOLDER_YE, HB_TT
    outline = _smooth(_rect(-20, HOLDER_U1_TOP, -ye, ye), 5.0, 0)
    if not BIG:   # 200: R12 inner corners keep the 214 plate's R12.5 corners 5 mm away as the bed passes
        r = TOP_CORNER_R
        for s in (-1, 1):
            outline -= _rect(HOLDER_U1_TOP - r, HOLDER_U1_TOP + 1, s * (ye - r), s * (ye + 1)) if s > 0 else \
                _rect(HOLDER_U1_TOP - r, HOLDER_U1_TOP + 1, -ye - 1, -ye + r)
            outline += _circ(HOLDER_U1_TOP - r, s * (ye - r), 2 * r)
    m = _ext_z(outline, -T, 0) + _clip_lip(-0.01, LIP_H, 10.0, -1)
    pads = [_circ(-10, y, 18) for y in _holder_screw_y()] + [_circ(A, y, 22) for y in (-R, R)] + [_circ(A, 0, 34)]
    m -= _truss_cut(-20, HOLDER_U1_TOP, pads, -T, 0)
    for y in _holder_screw_y():
        m -= zcyl(-10, y, -5.8, 1, M5)                              # 0.2 mm sacrificial bridge
        m -= zcyl(-10, y, -T - 1, -6.0, 10.0)                      # M5x12 from below, 6 mm of block under the head
    for s in (-1, 1):
        y = s * R
        m -= zcyl(A, y, -T - 1, 1, ROD_D + 0.1)                     # open rod hole (v7)
        for z0, d0, d1 in ((-T - 0.01, ROD_D + 1.7, ROD_D + 0.1), (-0.8, ROD_D + 0.1, ROD_D + 1.7)):
            m -= m3.Manifold.cylinder(0.81, d0 / 2, d1 / 2, SEG).translate([A, y, z0])   # 0.8 mm lead-in chamfers
        ys = s * (R + ROD_D / 2 + (ye - R - ROD_D / 2) / 2)          # nut slot midway between the rod and the end
        m -= box(A - (M3_NUT_AF + 0.3) / 2, A + (M3_NUT_AF + 0.3) / 2, ys - 1.4, ys + 1.4, PINCH_Z - 3.5, 1)   # M3 nut, from the top
        y0, y1 = (R, ye + 1) if s > 0 else (-ye - 1, -R)
        m -= _tear_y(A, y0, y1, PINCH_Z, M3)                         # M3 pinch screw from the holder's end
    z_cone = -T + B608_T + 0.2
    m -= zcyl(A, 0, -T - 1, z_cone, B608_D + 0.05)                  # 608ZZ
    m -= m3.Manifold.cylinder(5.8, (B608_D + 0.05) / 2, 10.5 / 2, SEG).translate([A, 0, z_cone - 0.01])   # 45-deg cone
    m -= zcyl(A, 0, z_cone + 5.7, 1.0, 10.5)                        # Ø10.5 through-bore: screw can never jam
    return m


def z_rod():
    """Rod (bottom-local), nominal cut: from the bottom pocket's floor (4 mm) up through the top holder's open hole."""
    return ROD_FLOOR, ROD_FLOOR + ROD_L


def rod_spacers():
    """z_rod_spacers set: 4x each of 1, 2, 3 mm Ø7.6 discs (1-3 rim notches = thickness), laid out on a 12 mm grid."""
    out = None
    for i, t in enumerate(SPACERS):
        for k in range(4):
            d = m3.Manifold.cylinder(t, 3.8, 3.8, 48).translate([12.0 * k, 12.0 * i, 0])
            for n in range(int(t)):
                a = math.radians(90 * n)
                d -= m3.Manifold.cylinder(t + 2, 0.6, 0.6, 12).translate([12.0 * k + 3.8 * math.cos(a), 12.0 * i + 3.8 * math.sin(a), -1])
            out = d if out is None else out + d
    return out


def lead_screw_range():
    """Lead-screw cut that still works (top-local top end from 1 mm above the 608 to ROD_POKE_MAX above the holder)."""
    z_bot = COUPLER_TOP - 12.0
    return H_FRAME - HB_TT + B608_T + 1.0 - z_bot, H_FRAME + ROD_POKE_MAX - z_bot


def lead_screw():
    """Lead screw (bottom-local): 12 mm into the coupler (z 28) .. 10 mm into top holder through 608 (z 372 -> 344 / 264)."""
    return COUPLER_TOP - 12.0, H_FRAME - HB_TT + 10.0


PLATE_TOP = ARM_RISE         # steel carriage plate top (bed 13.0 mm above it: 10 mm compressed spring + 3 mm bed plate)
PLATE_Z = (PLATE_TOP - PLATE_T, PLATE_TOP)                  # 10.5 .. 13.5
BED_HOLE_U = X_INNER - BED_HOLE / 2.0                       # bed screw, inward from the frame: 90.0 (300) / 55.5 (200)
HB_T = 12.0                  # v9 flat bed holder: one thickness everywhere
HB_TOP = PLATE_Z[0]          # 11.0: holder top = steel plate underside
HB_BOT = HB_TOP - HB_T       # -1.0
HB_LIP = 1.5                 # lip over each LM8LUU (the bearing is pushed up against it)
HB_ZH = HB_TOP - HB_LIP      # 9.5: LM8LUU top
HB_ZB = HB_ZH - LM8LUU_L     # -35.5: LM8LUU bottom (hangs 34.5 mm under the plate)
HB_HOUS_D = LM8LUU_D + 8.0   # 23 mm boss round each bearing (4 mm wall)
HB_PAD_T = HB_T              # pads are the full plate thickness
HB_NUT_Z = HB_BOT            # TR8 brass-nut flange face under the plate
HB_NUTTRAP_Z = HB_TOP - 6.0  # M3 nut traps (from the top) for the brass nut's 4x M3x12
HB_PINCH_U = AXIS_U - 15.75  # M3x16 pinch through the ear on the frame side of each bearing
HB_PINCH_Z = (HB_TOP + HB_BOT) / 2.0
HOLDER_YE = ROD_DY + (13.0 if BIG else 10.0)   # v6 holders' half-length along y (200: 10 mm keeps the top holder clear of the 214 plate's R12.5 corners)
BED_SCREW = "M4" if BED_HOLE > 220 else "M3"                # 310 bed: M4 holes; 214 MK2b: M3
KNOB_D = 22.0 if BIG else 18.0                               # levelling thumb nut under the steel plate (max Ø; checked in z_fit_sim)
KNOB_H = 8.0                                                # thumb-nut height (checked in z_fit_sim)
M5_HEAD, M5_NUT_AF, M5_WASHER = 9.5, 8.1, 10.6

def bolt_pt(s=1):
    """Carriage bolt (u, y) on this side, at the narrow end of the steel plate's outer slot."""
    return X_INNER - CAR_BOLT, s * CAR_BOLT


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


# ---- bed holder v8: bolts straight to the Flux steel plate (310: SKU 26737, 214: SKU 26813), from Flux's drawings
CAR_SCREW = "M5" if BIG else "M4"     # the 214 plate's slot narrow end is Ø5.4: M4 only
CAR_HOLE = M5 if BIG else 4.5         # pad hole for the carriage bolt
CAR_POCKET = 14.0 if BIG else 12.0    # open pocket under the pad: washer + nut + wrench
# carriage bolt hardware, modelled in z_fit_sim / the viewer: SHCS head Ø x h, fender washer Ø x t on the plate,
# shank Ø x length, flat washer Ø x t and hex nut AF x h under the pad. Stack: fender + plate + pad 12 + washer + nut
# = 20.7 (300) / 20.0 (200) mm, so a 25 mm screw passes right through the nut.
CAR_HW = dict(head=(8.5, 5.0), fender=(15.0, 1.2), shank=(5.0, 25.0), washer=(10.0, 1.0), nut=(8.0, 4.0)) if BIG else \
    dict(head=(7.0, 4.0), fender=(12.0, 1.0), shank=(4.0, 25.0), washer=(9.0, 0.8), nut=(7.0, 3.2))
CAR_SCREW_SPEC = f"{CAR_SCREW}x{CAR_HW['shank'][1]:.0f}"


def car_bolt_parts(bu, by, pt, zp0, seg=None):
    """Carriage bolt hardware at (bu, by): plate top at z = pt, pad underside at z = zp0. Returns a list of Manifolds."""
    k = {} if seg is None else {"seg": seg}
    (hd, hh), (fd, ft), (sd, sl), (wd, wt), (na, nh) = (CAR_HW[n] for n in ("head", "fender", "shank", "washer", "nut"))
    return [zcyl(bu, by, pt + ft, pt + ft + hh, hd, **k),                 # SHCS head
            zcyl(bu, by, pt + 0.1, pt + ft, fd, **k),                     # fender washer on the plate
            zcyl(bu, by, pt + ft - sl, pt + ft, sd, **k),                 # shank
            zcyl(bu, by, zp0 - wt, zp0 - 0.2, wd, **k),                   # washer under the pad
            zhex(bu, by, zp0 - wt - nh, zp0 - wt, na)]                    # hex nut
V8_PAD_D = 16.0 if BIG else 14.0      # pad round the carriage bolt (2.6 / 6.6 mm to the thumb nut, checked in z_fit_sim)
V8_PAD_IN = 88.0 if BIG else 74.0     # the pad runs inward (toward the lead screw) to this |y|, where the arm meets it
V8_BOLT_PLAY = 1.5                    # bolt slot along u in the pad (+-1.5 mm for the frame width)
V8_ARM_W = 14.0
V8_KNEE = (49.0, 96.0) if BIG else (49.0, 84.0)      # arm knee (u, |y|): u >= 48 above the tower tops keeps 4 mm from
                                                     # the top holder (u <= 44); 200: inboard of the Ø18 thumb nut
V8_ARM_END = (101.3, 88.0) if BIG else (67.5, 74.0)  # arm top end under the pad, inboard of the nut pocket


def bed_holder():
    """Bed holder v9 for the Flux steel carriage plate: one flat plate, HB_T thick everywhere (z HB_BOT..HB_TOP), its top
    face against the steel plate's underside.

    - LM8LUU bosses (Ø23) at (AXIS_U, +-CAR_BOLT): the rods line up with the plate's carriage bolts (300: rods 209.4 apart;
      200: 177). Each bearing is pushed up from below into a Ø15.15 bore against a 1.5 mm lip and gripped only over its
      top 10.5 mm; the rest hangs below. A slit runs from the bore to a pinch ear on the frame side (1x M3x16 + nut).
    - TR8x8 brass nut under the plate at y = 0, 4x M3x12 upward into 6 mm deep nut traps from the top.
    - A spine along y joins the three bosses; one arm per bearing runs inward (via V8_KNEE / V8_ARM_END, clear of the
      corner thumb nut and bed screw) to a flat pad under the carriage bolt with a +-1.5 mm slot along u.
    Prints flat, top face down (the lips and pads print on the bed), no supports.
    """
    A, R = AXIS_U, ROD_DY
    z0, z1 = HB_BOT, HB_TOP
    bu = X_INNER - CAR_BOLT
    w = V8_ARM_W
    cs = _rect(A - 8, A + 8, -R, R) + _circ(A, 0, 26)
    for s in (-1, 1):
        y = s * R
        cs += _circ(A, y, HB_HOUS_D) + _rect(A - 20.5, A - 8, y - 8, y + 8)          # bearing boss + pinch ear
        ku, ky = V8_KNEE[0], s * V8_KNEE[1]
        eu, ey = V8_ARM_END[0], s * V8_ARM_END[1]
        cs += _capsule_2d((A, y), (ku, ky), w) + _capsule_2d((ku, ky), (eu, ey), w)
        cs += m3.CrossSection.batch_hull([_circ(bu, y, V8_PAD_D), _circ(bu + V8_BOLT_PLAY, y, V8_PAD_D),
                                          _circ(bu, s * V8_PAD_IN, V8_PAD_D)])
    cs = max(_smooth(cs, 2.0, 3.0).decompose(), key=lambda c: c.area())        # drop smoothing slivers
    m = _ext_z(cs, z0, z1)
    for s in (-1, 1):
        y = s * R
        m -= zcyl(A, y, z0 - 1, HB_ZH, LM8LUU_D + 0.15)                          # LM8LUU bore, from below
        m -= zcyl(A, y, HB_ZH - 0.01, z1 + 1, ROD_D + 3.0)                         # Ø11 hole in the lip
        m -= box(A - 22, A - 6, y - 0.75, y + 0.75, z0 - 1, z1 + 1)               # pinch slit
        m -= _tear_y(HB_PINCH_U, y - 9, y + 9, HB_PINCH_Z, M3, down=True)          # M3x16 pinch (prints top face down)
        m -= _tear_y(HB_PINCH_U, y + 5, y + 9, HB_PINCH_Z, 6.0, down=True)         # head counterbore (+y side)
        m -= m3.Manifold.cylinder(4, M3_NUT_AF / math.sqrt(3), M3_NUT_AF / math.sqrt(3), 6).rotate([0, 0, 30]) \
            .rotate([-90, 0, 0]).translate([HB_PINCH_U, y - 9, HB_PINCH_Z])       # nut trap (-y side)
        b0, b1 = (bu - V8_BOLT_PLAY, y), (bu + V8_BOLT_PLAY, y)
        m -= _ext_z(_capsule_2d(b0, b1, CAR_HOLE), z0 - 1.0, z1 + 1.0)           # carriage bolt slot
    m -= zcyl(A, 0, z0 - 1, z1 + 1, NUT_HOLE_D)                                   # TR8 nut barrel
    for k in range(4):
        a = math.radians(45 + 90 * k)
        u, yy = A + NUT_PCD / 2 * math.cos(a), NUT_PCD / 2 * math.sin(a)
        m -= zcyl(u, yy, z0 - 1, z1 + 1, M3)
        m -= zhex(u, yy, HB_NUTTRAP_Z, z1 + 1, M3_NUT_AF)
    return m


# Flux steel plate outlines and holes, from Flux's drawings (corner holes dimensioned; the rest scaled, +-0.5 mm).
# edge: the V-notches' edges |x| = a + t |y|; waist: fillet radius there; slots: ((d_wide, Ø), (d_narrow, Ø)) along the
# diagonal from the centre, outer then inner; grid: lightening holes (x, y, Ø) in plate coordinates.
PLATE = {
    True: dict(sku="26737", corner_d=24.0, hole_d=4.5, edge=(65.0, 0.575), waist=30.0,
               slots=(((106.5, 15.0), (148.1, 7.6)), ((63.2, 15.0), (21.6, 7.6))),
               grid=[(a * 60, b * 60, 7.0) for a in (-1, 1) for b in (-1, 1)] + [(a * 60, b * 30, 5.0) for a in (-1, 1) for b in (-1, 1)]
                    + [(30, 0, 5.0), (-30, 0, 5.0), (0, 60, 7.0), (0, -60, 7.0), (0, 30, 5.0), (0, -30, 5.0)]),
    False: dict(sku="26813", corner_d=25.0, hole_d=4.1, edge=(39.5, 0.77), waist=39.0,
                slots=(((83.7, 10.0), (125.2, 5.4)), ((64.7, 10.0), (23.2, 5.4))),
                grid=[(a * 45, -60, 7.0) for a in (-1, 1)] + [(a * 45, 60, 5.0) for a in (-1, 1)]
                     + [(x, y, d) for x in (-45, 0, 45) for y, d in ((-30, 5.0), (-20, 7.0), (20, 5.0), (30, 7.0))]
                     + [(20, 0, 5.0), (-20, 0, 5.0), (10, 3, 3.0), (-10, 3, 3.0)]),
}


def bed_carriage():
    """Reference model (NOT printed) of the Flux steel Y-axis carriage plate: 310 plate (SKU 26737, 264 mm square,
    2.5 mm, 240 x 240 M4 corner holes) or 214 plate (SKU 26813, 233 mm square, 3 mm assumed, 208 x 208 corner holes;
    the MK2b bed's 209 mm screws still fit the Ø4.1 holes). X-plate with V-notched edges, 8 teardrop slots on the
    diagonals and a grid of lightening holes. Centered at (u = X_INNER, y = 0); the corner holes sit at +-BED_HOLE/2."""
    P = PLATE[BIG]
    cx = X_INNER
    h = BED_HOLE / 2.0
    cs = m3.CrossSection.batch_hull([_circ(cx + a * h, b * h, P["corner_d"]) for a in (-1, 1) for b in (-1, 1)])
    e0, t = P["edge"]
    for a in (-1, 1):
        for q in ((1, 0), (0, 1)):                                          # notch on the +-u and +-y edges
            pts = [(e0, 0.0), (e0 + t * 200, 200.0), (300.0, 200.0), (300.0, -200.0), (e0 + t * 200, -200.0)]
            pts = [[cx + a * x, a * yy] if q[0] else [cx + a * yy, a * x] for x, yy in pts]
            if sum(p0[0] * p1[1] - p1[0] * p0[1] for p0, p1 in zip(pts, pts[1:] + pts[:1])) < 0:
                pts = pts[::-1]
            cs -= _cs(pts)
    cs = _smooth(cs, 0, P["waist"])
    m = _ext_z(cs, PLATE_Z[0], PLATE_Z[1])
    z0, z1 = PLATE_Z[0] - 1, PLATE_Z[1] + 1
    for a in (-1, 1):
        for b in (-1, 1):
            m -= zcyl(cx + a * h, b * h, z0, z1, P["hole_d"])               # bed screw
            def dp(d):
                return cx + a * d / math.sqrt(2.0), b * d / math.sqrt(2.0)
            for (d0, w0), (d1, w1) in P["slots"]:
                m -= _ext_z(m3.CrossSection.batch_hull([_circ(*dp(d0), w0), _circ(*dp(d1), w1)]), z0, z1)
    for x, y, d in P["grid"]:
        m -= zcyl(cx + x, y, z0, z1, d)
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
    "z_bed_holder": (bed_holder, [180, 0, 0]),            # v9: flat, top face (lips, pads) on the bed, no supports; both holders fit one plate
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
    sp = drop(tm(rod_spacers()))
    assert sp.is_watertight and len(sp.split()) == 4 * len(SPACERS), "rod spacers"
    if _variants.name() == "300":    # same set for both builds
        sp.export(os.path.join(OUT, "z_rod_spacers.stl"))
        print(f"{'z_rod_spacers':20s} {sp.extents.round(1)} mm  {sp.volume / 1000:6.2f} cm3 (12 discs)")
    car = tm(bed_carriage())
    assert car.is_watertight, "bed carriage"
    car.apply_translation(-car.bounds[0])
    car.export(os.path.join(OUT, "z_bed_carriage" + _variants.suffix() + ".stl"))
    print(f"z_bed_carriage (steel plate, do not print) {car.extents.round(1)} mm")
    r0, r1 = z_rod()
    s0, s1 = lead_screw()
    l0, l1 = lead_screw_range()
    print(f"rods {ROD_L:.0f} nominal, any {ROD_L_MIN:.0f}..{ROD_L_MAX:.0f} (with spacers {ROD_L_MIN - max(SPACERS):.0f}); "
          f"lead screw ~{s1 - s0:.0f}, any {l0:.0f}..{l1:.0f}; "
          f"motor bottom {NEMA_L - MOTOR_FACE - 20:.0f} below the frame, feet {FOOT_H:.0f}. Z travel: run cad/z_fit_sim.py")
    print("Placement from the frame inner faces (mm):", {k: round(v, 1) for k, v in placement().items()})
