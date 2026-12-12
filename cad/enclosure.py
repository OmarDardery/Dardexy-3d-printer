"""Enclosure for the HyperCube 300 V2 + Mercury One.1: 3 mm acrylic skin, full-height hinged front door,
lift-off lid, open bottom (the Z motors hang below the bottom 2020s).

World coordinates = the gantry model (README): frame 460 x 440 outer (Rev 20.6: 420 mm X / 400 mm Y internal, 400 mm
full-height uprights), 2020 tops at Z = -19.85, bottom at Z = -439.85 (300) / -359.85 (200). Measured protrusions of the Mercury parts (cad/mercury_simulate.py loaders):
  X-joints reach X = +-233.5 (Z -6.8..26.9)          -> side panels' inner faces at X = +-239 (5.5 mm clear)
  rear stepper mounts reach Y = 252 (Z up to 25.6),
  XY motors sit on top, turned 33.2 deg (Y ~201..255, Z 25.65..~74) -> rear panel inner face at Y = 256 (~1.2 mm clear)
  front tension plates reach Y = -224 (Z -71.6..-9.6) -> door's inner face at Y = -234 (10 mm clear)
  V6 top at Z = 45 (+ PC4 collet), motors ~74        -> lid underside at Z = +130.15 (150 mm above the frame)

Outer size: 484 (X) x 496 (Y) x 573 (Z, incl. lid) mm; 65 mm feet below (Z motors hang under the frame).

Printed parts (PETG):
  enc_gusset_side    x8   9 mm corner gusset at every side-face frame joint (stiffens the frame + holds the
                          panel). 4x M5x8 + T-nut (2 in the vertical, 2 in the rail), 2x M3x10 button + nut
  enc_gusset_rear    x4   36 mm version for the rear joints (base plate + posts + rib). 4x M5x10 + T-nut, 2x M3x10 button + nut
  enc_gusset_front   x2   5.5 mm, bottom front joints (no panel; the top front joints carry the tension plates). 4x M5x10 + T-nut
  enc_standoff_side  x8   9 mm: middle of the verticals + rail centres -> side panel. 1x M5x8 + T-nut, 2x M3x10 + nut
  enc_standoff_rear  x4   36 mm: same on the rear. 1x M5x10 + T-nut, 2x M3x10 + nut
  enc_corner_bracket x4   joins side + rear panels above the frame (rear corners). 2x M3x10 + nut
  enc_lid_corner     x4   under the lid, drops inside the walls (front ones are the door stop). 1x M3x16 + nut
  enc_hinge_side     x3   leaf on the left side panel (2 knuckles). 2x M3x10 + nut; pin M3x50 + nut
  enc_hinge_door     x3   leaf on the door (middle knuckle). 2x M3x10 + nut
  enc_magnet_catch   x2   front-right vertical, 10x3 magnet; 1x M5x8 + T-nut. Door side: M3x8 + steel M5 washer + nut
  enc_handle         x2   door + lid. 2x M3x12 from inside into captive nuts
  enc_pc4_grommet    x1   rear panel, PTFE/PC4 tube pass-through. 2x M3x10 + nut
  enc_cable_grommet  x1   rear panel, cable slot. 2x M3x10 + nut

Panels (dxf/enclosure/*.dxf, 3 mm clear acrylic, all holes cut by the laser shop):
  side_left / side_right 496 x 570, rear 478 x 570, door 477 x 568, lid 484 x 496.
"""
import os
import manifold3d as m3
import numpy as np
import sys
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import variants as _variants

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "stl", "enclosure")
DXF_OUT = os.path.join(ROOT, "dxf", "enclosure" + _variants.suffix())
SEG = 64

