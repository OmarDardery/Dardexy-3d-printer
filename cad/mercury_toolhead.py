"""ZeroG Mercury One.1 + HyperCube 300 V2 (3x MGN12H) — parametric toolhead CAD (Rev 18: compact 2-part toolhead).

Coordinate system (installed toolhead local frame, mm):
  X = 0    : nozzle & MGN12H carriage centerline (+X = right, -X = left)
  Y = 0    : 2020 X-gantry beam centerline (-Y = front, +Y = rear)
  Z = 0    : bottom face of the 2020 X-gantry beam (+Z = up)

Mercury One.1 belt datums (from ZeroG `mercury_235_assembly.step`):
  - 2020 X-Gantry Beam : Y = [-10.0, +10.0], Z = [0.0, +20.0]
  - MGN12H Rail        : Y = [-6.0, +6.0],   Z = [+20.0, +28.0]
  - MGN12H Carriage    : X = [-22.7, +22.7], Y = [-13.5, +13.5], Z = [+23.0, +33.0]
  - Belt Y-Plane       : Y = [-21.58, -20.20] (center Y_BELT = -20.890 mm, teeth face -Y)
  - Lower Belt A       : Z = [+2.0, +8.0]    (center Z_BELT_A = +5.000 mm)
  - Upper Belt B       : Z = [+12.0, +18.0]  (center Z_BELT_B = +15.000 mm)

Rev 18 toolhead (2 printed parts):
  1. toolhead_carriage_block.stl — MGN12H saddle + sensorless X bumpers + belt-clamp leg (3x M4 inserts)
  2. toolhead_body.stl           — one piece: toothed belt-clamp spine + heatsink seat + 4010 face with its
                                   funnel onto the fins + M12 probe ring (right) + upright 5015 seat (left)
                                   + two-sided U duct round the nozzle. Hotend goes in from below.
Also: y_homing_bumper_left/right.stl, idler_bushing_5to3_30mm_x8.stl (frame parts).

Usage:
  python3 cad/mercury_toolhead.py
"""
from dataclasses import dataclass, asdict
import json
import math
import os
import numpy as np
import manifold3d as m3
import trimesh

SEG = 96


