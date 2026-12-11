"""Z axis for the HyperCube 300 V2 + Mercury One.1: one side shown, the other side uses the same parts
rotated 180 deg about Z (every part is symmetric in Y).

Per side, in one line along Y: 8 mm rod - TR8x8 lead screw - 8 mm rod, rods 240 mm apart (= the 310 mm
bed's 240 x 240 mounting-hole spacing), screw in the middle. All on the inner face of the left/right
(Y-direction) 2020s, 30 mm in from that face (X = +-180; the 310 bed edge is at +-155).

Printed parts (one side; x2 for both sides):
  z_rod_holder      x4  rod clamp (2 top + 2 bottom, all the same way up: the bottom ones' clamp blocks hang
                        below the bottom 2020), 2x M5x10 + T-nut, 2x M3x20 + nut pinch
  z_motor_mount     x1  Rev 20: shelf at the underside of the bottom 2020, NEMA17 hangs below the frame (shaft up),
                        2x M5x10 + T-nut, 4x M3x12 into the motor
  z_screw_top_holder x1 608ZZ pocket for the lead screw's top end, 2x M5x10 + T-nut
  z_bed_holder      x1  flat 10 mm plate across the tops of 2 LM8LUU towers (one M5x12 + nut pinch each, from the side);
                        the TR8x8 brass nut hangs under the plate (4x M3x20 upward, nuts on top); the 2020 bed rail sits
                        on two pads of the plate at y = +-YOKE_Y, 2x M5x12 + washer up into T-nuts in the rail's bottom slot
                        per pad. Printed upside down (plate on the bed), no supports.
  z_bed_rail        x1  2020 aluminium, 270 mm (200 build: 239), along Y under the bed's M4 holes (not printed), its bottom
                        on the bearing-tower tops; drill 2x 4.5 mm through both walls at the bed holes: M4x50 down through
                        the bed, spring, z_bed_spacer, rail, knob under the rail (200 build: M3x50)
  z_bed_spacer      x2  11.5 mm spacer under each bed spring (the rail sits 11.5 mm lower than the bed needs)
  frame_foot        x4  (whole frame) L-foot under each bottom corner, 2x M5x12 + T-nut, 65 mm high (Rev 20:
                        the Z motors and bottom rod clamps hang below the frame)

Local coordinates per part: u = distance inward from the frame's inner face (X = 210 - u on the right),
y along the frame side, z up. Top parts: z = 0 at the underside of the top 2020 (world Z = -39.85 in the
gantry model). Bottom parts: z = 0 at the top of the bottom 2020 (that 2020 spans z -20 .. 0).
Everything at the top that protrudes inward past u = 6 stays below z = -6.5 (world Z = -46.35): the
toolhead never goes below Z = -30.5 (Rev 19.1) and reaches u = 21 (left) / 36 (right) at its X limits.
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
ARM_RISE = 2.0         # rail top above the holder's z = 0 (bed holder v3: rail bottom on the bearing-tower tops, z -18)
X_INNER = (_variants.BASE["frame_x_out"] - _V["dx"] - 40.0) / 2.0   # 210 / 160 (frame inner half-width)
Z_TOP_UNDERSIDE = -39.85
UPRIGHT_L = _V["upright_mm"]   # Rev 21: full-height uprights (400 / 320 mm), floor to the underside of the top 2020
H_FRAME = UPRIGHT_L - 20.0     # underside of the top side 2020 to the top of the bottom side 2020 (380 / 300)
MOTOR_SHELF = (-27.0, -20.0)   # motor shelf (bottom-local z): its top flush with the underside of the bottom 2020
NEMA_L = 48.0          # longest Z motor body that fits above the feet
COUPLER_TOP = 6.0      # 5x8 coupler (25 mm) top: sits 1 mm over the shelf, 16 mm on the motor shaft
NUT_FLANGE = 3.5       # TR8 brass-nut flange under the bed holder's tab
FOOT_H = 65.0          # frame feet: motor bottom (z -75) is 55 below the frame, + 10 mm floor clearance
CLEAR_Z = -6.5         # inward protrusions of top parts stay below this (local z)
SPACER_H = 11.5        # z_bed_spacer under each spring: keeps the bed where it was before the rail moved down 11.5 mm
BED_ABOVE_ARM = 13.0 + SPACER_H   # bed top above the rail top: 3 mm plate + 10 mm compressed spring (worst case) + spacer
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


def tri_u(u0, u1, y0, y1, z_top, z_bot):
    """Gusset in the UZ plane: full height at u0 (z_bot..z_top), zero at u1 (z_top)."""
    cs = m3.CrossSection([[[u0, z_bot], [u1, z_top], [u0, z_top]]])
    return m3.Manifold.extrude(cs, y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def frame_screws(m, ys, z=10.0, u1=7.0):
    for y in ys:
        m -= ucyl(-1, u1, y, z, M5)
    return m


# --------------------------------------------------------------------------- parts
def rod_holder():
    """Top orientation: z 0..20 against the 2020, clamp block below (z -32 .. -6.5)."""
    m = box(0, 6, -18, 18, -32, 20) + box(0, 44, -11, 11, -32, CLEAR_Z)
    m = frame_screws(m, (-11, 11))
    m -= zcyl(AXIS_U, 0, -33, 0, ROD_D + 0.15)
    m -= box(AXIS_U, 45, -0.75, 0.75, -33, CLEAR_Z + 1)            # clamp slot
    for z in (-25.0, -13.5):
        m -= ycyl(38.5, -12, 12, z, M3)                             # pinch screw
        m -= ycyl(38.5, 6.5, 12, z, 6.2)                            # M3x20 head counterbore (+y side)
        m -= yhex(38.5, -12, -8.6, z, M3_NUT_AF)                    # nut trap (-y side)
    return m


def screw_top_holder():
    m = box(0, 6, -18, 18, -20, 20) + box(0, 30, -15, 15, -20, CLEAR_Z) + zcyl(AXIS_U, 0, -20, CLEAR_Z, 30)
    m = frame_screws(m, (-11, 11))
    m -= zcyl(AXIS_U, 0, -21, -20 + B608_T + 0.2, B608_D + 0.05)   # 608ZZ pocket, open downward
    m -= zcyl(AXIS_U, 0, -20 + B608_T + 0.4, 0, 10.0)               # 0.2 mm sacrificial bridge + screw end clearance
    return m


def gusset_up(u0, u1, y0, y1, z0, h):
    """Gusset standing on a shelf top (z0): full height h at u0, zero at u1."""
    cs = m3.CrossSection([[[u0, z0], [u1, z0], [u0, z0 + h]]])
    return m3.Manifold.extrude(cs, y1 - y0).rotate([90, 0, 0]).translate([0, y1, 0])


def motor_mount():
    """Bottom-local (z = 0 at the top of the bottom 2020, which spans z -20 .. 0): back plate on the 2020's inner
    face, shelf flush with the 2020's underside (z -27 .. -20), motor hangs below the frame, shaft up.
    Gussets stand on the shelf up to z 0, so nothing rises above the 2020."""
    z0, zs = MOTOR_SHELF
    m = box(0, 6, -36, 36, z0, 0) + box(0, 55, -26, 26, z0, zs)
    for y0, y1 in ((22.2, 26.0), (-26.0, -22.2)):
        m += gusset_up(5.9, 50.0, y0, y1, zs - 0.01, -zs)
    m = frame_screws(m, (-31, 31), z=-10.0)
    m -= zcyl(AXIS_U, 0, z0 - 1, zs + 1, NEMA_BOSS + 1.0)
    for du in (-1, 1):
        for dy in (-1, 1):
            m -= zcyl(AXIS_U + du * NEMA_HOLE / 2, dy * NEMA_HOLE / 2, z0 - 1, zs + 1, M3)
    return m


RAIL_W = 20.0                # 2020 bed rail: one per side, along Y under the bed's M4 holes
RAIL_TOP = ARM_RISE          # rail top (bed 24.5 mm above it: 3 mm plate + 10 mm spring + 11.5 mm spacer)
RAIL_Z = (RAIL_TOP - RAIL_W, RAIL_TOP)
BED_HOLE_U = X_INNER - BED_HOLE / 2.0                       # bed screw, inward from the frame: 90 (300) / 55.5 (200)
RAIL_U0 = max(BED_HOLE_U - RAIL_W / 2.0, 50.5)              # rail outer face: 80 (300), 50.5 (200: hole 5 mm from the edge)
RAIL_U1 = RAIL_U0 + RAIL_W
RAIL_L = 2 * (ROD_DY + 15.0)                                # 270 (300) / 239 (200): bed holes 15 mm from each end
YOKE_Y = 70.0 if ROD_DY > 110 else 55.0   # rail pads at y = +-70 (300 build) / +-55 (200 build): clear of the knob under each bed hole
RAIL_BOLT_Y = 7.0            # 2 bolts per pad at y +- 7 (two T-nuts side by side in the bottom slot)
HB_ZB = -63.0                # holder bottom = LM8LUU bottom
HB_ZH = HB_ZB + LM8LUU_L     # -18: tower tops = plate top = rail bottom
HB_PLATE_T = 10.0            # plate under the rail
HB_HOUS_D = LM8LUU_D + 8.0   # 23 mm bearing towers (4 mm wall)
HB_SPINE_W = 22.0           # straight bar, nearly flush with the towers: room for the TR8 flange's M3 nuts
HB_PAD_W = 28.0              # rail pad width along Y
HB_NUT_Z = HB_ZH - HB_PLATE_T         # brass-nut flange face on the plate underside (-28); the nut body pokes 1.5 mm out of the top
HB_PINCH_U = AXIS_U - 14.5   # bearing pinch screw axis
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


def bed_holder():
    """Bed holder v3 (omar's layout), one per side. A flat 10 mm plate (z -28..-18) joins the tops of the two LM8LUU towers
    (z -63..-18) and reaches out to two rail pads at y = +-YOKE_Y; the 2020 rail sits on the plate (its bottom at the tower
    tops) and is held by 2x M5x12 + washer per pad, upward into T-nuts in its bottom slot. Each tower is pinched by one
    M5x12 + nut from the side. The TR8 brass nut hangs under the plate (flange face z -28, no boss, 4x M3x20 upward, nuts on
    top). Printed upside down: the plate is the first layer, the towers grow up from it, every hole is vertical or a
    teardrop."""
    A, R = AXIS_U, ROD_DY
    zb, zh, zp = HB_ZB, HB_ZH, HB_ZH - HB_PLATE_T
    plan = _rect(A - HB_SPINE_W / 2, A + HB_SPINE_W / 2, -R, R)
    for s in (-1, 1):                                                      # (the towers are added as cylinders below)
        y, w = s * YOKE_Y, HB_PAD_W / 2
        plan = plan + _cs([[A - 6, y - w - 8], [RAIL_U0 - 6, y - w], [RAIL_U1 + 2, y - w], [RAIL_U1 + 2, y + w],
                           [RAIL_U0 - 6, y + w], [A - 6, y + w + 8]])
    m = _ext_z(_smooth(plan, 3.0, 12.0), zp, zh)
    zm = (zb + zh) / 2
    for s in (-1, 1):
        y = s * R
        m += zcyl(A, y, zb, zh, HB_HOUS_D)
        ear = _smooth(_rect(A - 19, A, y - 8, y + 8), 2.0, 0)
        side = _smooth(_cs([[A - 19, zm - 9], [A - 4, zm - 24], [A, zb], [A, zh], [A - 4, zm + 24], [A - 19, zm + 9]]), 2.0, 0)
        m += _ext_z(ear, zb, zh) ^ _ext_y(side, y - 9, y + 9)
    for s in (-1, 1):
        y = s * R
        m -= zcyl(A, y, zb - 1, zh + 1, LM8LUU_D + 0.15)                     # LM8LUU bore
        m -= box(A - 25, A, y - 0.75, y + 0.75, zb - 1, zh + 1)              # pinch slot
        m -= _tear_y(HB_PINCH_U, y - 9, y + 9, zm, M5, down=True)            # M5x12 pinch
        m -= _tear_y(HB_PINCH_U, y + 4, y + 9, zm, M5_HEAD, down=True)       # head counterbore (+y)
        m -= m3.Manifold.cylinder(6, M5_NUT_AF / math.sqrt(3), M5_NUT_AF / math.sqrt(3), 6).rotate([0, 0, 30]) \
            .rotate([-90, 0, 0]).translate([HB_PINCH_U, y - 9, zm])           # nut trap (-y), y - 9 .. y - 3
        for dy in (-RAIL_BOLT_Y, RAIL_BOLT_Y):                              # rail: M5x12 + washer up into the bottom slot
            yy = s * YOKE_Y + dy
            m -= zcyl((RAIL_U0 + RAIL_U1) / 2, yy, zp - 1, zh + 1, M5)
            m -= zcyl((RAIL_U0 + RAIL_U1) / 2, yy, zp - 1, zp + 3.0, M5_WASHER)
    m -= zcyl(AXIS_U, 0, HB_NUT_Z - 1, zh + 1, NUT_HOLE_D)                  # TR8 nut body
    for k in range(4):
        a = math.radians(45 + 90 * k)
        u, y = AXIS_U + NUT_PCD / 2 * math.cos(a), NUT_PCD / 2 * math.sin(a)
        m -= zcyl(u, y, HB_NUT_Z - 1, zh + 1, M3)
        m -= zhex(u, y, zh - 2.4, zh + 1, M3_NUT_AF)                         # M3 nut seat on the plate top
    return m


def bed_spacer():
    """11.5 mm spacer between the rail top and each bed spring (Ø14, Ø4.5 bore, 1.5 mm spring seat)."""
    m = zcyl(0, 0, 0, SPACER_H, 14.0) - zcyl(0, 0, -1, SPACER_H + 1, 4.5)
    return m - zcyl(0, 0, SPACER_H - 1.5, SPACER_H + 1, 9.6)


def bed_rail():
    """The 2020 bed rail (cut from your stock, not printed): RAIL_L long, with the 4.5 mm bed-screw hole drilled through
    both walls at each end (the M4 goes down through the bed, a spring, a z_bed_spacer, the rail and into a knob underneath)."""
    m = box(RAIL_U0, RAIL_U1, -RAIL_L / 2, RAIL_L / 2, RAIL_Z[0], RAIL_Z[1])
    for s in (-1, 1):
        m -= zcyl(BED_HOLE_U, s * ROD_DY, RAIL_Z[0] - 1, RAIL_Z[1] + 1, 4.5)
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
    "z_rod_holder": (rod_holder, [0, 0, 0]),             # block down, bore vertical
    "z_screw_top_holder": (screw_top_holder, [0, 0, 0]),  # bearing pocket opens onto the bed
    "z_motor_mount": (motor_mount, [0, 0, 0]),            # Rev 20: shelf on the bed, gussets point up
    "z_bed_holder": (bed_holder, [180, 0, 45]),           # upside down (plate on the bed); 45 deg fits the 256 mm X1C plate
    "z_bed_spacer": (bed_spacer, [0, 0, 0]),
    "frame_foot": (frame_foot, [0, 0, 0]),
}


def world_right(name, m):
    """Installed pose on the right side (X = 210 - u), print-Z for the bed at the nozzle (Z = 0 print height)."""
    mir = m.scale([-1, 1, 1]).translate([X_INNER, Y_BED_CENTER, 0])
    if name in ("z_bed_holder", "z_bed_rail"):
        return mir.translate([0, 0, NOZZLE_Z - BED_ABOVE_ARM - ARM_RISE])
    return mir.translate([0, 0, Z_TOP_UNDERSIDE])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, (fn, rot) in PRINT.items():
        if _variants.name() != "300" and name not in ("z_bed_holder",):
            continue   # every other part prints identically in the 200 variant (stl/z_axis/*.stl)
        t = drop(tm(fn().rotate(rot)))
        assert t.is_watertight and t.is_volume and len(t.split()) == 1, name
        t.export(os.path.join(OUT, name + _variants.suffix() + ".stl"))
        print(f"{name:20s} {t.extents.round(1)} mm  {t.volume / 1000:6.2f} cm3")
    rail = tm(bed_rail())
    assert rail.is_watertight, "bed rail"
    rail.apply_translation(-rail.bounds[0])
    rail.export(os.path.join(OUT, "z_bed_rail" + _variants.suffix() + ".stl"))
    print(f"z_bed_rail (aluminium, do not print) {rail.extents.round(1)} mm")
    z_bot_top = Z_TOP_UNDERSIDE - H_FRAME
    holder_at_z0 = NOZZLE_Z - BED_ABOVE_ARM - ARM_RISE              # bed holder z = 0 with the bed at the nozzle
    nut_head = 3.0                                                  # M3x20 SHCS heads below the brass flange (inserted upward)
    holder_lowest = max(z_bot_top + COUPLER_TOP + 1.0 + NUT_FLANGE + nut_head - HB_NUT_Z,   # M3 heads 1 mm over the coupler
                        z_bot_top - 26.5 + 1.0 - HB_ZB)                                   # towers 1 mm over the bottom rod clamp blocks
    rod_l = H_FRAME - 6.5 + 52.0          # top clamp block top (z -6.5 under the top 2020) .. bottom block bottom (z -52)
    screw_l = (H_FRAME - 14.0) - (COUPLER_TOP - 12.0)   # 6 mm into the top 608 .. 12 mm into the coupler
    motor_bottom = MOTOR_SHELF[0] - NEMA_L
    print(f"Z travel (bed top at the nozzle -> lowest): {holder_at_z0 - holder_lowest:.1f} mm "
          f"(uprights {UPRIGHT_L:.0f} full height; rods {rod_l:.0f}, lead screw ~{screw_l:.0f}; "
          f"motor bottom {-motor_bottom - 20:.0f} below the frame, feet {FOOT_H:.0f})")