# ---- frame & skin (world mm)
PT = 3.0
FX = 230.0 - _variants.active()["dx"] / 2.0                             # half the frame's outer X (Rev 20.6: 460 mm outer X)
FY = 220.0 - _variants.active()["dy"] / 2.0                             # half the frame's outer Y (Rev 20.1: 400 mm Y members + corner joints)
Z_FTOP = -19.85
Z_FBOT = -39.85 - _variants.active()["upright_mm"]   # full-height uprights (400 / 320 mm) run to the underside of the bottom 2020
X_IN, X_OUT = FX + 9.0, FX + 12.0      # 239.0, 242.0
Y_DOOR_IN, Y_DOOR_OUT = -FY - 14.0, -FY - 17.0
Y_REAR_IN, Y_REAR_OUT = FY + 36.0, FY + 39.0
Z_LID = 130.15                         # lid underside = top of side/rear panels
DOOR_GAP = 0.5
# fixing positions
Z_VERT = (-240.0,)                     # plain standoffs: middle of the corner verticals
GUSSET_L = 75.0                        # corner gusset arm length (from the frame corner)
GUSSET_M5 = (-32.0, -62.0)             # M5 positions along each arm (slot centre at -10 across)
GUSSET_M3 = ((-29.0, -50.0), (-50.0, -29.0))   # panel screws, in the open window behind the gusset
Z_RAIL = (-29.85, Z_FBOT + 10.0)             # standoffs on top/bottom rails (centre of the panel)
Y_VERT_SIDE = (-FY + 10.0, FY - 10.0)          # vertical slot centres seen from the side
X_VERT_REAR = (-(FX - 10.0), FX - 10.0)        # vertical slot centres seen from the rear
Z_BRACKET = (84.5, 107.0)              # above 48 mm NEMA17 top (73.65) and below lid_corner (118.15)
Z_HINGE = (-310.0, -125.0, 60.0)       # hinge centres
HINGE_H = 42.0
PIVOT = (-(X_OUT + 4.0), Y_DOOR_IN - 7.0)      # left hinge axis (X, Y)
Z_CATCH = (-110.0, -330.0)             # catch centres; magnet 10 mm above centre
Z_HANDLE = -180.0                      # keeps upper door handle screw (Z -136) below upper magnet catch (-130..-90)
# ---- hardware
M3, M5 = 3.4, 5.4
M3_AF, M3_NT = 5.6, 2.6
M5_HEAD = 9.6
MAG_D, MAG_T = 10.3, 3.2
STANDOFF_W, STANDOFF_L = 20.0, 36.0
M3_PITCH = 12.0                        # standoff panel screws at +-12 along the extrusion


def box(x0, x1, y0, y1, z0, z1):
    return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def zcyl(x, y, z0, z1, d, seg=SEG):
    return m3.Manifold.cylinder(z1 - z0, d / 2, d / 2, seg).translate([x, y, z0])


def xcyl(x0, x1, y, z, d):
    return m3.Manifold.cylinder(x1 - x0, d / 2, d / 2, SEG).rotate([0, 90, 0]).translate([x0, y, z])


def ycyl(x, y0, y1, z, d):
    return m3.Manifold.cylinder(y1 - y0, d / 2, d / 2, SEG).rotate([-90, 0, 0]).translate([x, y0, z])


def zhex(x, y, z0, z1, af):
    return m3.Manifold.cylinder(z1 - z0, af / 3 ** 0.5, af / 3 ** 0.5, 6).translate([x, y, z0])


def xhex(x0, x1, y, z, af):
    return m3.Manifold.cylinder(x1 - x0, af / 3 ** 0.5, af / 3 ** 0.5, 6).rotate([0, 90, 0]).translate([x0, y, z])


def yhex(x, y0, y1, z, af):
    return m3.Manifold.cylinder(y1 - y0, af / 3 ** 0.5, af / 3 ** 0.5, 6).rotate([0, 0, 30]).rotate([-90, 0, 0]).translate([x, y0, z])


# ---------------------------------------------------------------- printed parts (local coords)
def standoff(length):
    """z = 0 on the 2020 face, z = length on the panel's inner face. y along the extrusion."""
    w, l = STANDOFF_W / 2, STANDOFF_L / 2
    m = box(-w, w, -l, l, 0, length)
    m += box(-3.0, 3.0, -l + 4, l - 4, -1.6, 0)                       # slot key (centres it on the slot)
    head_z = 3.6 if length < 12 else 5.0
    m -= zcyl(0, 0, -2, head_z - 0.2, M5)                              # 0.2 mm sacrificial bridge diaphragm
    m -= zcyl(0, 0, head_z, length + 1, M5_HEAD)                       # M5 head pocket, open to the panel side
    for y in (-M3_PITCH, M3_PITCH):
        m -= zcyl(0, y, length - 9 if length > 10 else 0.5, length + 1, M3)
        zn = length - 5.0
        m -= box(-3.3, w + 1, y - M3_AF / 2, y + M3_AF / 2, zn - M3_NT / 2, zn + M3_NT / 2)   # side nut slot
    return m