@dataclass
class ToolheadParams:
    # --- Official Mercury One.1 datums (measured from mercury_235_assembly.step) ---
    CARRIAGE_X: float = 45.4
    CARRIAGE_Y: float = 27.0
    CARRIAGE_Z0: float = 23.0
    CARRIAGE_Z1: float = 33.0
    CARRIAGE_HOLE_DX: float = 20.0
    CARRIAGE_HOLE_DY: float = 20.0

    Y_BELT: float = -20.890       # Belt centerline (runs -21.580 .. -20.200; teeth face -Y)
    BELT_T: float = 1.380         # GT2 belt thickness
    BELT_W: float = 6.000         # GT2 belt width
    Z_BELT_A: float = 5.000       # Lower Belt A center (+2.0 .. +8.0)
    Z_BELT_B: float = 15.000      # Upper Belt B center (+12.0 .. +18.0)
    BELT_SQUEEZE: float = 0.150   # Positive clamp compression on 1.38 mm belt

    # --- Printer-calibrated fastener tolerances (Bambu Lab X1C, 0.4 mm nozzle) ---
    M3_CLEAR_D: float = 3.30      # M3 clearance hole diameter
    M3_HEAD_D: float = 6.10       # M3 SHCS head counterbore diameter
    M3_SHCS_HEAD_H: float = 3.00  # Nominal M3 SHCS socket head height (DIN 912)
    M3_NUT_AF: float = 5.65       # M3 hex nut across-flats (sliding captive slot)
    M3_NUT_PRESS_AF: float = 5.55 # M3 hex nut snug press-fit (stays put during assembly)
    M3_NUT_H: float = 2.60        # M3 hex nut trap depth (2.4 nominal + 0.2 clearance)
    M3_INSERT_D: float = 4.0      # Flux 4.25 OD x 4 M3 insert hole
    M3_INSERT_DEPTH: float = 4.6
    M3_TIP_D: float = 3.2         # blind tip-clearance hole beyond an insert

    # --- Carriage block: saddle, sensorless X bumpers, belt-clamp leg ---
    SADDLE_Z1: float = 38.0       # 5.0 mm saddle thickness above MGN12H top (Z=33) -> M3x8 fits cleanly
    SADDLE_X: float = 23.0
    SADDLE_Y_BACK: float = 14.0
    BUMPER_X_LEFT: float = -39.5  # Rev 18: 0.5 mm outboard of the 5015 screw heads (X -39.0)
    BUMPER_X_RIGHT: float = 39.5
    BUMPER_Y0: float = -15.5      # Centered on the real XJoint_Top flat inboard wall (Y=[-16.33,+13.56])
    BUMPER_Y1: float = -7.0       # 1.0 mm clear in front of the MGN12 X-rail (Y=[-6.0, +6.0])
    BUMPER_Z0: float = 21.0       # 1.0 mm above the 2020 X-beam, hits XJoint_Top (Z<=26.85)
    SPINE_Y_FRONT: float = -26.6  # Front face of the toothed spine (-26.6 .. -20.35)
    SPINE_X: float = 22.0         # Half-width (clamps belts from |X|=10..22 = 6 GT2 teeth)
    LEG_Y_BACK_LOW: float = -11.0   # Leg below Z=20: 1.0 mm clear of the 2020 beam front (Y=-10)
    LEG_Y_BACK_HIGH: float = -14.5  # Leg Z=20..33: 1.0 mm clear of the MGN12H front (Y=-13.5)
    LEG_Z_BOT: float = -8.5
    M4_SCREWS: tuple = ((0.0, 5.0), (-5.0, -3.0), (5.0, -3.0))  # (X, Z); |X|<10 = no belt; heads pass the 4010 hole
    M4_CLEAR_D: float = 4.40
    M4_HEAD_D: float = 7.40        # M4 SHCS head 7.0
    M4_INSERT_D: float = 5.60      # Hole for 6.0 OD knurled insert
    M4_INSERT_DEPTH: float = 8.60  # Insert 8.0 long
    M4_SCREW_L: float = 12.0
    LIP_X: float = 8.0             # body top lip hooks over the carriage block (carries weight, locates in X)
    LIP_Y_BACK: float = -16.5
    LIP_Z0: float = 35.0
    LEG_POCKET_X: tuple = (9.5, 19.5)  # back-side lightening pockets in the leg (outboard of the inserts)
    LEG_POCKET_Z: tuple = (-5.5, 30.0)
    LEG_FRONT_WALL: float = 2.5
    TIE_SLOT_X: tuple = (11.0, 19.0)   # harness zip-tie slots in the saddle top (X), tunnel between
    TIE_Y: tuple = (-18.9, -15.9)
    TIE_TUNNEL_Z: tuple = (33.5, 35.5)

    # --- Hotend: Creality CR-10 heatsink (20 x 12 x 27) + bimetal heatbreak + Volcano block ---
    NOZZLE_X: float = 0.0
    NOZZLE_Y: float = -39.0       # Heatsink Y = -45.0 .. -33.0
    HS_W: float = 20.0
    HS_D: float = 12.0
    HS_Z0: float = -17.0          # Heatsink bottom (2.0 mm heatbreak neck above the Volcano block top Z=-19.0)
    HS_Z1: float = 10.0           # Heatsink top; top block Z = 2 .. 10
    HS_BOLT_X: float = 7.0        # 2x M3x16 through the heatsink top block (X +-7, Z 6) into body inserts
    HS_BOLT_Z: float = 6.0
    HS_SCREW_L: float = 16.0
    HS_INSERT_D: float = 3.80
    HS_INSERT_DEPTH: float = 4.60
    COUPLER_CLEAR_D: float = 14.0 # Bowden push-fit coupler clearance above the heatsink / PTFE hole in the top plate
    HOTEND_VOLCANO_DROP: float = 8.5
    H_X: float = 20.5             # heatsink seat X -20.5 .. H_X_RIGHT, Y -33 .. -26.6, Z SEAT_Z0 .. SEAT_Z1
    H_X_RIGHT: float = 21.0
    SEAT_Z0: float = -8.5
    SEAT_Z1: float = 38.0          # seat top = 45 deg ramp from the spine top (prints upside down without support)

    # --- 4010 heatsink fan on the body's front face (integral funnel onto the CR-10 fins) ---
    FAN4010_Y_FRONT: float = -56.5  # fan rear face: fan Y -66.5 .. -56.5, face plate Y -56.5 .. -53.5
    FAN4010_THICK: float = 3.0
    FAN4010_Z_CTR: float = 9.5      # fan Z -10.5 .. 29.5 (above the 5015's lower ear boss)
    FAN4010_HOLE_DXY: float = 32.0
    FAN_SCREW_L: float = 16.0       # 4x M3x16 through the fan into inserts in the face plate
    CHEEK_Y1: float = -36.0         # funnel cheeks hug the heatsink to Y -36 (3 mm side exhaust slots behind)
    ROOF_Z: tuple = (10.4, 12.0)    # roof over the heatsink (coupler through a 14 mm hole), ties cheeks to the seat

    # --- 5015 part-cooling blower: upright on the left, intake facing -X ---
    #     Blower frame (flat model rotated: flat X -> +Y, flat Y -> +Z, flat Z -> +X): scroll R25 about
    #     (Y, Z) = (BLOWER_YC, BLOWER_ZC), X = BLOWER_X0 .. BLOWER_X0 + 15, outlet facing -Z at
    #     Y = YC+5 .. YC+25 (rear-bottom). Rear edge Y -23.5 (beside the spine's left end, 0.3 mm clear).
    BLOWER_T: float = 15.0
    BLOWER_X0: float = -36.0      # intake face; ear screw heads reach X -39.0
    BLOWER_YC: float = -48.5
    BLOWER_ZC: float = 3.5        # outlet face Z -21.5; lower ear (Z -15) stays above the frame top

    # --- Two-sided U duct (in the body): outlet -> down -> left jet; and round the front -> right jet ---
    DUCT_WALL: float = 1.60
    DUCT_INLET_W: float = 16.5      # along Y, inner; outer = the 5015 outlet footprint (20 x 15), butt joint
    DUCT_INLET_L: float = 11.5      # along X, inner
    DUCT_OUT_D: float = 16.2        # exits 16.2 mm either side of the nozzle
    DUCT_OUT_PITCH_DEG: float = 25.0
    DUCT_AIM_Z: float = -46.6       # both jets aim 2.6 mm below the Volcano tip (Z -44)
    DUCT_OUT_H: float = 3.0
    DUCT_OUT_W_R: float = 14.0      # right jet (long path)
    DUCT_OUT_W_L: float = 12.0      # left jet (short path) a little narrower to balance the flow

    # --- M12 inductive probe (Rev 17: right side) ---
    PROBE_X: float = 30.0         # x_offset +30.0, y_offset 0.0 (right duct plenum runs inboard of it)
    PROBE_Y: float = -39.0
    PROBE_BORE_D: float = 12.3
    PROBE_OUTER_D: float = 18.0
    PROBE_Z0: float = -6.0
    PROBE_Z1: float = 6.0
    PROBE_PINCH_Y: float = -51.0  # front pinch ears Y -54.5 .. -47.0; M3x10 along X, head outboard
    PROBE_PINCH_Z: float = 0.0
    PROBE_ARM_Y0: float = -34.5

    # --- Rear Y sensorless homing stops (frame parts) ---
    Y_BUMPER_STRIKE_Y: float = 187.85
    Y_BUMPER_REAR_Y: float = 195.00
    Y_BUMPER_X_INB0: float = 14.5
    Y_BUMPER_X_INB1: float = 23.0
    Y_BUMPER_PAD_Z1: float = 26.5

    @property
    def clamp_y_mate(self):
        return self.Y_BELT + self.BELT_T / 2.0 - self.BELT_SQUEEZE

    @property
    def belt_y_front(self):
        return self.Y_BELT - self.BELT_T / 2.0

    @property
    def blower_x1(self):
        return self.BLOWER_X0 + self.BLOWER_T

    @property
    def blower_z0(self):
        """Outlet face (bottom of the outlet chute)."""
        return self.BLOWER_ZC - 25.0

    @property
    def blower_ears(self):
        """(Y, Z) of the 2 ear holes (screws along +X from the intake face)."""
        return ((self.BLOWER_YC + 20.0, self.BLOWER_ZC + 20.5), (self.BLOWER_YC - 20.0, self.BLOWER_ZC - 18.5))

    @property
    def blower_outlet(self):
        """(x0, x1, y0, y1, z_face) of the 5015 outlet (faces -Z)."""
        return (self.BLOWER_X0, self.blower_x1, self.BLOWER_YC + 5.0, self.BLOWER_YC + 25.0, self.blower_z0)


# --------------------------------------------------------------------------- primitives
def box(x0, x1, y0, y1, z0, z1):
    return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def zcyl(x, y, z0, z1, d, seg=SEG):
    return m3.Manifold.cylinder(z1 - z0, d / 2.0, d / 2.0, seg).translate([x, y, z0])


