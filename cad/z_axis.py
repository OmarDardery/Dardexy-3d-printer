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
  z_bed_holder      x1  2x LM8LUU (pinch-clamped, 2x M3x20 + nut each) + TR8x8 brass nut (4x M3x16 upward, nuts on top);
                        spine + two U-yokes at y = +-70 that clamp the bed rail on both faces (4x M5x12 + T-nut each)
  z_bed_rail        x1  2020 aluminium, 270 mm (200 build: 239), along Y under the bed's M4 holes (not printed);
                        drill 2x 4.5 mm through both walls at the bed holes: M4x40 down through the bed, spring, rail,
                        knob under the rail (no arms)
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


def tear_u(u0, u1, y, z, d):
    """Teardrop hole along U (apex up, 45-deg roof): prints without supports."""
    rr = d / 2.0
    k = rr * math.sqrt(2) / 2.0
    cs = m3.CrossSection([[[-k, -k], [-k, k], [-rr * math.sqrt(2), 0.0]]])   # (px, py) = (-z, y): apex at px = -r*sqrt2 -> z up
    return ucyl(u0, u1, y, z, d) + m3.Manifold.extrude(cs, u1 - u0).rotate([0, 90, 0]).translate([u0, y, z])


def tear_y(u, y0, y1, z, d):
    """Teardrop hole along Y (apex up): prints without supports."""
    rr = d / 2.0
    k = rr * math.sqrt(2) / 2.0
    cs = m3.CrossSection([[[-k, -k], [k, -k], [0.0, -rr * math.sqrt(2)]]])    # (px, py) = (u, -z): apex at py = -r*sqrt2 -> z up
    return ycyl(u, y0, y1, z, d) + m3.Manifold.extrude(cs, y1 - y0).rotate([-90, 0, 0]).translate([u, y0, z])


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


RAIL_W = 20.0                # 2020 bed rail: one per side, along Y under the bed's M4 holes
RAIL_TOP = ARM_RISE          # rail top = the old arm pad top (bed 13 mm above it: 3 mm plate + 10 mm spring)
RAIL_Z = (RAIL_TOP - RAIL_W, RAIL_TOP)
BED_HOLE_U = X_INNER - BED_HOLE / 2.0                       # bed screw, inward from the frame: 90 (300) / 55.5 (200)
RAIL_U0 = max(BED_HOLE_U - RAIL_W / 2.0, 50.5)              # rail outer face: 80 (300), 50.5 (200: hole 5 mm from the edge)
RAIL_U1 = RAIL_U0 + RAIL_W
RAIL_L = 2 * (ROD_DY + 15.0)                                # 270 (300) / 239 (200): bed holes 15 mm from each end
YOKE_Y = 70.0                # the rail is held at y = +-70 (140 mm apart); bed holes at +-ROD_DY overhang 50 mm (300 build)
YOKE_HW = 13.0               # yoke half width along the rail (washer + head clear of the edges)
WALL_T = 8.0                 # yoke walls on the rail's outer and inner faces: 2x M5x12 + M5 washer + T-nut through each (3 mm recess, 5 mm left)
GAP = 0.25                   # clearance per side between the rail and the yoke walls (rail 20.0 to 20.3 mm)
WALL_TOP = 17.5              # wall height above the rail bottom (top at z 11): leaves 2.3 mm above the washer recess (z 3.5 + 5.2)
WASHER_D = 10.4              # recess for an M5 washer (10 mm, 0.9 mm thick) under the head
SLOT_CABLE = (24.0, 27.0)    # cable-tie slots through the spine slab at y = +-40 (u range)
RAIL_BOLT_Y = 7.0            # bolts at yoke y +- 7 (14 mm apart: two spring T-nuts side by side), z = rail mid height