def standoff_side():
    return standoff(X_IN - FX)           # 9 mm


def standoff_rear():
    return standoff(Y_REAR_IN - FY)      # 36 mm


def ccw(pts):
    a = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]))
    return pts if a > 0 else pts[::-1]


def frame_gusset(depth, panel=True):
    """Corner gusset on the OUTER face of a 2020 frame joint. Local: frame corner at (0, 0), the vertical
    occupies a in [-20, 0] (running along -b), the rail b in [-20, 0] (running along -a); z = 0 on the frame
    face, z = depth toward the panel. 4x M5 (2 per arm) tie vertical and rail together; with a panel, 2x M3
    through the gusset web (side: hex pockets from inside the frame; rear: side-entry nut slots near the panel)."""
    L, e = GUSSET_L, -1.5
    hull = m3.CrossSection([ccw([[e, e], [e, -L], [-20, -L], [-L, -20], [-L, e]])])
    t_base = depth if depth <= 12 else 6.0
    m = m3.Manifold.extrude(hull, t_base)
    if depth > 12:                                                     # tall: base + posts + diagonal rib
        for a_, b_ in GUSSET_M3:
            m += zcyl(a_, b_, 0, depth, 12.0)
        (a0, b0), (a1, b1) = GUSSET_M3
        n = np.array([b0 - b1, a1 - a0]); n = n / np.linalg.norm(n) * 2.5
        rib = [[a0 + n[0], b0 + n[1]], [a1 + n[0], b1 + n[1]], [a1 - n[0], b1 - n[1]], [a0 - n[0], b0 - n[1]]]
        m += m3.Manifold.extrude(m3.CrossSection([ccw(rib)]), depth)
        for a_, b_ in ((-10.0, -L + 6), (-L + 6, -10.0)):                # end posts on the arms
            m += zcyl(a_, b_, 0, depth, 10.0)
    for k in GUSSET_M5:
        for a_, b_ in ((-10.0, k), (k, -10.0)):
            m -= zcyl(a_, b_, -1, depth + 1, M5)
            if panel:
                m -= zcyl(a_, b_, 3.6 if depth <= 12 else t_base, depth + 1, M5_HEAD)
    if panel:
        for a_, b_ in GUSSET_M3:
            if depth > 12:
                m -= zcyl(a_, b_, depth - 9.0, depth + 1, M3)
                zn = depth - 5.0
                m -= box(-3.3, 8.0, -M3_AF / 2, M3_AF / 2, zn - M3_NT / 2, zn + M3_NT / 2).rotate([0, 0, -135]).translate([a_, b_, 0])
            else:
                m -= zcyl(a_, b_, 5.5, depth + 1, M3)                 # 0.2 mm sacrificial bridge over hex pocket
                m -= zhex(a_, b_, -1, 5.3, M3_AF)
    return m


def gusset_side():
    return frame_gusset(X_IN - FX)


def gusset_rear():
    return frame_gusset(Y_REAR_IN - FY)


def gusset_front():
    return frame_gusset(5.5, panel=False)


def _gusset_frame(origin, ea, eb, ez):
    M = np.column_stack([ea, eb, ez, origin]).astype(float)
    return M


def place_gusset(m, origin, ea, eb, ez):
    t = tm(m)
    T4 = np.eye(4); T4[:3, :] = _gusset_frame(origin, ea, eb, ez)
    t.apply_transform(T4)                 # trimesh fixes the winding for mirrored frames
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32), tri_verts=np.asarray(t.faces, np.uint32)))


def gusset_sites():
    """(kind, origin, ea, eb, ez) for every frame-corner gusset."""
    out = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for top in (True, False):
                zc, ebz = (Z_FTOP, 1.0) if top else (Z_FBOT, -1.0)
                out.append(("side", (sx * FX, sy * FY, zc), (0, sy, 0), (0, 0, ebz), (sx, 0, 0)))
        for top in (True, False):
            zc, ebz = (Z_FTOP, 1.0) if top else (Z_FBOT, -1.0)
            out.append(("rear", (sx * FX, FY, zc), (sx, 0, 0), (0, 0, ebz), (0, 1, 0)))
        out.append(("front", (sx * FX, -FY, Z_FBOT), (sx, 0, 0), (0, 0, -1.0), (0, -1, 0)))
    return out