def ycyl(x, z, y0, y1, d, seg=SEG):
    return m3.Manifold.cylinder(y1 - y0, d / 2.0, d / 2.0, seg).rotate([-90, 0, 0]).translate([x, y0, z])


def xcyl(y, z, x0, x1, d, seg=SEG):
    return m3.Manifold.cylinder(x1 - x0, d / 2.0, d / 2.0, seg).rotate([0, 90, 0]).translate([x0, y, z])


def hex_prism_y(x, z, y0, y1, af, flat_top=True):
    r = af / math.sqrt(3.0)
    c = m3.Manifold.cylinder(y1 - y0, r, r, 6)
    # cylinder(6) already has flats at Y=+-af/2; rotate(-90 around X) maps Y -> -Z,
    # giving true horizontal flats at Z=+-af/2 when flat_top=True!
    if not flat_top:
        c = c.rotate([0, 0, 30])
    return c.rotate([-90, 0, 0]).translate([x, y0, z])


def hex_prism_x(y, z, x0, x1, af, flat_top=True):
    r = af / math.sqrt(3.0)
    c = m3.Manifold.cylinder(x1 - x0, r, r, 6)
    if flat_top:
        c = c.rotate([0, 0, 30])
    return c.rotate([0, 90, 0]).translate([x0, y, z])


def teardrop_y(x, z, y0, y1, d, up_z=-1.0, seg=SEG):
    r = d / 2.0
    tip = m3.Manifold.cylinder(y1 - y0, 0.02, 0.02, 8).rotate([-90, 0, 0]).translate(
        [x, y0, z + up_z * r * math.sqrt(2.0)])
    return m3.Manifold.batch_hull([ycyl(x, z, y0, y1, d, seg), tip])


def teardrop_x(y, z, x0, x1, d, up_z=-1.0, seg=SEG):
    r = d / 2.0
    tip = m3.Manifold.cylinder(x1 - x0, 0.02, 0.02, 8).rotate([0, 90, 0]).translate(
        [x0, y, z + up_z * r * math.sqrt(2.0)])
    return m3.Manifold.batch_hull([xcyl(y, z, x0, x1, d, seg), tip])


def prism_x(x0, x1, pts_yz):
    return m3.Manifold.hull_points([[x, y, z] for x in (x0, x1) for (y, z) in pts_yz])


def prism_y(y0, y1, pts_xz):
    return m3.Manifold.hull_points([[x, y, z] for y in (y0, y1) for (x, z) in pts_xz])


def union(parts):
    return m3.Manifold.batch_boolean(parts, m3.OpType.Add)


def to_trimesh(M):
    mesh = M.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=False)


def drop_to_bed(M):
    b = M.bounding_box()
    return M.translate([-(b[0] + b[3]) / 2.0, -(b[1] + b[4]) / 2.0, -b[2]])



# --------------------------------------------------------------------------- duct tube helpers
def _rounded_rect_pts(hw, hh, r, n_arc=5):
    r = min(r, hw * 0.85, hh * 0.85)
    pts = []
    corners = [(hw - r, hh - r, 0.0), (-hw + r, hh - r, math.pi / 2),
               (-hw + r, -hh + r, math.pi), (hw - r, -hh + r, 3 * math.pi / 2)]
    for cx, cy, a0 in corners:
        for k in range(n_arc):
            a = a0 + (math.pi / 2.0) * k / (n_arc - 1)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return np.array(pts, dtype=float)


def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def _section_ring(c, u, v, hu, hv, r, n_arc=5):
    """Rounded-rectangle ring (3D points) centred at c in the plane spanned by unit vectors u, v."""
    c, u, v = np.asarray(c, float), _unit(u), _unit(v)
    return np.array([c + px * u + py * v for px, py in _rounded_rect_pts(hu, hv, r, n_arc)])


def _sphere_dirs(R):
    d = [np.array([i, j, k], float) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0)]
    return [R * x / np.linalg.norm(x) for x in d]


def _tube(rings, grow=0.0):
    """Union of convex hulls of consecutive rings; grow > 0 = Minkowski-style offset (outer wall)."""
    dirs = _sphere_dirs(grow) if grow > 0 else [np.zeros(3)]
    clouds = [np.vstack([ring + d for d in dirs]) for ring in rings]
    return union([m3.Manifold.hull_points(np.vstack([clouds[i], clouds[i + 1]]).tolist())
                  for i in range(len(clouds) - 1)])



def rrect_z(x0, x1, y0, y1, z0, z1, r, chamfer=True):
    """Box with its two FRONT (y0) vertical edges rounded to radius r. chamfer: the last 45 deg of each round
    becomes a straight 45 deg run into the front face, so the cover can print front face down without support."""
    k = r * (math.sqrt(2.0) - 1.0)
    pts = [zcyl(x0 + r, y0 + r, z0, z1, 2.0 * r), zcyl(x1 - r, y0 + r, z0, z1, 2.0 * r), box(x0, x1, y0 + r, y1, z0, z1)]
    if chamfer:
        pts.append(box(x0 + r - k, x1 - r + k, y0, y0 + 0.01, z0, z1))
    return m3.Manifold.batch_hull(pts)


