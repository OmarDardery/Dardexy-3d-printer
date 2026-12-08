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
  z_bed_holder      x1  2x LM8LUU (pinch-clamped, 2x M3x20 + nut each) + TR8x8 brass nut (4x M3x16 upward, nuts on top)
  z_bed_arm         x2  bolts to the holder beside each bearing (2x M5x20 + nut), carries one bed corner:
                        M4x40 down through the bed, spring, knob under the arm (no bed frame)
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
ARM_RISE = 13.5        # bed-arm pad above the holder's z = 0 (Rev 20.4: fixed Rev 19.1 sign error; +1.5 mm above Rev 19's 12.0 so top clearance stays 3.15 mm)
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
BED_ABOVE_ARM = 13.0   # bed top above the bed-arm pad: 3 mm plate + 10 mm compressed spring (worst case)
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
    m -= zcyl(AXIS_U, 0, -21, -20 + B608_T + 0.2, B608_D + 0.1)   # 608ZZ pocket, open downward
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


ARM_BLOCK_U = (41.0, 55.0)   # arm mount block on the bed holder, beside each bearing
ARM_Y = 7.0                  # bed arm half-thickness (14 mm, printed lying on its side)
M5_NUT_AF, M5_NUT_T = 8.1, 4.2
ARM_BOLT_Z = (-56.0, -42.0)  # 2x M5x20 arm -> holder (stacked, nuts in side slots)


def bed_holder():
    """z = 0 is ARM_RISE under the top of the bed arms' pads (the bed sits BED_ABOVE_ARM above the pads on springs).
    Bed arms (bed_arm) bolt to the block beside each bearing."""
    zb, zh = -63.0, -63.0 + LM8LUU_L     # bottom, housing top (-18)
    yh = ROD_DY + LM8LUU_D / 2 + 4.0     # spine half-length (housing ends)
    ua, ub = ARM_BLOCK_U
    m = box(19.0, 46.0, -yh, yh, zb, zb + 6)                               # spine housing-to-housing (print face)
    m += box(15.0, 45.0, -16, 16, zb, zb + 6)                              # nut tab
    m += box(40.0, 46.0, -yh, yh, zb, -35)                                 # stiffening rib
    for s in (-1, 1):
        y = s * ROD_DY
        m += zcyl(AXIS_U, y, zb, zh, LM8LUU_D + 8)                          # bearing housing
        m += box(13.5, AXIS_U, y - 7, y + 7, zb, zh)                        # pinch ears
        m += box(AXIS_U, ub, y - 14, y + 14, zb, -35)                       # arm mount block
    for s in (-1, 1):
        y = s * ROD_DY
        m -= zcyl(AXIS_U, y, zb - 1, zh + 1, LM8LUU_D + 0.15)
        m -= box(12.5, AXIS_U, y - 0.75, y + 0.75, zb - 1, zh + 1)          # pinch slot
        for z in (zb + 12, zh - 12):
            m -= ycyl(18.0, y - 8, y + 8, z, M3)
            m -= yhex(18.0, y - 8, y - 4.6, z, M3_NUT_AF)
        for z in ARM_BOLT_Z:                                                # M5x20 from the arm, nut in a side slot
            m -= ucyl(ua - 0.5, ub + 1, y, z, M5)
            m -= box(46.0, 46.0 + M5_NUT_T, y - 15, y + M5_NUT_AF / 2, z - M5_NUT_AF / 2, z + M5_NUT_AF / 2)
    m -= zcyl(AXIS_U, 0, zb - 1, zb + 7, NUT_HOLE_D)                       # TR8 nut body
    for k in range(4):
        a = math.radians(45 + 90 * k)
        m -= zcyl(AXIS_U + NUT_PCD / 2 * math.cos(a), NUT_PCD / 2 * math.sin(a), zb - 1, zb + 7, M3)
    return m