def corner_bracket():
    """Inside corner, legs along +x (against panel A) and +y (against panel B), z up. 5 thick, 26 long, 18 tall."""
    t, L, H = 5.0, 26.0, 18.0
    m = box(0, L, 0, t, 0, H) + box(0, t, 0, L, 0, H)
    m += m3.Manifold.extrude(m3.CrossSection([[[t, t], [t + 10, t], [t, t + 10]]]), H)   # fillet
    for a in (0, 1):
        hole = ycyl(L - 9, -1, t + 1, H / 2, M3) + yhex(L - 9, t - M3_NT, t + 1, H / 2, M3_AF)
        m -= hole if a == 0 else hole.mirror([1, -1, 0])
    return m


def lid_corner():
    """Block under the lid: z = 0 at the lid underside, hangs down 12. Outer faces at x = 0 and y = 0."""
    s, h = 24.0, 12.0
    m = box(-s, 0, -s, 0, -h, 0)
    m -= box(-3, 1, -s - 1, 1, -h - 1, -h + 2.5) ^ m3.Manifold.cube([10, 40, 10]).rotate([0, -45, 0]).translate([-3.0, -s - 2, -h - 7.0])
    m -= box(-s - 1, 1, -3, 1, -h - 1, -h + 2.5) ^ m3.Manifold.cube([40, 10, 10]).rotate([45, 0, 0]).translate([-s - 2, -3.0, -h - 7.0])
    m -= zcyl(-s / 2, -s / 2, -h - 1, 1, M3)
    m -= zhex(-s / 2, -s / 2, -h - 1, -h + M3_NT, M3_AF)
    return m


def _knuckles_chamf(zs, r, bed_axis):
    """Knuckle cylinder clipped 45 deg on the bed-facing outer quadrant so it prints with 0 mm2 support."""
    s = 2.0 * r
    m = None
    for z0, z1 in zs:
        c = zcyl(0, 0, z0, z1, s)
        cut = m3.Manifold.cube([2.0 * s, 2.0 * s, z1 - z0 + 2.0]).translate([r / np.sqrt(2.0), -s, z0 - 1.0])
        cut = cut.rotate([0, 0, -45.0 if bed_axis == "x" else 135.0])
        c = c - cut
        m = c if m is None else m + c
    return m


R_KN = 4.0
KN_SIDE = ((0.0, 13.8), (28.2, HINGE_H))
KN_DOOR = ((14.2, 27.8),)


def hinge_side():
    """Local: pivot at (0,0), hinge centre height at z = 21. Side panel's outer face is x = +4 (rel. to pivot),
    leaf on x 1..4, running +y. (World: x_rel = X - PIVOT_X, y_rel = Y - PIVOT_Y; left side.)"""
    m = _knuckles_chamf(KN_SIDE, R_KN, "x")
    m += box(1.0, 4.0, 4.5, 36.0, 0, HINGE_H)                              # leaf
    m += box(0.0, 4.0, -0.05, 4.55, KN_SIDE[0][0], KN_SIDE[0][1]) + box(0.0, 4.0, -0.05, 4.55, KN_SIDE[1][0], KN_SIDE[1][1])
    m -= zcyl(0, 0, KN_DOOR[0][0] - 0.4, KN_DOOR[0][1] + 0.4, 2 * R_KN + 1.0)
    m -= zcyl(0, 0, -1, HINGE_H + 1, M3)
    for y in _hinge_side_holes_rel():
        m -= xcyl(0, 5, y, HINGE_H / 2, M3)
    return m.simplify(1e-3)