# --------------------------------------------------------------------------- 1. carriage block
def build_carriage_block(P: ToolheadParams):
    """MGN12H saddle + sensorless X bumpers + belt-clamp leg (4x M4 inserts). Prints upside down (saddle top on the bed)."""
    ym = P.clamp_y_mate
    saddle = box(-P.SADDLE_X, P.SADDLE_X, ym - 0.01, P.SADDLE_Y_BACK, P.CARRIAGE_Z1, P.SADDLE_Z1)
    bumper_L_arm = box(P.BUMPER_X_LEFT, -P.SADDLE_X + 0.01, P.BUMPER_Y0, P.BUMPER_Y1, P.CARRIAGE_Z1, P.SADDLE_Z1)
    bumper_L_pad = box(P.BUMPER_X_LEFT, -24.3, P.BUMPER_Y0, P.BUMPER_Y1, P.BUMPER_Z0, P.CARRIAGE_Z1 + 0.01)
    bumper_R_arm = box(P.SADDLE_X - 0.01, P.BUMPER_X_RIGHT, P.BUMPER_Y0, P.BUMPER_Y1, P.CARRIAGE_Z1, P.SADDLE_Z1)
    bumper_R_pad = box(24.3, P.BUMPER_X_RIGHT, P.BUMPER_Y0, P.BUMPER_Y1, P.BUMPER_Z0, P.CARRIAGE_Z1 + 0.01)
    leg_low = box(-P.SPINE_X, P.SPINE_X, ym - 0.01, P.LEG_Y_BACK_LOW, P.LEG_Z_BOT, 19.0)
    leg_step = prism_x(-P.SPINE_X, P.SPINE_X, [
        (ym - 0.01, 18.99), (P.LEG_Y_BACK_LOW, 18.99),
        (P.LEG_Y_BACK_HIGH, 19.0 + (P.LEG_Y_BACK_LOW - P.LEG_Y_BACK_HIGH)), (ym - 0.01, 22.6),
    ])
    leg_high = box(-P.SPINE_X, P.SPINE_X, ym - 0.01, P.LEG_Y_BACK_HIGH, 19.99, P.CARRIAGE_Z1 + 0.01)
    z_br = 20.5
    # tapered braces (bumper arm -> leg): full depth at the saddle, 45 deg down to the leg
    xo = abs(P.BUMPER_X_LEFT) - 1.5
    brace_L = prism_y(ym - 0.01, P.BUMPER_Y0 + 0.01, [(-P.SPINE_X + 0.01, z_br), (-P.SPINE_X + 0.01, P.SADDLE_Z1),
                                                     (-xo, P.SADDLE_Z1), (-xo, P.CARRIAGE_Z1)])
    brace_R = brace_L.mirror([1, 0, 0])
    blk = union([saddle, bumper_L_arm, bumper_L_pad, bumper_R_arm, bumper_R_pad,
                 leg_low, leg_step, leg_high, brace_L, brace_R])

    cuts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            cuts.append(zcyl(sx * P.CARRIAGE_HOLE_DX / 2.0, sy * P.CARRIAGE_HOLE_DY / 2.0,
                             P.CARRIAGE_Z1 - 1.0, P.SADDLE_Z1 + 1.0, P.M3_CLEAR_D))
    for (sx, sz) in P.M4_SCREWS:
        cuts.append(teardrop_y(sx, sz, ym - 0.5, ym + P.M4_INSERT_DEPTH, P.M4_INSERT_D, up_z=-1.0))
    for sgn in (-1, 1):
        xa, xb = sorted([sgn * P.LEG_POCKET_X[0], sgn * P.LEG_POCKET_X[1]])
        cuts.append(box(xa, xb, ym + P.LEG_FRONT_WALL, P.LEG_Y_BACK_LOW + 1.0, P.LEG_POCKET_Z[0], P.LEG_POCKET_Z[1]))
    # bumper pads hollowed from below (2 mm walls; the strike face is the outer X face)
    for sgn in (-1, 1):
        xa, xb = sorted([sgn * (abs(P.BUMPER_X_LEFT) - 2.0), sgn * 26.3])
        cuts.append(box(xa, xb, P.BUMPER_Y0 + 2.0, P.BUMPER_Y1 - 2.0, P.BUMPER_Z0 - 1.0, P.CARRIAGE_Z1 - 2.0))
    # saddle underside pockets inside the MGN12H screw pattern (open at the print top, saddle top stays 2.5 mm)
    cuts += [box(-6.5, 6.5, -6.5, 6.5, P.CARRIAGE_Z1 - 1.0, P.CARRIAGE_Z1 + 2.5),
             box(-17.5, -13.5, -6.5, 6.5, P.CARRIAGE_Z1 - 1.0, P.CARRIAGE_Z1 + 2.5),
             box(13.5, 17.5, -6.5, 6.5, P.CARRIAGE_Z1 - 1.0, P.CARRIAGE_Z1 + 2.5)]
    cuts.append(box(-3.5, 3.5, ym + P.LEG_FRONT_WALL, P.LEG_Y_BACK_LOW + 1.0, 10.5, P.LEG_POCKET_Z[1]))
    cuts.append(box(-P.LIP_X - 0.2, P.LIP_X + 0.2, ym - 1.0, P.LIP_Y_BACK + 0.2, P.LIP_Z0 - 0.2, P.SADDLE_Z1 + 1.0))
    # harness tie-down on the saddle (zip tie down one slot, through the tunnel, up the other)
    for tx in P.TIE_SLOT_X:
        cuts.append(box(tx - 1.0, tx + 1.0, P.TIE_Y[0], P.TIE_Y[1], P.TIE_TUNNEL_Z[0], P.SADDLE_Z1 + 1.0))
    cuts.append(box(P.TIE_SLOT_X[0] - 1.0, P.TIE_SLOT_X[1] + 1.0, P.TIE_Y[0], P.TIE_Y[1], P.TIE_TUNNEL_Z[0], P.TIE_TUNNEL_Z[1]))
    return (blk ^ box(-60.0, 60.0, ym, 30.0, -30.0, P.SADDLE_Z1)) - union(cuts)


# --------------------------------------------------------------------------- 2. body: duct air path
def _jet_frame(P: ToolheadParams, side):
    """side +1 = right jet (air flows -X), -1 = left jet. Returns (f, vf): flow direction and exit height axis."""
    c, s_ = math.cos(math.radians(P.DUCT_OUT_PITCH_DEG)), math.sin(math.radians(P.DUCT_OUT_PITCH_DEG))
    return np.array([-side * c, 0.0, -s_]), np.array([-side * s_, 0.0, c])


def duct_sections(P: ToolheadParams):
    """Inner air path of the U duct as rounded-rect stations (centre, u, v, half_u, half_v, r) per branch.

    Inlet = the upright 5015's outlet (faces -Z, rear-bottom of the blower on the left). 'left': straight down
    and in to the left jet. 'right': down, forward round the front of the heater block (1.25 mm + sock clear)
    and back along its right side to the right jet. Both jets fire DUCT_OUT_PITCH_DEG down at DUCT_AIM_Z.
    """
    X, Y, Z = np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
    x0, x1, y0, y1, zf = P.blower_outlet
    xc, yc = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    hu_in, hv_in = P.DUCT_INLET_W / 2.0, P.DUCT_INLET_L / 2.0
    t = math.tan(math.radians(P.DUCT_OUT_PITCH_DEG))
    ny, az, do = P.NOZZLE_Y, P.DUCT_AIM_Z, P.DUCT_OUT_D
    hh = P.DUCT_OUT_H / 2.0
    inlet = [((xc, yc, zf), Y, X, hu_in, hv_in, 1.5), ((xc, yc, zf - 1.5), Y, X, hu_in, hv_in, 1.5)]

    def chute(side, hw, run=3.5):
        _, vf = _jet_frame(P, side)
        return [((side * (do + run), ny, az + (do + run) * t + 0.6), Y, Z, hw, 2.4, 1.2),
                ((side * (do + run / 2.0), ny, az + (do + run / 2.0) * t), Y, vf, hw, 2.0, 1.0),
                ((side * do, ny, az + do * t), Y, vf, hw, hh, 1.0)]

    left = inlet + [((xc + 1.0, yc - 6.5, -30.0), X, Y, 5.5, 6.0, 1.5)] + chute(-1, P.DUCT_OUT_W_L / 2.0)
    right = inlet + [
        ((xc + 1.0, yc - 9.5, -31.0), X, Y, 5.5, 7.0, 1.5),      # down and forward under the blower
        ((-20.0, -57.5, -35.0), Y, Z, 6.0, 5.0, 1.5),             # front-left corner
        ((0.0, -57.5, -35.0), Y, Z, 6.0, 5.0, 1.5),               # across the front of the block
        ((14.5, -57.5, -35.0), Y, Z, 6.0, 5.0, 1.5),              # front-right corner
        ((19.9, -50.5, -32.5), X, Z, 1.7, 5.0, 1.0),              # back along the right of the block
        ((19.9, -45.0, -31.5), X, Z, 1.7, 4.0, 1.0),
        ((19.9, -40.0, -30.0), X, Y, 1.7, 5.5, 1.0),              # plenum over the chute, outboard of its start
    ] + chute(+1, P.DUCT_OUT_W_R / 2.0, run=2.0)
    frames = {"left": _jet_frame(P, -1)[0], "right": _jet_frame(P, +1)[0]}
    return {"left": left, "right": right}, frames