def bed_arm():
    """Carries one bed corner: bolts flat against the holder's block (u = 55), M4 bed screw at u = BED_HOLE_U.
    Profile in (u, z), 14 mm thick; clears standard Ø40-60 mm bed knobs flush under the 10 mm pad and prints flat
    with 0 mm² supports via a 45-deg counterbore roof.
    Rev 20.6: X_INNER 220 -> 210 puts the bed screw at u = 90, so the upper neck steps inward (u 48..57) above the
    bolt block to keep 33 mm between the neck and the screw (clears Ø60 mm knobs) without touching the rod holder."""
    u_hole = X_INNER - BED_HOLE / 2                                       # 90
    r = ARM_RISE
    u0, u_root, pad_t = ARM_BLOCK_U[1], 68.0, 10.0
    if _V is _variants.VARIANTS["200"]:
        # 200 variant: the bed screw lands at u = 55.5, right over the bolt block, so the pad cantilevers outward
        # (toward the frame) from a neck that stands at u 66..78. Knob / wing nut under the pad: max Ø20 mm
        # (10.5 mm from the screw to the neck), low-profile knobs only.
        u_root, u_neck0, u_neck1, u_pad0 = 70.0, 66.0, 78.0, u_hole - 7.0
        pts = [[u0, -63.0], [u_neck1, -63.0], [u_neck1, r], [u_pad0, r], [u_pad0, r - pad_t], [u_neck0, r - pad_t],
               [u_neck0, -34.0], [u0, -34.0]]
    else:
        pts = [[u0, -63.0], [u_root, -63.0], [u_root, -34.0], [57.0, -23.0], [57.0, r - pad_t - 2.0],
               [59.0, r - pad_t], [u_hole + 12, r - pad_t], [u_hole + 12, r], [48.0, r], [48.0, -27.0], [u0, -34.0]]
    m = m3.Manifold.extrude(m3.CrossSection([pts]), 2 * ARM_Y).rotate([90, 0, 0]).translate([0, ARM_Y, 0])
    for z in ARM_BOLT_Z:
        m -= ucyl(u0 - 1, u0 + 8.5, 0, z, M5)
        cb = ucyl(u0 + 7.5, u_root + 2.0, 0, z, 9.5)                     # 7.5 mm flange -> M5x20 tip at u=42.5 (2.0 mm clear)
        m -= m3.Manifold.batch_hull([cb, box(u0 + 7.5, u_root + 2.0, 5.5, 5.6, z - 1.2, z + 1.2)])  # 45-deg roof (+y -> +z print)
    m -= zcyl(u_hole, 0, r - pad_t - 1, r + 1, 3.6 if BED_HOLE < 220 else 4.5)   # M3 (200 mm bed, Ø3.2 holes) / M4 bed screw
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
    "z_bed_holder": (bed_holder, [0, 0, 42]),             # spine down; 42 deg so it fits the X1C plate
    "z_bed_arm": (bed_arm, [90, 0, 0]),                   # lying on its side
    "frame_foot": (frame_foot, [0, 0, 0]),
}


def world_right(name, m):
    """Installed pose on the right side (X = 210 - u), print-Z for the bed at the nozzle (Z = 0 print height)."""
    mir = m.scale([-1, 1, 1]).translate([X_INNER, Y_BED_CENTER, 0])
    if name in ("z_bed_holder", "z_bed_arm"):
        return mir.translate([0, 0, NOZZLE_Z - BED_ABOVE_ARM - ARM_RISE])
    return mir.translate([0, 0, Z_TOP_UNDERSIDE])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, (fn, rot) in PRINT.items():
        if _variants.name() != "300" and name not in ("z_bed_holder", "z_bed_arm"):
            continue   # every other part prints identically in the 200 variant (stl/z_axis/*.stl)
        t = drop(tm(fn().rotate(rot)))
        assert t.is_watertight and t.is_volume and len(t.split()) == 1, name
        t.export(os.path.join(OUT, name + _variants.suffix() + ".stl"))
        print(f"{name:20s} {t.extents.round(1)} mm  {t.volume / 1000:6.2f} cm3")
    z_bot_top = Z_TOP_UNDERSIDE - H_FRAME
    holder_at_z0 = NOZZLE_Z - BED_ABOVE_ARM - ARM_RISE              # bed holder z = 0 with the bed at the nozzle
    nut_head = 3.0                                                  # M3x16 SHCS heads below the brass flange (inserted upward)
    holder_lowest = z_bot_top + COUPLER_TOP + 1.0 + NUT_FLANGE + nut_head + 63.0   # screw heads 1 mm over the coupler; tab at z -63
    rod_l = H_FRAME - 6.5 + 52.0          # top clamp block top (z -6.5 under the top 2020) .. bottom block bottom (z -52)
    screw_l = (H_FRAME - 14.0) - (COUPLER_TOP - 12.0)   # 6 mm into the top 608 .. 12 mm into the coupler
    motor_bottom = MOTOR_SHELF[0] - NEMA_L
    print(f"Z travel (bed top at the nozzle -> lowest): {holder_at_z0 - holder_lowest:.1f} mm "
          f"(uprights {UPRIGHT_L:.0f} full height; rods {rod_l:.0f}, lead screw ~{screw_l:.0f}; "
          f"motor bottom {-motor_bottom - 20:.0f} below the frame, feet {FOOT_H:.0f})")