def hinge_door():
    """Door's outer face is y = +4 (rel. to pivot), leaf on y 1..4, running +x."""
    m = _knuckles_chamf(KN_DOOR, R_KN, "y")
    m += box(4.5, 38.0, 1.0, 4.0, 0, HINGE_H)
    m += box(-0.05, 4.55, 0.0, 4.0, KN_DOOR[0][0], KN_DOOR[0][1])
    for z0, z1 in KN_SIDE:
        m -= zcyl(0, 0, z0 - 0.4, z1 + 0.4, 2 * R_KN + 1.0)
    m -= zcyl(0, 0, -1, HINGE_H + 1, M3)
    for x in _hinge_door_holes_rel():
        m -= ycyl(x, 0, 5, HINGE_H / 2, M3)
    return m.simplify(1e-3)


def _hinge_side_holes_rel():
    return (Y_DOOR_IN + 6.0 - PIVOT[1], Y_DOOR_IN + 21.0 - PIVOT[1])     # world Y -228, -213


def _hinge_door_holes_rel():
    return (-FX - PIVOT[0], -(FX - 14.0) - PIVOT[0])     # world X -230, -216 (relative 16, 30)


CATCH_D = -FY - (Y_DOOR_IN + 5.2)                   # 8.8: M3x8 + steel washer + nut sticks 5.0 mm inside door (0.2 mm clear)


def magnet_catch():
    """z = 0 on the vertical's front face, z = depth toward the door. x across the slot, y = world Z (up)."""
    d = CATCH_D
    m = box(-8, 8, -20, 20, 0, d)
    m += box(-3.0, 3.0, -16, 16, -1.6, 0)
    m -= zcyl(0, -8, -2, 3.4, M5)                                     # 0.2 mm sacrificial bridge for M5x8
    m -= zcyl(0, -8, 3.6, d + 1, M5_HEAD)
    m -= zcyl(0, 10, d - MAG_T, d + 1, MAG_D)
    return m


def handle():
    """Bar handle, profile in the x-z plane (z = 0 on the panel), 12 thick in y. Posts 88 apart."""
    pts = [[-50, 0], [-38, 0], [-34, 14], [34, 14], [38, 0], [50, 0], [46, 24], [-46, 24]]
    m = m3.Manifold.extrude(m3.CrossSection([pts]), 12).rotate([90, 0, 0]).translate([0, 6, 0])
    for x in (-44.0, 44.0):
        m -= zcyl(x, 0, -1, 12, M3)
        m -= zhex(x, 0, 6, 6 + M3_NT, M3_AF) + box(x - M3_AF / 2, x + M3_AF / 2, -7, 0, 6, 6 + M3_NT)
    return m


def pc4_grommet():
    m = zcyl(0, 0, 0, 2.5, 28) + zcyl(0, 0, 0, 2.5 + PT + 2, 11.8)
    m -= zcyl(0, 0, -1, 10, 4.4)
    m -= m3.Manifold.cylinder(1.2, 2.2, 3.4, SEG).translate([0, 0, 2.5 + PT + 2 - 1.2])   # tube lead-in
    for x in (-9.5, 9.5):
        m -= zcyl(x, 0, -1, 4, M3)
    return m


SLOT_W, SLOT_H = 64.0, 24.0


def cable_grommet():
    def rr(w, h, r):
        c = m3.CrossSection.square([w - 2 * r, h - 2 * r], center=True).offset(r, m3.JoinType.Round, circular_segments=SEG)
        return c
    m = m3.Manifold.extrude(rr(90, 40, 6), 2.5) + m3.Manifold.extrude(rr(SLOT_W - 0.6, SLOT_H - 0.6, 5.7), 2.5 + PT)
    m -= m3.Manifold.extrude(rr(SLOT_W - 6, SLOT_H - 6, 3), 10).translate([0, 0, -1])
    for x in (-39.0, 39.0):
        m -= zcyl(x, 0, -1, 4, M3)
    return m


PRINT = {
    "enc_gusset_side": (gusset_side, [0, 0, 0], 8),
    "enc_gusset_rear": (gusset_rear, [0, 0, 0], 4),
    "enc_gusset_front": (gusset_front, [0, 0, 0], 2),
    "enc_standoff_side": (standoff_side, [180, 0, 0], 8),
    "enc_standoff_rear": (standoff_rear, [180, 0, 0], 4),
    "enc_corner_bracket": (corner_bracket, [0, 0, 0], 4),
    "enc_lid_corner": (lid_corner, [180, 0, 0], 4),
    "enc_hinge_side": (hinge_side, [0, 90, 0], 3),
    "enc_hinge_door": (hinge_door, [-90, 0, 0], 3),
    "enc_magnet_catch": (magnet_catch, [180, 0, 0], 2),
    "enc_handle": (handle, [90, 0, 0], 2),
    "enc_pc4_grommet": (pc4_grommet, [0, 0, 0], 1),
    "enc_cable_grommet": (cable_grommet, [0, 0, 0], 1),
}