def _blower_keepout(P: ToolheadParams, extra=0.0):
    x0, x1, _, _, zf = P.blower_outlet
    return box(x0 - extra, x1 + extra, P.BLOWER_YC - 27.0, P.BLOWER_YC + 27.0, zf - extra, 40.0)


def duct_outer(P: ToolheadParams, extra: float = 0.0):
    secs_d, f_d = duct_sections(P)
    w = P.DUCT_WALL + 0.15 + extra
    outs = []
    for k, secs in secs_d.items():
        o = _tube([_section_ring(*sc) for sc in secs], grow=w)
        c_out, f, vf = np.asarray(secs[-1][0]), f_d[k], np.asarray(secs[-1][2])
        Wd = _unit(secs[-1][1])
        hw = secs[-1][3] + w + 0.5                     # trim only this jet's own lip (a wider cutter holed the other run)
        cutter = m3.Manifold.hull_points([(c_out + a * Wd + b * vf + s * f).tolist()     # cut at the exit plane
                                          for a in (-hw, hw) for b in (-6.0, 6.0) for s in (extra, w + 1.0)])
        outs.append(o - cutter)
    return union(outs) - _blower_keepout(P, -extra)


def duct_inner(P: ToolheadParams):
    secs_d, f_d = duct_sections(P)
    ins = []
    for k, secs in secs_d.items():
        rings = [_section_ring(*sc) for sc in secs]
        ins.append(_tube([rings[0] + np.array([0, 0, 4.0])] + rings + [rings[-1] + 6.0 * f_d[k]]))
    return union(ins)


def duct_support_blocker(P: ToolheadParams, grow: float = 0.5):
    """Slicer support-blocker volume: the duct's air path grown by 0.5 mm (inside the 1.55 mm wall), so the slicer
    puts no support inside the sealed duct while the outside of the body still gets its tree supports."""
    secs_d, f_d = duct_sections(P)
    ins = []
    for k, secs in secs_d.items():
        rings = [_section_ring(*sc) for sc in secs]
        ins.append(_tube([rings[0] + np.array([0, 0, 4.0])] + rings + [rings[-1] + 6.0 * f_d[k]], grow=grow))
    return union(ins) - _blower_keepout(P, 0.0)


# --------------------------------------------------------------------------- 2. body
def _funnel_inner(P: ToolheadParams):
    """Air path of the 4010 funnel: the fan's Ø37 bore at the face, tapering onto the heatsink fins (mouth X +-10.5,
    Z -14.5 .. 10.2), with a flat floor (a bridge when printed upside down)."""
    yfp, hs_front = P.FAN4010_Y_FRONT, P.NOZZLE_Y - P.HS_D / 2.0
    yb_fp, y_out = yfp + P.FAN4010_THICK, hs_front - 0.3
    hw_in, z_in0, z_in1 = P.HS_W / 2.0 + 0.5, -14.5, P.HS_Z1 + 0.2
    return union([m3.Manifold.batch_hull([ycyl(0.0, P.FAN4010_Z_CTR, yfp - 1.0, yb_fp, 37.0),
                                          box(-hw_in, hw_in, y_out - 0.01, y_out + 0.5, z_in0, z_in1)]),
                  box(-hw_in, hw_in, yb_fp, y_out + 0.5, z_in0, 0.0)])