def bed_holder():
    """z = 0 is ARM_RISE under the rail top (the bed sits BED_ABOVE_ARM above the rail top on springs).
    Solid, chunky part: a 12 mm spine slab with a full-width rib, a filled tower around each LM8LUU housing, a
    solid stem + base block for each of the two yokes at y = +-YOKE_Y, and 8 mm yoke walls that clamp the 2020 bed
    rail on both faces (2x M5x12 + M5 washer + T-nut through each wall into the rail's side slots; the walls leave
    GAP per side so the rail drops in). The rail sits on the solid block (z = rail bottom). Only the nut tab is kept
    6 mm thick (a shallow pocket on top) so the brass nut's M3x16 screws keep their length. Nothing rises above the
    housing tops (z -18) at u < 46, so the top clearance to the rod clamps is unchanged; the yokes stay clear of the
    bed screws (y = +-ROD_DY). The 5.4 mm horizontal M5 holes are teardrops (no supports); two cable-tie slots through
    the slab at y = +-40."""
    zb, zh = -63.0, -63.0 + LM8LUU_L     # bottom, housing top (-18)
    yh = ROD_DY + LM8LUU_D / 2 + 4.0     # spine half-length (housing ends)
    m = box(20.0, 46.0, -yh, yh, zb, zb + 12)                              # spine slab housing-to-housing (print face)
    m += box(15.0, 45.0, -16, 16, zb, zb + 6)                              # nut tab
    m += box(34.0, 46.0, -yh, yh, zb, -40)                                 # full rib (stays below the housing top, z -18)
    for s in (-1, 1):
        y = s * ROD_DY
        m += zcyl(AXIS_U, y, zb, zh, LM8LUU_D + 8)                          # bearing housing
        m += box(13.5, AXIS_U, y - 7, y + 7, zb, zh)                        # pinch ears
        m += box(AXIS_U, 46.0, y - 14, y + 14, zb, zh)                      # solid tower: housing filled out to the spine
    ro0, ri1 = RAIL_U0 - GAP, RAIL_U1 + GAP                                # inner faces of the two walls
    wo0, wi1 = ro0 - WALL_T, ri1 + WALL_T                                  # outer faces
    zt = RAIL_Z[0] + WALL_TOP
    for s in (-1, 1):
        yc = s * YOKE_Y
        m += box(min(45.0, wo0), wo0 + 0.01, yc - YOKE_HW, yc + YOKE_HW, zb, -35.0)   # solid stem from the spine to the yoke
        m += box(wo0, wi1, yc - YOKE_HW, yc + YOKE_HW, zb, RAIL_Z[0])       # solid base block: the rail sits on it
        m += box(wo0, ro0, yc - YOKE_HW, yc + YOKE_HW, RAIL_Z[0], zt)       # outer wall
        m += box(ri1, wi1, yc - YOKE_HW, yc + YOKE_HW, RAIL_Z[0], zt)       # inner wall
    m -= box(18.0, 44.0, -16, 16, zb + 6, zb + 13.0 + 40)                  # nut pocket: brass nut body + screw clearance
    for s in (-1, 1):
        y = s * ROD_DY
        m -= zcyl(AXIS_U, y, zb - 1, zh + 1, LM8LUU_D + 0.15)
        m -= box(12.5, AXIS_U, y - 0.75, y + 0.75, zb - 1, zh + 1)          # pinch slot
        for z in (zb + 12, zh - 12):
            m -= ycyl(18.0, y - 8, y + 8, z, M3)
            m -= yhex(18.0, y - 8, y - 4.6, z, M3_NUT_AF)
    zr = RAIL_TOP - RAIL_W / 2
    for s in (-1, 1):
        for dy in (-RAIL_BOLT_Y, RAIL_BOLT_Y):
            y = s * YOKE_Y + dy
            m -= tear_u(wo0 - 1, ro0 + 1, y, zr, M5)                        # outer wall: head + washer recess on the frame side
            m -= ucyl(wo0 - 1, wo0 + 3.0, y, zr, WASHER_D)         # round: only 3 mm deep, a teardrop apex would reach the wall top
            m -= tear_u(ri1 - 1, wi1 + 1, y, zr, M5)                        # inner wall: head + washer recess on the inboard side
            m -= ucyl(wi1 - 3.0, wi1 + 1, y, zr, WASHER_D)
    for s in (-1, 1):                                                       # cable-tie slots (3 x 8 mm, through the slab)
        m -= box(SLOT_CABLE[0], SLOT_CABLE[1], s * 40.0 - 4.0, s * 40.0 + 4.0, zb - 1, zb + 13)
    m -= zcyl(AXIS_U, 0, zb - 1, zb + 7, NUT_HOLE_D)                       # TR8 nut body
    for k in range(4):
        a = math.radians(45 + 90 * k)
        m -= zcyl(AXIS_U + NUT_PCD / 2 * math.cos(a), NUT_PCD / 2 * math.sin(a), zb - 1, zb + 7, M3)
    return m