# ---------------------------------------------------------------- world placement (for checks / renders)
def world_parts():
    """List of (name, manifold) in world coordinates."""
    out = []
    so_s, so_r = standoff_side(), standoff_rear()
    for sx in (-1, 1):
        for y in Y_VERT_SIDE:
            for z in Z_VERT:
                out.append(("standoff_side", _place_standoff(so_s, sx, y, z, along="z")))
        for z in Z_RAIL:
            out.append(("standoff_side", _place_standoff(so_s, sx, 0.0, z, along="y")))
    for x in X_VERT_REAR:
        for z in Z_VERT:
            out.append(("standoff_rear", _place_rear(so_r, x, z, along="z")))
    for z in Z_RAIL:
        out.append(("standoff_rear", _place_rear(so_r, 0.0, z, along="x")))
    gs = {"side": gusset_side(), "rear": gusset_rear(), "front": gusset_front()}
    for kind, o, ea, eb, ez in gusset_sites():
        out.append(("gusset_" + kind, place_gusset(gs[kind], np.array(o), np.array(ea), np.array(eb), np.array(ez))))
    cb = corner_bracket().translate([0, 0, -9.0]).mirror([0, 1, 0])         # legs along +x and -y (H = 18.0)
    for sx in (-1, 1):
        for z in Z_BRACKET:
            b = cb if sx < 0 else cb.mirror([1, 0, 0])
            out.append(("corner_bracket", b.translate([sx * X_IN, Y_REAR_IN, z])))
    lc = lid_corner()                                                        # outer faces at +x, +y
    for sx in (-1, 1):
        for front in (False, True):
            c = lc if sx > 0 else lc.mirror([1, 0, 0])
            c = c.mirror([0, 1, 0]) if front else c
            y = (Y_DOOR_IN + 1.0) if front else (Y_REAR_IN - 1.0)
            out.append(("lid_corner", c.translate([sx * (X_IN - 1.0), y, Z_LID])))
    hs, hd = hinge_side(), hinge_door()
    for zc in Z_HINGE:
        out.append(("hinge_side", hs.translate([PIVOT[0], PIVOT[1], zc - HINGE_H / 2])))
        out.append(("hinge_door", hd.translate([PIVOT[0], PIVOT[1], zc - HINGE_H / 2])))
    mc = magnet_catch().rotate([90, 0, 0])                                   # local z -> world -Y, local y -> world Z
    for zc in Z_CATCH:
        out.append(("magnet_catch", mc.translate([FX - 10.0, -FY, zc])))
    out.append(("handle", _orient_handle_door(handle())))
    out.append(("handle", handle().translate([0, 11.0, Z_LID + PT])))
    out.append(("pc4_grommet", _orient_rear_grommet(pc4_grommet(), 0.0, 90.0)))
    out.append(("cable_grommet", _orient_rear_grommet(cable_grommet(), 0.0, -370.0)))
    return out


def _place_standoff(m, sx, y, z, along):
    """Side standoff: local z -> world +X (right) / -X (left); local y (along extrusion) -> world Z or Y."""
    if along == "z":
        m = m.rotate([90, 0, 0])            # local y -> world z, local z -> world -y
    m = m.rotate([0, 0, 0])
    # now map local z (or -y after the first rotate) to world X
    if along == "z":
        m = m.rotate([0, 0, 90])            # world -y -> world +x
    else:
        m = m.rotate([0, 90, 0])            # local z -> world x; local x -> world -z (y stays y)
    if sx < 0:
        m = m.mirror([1, 0, 0])
    return m.translate([sx * FX, y, z])


def _place_rear(m, x, z, along):
    if along == "z":
        m = m.rotate([-90, 0, 0])           # local z -> world +y, local y -> world z
    else:
        m = m.rotate([0, 0, 90]).rotate([-90, 0, 0])   # local y -> world -x ... then z -> +y
    return m.translate([x, FY, z])