def build_body(P: ToolheadParams):
    """One-piece toolhead body. Prints upside down (spine top on the bed).

    - Toothed spine clamps both belts against the carriage block (3x M4x12 into its inserts); top lip hooks over it.
    - Heatsink seat (Y -33 face): 2x M3x16 through the heatsink top block into 2 inserts. The hotend goes in from
      below; its screws (and the M4s) are driven through the 4010's bore with the fan off.
    - 4010 face plate with the funnel onto the fins: cheeks to Y -36 and a roof over the heatsink tie it to the seat.
      Fan held by 4x M3x16 into inserts in the face plate.
    - M12 probe ring on the right (x_offset +30), pinch bolt along X from the right.
    - 5015 seat on the left: 2 ear bosses (inserts), screws from the intake side.
    - Two-sided U duct round the nozzle, hung from the spine (left) and the probe arm (right).
    """
    yf, ym, ybf, ny = P.SPINE_Y_FRONT, P.clamp_y_mate, P.belt_y_front, P.NOZZLE_Y
    z_top = P.CARRIAGE_Z1
    hs_y_back = ny + P.HS_D / 2.0                 # -33.0
    hs_front = ny - P.HS_D / 2.0                  # -45.0
    x_bl = P.blower_x1                            # -21.0, blower's inner face (ear bosses start here)
    yfp = P.FAN4010_Y_FRONT
    yb_fp = yfp + P.FAN4010_THICK
    zc = P.FAN4010_Z_CTR
    y_out = hs_front - 0.3
    hw_in, fw = P.HS_W / 2.0 + 0.5, 1.7
    z_in0, z_in1 = -14.5, P.HS_Z1 + 0.2
    c = 3.0                                       # 45 deg chamfer on the visible edges

    solids = []
    # spine + lip (spine top chamfered at the front)
    solids += [box(-P.SPINE_X, P.SPINE_X, yf, ym, P.LEG_Z_BOT, z_top + 0.01),
               prism_x(-P.SPINE_X, P.SPINE_X, [(yf, z_top), (ym, z_top), (ym, P.SADDLE_Z1), (yf + 1.5, P.SADDLE_Z1), (yf, P.SADDLE_Z1 - 1.5)]),
               box(-P.LIP_X, P.LIP_X, ym - 0.01, P.LIP_Y_BACK, P.LIP_Z0, P.SADDLE_Z1)]
    # heatsink seat, top front edge chamfered
    solids += [prism_x(-P.H_X, P.H_X_RIGHT, [(hs_y_back, P.SEAT_Z0), (yf + 0.01, P.SEAT_Z0), (yf + 0.01, P.SEAT_Z1),
                                            (hs_y_back, P.SEAT_Z1 - (yf - hs_y_back))])]
    # 4010 face plate + funnel (chamfered corners) + cheeks + roof
    # face plate: fan square below, rising with 45 deg shoulders to the spine-top plane (Z 38) above the fan
    zt = P.SADDLE_Z1
    face = m3.Manifold.batch_hull([box(-20.0 + c, 20.0 - c, yfp, yb_fp, zc - 20.0, zc + 20.0),
                                   box(-20.0, 20.0, yfp, yb_fp, zc - 20.0 + c, zc + 20.0),
                                   box(-20.0 + (zt - zc - 20.0), 20.0 - (zt - zc - 20.0), yfp, yb_fp, zc, zt)])
    pad_y1 = yfp + P.M3_INSERT_DEPTH + 2.0       # insert + M3x16 tip clearance, nothing more
    funnel = m3.Manifold.batch_hull([box(-20.0, 20.0, yb_fp - 0.02, yb_fp, zc - 20.0 + c, zc + 20.0),
                                     box(-hw_in - fw, hw_in + fw, y_out - 0.01, y_out, z_in0 - fw, P.ROOF_Z[1])])
    cheeks = union([box(hw_in if sx > 0 else -hw_in - fw, hw_in + fw if sx > 0 else -hw_in,
                        y_out - 0.01, P.CHEEK_Y1, z_in0, P.ROOF_Z[1]) for sx in (-1, 1)])
    roof = box(-hw_in - fw, hw_in + fw, y_out - 0.01, hs_y_back + 0.01, P.ROOF_Z[0], P.ROOF_Z[1])
    pads = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            fz = zc + sz * P.FAN4010_HOLE_DXY / 2.0
            xa, xb = sorted([sx * 12.3, sx * 20.0])
            pads.append(prism_x(xa, xb, [(yb_fp - 0.01, fz - 3.9), (pad_y1, fz - 3.9),           # top-back edge at 45 deg
                                         (pad_y1, fz + 3.9 - (pad_y1 - yb_fp)), (yb_fp - 0.01, fz + 3.9)]))
    solids += [face, funnel, cheeks, roof] + pads
    # M12 probe (right): ring, arm into the seat/spine, gusset, front pinch ears
    px, py = P.PROBE_X, P.PROBE_Y
    rr = (P.PROBE_OUTER_D - P.PROBE_BORE_D) / 2.0
    solids += [zcyl(px, py, P.PROBE_Z0, P.PROBE_Z1 - rr, P.PROBE_OUTER_D),
               m3.Manifold.cylinder(rr + 0.01, P.PROBE_OUTER_D / 2.0, P.PROBE_BORE_D / 2.0, SEG).translate([px, py, P.PROBE_Z1 - rr - 0.01]),
               box(13.0, 25.5, P.PROBE_ARM_Y0, yf, P.PROBE_Z0, P.PROBE_Z1),
               prism_x(13.0, P.H_X_RIGHT, [(P.PROBE_ARM_Y0, P.PROBE_Z1 - 0.01), (hs_y_back + 0.01, P.PROBE_Z1 - 0.01),
                                           (hs_y_back + 0.01, P.PROBE_Z1 + hs_y_back - P.PROBE_ARM_Y0)]),
               prism_y(P.PROBE_ARM_Y0, yf, [(25.5, P.PROBE_Z1 - 0.01), (P.H_X_RIGHT - 0.01, P.PROBE_Z1 - 0.01),
                                            (P.H_X_RIGHT - 0.01, P.PROBE_Z1 + (25.5 - P.H_X_RIGHT))]),
               box(px + 1.1, px + 4.3, -54.5, py - 7.0, P.PROBE_Z0, P.PROBE_Z1),
               box(px - 5.7, px - 1.1, -54.5, py - 7.0, P.PROBE_Z0, P.PROBE_Z1),
               # 45 deg roof over the pinch ears (their top would otherwise print as a ceiling)
               prism_x(px - 5.7, px + 4.3, [(-54.5, P.PROBE_Z1 - 0.01), (py - 7.0, P.PROBE_Z1 - 0.01),
                                            (py - 7.0, P.PROBE_Z1 + (py - 7.0 + 54.5))])]
    # 5015 ear bosses (left): upper into the seat, lower tied to the face plate (under the fan) and the duct
    (e1y, e1z), (e2y, e2z) = P.blower_ears
    solids += [xcyl(e1y, e1z, x_bl, x_bl + 5.6, 8.0), box(x_bl, x_bl + 5.6, e1y - 4.0, yf + 0.01, e1z - 4.5, e1z + 4.0),
               xcyl(e2y, e2z, x_bl, x_bl + 5.6, 8.0), box(x_bl, x_bl + 5.0, -69.0, -61.0, -36.0, e2z),
               box(x_bl, -15.0, e2y, yb_fp, e2z - 4.0, zc - 20.0 - 0.5)]
    # duct + struts (left: spine bottom -> duct drop tube; right: probe arm -> right arm)
    solids += [duct_outer(P),
               box(-22.0, -17.5, -26.0, -22.5, -25.0, P.LEG_Z_BOT + 0.1),
               box(P.BLOWER_X0 + 1.0, -17.5, -26.0, -22.5, -25.0, P.blower_z0 - 0.2),
               box(14.5, 20.5, -34.5, -30.0, -33.0, P.PROBE_Z0 + 0.1)]
    body = union(solids)

    cuts = [duct_inner(P), _funnel_inner(P),
            # heatsink bay, open below so the hotend goes in from underneath
            box(-hw_in, hw_in, y_out - 0.5, hs_y_back, -60.0, P.ROOF_Z[0]),
            # side exhaust slots between the cheeks and the seat
            box(-hw_in - fw - 1.0, hw_in + fw + 1.0, P.CHEEK_Y1, hs_y_back, z_in0, P.ROOF_Z[0])]
    # belt channels (teeth added back after the cuts)
    belt_teeth = []
    ch_d = ym - ybf
    for zb in (P.Z_BELT_A, P.Z_BELT_B):
        z0, z1 = zb - 3.15, zb + 3.15
        for sgn in (-1, 1):
            xa, xb = sorted([sgn * 10.0, sgn * (P.SPINE_X + 1.0)])
            cuts.append(box(xa, xb, ybf, ym + 0.5, z0, z1))
            cuts.append(prism_x(xa, xb, [(ybf, z0 + 0.01), (ym + 0.5, z0 + 0.01), (ym + 0.5, z0 - ch_d - 0.5)]))
            for k in range(6):
                xt = sgn * (11.0 + 2.0 * k)
                belt_teeth.append(box(xt - 0.48, xt + 0.48, ybf - 0.15, ybf + 0.65, z0 + 0.05, z1 - 0.05))
    # M4 clearance + head counterbores in the seat (driven from the front through the 4010 bore, hotend out)
    for (sx, sz) in P.M4_SCREWS:
        cuts.append(teardrop_y(sx, sz, yf - 0.5, ym + 0.5, P.M4_CLEAR_D, up_z=-1.0))
        cuts.append(teardrop_y(sx, sz, hs_y_back - 1.0, yf + 0.01, P.M4_HEAD_D, up_z=-1.0))
    # coupler / PTFE through the roof
    cuts.append(zcyl(P.NOZZLE_X, ny, P.ROOF_Z[0] - 1.0, P.ROOF_Z[1] + 1.0, P.COUPLER_CLEAR_D))
    # heatsink inserts + M3x16 tip clearance
    for sgn in (-1, 1):
        vx = sgn * P.HS_BOLT_X
        cuts.append(teardrop_y(vx, P.HS_BOLT_Z, hs_y_back - 1.0, hs_y_back + P.HS_INSERT_DEPTH, P.HS_INSERT_D, up_z=-1.0))
        cuts.append(teardrop_y(vx, P.HS_BOLT_Z, hs_y_back - 1.0, hs_y_back + P.HS_INSERT_DEPTH + 1.2, P.M3_TIP_D, up_z=-1.0))
    # 4010 inserts (pressed in from the front) + M3x16 tip clearance
    for sx in (-1, 1):
        for sz in (-1, 1):
            fx, fz = sx * P.FAN4010_HOLE_DXY / 2.0, zc + sz * P.FAN4010_HOLE_DXY / 2.0
            cuts.append(ycyl(fx, fz, yfp - 1.0, yfp + P.M3_INSERT_DEPTH, P.M3_INSERT_D))
            cuts.append(ycyl(fx, fz, yfp - 1.0, yfp + P.M3_INSERT_DEPTH + 2.0, P.M3_TIP_D))
    # probe bore, locknut clearance above the ring, pinch slit, pinch bolt + nut (inboard)
    cuts += [zcyl(px, py, P.PROBE_Z0 - 1.0, P.PROBE_Z1 + 1.0, P.PROBE_BORE_D),
             zcyl(px, py, P.PROBE_Z1 + 0.01, P.SADDLE_Z1 + 1.0, P.PROBE_OUTER_D),
             # the ears follow the ring's 45 deg cone top inside its footprint (no flat ceiling when printed)
             zcyl(px, py, P.PROBE_Z1 - rr, P.PROBE_Z1 + 0.02, P.PROBE_OUTER_D + 0.02)
             - m3.Manifold.cylinder(rr + 0.02, P.PROBE_OUTER_D / 2.0 + 0.01, P.PROBE_BORE_D / 2.0 - 0.01, SEG).translate([px, py, P.PROBE_Z1 - rr]),
             box(px - 1.1, px + 1.1, -56.0, py, P.PROBE_Z0 - 1.0, P.PROBE_Z1 + 1.0),
             teardrop_x(P.PROBE_PINCH_Y, P.PROBE_PINCH_Z, px - 7.0, px + 6.0, P.M3_CLEAR_D, up_z=-1.0),
             hex_prism_x(P.PROBE_PINCH_Y, P.PROBE_PINCH_Z, px - 6.5, px - 5.7 + P.M3_NUT_H, P.M3_NUT_PRESS_AF, flat_top=True)]
    # 5015 ear inserts + M3x18 tip clearance
    for (ey, ez) in P.blower_ears:
        cuts.append(teardrop_x(ey, ez, x_bl - 0.1, x_bl + P.M3_INSERT_DEPTH, P.M3_INSERT_D, up_z=-1.0))
        cuts.append(teardrop_x(ey, ez, x_bl - 0.1, x_bl + 5.6 - 0.8, P.M3_TIP_D, up_z=-1.0))
    body = (body - union(cuts)) + union(belt_teeth)
    # 0.3 mm clear of the 5015's rear corner (it sits beside the left end of the spine)
    body = body - box(-60.0, x_bl + 0.3, P.BLOWER_YC - 27.0, P.BLOWER_YC + 25.3, P.blower_z0 + 0.01, P.BLOWER_ZC + 25.3)
    pieces = sorted(body.decompose(), key=lambda m: -m.volume())
    if len(pieces) > 1 and pieces[1].volume() > 1.0:
        raise RuntimeError(f"body splits into {len(pieces)} pieces: {[round(p.volume(), 1) for p in pieces]}")
    return pieces[0]