def rail_drill_jig():
    """Printed drill template for the bed rail: slide it over the rail (pocket 20.5 mm wide, 6 mm deep, rail pushed
    against the end stop) and drill the two bed-screw holes through the 4.6 mm guide holes. Printed plate-down, lips up.
    In use it sits upside down on the rail top, so the guides land at u = BED_HOLE_U and y = +-ROD_DY from the rail
    centre (15 mm from each end of the 270 mm rail; 200 build 239 mm)."""
    lip, plate, depth = 3.0, 6.0, 6.0
    u0, u1 = RAIL_U0 - GAP - lip, RAIL_U1 + GAP + lip
    y0, y1 = -RAIL_L / 2 - lip, RAIL_L / 2
    m = box(u0, u1, y0, y1, 0.0, plate)
    m += box(u0, RAIL_U0 - GAP, y0, y1, plate, plate + depth)               # side lips
    m += box(RAIL_U1 + GAP, u1, y0, y1, plate, plate + depth)
    m += box(u0, u1, y0, y0 + lip, plate, plate + depth)                    # end stop
    for s in (-1, 1):
        m -= zcyl(BED_HOLE_U, s * ROD_DY, -1, plate + 1, 4.6)               # drill guides
    return m


def bed_rail():
    """The 2020 bed rail (cut from your stock, not printed): RAIL_L long, with the 4.5 mm bed-screw hole drilled through
    both walls at each end (the M4 goes down through the bed, a spring, the rail and into a knob underneath)."""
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
    "z_bed_holder": (bed_holder, [0, 0, 45]),             # spine down; 45 deg: 212.5 x 212.5 mm footprint on the X1C plate
    "z_rail_drill_jig": (rail_drill_jig, [0, 0, 0]),      # plate down, lips up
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
        if _variants.name() != "300" and name not in ("z_bed_holder", "z_rail_drill_jig"):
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
    nut_head = 3.0                                                  # M3x16 SHCS heads below the brass flange (inserted upward)
    holder_lowest = z_bot_top + COUPLER_TOP + 1.0 + NUT_FLANGE + nut_head + 63.0   # screw heads 1 mm over the coupler; tab at z -63
    rod_l = H_FRAME - 6.5 + 52.0          # top clamp block top (z -6.5 under the top 2020) .. bottom block bottom (z -52)
    screw_l = (H_FRAME - 14.0) - (COUPLER_TOP - 12.0)   # 6 mm into the top 608 .. 12 mm into the coupler
    motor_bottom = MOTOR_SHELF[0] - NEMA_L
    print(f"Z travel (bed top at the nozzle -> lowest): {holder_at_z0 - holder_lowest:.1f} mm "
          f"(uprights {UPRIGHT_L:.0f} full height; rods {rod_l:.0f}, lead screw ~{screw_l:.0f}; "
          f"motor bottom {-motor_bottom - 20:.0f} below the frame, feet {FOOT_H:.0f})")