def _orient_handle_door(m):
    # local: x along bar, z out of the panel, y thickness. World: bar vertical (Z), out of door = -Y.
    m = m.rotate([0, 90, 0])        # x -> -z, z -> x
    m = m.rotate([0, 0, -90])       # x -> -y
    return m.translate([FX - 4.0, Y_DOOR_OUT, Z_HANDLE])


def _orient_rear_grommet(m, x, z):
    # local z = 0 at the flange's outer face, +z into the panel -> world -Y; flange sits on the panel's outer face
    m = m.rotate([90, 0, 0])        # z -> -y
    return m.translate([x, Y_REAR_OUT + 2.5, z])


# ---------------------------------------------------------------- panels (2D, for DXF)
def panels():
    """Returns {name: (w, h, holes[(u, v, d)], slots[(u, v, w, h, r)])}. u/v in mm from the panel's lower-left
    corner seen from OUTSIDE the enclosure."""
    P = {}
    zb = Z_FBOT
    H = Z_LID - Z_FBOT                     # 570 (300) / 490 (200)
    # side panels: seen from outside. Right side: u = Y + 237 (front at left). Left side: u = 259 - Y.
    side_w = Y_REAR_OUT - Y_DOOR_OUT       # 496
    for name, sx in (("side_left", -1), ("side_right", 1)):
        u_of = (lambda Y: Y - Y_DOOR_OUT) if sx > 0 else (lambda Y: Y_REAR_OUT - Y)
        holes = []
        for y in Y_VERT_SIDE:
            for z in Z_VERT:
                for dz in (-M3_PITCH, M3_PITCH):
                    holes.append((u_of(y), z + dz - zb, M3))
        for z in Z_RAIL:
            for dy in (-M3_PITCH, M3_PITCH):
                holes.append((u_of(dy), z - zb, M3))
        for z in Z_BRACKET:
            holes.append((u_of(Y_REAR_IN - 17.0), z - zb, M3))
        for kind, o, ea, eb, ez in gusset_sites():
            if kind == "side" and o[0] * sx > 0:
                for a_, b_ in GUSSET_M3:
                    w_ = np.array(o) + a_ * np.array(ea) + b_ * np.array(eb)
                    holes.append((u_of(w_[1]), w_[2] - zb, M3))
        if sx < 0:
            for zc in Z_HINGE:
                for y in (Y_DOOR_IN + 6.0, Y_DOOR_IN + 21.0):
                    holes.append((u_of(y), zc - zb, M3))
        P[name] = (side_w, H, holes, [])
    # rear: seen from behind, u = 239 - X
    rw = 2 * X_IN                          # 478
    u_of = lambda X: X_IN - X
    holes = []
    for x in X_VERT_REAR:
        for z in Z_VERT:
            for dz in (-M3_PITCH, M3_PITCH):
                holes.append((u_of(x), z + dz - zb, M3))
    for z in Z_RAIL:
        for dx in (-M3_PITCH, M3_PITCH):
            holes.append((u_of(dx), z - zb, M3))
    for sx in (-1, 1):
        for z in Z_BRACKET:
            holes.append((u_of(sx * (X_IN - 17.0)), z - zb, M3))
    for kind, o, ea, eb, ez in gusset_sites():
        if kind == "rear":
            for a_, b_ in GUSSET_M3:
                w_ = np.array(o) + a_ * np.array(ea) + b_ * np.array(eb)
                holes.append((u_of(w_[0]), w_[2] - zb, M3))
    holes.append((u_of(0.0), 90.0 - zb, 12.0))
    for dx in (-9.5, 9.5):
        holes.append((u_of(dx), 90.0 - zb, M3))
    for dx in (-39.0, 39.0):
        holes.append((u_of(dx), -370.0 - zb, M3))
    P["rear"] = (rw, H, holes, [(u_of(0.0), -370.0 - zb, SLOT_W, SLOT_H, 6.0)])
    # door: seen from the front, u = X + 238.5
    dz0 = Z_FBOT + 1.0
    dw, dh = 2 * (X_IN - DOOR_GAP), (Z_LID - 1.0) - dz0     # 477 x 568
    u_of = lambda X: X + (X_IN - DOOR_GAP)
    holes = []
    for zc in Z_HINGE:
        for x in (-FX, -(FX - 14.0)):
            holes.append((u_of(x), zc - dz0, M3))
    for zc in Z_CATCH:
        holes.append((u_of(FX - 10.0), zc + 10.0 - dz0, M3))
    for dzh in (-44.0, 44.0):
        holes.append((u_of(FX - 4.0), Z_HANDLE + dzh - dz0, M3))
    P["door"] = (dw, dh, holes, [])
    # lid: seen from above, u = X + 242, v = Y + 237
    holes = []
    for sx in (-1, 1):
        for y in (Y_DOOR_IN + 1.0 - 12.0 * -1, Y_REAR_IN - 1.0 - 12.0):
            holes.append((sx * (X_IN - 1.0 - 12.0) + X_OUT, y - Y_DOOR_OUT, M3))
    for dx in (-44.0, 44.0):
        holes.append((dx + X_OUT, 11.0 - Y_DOOR_OUT, M3))
    P["lid"] = (2 * X_OUT, Y_REAR_OUT - Y_DOOR_OUT, holes, [])
    return P