# --------------------------------------------------------------------------- Rear Y Sensorless Homing Stops (Rev 3)
def build_y_homing_bumper(P: ToolheadParams, side: str = "left"):
    """Rev 3 Inboard-Side Sensorless +Y Hard-Stop Bumper (`left` or `right`).

    Built in Y-rail local coordinates:
      x_local = 0 at Y-2020 extrusion center (+X = right; inboard is +X for left, -X for right)
      y_local = world Y (strike face at Y_BUMPER_STRIKE_Y = +187.85, rear brace at +195.00)
      z_local = Z above Y-2020 top face (Z = 0 is top of Y-2020, Z = -20 is bottom of Y-2020)

    Clearance guarantees (verified with real stock ZeroG XJoint + MGN12H carriage STLs):
      - Lower mounting foot (x_inboard = [10.0, 14.5], Z = [-16.0, +1.5]): bolts into inboard
        Y-2020 side T-slot (M5x10 + M5 T-nut at Z = -10.0) strictly BELOW the MGN12H carriage
        underside (+3.0 mm -> +1.5 mm vertical gap!).
      - Riser & elevated strike pad (x_inboard = [14.5, 23.0], Z = [-16.0, +26.5], Y = [187.85, 195.00]):
        sits +1.0 mm LATERALLY OUTSIDE the +-13.5 mm MGN12H carriage AND rises to Z = +14.5..+26.5
        (+1.5 mm ABOVE carriage top) where it meets the solid rear wall of stock XJoint_Bottom
        (x_inboard = [-6.36, +24.06], Z = [+13.0, +29.85], Y_rel = +14.00) dead-flat!
      - Braced solidly against the Rear Stepper Tower front face at Y = +195.00!
      - +21.0 mm clear of both Y-belts (which run on the outboard side at x_inboard = -7.88..-6.50)!
      - Print orientation: Flat on its inboard face (x_inboard = 23.0 on bed -> 0.0 mm^2 support!).
    """
    y0 = P.Y_BUMPER_STRIKE_Y     # 187.85
    y1 = P.Y_BUMPER_REAR_Y       # 195.00 (7.15 mm solid strike block!)
    y_foot1 = 199.85             # 12.0 mm long side-slot foot under Rear Stepper Tower (clears rear X-2020 at +200!)
    x0 = P.Y_BUMPER_X_INB0       # 14.5 (+1.0 mm clear of MGN12H carriage at +13.5!)
    x1 = P.Y_BUMPER_X_INB1       # 23.0

    # Build in LEFT local coords (inboard = +X)
    # 1. Lower inboard Y-2020 T-slot mounting foot (strictly Z <= +1.5 -> +1.5 mm under MGN12H carriage!)
    foot = box(10.0, x1, y0, y_foot1, -16.0, 1.5)
    # 2. Vertical riser & strike column completely BESIDE MGN12H carriage (x_inboard = [14.5, 23.0])
    #    Braced flat against Rear Stepper Tower at Y = +195.00; full height Z = -16.0 .. +26.5!
    strike_col = box(x0, x1, y0, y1, -16.0, P.Y_BUMPER_PAD_Z1)
    # 3. 45-deg rear stiffening gusset on the outboard-free zone below Z=+1.5 (already solid in foot!)
    body = union([foot, strike_col])
    # M5 side-slot bolt hole (Ø5.4 mm) + M5 SHCS counterbore (Ø9.2 mm from x=16.5..24 -> leaves 6.5 mm solid under head!)
    # Centered at Y = (y0 + y_foot1)/2 = 193.85, Z = -10.0 (dead center of Y-2020 inboard T-slot!)
    yc_bolt = (y0 + y_foot1) / 2.0
    cuts = [
        xcyl(yc_bolt, -10.0, 9.0, x1 + 1.0, 5.4),
        xcyl(yc_bolt, -10.0, 16.5, x1 + 1.0, 9.2),
    ]
    B = body - union(cuts)
    if side == "right":
        B = B.mirror([1, 0, 0])
    return B