def write_dxf(path, w, h, holes, slots):
    L = ["0", "SECTION", "2", "HEADER", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]

    def line(x0, y0, x1, y1, layer="CUT"):
        L.extend(["0", "LINE", "8", layer, "10", f"{x0:.3f}", "20", f"{y0:.3f}", "30", "0", "11", f"{x1:.3f}", "21", f"{y1:.3f}", "31", "0"])

    def circle(x, y, r, layer="CUT"):
        L.extend(["0", "CIRCLE", "8", layer, "10", f"{x:.3f}", "20", f"{y:.3f}", "30", "0", "40", f"{r:.3f}"])

    def arc(x, y, r, a0, a1, layer="CUT"):
        L.extend(["0", "ARC", "8", layer, "10", f"{x:.3f}", "20", f"{y:.3f}", "30", "0", "40", f"{r:.3f}", "50", f"{a0:.3f}", "51", f"{a1:.3f}"])

    def rrect(cx, cy, rw, rh, r):
        x0, x1, y0, y1 = cx - rw / 2, cx + rw / 2, cy - rh / 2, cy + rh / 2
        line(x0 + r, y0, x1 - r, y0); line(x1, y0 + r, x1, y1 - r); line(x1 - r, y1, x0 + r, y1); line(x0, y1 - r, x0, y0 + r)
        if r > 0:
            arc(x1 - r, y0 + r, r, 270, 360); arc(x1 - r, y1 - r, r, 0, 90); arc(x0 + r, y1 - r, r, 90, 180); arc(x0 + r, y0 + r, r, 180, 270)

    rrect(w / 2, h / 2, w, h, 4.0)
    for u, v, d in holes:
        circle(u, v, d / 2)
    for u, v, sw, sh, r in slots:
        rrect(u, v, sw, sh, r)
    L.extend(["0", "ENDSEC", "0", "EOF"])
    with open(path, "w") as f:
        f.write("\n".join(L) + "\n")


def tm(m):
    mesh = m.to_mesh()
    return trimesh.Trimesh(vertices=np.asarray(mesh.vert_properties)[:, :3], faces=np.asarray(mesh.tri_verts), process=True)


def drop(t):
    t.apply_translation([-t.bounds[0][0], -t.bounds[0][1], -t.bounds[0][2]])
    return t


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(DXF_OUT, exist_ok=True)
    for name, (fn, rot, qty) in PRINT.items():
        t = drop(tm(fn().rotate(rot)))
        assert t.is_watertight and t.is_volume and len(t.split()) == 1, name
        if _variants.name() == "300":   # the printed enclosure parts are identical in every variant
            t.export(os.path.join(OUT, name + ".stl"))
        print(f"{name:20s} x{qty:<2d} {t.extents.round(1)} mm  {t.volume / 1000:6.2f} cm3")
    for name, (w, h, holes, slots) in panels().items():
        write_dxf(os.path.join(DXF_OUT, f"panel_{name}.dxf"), w, h, holes, slots)
        print(f"panel_{name:11s} {w:.1f} x {h:.1f} mm, {len(holes)} holes, {len(slots)} slots")