# --------------------------------------------------------------------------- Optional 5mm -> 3mm Idler Bushings
def build_idler_bushing(height=30.0, od=4.95, id_=3.25):
    return zcyl(0.0, 0.0, 0.0, height, od) - zcyl(0.0, 0.0, -0.5, height + 0.5, id_)



# --------------------------------------------------------------------------- Build All
RETIRED = ("p1b_front_body", "p3_uniflow_5015_hollow_duct", "p4_rear_blower_bracket", "rb_right_brace_module",
           "w_connector_plate", "p1a_carriage_block", "p1b_core", "h_hotend_module", "pr_m12_probe_module",
           "p2_cr10_4010_shroud", "p3_dual_jet_duct", "p4_blower_shelf", "top_mount_carriage_block", "top_mount_core",
           "heatsink_mount", "probe_mount", "heatsink_fan_mount", "part_cooling_duct", "blower_mount", "toolhead_cover",
           "toolhead_fan_shroud")


def build_all(out_dir=None, P=None):
    P = P or ToolheadParams()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = out_dir or os.path.join(root, "stl", "toolhead")
    os.makedirs(out_dir, exist_ok=True)

    installed = {
        "toolhead_carriage_block": build_carriage_block(P),
        "toolhead_body": build_body(P),
        "y_homing_bumper_left": build_y_homing_bumper(P, "left"),
        "y_homing_bumper_right": build_y_homing_bumper(P, "right"),
        "idler_bushing_5to3_30mm_x8": build_idler_bushing(height=30.0),
    }
    rot = {
        "toolhead_carriage_block": [180, 0, 0],       # saddle top on the bed
        "toolhead_body": [180, 0, 0],                 # top plate on the bed
        "y_homing_bumper_left": [0, 90, 0],
        "y_homing_bumper_right": [0, -90, 0],
        "idler_bushing_5to3_30mm_x8": [0, 0, 0],
    }
    printed = {k: drop_to_bed(M.rotate(rot[k])) for k, M in installed.items()}
    # support blocker for the body's duct, in the body's print frame (used by cad/slice_x1c.py, not printed)
    rb = installed["toolhead_body"].rotate(rot["toolhead_body"]).bounding_box()
    blocker = duct_support_blocker(P).rotate(rot["toolhead_body"]).translate(
        [-(rb[0] + rb[3]) / 2.0, -(rb[1] + rb[4]) / 2.0, -rb[2]])
    os.makedirs(os.path.join(out_dir, "slicer"), exist_ok=True)
    to_trimesh(blocker).export(os.path.join(out_dir, "slicer", "toolhead_body_duct_support_blocker.stl"))
    for old in RETIRED:
        for suf in (".stl", "_installed.stl"):
            if os.path.exists(os.path.join(out_dir, old + suf)):
                os.remove(os.path.join(out_dir, old + suf))

    info = {"params": asdict(P), "parts": {}}
    for name, M in installed.items():
        ti = to_trimesh(M)
        tp = to_trimesh(printed[name])
        ti.export(os.path.join(out_dir, f"{name}_installed.stl"))
        tp.export(os.path.join(out_dir, f"{name}.stl"))
        info["parts"][name] = {
            "volume_cm3": round(M.volume() / 1000.0, 2),
            "watertight": bool(tp.is_watertight),
            "genus": int(M.genus()),
            "bounds_installed_min": [round(float(v), 2) for v in ti.bounds[0]],
            "bounds_installed_max": [round(float(v), 2) for v in ti.bounds[1]],
            "extents_print": [round(float(v), 2) for v in tp.extents],
        }
        print(f"Built {name:30s} | vol={info['parts'][name]['volume_cm3']:5.2f} cm3 "
              f"| wt={info['parts'][name]['watertight']} | print_ext={info['parts'][name]['extents_print']}")

    with open(os.path.join(out_dir, "build_info.json"), "w") as f:
        json.dump(info, f, indent=2)
    return P, installed, printed, info


if __name__ == "__main__":
    build_all()
