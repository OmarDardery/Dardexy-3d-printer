"""ZeroG Mercury One.1 + HyperCube 300 V2 (3x MGN12H) — Parametric Toolhead CAD.

Coordinate system (installed toolhead local frame, mm):
  X = 0    : nozzle & MGN12H carriage centerline (+X = right, -X = left)
  Y = 0    : 2020 X-gantry beam centerline (-Y = front, +Y = rear)
  Z = 0    : bottom face of the 2020 X-gantry beam (+Z = up)

Exact Mercury One.1 belt datums verified from official ZeroG
`mercury_235_assembly.step` (ZeroGDesign/docs gh-pages docs/assets/stl/m1_1/):
  - 2020 X-Gantry Beam : Y = [-10.0, +10.0], Z = [0.0, +20.0]
  - MGN12H Rail        : Y = [-6.0, +6.0],   Z = [+20.0, +28.0]
  - MGN12H Carriage    : X = [-22.7, +22.7], Y = [-13.5, +13.5], Z = [+23.0, +33.0]
  - Belt Y-Plane       : Y = [-21.58, -20.20] (center Y_BELT = -20.890 mm, teeth face -Y)
  - Lower Belt A       : Z = [+2.0, +8.0]    (center Z_BELT_A = +5.000 mm)
  - Upper Belt B       : Z = [+12.0, +18.0]  (center Z_BELT_B = +15.000 mm)

Generates watertight, print-oriented STLs in `stl/toolhead/` (and `*_installed.stl`):
  1. p1_unified_top_front_body.stl   — Top MGN12H saddle + front spine w/ GT2 belt teeth
                                       + rear E3D V6 groove cradle + M12 split clamp
                                       + 5015 & duct mounting flange
  2. p1b_2screw_belt_clamp.stl       — 2-screw front-of-2020 Mercury One.1 belt clamp plate
  3. p2_merged_v6_4010_shroud.stl    — Merged front E3D V6 groove clamp + 4010 heatsink shroud
  4. p3_uniflow_5015_hollow_duct.stl — Smooth hollow 5015 part-cooling duct (1.6 mm walls)
  5. idler_bushing_5to3_x8.stl       — Optional 5 mm OD -> 3 mm ID sleeve bushing for reusing
                                       HyperCube 300 V2 3 mm-bore idlers in stock ZeroG towers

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
    BEAM_H: float = 20.0
    BEAM_W: float = 20.0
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
    M3_NUT_AF: float = 5.70       # M3 hex nut across-flats (5.5 nominal + 0.2 clearance)
    M3_NUT_H: float = 2.60        # M3 hex nut trap depth (2.4 nominal + 0.2 clearance)

    # --- P1 Top Saddle & Front Spine ---
    SADDLE_Z1: float = 38.0       # 5.0 mm saddle thickness above MGN12H top (Z=33) -> M3x8 fits cleanly
    SADDLE_X: float = 23.0        # Half-width (46 mm total)
    SADDLE_Y_BACK: float = 15.0
    SPINE_Y_FRONT: float = -26.6  # Front face of spine (-26.6 .. -20.35; 5.02 mm solid ahead of belt)
    SPINE_X: float = 22.0         # Half-width (44 mm total; clamps belts from |X|=10..22 = 6 GT2 teeth)
    SPINE_Z_BOT: float = -6.0

    # --- P1b Belt Clamp Plate (sits behind belts, clears 2020 beam at Y=-10 & MGN12H at Y=-13.5) ---
    CLAMP_Y_BACK: float = -14.7   # +4.7 mm clear of 2020 beam, +1.2 mm clear of MGN12H carriage
    CLAMP_Z0: float = 0.0
    CLAMP_Z1: float = 20.0
    CLAMP_SCREW_X: float = 16.0   # 2x M3x10/12 at X = +-16.0, Z = +10.0 (midway between Belt A & B)
    CLAMP_SCREW_Z: float = 10.0

    # --- E3D V6 Hotend (shifted -6.0 mm in Y to clear true Mercury One.1 belts) ---
    NOZZLE_X: float = 0.0
    NOZZLE_Y: float = -39.0       # +1.25 mm clear behind Ø22.3 heatsink fins from spine Y=-26.6
    V6_COLLAR_BOT_Z0: float = 10.0
    V6_NECK_Z0: float = 13.0
    V6_NECK_Z1: float = 19.0
    V6_COLLAR_TOP_Z1: float = 22.7
    V6_COLLAR_D: float = 16.3     # 16.0 nominal + 0.3 clearance
    V6_NECK_D: float = 12.3       # 12.0 nominal + 0.3 clearance
    V6_CLAMP_X: float = 16.0      # Half-width of V6 groove clamp
    V6_BOLT_X: float = 12.0       # 2x M3x20 clamp bolts at X = +-12.0, Z = +16.25
    V6_BOLT_Z: float = 16.25
    V6_SPLIT_GAP: float = 0.40    # Pinch gap between P1 and P2 at Y = NOZZLE_Y

    # --- P2 Merged V6 Clamp + 4010 Heatsink Shroud ---
    FAN4010_Y_FRONT: float = -54.5  # Faceplate Y = -54.5 .. -51.5 (3.0 mm thick)
    FAN4010_THICK: float = 3.0
    FAN4010_Z_CTR: float = -3.0     # Covers Z = -23.0 .. +17.0 (heatsink fins Z = -16 .. +10)
    FAN4010_BORE_D: float = 38.0    # Open circular bore (zero blockage)
    FAN4010_HOLE_DXY: float = 32.0  # 32 x 32 mm M3 pattern (X=+-16, Z=-19 / +13)
    BAFFLE_Z0: float = -18.8
    BAFFLE_Z1: float = -16.8
    HEATBREAK_CUTOUT_D: float = 14.0

    # --- Mirrored 5015 Radial Blower (mounted on P1 right flange, intake facing +X) ---
    FLANGE_X0: float = 20.8       # +0.8 mm clear of P2 faceplate (X=+20.0)
    FLANGE_X1: float = 24.3       # 3.5 mm thick; 5015 sits at X = +24.3 .. +39.3
    BLOWER_Y_CTR: float = -47.5   # Scroll R=25 -> rear edge Y=-22.5 (+0.92 mm clear of belts Y=-21.58)
    BLOWER_Z_CTR: float = 11.5
    BLOWER_EAR1: tuple = (-67.5, 32.0)   # Top-Front ear (Y, Z)
    BLOWER_EAR2: tuple = (-27.5, -7.0)   # Bot-Rear ear (Y, Z)
    BLOWER_OUT_X_CTR: float = 31.8       # 24.3 + 7.5
    BLOWER_OUT_Y_CTR: float = -62.5      # -47.5 - 15.0 (20 mm wide: -72.5 .. -52.5)
    BLOWER_OUT_Z: float = -13.5

    # --- P3 Uniflow Hollow 5015 Duct ---
    DUCT_WALL: float = 1.60       # 4 perimeters @ 0.40 mm line width
    DUCT_INLET_W: float = 15.4    # X inner width (15.0 blower + 0.4)
    DUCT_INLET_L: float = 20.4    # Y inner length (20.0 blower + 0.4)
    DUCT_OUT_X: float = 18.5      # +3.0 mm thermal clearance from heater block (even w/ silicone sock)
    DUCT_OUT_Y: float = -39.0     # Aligned with nozzle Y
    DUCT_OUT_Z: float = -29.0     # Lowest outer lip ~Z=-33.0 (+2.5 mm safely above nozzle tip Z=-35.5)
    DUCT_OUT_W: float = 16.0      # Converging slot width along Y
    DUCT_OUT_H: float = 4.5       # Converging slot height
    DUCT_MOUNT_Z: float = -15.5   # 2x M3x8 bolts below 5015 body (Z=-13.5) and above front 2020 (Z=-19.85)
    DUCT_MOUNT_YS: tuple = (-44.0, -31.0)

    # --- M12 Inductive Probe Split Clamp (left side of P1) ---
    PROBE_X: float = -28.0        # Probe offset from nozzle: X = -28.0, Y = 0.0
    PROBE_Y: float = -39.0
    PROBE_BORE_D: float = 12.3
    PROBE_OUTER_D: float = 19.0
    PROBE_Z0: float = -6.0
    PROBE_Z1: float = 6.0
    PROBE_PINCH_X: float = -39.5
    PROBE_PINCH_Z: float = 0.0

    @property
    def clamp_y_mate(self):
        """Mating plane between P1 belt-clamp surround and P1b plate."""
        # Belt sits at Y = Y_BELT +- BELT_T/2 = [-21.58, -20.20].
        # Channel floor in P1 is at Y_BELT - BELT_T/2 (-21.58).
        # Mating face is at Y_BELT + BELT_T/2 - BELT_SQUEEZE (-20.35).
        return self.Y_BELT + self.BELT_T / 2.0 - self.BELT_SQUEEZE

    @property
    def belt_y_front(self):
        return self.Y_BELT - self.BELT_T / 2.0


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
    """Hexagon prism along Y with across-flats `af`."""
    r = af / math.sqrt(3.0)
    c = m3.Manifold.cylinder(y1 - y0, r, r, 6)
    if flat_top:
        c = c.rotate([0, 0, 30])
    return c.rotate([-90, 0, 0]).translate([x, y0, z])


def hex_prism_x(y, z, x0, x1, af, flat_top=True):
    """Hexagon prism along X with across-flats `af`."""
    r = af / math.sqrt(3.0)
    c = m3.Manifold.cylinder(x1 - x0, r, r, 6)
    if flat_top:
        c = c.rotate([0, 0, 30])
    return c.rotate([0, 90, 0]).translate([x0, y, z])


def hex_prism_z(x, y, z0, z1, af):
    r = af / math.sqrt(3.0)
    return m3.Manifold.cylinder(z1 - z0, r, r, 6).translate([x, y, z0])


def teardrop_y(x, z, y0, y1, d, up_z=-1.0, seg=SEG):
    """Horizontal hole along Y with 45-degree teardrop tip toward `up_z` (+1 or -1 in Z)."""
    r = d / 2.0
    tip = m3.Manifold.cylinder(y1 - y0, 0.02, 0.02, 8).rotate([-90, 0, 0]).translate(
        [x, y0, z + up_z * r * math.sqrt(2.0)])
    return m3.Manifold.batch_hull([ycyl(x, z, y0, y1, d, seg), tip])


def teardrop_x(y, z, x0, x1, d, up_z=-1.0, seg=SEG):
    """Horizontal hole along X with 45-degree teardrop tip toward `up_z` (+1 or -1 in Z)."""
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


# --------------------------------------------------------------------------- P1: Unified Body
def build_p1(P: ToolheadParams):
    """P1: Unified Top MGN12H Saddle + Front Spine w/ GT2 Teeth + Rear V6 Cradle
    + M12 Inductive Probe Split Clamp + Mirrored 5015 & Duct Right Flange.

    Print orientation: UPSIDE-DOWN (Z = SADDLE_Z1 = +38.0 flat on the build plate).
    All horizontal holes use teardrops pointing -Z (which is +Z in print orientation).
    """
    yf = P.SPINE_Y_FRONT          # -26.6
    ym = P.clamp_y_mate           # -20.35 (mating face with P1b)
    ybf = P.belt_y_front          # -21.58 (front face of belt = channel floor)
    ny = P.NOZZLE_Y               # -39.0
    y_split_rear = ny + P.V6_SPLIT_GAP / 2.0   # -38.8

    # 1. Top MGN12H Saddle (Z = +33.0 .. +38.0, 5.0 mm thick)
    #    Covers full MGN12H top face and bridges cleanly to front spine and right flange
    saddle = box(-P.SADDLE_X, P.FLANGE_X1, yf, P.SADDLE_Y_BACK, P.CARRIAGE_Z1, P.SADDLE_Z1)

    # 2. Front Spine (Z = -6.0 .. +33.0)
    #    - Above belts (Z = +20.0 .. +33.0): extends back to ym (-20.35), plus rear stiffener
    #      shelf between Y=-20.35..-14.7 (+1.2 mm clear of MGN12H at -13.5, +2.0 mm above Belt B!)
    #    - Clamp zone (Z = 0.0 .. +20.0): Y = yf .. ym (-26.6 .. -20.35), with GT2 channels cut below
    #    - Lower spine (Z = -6.0 .. 0.0): Y = yf .. -22.5 (+0.92 mm clear in front of belts)
    spine_clamp = box(-P.SPINE_X, P.SPINE_X, yf, ym, P.CLAMP_Z0, P.CARRIAGE_Z1 + 0.01)
    spine_lower = box(-P.SPINE_X, P.FLANGE_X0 + 0.01, yf, -22.5, P.SPINE_Z_BOT, P.CLAMP_Z0 + 0.01)
    # Upper-rear stiffening web above P1b (Z = +20.2 .. +33.0, clears MGN12H at Y=-13.5 by 1.2 mm)
    # 45-deg chamfer from (Y=-14.7, Z=+33.0) to (Y=-20.35, Z=+27.35) -> zero overhang upside-down!
    spine_upper_rib = prism_x(-P.SPINE_X, P.SPINE_X, [
        (ym - 0.01, P.CARRIAGE_Z1 + 0.01),
        (P.CLAMP_Y_BACK, P.CARRIAGE_Z1 + 0.01),
        (P.CLAMP_Y_BACK, 26.5),
        (ym - 0.01, 20.85),
    ])

    # 3. Rear E3D V6 Groove Cradle (Z = +10.0 .. +22.7, Y = -38.8 .. -26.6, X = -16 .. +16)
    v6_rear_block = box(-P.V6_CLAMP_X, P.V6_CLAMP_X, y_split_rear, yf + 0.01,
                        P.V6_COLLAR_BOT_Z0, P.V6_COLLAR_TOP_Z1)
    # 45-degree support-free transition ramps ABOVE V6 cradle (Z = +22.7 .. +35.0)
    # Left & right wings clear of the Ø12 mm Bowden collet keepout cylinder at (0, -39.0)!
    ramp_dy = yf - y_split_rear   # 12.2 mm
    v6_ramp_L = prism_x(-P.V6_CLAMP_X, -6.5, [
        (y_split_rear, P.V6_COLLAR_TOP_Z1 - 0.01),
        (yf + 0.01, P.V6_COLLAR_TOP_Z1 - 0.01),
        (yf + 0.01, P.V6_COLLAR_TOP_Z1 + ramp_dy),
    ])
    v6_ramp_R = prism_x(6.5, P.V6_CLAMP_X, [
        (y_split_rear, P.V6_COLLAR_TOP_Z1 - 0.01),
        (yf + 0.01, P.V6_COLLAR_TOP_Z1 - 0.01),
        (yf + 0.01, P.V6_COLLAR_TOP_Z1 + ramp_dy),
    ])
    # Center ramp behind the Bowden collet (stops at Y = ny + 6.2 = -32.8 -> Ø12.4 mm collet room!)
    y_collet_back = ny + 6.2
    v6_ramp_C = prism_x(-6.6, 6.6, [
        (y_collet_back, P.V6_COLLAR_TOP_Z1 - 0.01),
        (yf + 0.01, P.V6_COLLAR_TOP_Z1 - 0.01),
        (yf + 0.01, P.V6_COLLAR_TOP_Z1 + (yf - y_collet_back)),
    ])

    # 4. Mirrored 5015 + P3 Duct Right Flange (X = +20.8 .. +24.3)
    #    - Reaches Z = +38.0 (flat on print bed upside-down!)
    #    - Rear edge at Y = -22.5 (+0.92 mm clear of belts at Y = -21.58!)
    #    - Front edge: Y = -73.0 at Z = +26.5..+38.0 (Top-Front 5015 ear at Y=-67.5, Z=+32.0),
    #      then 45-deg sweep back to Y = -49.0 at Z = +2.5, then vertical down to Z = -18.5
    #      (supports Bot-Rear 5015 ear at Y=-27.5, Z=-7.0 & 2x P3 duct screws at Z=-15.5)
    flange_upper = box(P.FLANGE_X0, P.FLANGE_X1, -73.0, -22.5, 26.5, P.SADDLE_Z1)
    flange_sweep = prism_x(P.FLANGE_X0, P.FLANGE_X1, [
        (-73.0, 26.51),
        (-22.5, 26.51),
        (-22.5, 2.5),
        (-49.0, 2.5),
    ])
    flange_lower = box(P.FLANGE_X0, P.FLANGE_X1, -49.0, -22.5, -18.5, 2.51)
    # Tie bridge between spine (X=+22.0) and flange (X=+20.8..+24.3) at Y = -26.6 .. -22.5
    flange_tie = box(P.FLANGE_X0 - 2.0, P.FLANGE_X1, yf, -22.5, P.SPINE_Z_BOT, P.SADDLE_Z1)
    # Local 5.0 mm captive-nut bosses on the -X inboard face of the flange (X = +19.3 .. +20.81)
    # at the 2x 5015 ears and 2x P3 duct bolts (all completely clear of P2 and V6!)
    nut_bosses = []
    for (ey, ez) in [P.BLOWER_EAR1, P.BLOWER_EAR2,
                     (P.DUCT_MOUNT_YS[0], P.DUCT_MOUNT_Z), (P.DUCT_MOUNT_YS[1], P.DUCT_MOUNT_Z)]:
        # Cylindrical boss + 45-deg print chamfer toward +Z (downward in upside-down print)
        b_rad = 4.8
        nut_bosses.append(xcyl(ey, ez, P.FLANGE_X0 - 1.5, P.FLANGE_X0 + 0.02, 2.0 * b_rad))
        nut_bosses.append(prism_y(ey - b_rad, ey + b_rad, [
            (P.FLANGE_X0 - 1.5, ez),
            (P.FLANGE_X0 + 0.02, ez),
            (P.FLANGE_X0 + 0.02, ez + b_rad + 1.6),
            (P.FLANGE_X0 - 1.5, ez + b_rad * 0.4),
        ]))

    # 5. M12 Inductive Probe Split-Clamp C-Ring (X = -28.0, Y = -39.0, Z = -6.0 .. +6.0)
    m12_ring = zcyl(P.PROBE_X, P.PROBE_Y, P.PROBE_Z0, P.PROBE_Z1, P.PROBE_OUTER_D)
    # Bridge arm connecting C-ring cleanly back to front spine (Y = -33.0 .. -22.5 -> +0.92 mm clear of belts!)
    m12_arm = box(-25.5, -16.0, -34.5, -22.5, P.PROBE_Z0, P.PROBE_Z1)
    # 45-deg vertical gusset behind the M12 probe locknut keepout (keepout R=10.5 around (-28, -39) -> Y > -28.5)
    m12_gusset = prism_y(-26.6, -22.5, [
        (-25.5, P.PROBE_Z1 - 0.01),
        (-16.0, P.PROBE_Z1 - 0.01),
        (-16.0, P.PROBE_Z1 + 10.0),
    ])
    # Split clamp pinch ears on -X side (front ear 3.2 mm, rear ear 4.6 mm for captive M3 hex nut)
    m12_ear_f = box(-43.0, -35.5, P.PROBE_Y - 4.3, P.PROBE_Y - 1.1, P.PROBE_Z0, P.PROBE_Z1)
    m12_ear_r = box(-43.0, -35.5, P.PROBE_Y + 1.1, P.PROBE_Y + 5.7, P.PROBE_Z0, P.PROBE_Z1)

    solid = union([
        saddle, spine_clamp, spine_lower, spine_upper_rib,
        v6_rear_block, v6_ramp_L, v6_ramp_R, v6_ramp_C,
        flange_upper, flange_sweep, flange_lower, flange_tie,
        m12_ring, m12_arm, m12_gusset, m12_ear_f, m12_ear_r,
    ] + nut_bosses)

    # --- SUBTRACTIONS ---
    cuts = []
    # A. 4x MGN12H top mounting bolts (X = +-10, Y = +-10, vertical Z = +33..+38)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cuts.append(zcyl(sx * P.CARRIAGE_HOLE_DX / 2.0, sy * P.CARRIAGE_HOLE_DY / 2.0,
                             P.CARRIAGE_Z1 - 1.0, P.SADDLE_Z1 + 1.0, P.M3_CLEAR_D))

    # B. Belt channels on rear of spine (|X| = 10.0 .. 23.0, Y = ybf .. ym+0.5, Z_A & Z_B +- 3.2 mm)
    #    With 45-deg chamfer on top (in print coords = Z_min in installed coords) for zero overhang!
    belt_teeth = []
    ch_d = ym - ybf   # 1.23 mm
    for zc in (P.Z_BELT_A, P.Z_BELT_B):
        z0, z1 = zc - 3.15, zc + 3.15
        for sgn in (-1, 1):
            xa, xb = sorted([sgn * 10.0, sgn * (P.SPINE_X + 1.0)])
            cuts.append(box(xa, xb, ybf, ym + 0.5, z0, z1))
            # 45-deg chamfer at z1 (which is bottom in upside-down print) -> wait: in upside-down print,
            # z decreases as layers go up! So z1 (higher installed Z) is printed FIRST, and z0 (lower installed Z)
            # is the ceiling overhang! Chamfer z0 downward by ch_d (1.23 mm) so ceiling is 45 deg!
            cuts.append(prism_x(xa, xb, [
                (ybf, z0 + 0.01),
                (ym + 0.5, z0 + 0.01),
                (ym + 0.5, z0 - ch_d - 0.5),
            ]))
            # GT2 2.0 mm-pitch teeth ribs protruding +Y from ybf (-21.58) to ybf + 0.65 (-20.93)
            # (6 teeth per side: |X| = 11, 13, 15, 17, 19, 21)
            for k in range(6):
                xt = sgn * (11.0 + 2.0 * k)
                belt_teeth.append(box(xt - 0.48, xt + 0.48, ybf - 0.15, ybf + 0.65, z0 + 0.05, z1 - 0.05))

    # C. 2x Belt Clamp M3 bolts at X = +-16.0, Z = +10.0 (horizontal along Y)
    #    Circular Ø3.3 shank stays strictly within Z=8.35..11.65 (clear of Belt A Z<=8 & Belt B Z>=12!)
    #    Flush front counterbore Ø6.1 x 3.0 mm (leaves 3.25 mm solid plastic under head!)
    for sgn in (-1, 1):
        bx = sgn * P.CLAMP_SCREW_X
        cuts.append(ycyl(bx, P.CLAMP_SCREW_Z, yf - 1.0, ym + 1.0, P.M3_CLEAR_D))
        cuts.append(teardrop_y(bx, P.CLAMP_SCREW_Z, yf - 1.0, yf + 3.0, P.M3_HEAD_D, up_z=-1.0))

    # D. E3D V6 True Cylindrical Groove Mount Cavity (centered at X=0, Y=NOZZLE_Y=-39.0)
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_COLLAR_BOT_Z0 - 0.5, P.V6_NECK_Z0 + 0.02, P.V6_COLLAR_D))
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_NECK_Z0 - 0.1, P.V6_NECK_Z1 + 0.1, P.V6_NECK_D))
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_NECK_Z1 - 0.02, P.V6_COLLAR_TOP_Z1 + 0.5, P.V6_COLLAR_D))
    # Bowden PTFE collet vertical clearance cylinder above V6 groove top (Ø12.2 mm)
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_COLLAR_TOP_Z1 - 0.1, P.SADDLE_Z1 + 1.0, 12.2))

    # E. 2x Front E3D V6 Clamp Bolts (X = +-12.0, Z = +16.25) + Side-Entry Captive M3 Nut Traps!
    #    Nut trap sits at Y = -30.5 .. -27.7 (well in front of spine Y=-26.6 & +6.1 mm ahead of Belt B!)
    for sgn in (-1, 1):
        vx = sgn * P.V6_BOLT_X
        cuts.append(teardrop_y(vx, P.V6_BOLT_Z, y_split_rear - 1.0, -25.5, P.M3_CLEAR_D, up_z=-1.0))
        # Captive M3 hex nut pocket + side insertion slot from outer edge X = +-16.0
        y_nut0, y_nut1 = -30.5, -30.5 + P.M3_NUT_H + 0.2   # -30.5 .. -27.7 (2.8 mm)
        cuts.append(hex_prism_y(vx, P.V6_BOLT_Z, y_nut0, y_nut1, P.M3_NUT_AF, flat_top=True))
        xa, xb = sorted([vx, sgn * (P.V6_CLAMP_X + 1.0)])
        cuts.append(box(xa, xb, y_nut0, y_nut1, P.V6_BOLT_Z - P.M3_NUT_AF / 2.0, P.V6_BOLT_Z + P.M3_NUT_AF / 2.0))

    # F. 2x Mirrored 5015 Blower Bolts + Captive M3 Nut Traps on -X boss face
    #    + 2x P3 Duct Bolts + Captive M3 Nut Traps on -X boss face
    for (ey, ez) in [P.BLOWER_EAR1, P.BLOWER_EAR2,
                     (P.DUCT_MOUNT_YS[0], P.DUCT_MOUNT_Z), (P.DUCT_MOUNT_YS[1], P.DUCT_MOUNT_Z)]:
        cuts.append(teardrop_x(ey, ez, P.FLANGE_X0 - 2.5, P.FLANGE_X1 + 1.0, P.M3_CLEAR_D, up_z=-1.0))
        cuts.append(hex_prism_x(ey, ez, P.FLANGE_X0 - 2.0, P.FLANGE_X0 - 1.5 + P.M3_NUT_H,
                                P.M3_NUT_AF, flat_top=True))

    # G. M12 Inductive Probe Bore + Split Gap + Pinch Bolt + Captive M3 Nut Trap
    cuts.append(zcyl(P.PROBE_X, P.PROBE_Y, P.PROBE_Z0 - 1.0, P.PROBE_Z1 + 1.0, P.PROBE_BORE_D))
    # Full vertical keepout above M12 ring for probe body/locknut (R=9.8 mm above Z=+6.0 -> never intersects anything!)
    cuts.append(zcyl(P.PROBE_X, P.PROBE_Y, P.PROBE_Z1 + 0.01, P.SADDLE_Z1 + 2.0, 19.6))
    # Split slot on -X side
    cuts.append(box(-44.0, P.PROBE_X, P.PROBE_Y - 1.1, P.PROBE_Y + 1.1, P.PROBE_Z0 - 1.0, P.PROBE_Z1 + 1.0))
    # M3 pinch bolt along Y at X = -39.5, Z = 0.0 + rear captive hex nut trap
    cuts.append(teardrop_y(P.PROBE_PINCH_X, P.PROBE_PINCH_Z, P.PROBE_Y - 6.0, P.PROBE_Y + 7.0,
                           P.M3_CLEAR_D, up_z=-1.0))
    cuts.append(hex_prism_y(P.PROBE_PINCH_X, P.PROBE_PINCH_Z,
                            P.PROBE_Y + 5.7 - P.M3_NUT_H, P.PROBE_Y + 6.5, P.M3_NUT_AF, flat_top=True))

    P1 = (solid - union(cuts)) + union(belt_teeth)
    # Clip cleanly at Z <= SADDLE_Z1 so the entire top saddle & flange sit dead flat on the print bed
    P1 = P1 ^ box(-60.0, 40.0, -85.0, 25.0, -30.0, P.SADDLE_Z1)
    return P1


# --------------------------------------------------------------------------- P1b: 2-Screw Belt Clamp
def build_p1b(P: ToolheadParams):
    """P1b: 2-Screw Front-of-2020 Mercury One.1 Belt Clamp Plate.

    Clamps both Lower Belt A (Z=+5) and Upper Belt B (Z=+15) squarely against P1's
    GT2 comb teeth with 2x M3x10/12 SHCS at X = +-16.0, Z = +10.0 and captive M3 hex nuts.
    Clears 2020 X-beam (Y=-10.0) by +4.7 mm and MGN12H carriage (Y=-13.5) by +1.2 mm.

    Print orientation: Flat on clamping face (Y = clamp_y_mate on the bed, nut traps UP).
    """
    ym = P.clamp_y_mate    # -20.35
    yb = P.CLAMP_Y_BACK    # -14.70 (5.65 mm thick)

    plate = box(-P.SPINE_X, P.SPINE_X, ym, yb, P.CLAMP_Z0, P.CLAMP_Z1)
    cuts = []
    for sgn in (-1, 1):
        bx = sgn * P.CLAMP_SCREW_X
        cuts.append(ycyl(bx, P.CLAMP_SCREW_Z, ym - 1.0, yb + 1.0, P.M3_CLEAR_D))
        cuts.append(hex_prism_y(bx, P.CLAMP_SCREW_Z, yb - P.M3_NUT_H, yb + 0.5, P.M3_NUT_AF, flat_top=True))
    return plate - union(cuts)


# --------------------------------------------------------------------------- P2: Merged V6 + 4010 Shroud
def build_p2(P: ToolheadParams):
    """P2: Merged Front E3D V6 Groove Clamp + 4010 Axial Heatsink Fan Shroud.

    - Front 4010 faceplate: 40x40x3 mm at Y = -54.5 .. -51.5, Ø38.0 mm open circular bore
    - Merge collar strictly above Z = +16.2 mm (zero bore blockage!), flush to front face
      so printing front-face-down is 100% support-free!
    - True cylindrical front E3D V6 groove mount (Ø16.3 collars / Ø12.3 neck)
    - Side airflow guide walls + bottom thermal baffle with Ø14.0 mm heatbreak cutout

    Print orientation: Front 4010 faceplate FLAT ON THE BED (rotated +90 deg around X).
    """
    yf = P.FAN4010_Y_FRONT          # -54.5
    yb_fp = yf + P.FAN4010_THICK    # -51.5
    ny = P.NOZZLE_Y                 # -39.0
    y_split_front = ny - P.V6_SPLIT_GAP / 2.0   # -39.2
    zc = P.FAN4010_Z_CTR            # -3.0
    z_fp0, z_fp1 = zc - 20.0, zc + 20.0         # -23.0 .. +17.0

    # 1. 4010 Front Faceplate (40 x 40 x 3 mm)
    faceplate = box(-20.0, 20.0, yf, yb_fp, z_fp0, z_fp1)

    # 2. Top Merge Collar (Z = +16.2 .. +22.7, flush with front face Y = -54.5 for support-free printing!)
    #    Strictly above the Ø38.0 bore (top of bore is Z = -3.0 + 19.0 = +16.0 -> 0.0 mm blockage!)
    merge_collar = box(-P.V6_CLAMP_X, P.V6_CLAMP_X, yf, -45.5, 16.2, P.V6_COLLAR_TOP_Z1)

    # 3. Front E3D V6 Groove Clamp Block (Y = -48.0 .. -39.2, Z = +10.0 .. +22.7)
    #    Side wings bridge smoothly from faceplate (Y=-51.5) to V6 clamp outside the Ø38 bore
    #    (the Ø38 circular bore cut below guarantees 0.0 mm bore blockage!)
    v6_front_block = box(-P.V6_CLAMP_X, P.V6_CLAMP_X, -48.0, y_split_front,
                         P.V6_COLLAR_BOT_Z0, P.V6_COLLAR_TOP_Z1)
    v6_bridge = box(-17.7, 17.7, yb_fp - 0.01, -47.99, 10.0, 16.25)

    # 4. Side Airflow Baffles (X = +-15.3 .. +-17.7, Z = -18.8 .. +16.5, Y = -51.5 .. -43.5)
    side_L = box(-17.7, -15.3, yb_fp - 0.01, -43.5, P.BAFFLE_Z0, 16.5)
    side_R = box(15.3, 17.7, yb_fp - 0.01, -43.5, P.BAFFLE_Z0, 16.5)

    # 5. Bottom Thermal Baffle (Z = -18.8 .. -16.8, Y = -51.5 .. -39.5)
    #    Blocks heatsink fan airflow from blowing on heater block, with Ø14.0 mm heatbreak notch!
    baffle_bot = box(-17.7, 17.7, yb_fp - 0.01, -39.5, P.BAFFLE_Z0, P.BAFFLE_Z1)

    # 6. Local corner pads for 4010 fan rear captive nut pockets (Y = -51.5 .. -50.3, 4.2 mm total)
    #    So M3x14 SHCS engages full M3 hex nuts cleanly!
    fan_pads = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            fx = sx * P.FAN4010_HOLE_DXY / 2.0
            fz = zc + sz * P.FAN4010_HOLE_DXY / 2.0
            fan_pads.append(box(fx - 3.9, fx + 3.9, yb_fp - 0.01, yb_fp + 1.2, fz - 3.9, fz + 3.9))

    solid = union([
        faceplate, merge_collar, v6_front_block, v6_bridge,
        side_L, side_R, baffle_bot,
    ] + fan_pads)

    # --- SUBTRACTIONS ---
    cuts = []
    # A. Open Ø38.0 mm circular fan bore through faceplate & bridge (ZERO blockage!)
    cuts.append(ycyl(0.0, zc, yf - 1.0, -47.95, P.FAN4010_BORE_D))

    # B. E3D V6 True Cylindrical Groove Mount Cavity (centered at X=0, Y=NOZZLE_Y=-39.0)
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_COLLAR_BOT_Z0 - 0.5, P.V6_NECK_Z0 + 0.02, P.V6_COLLAR_D))
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_NECK_Z0 - 0.1, P.V6_NECK_Z1 + 0.1, P.V6_NECK_D))
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_NECK_Z1 - 0.02, P.V6_COLLAR_TOP_Z1 + 0.5, P.V6_COLLAR_D))

    # C. E3D V6 Heatsink cylinder relief (Ø23.6 mm for Ø22.3 fins -> +0.65 mm radial clearance!)
    cuts.append(zcyl(P.NOZZLE_X, ny, P.BAFFLE_Z1 - 0.01, P.V6_COLLAR_BOT_Z0 + 0.05, 23.6))

    # D. Ø14.0 mm semicircular heatbreak thermal clearance cutout in bottom baffle
    cuts.append(zcyl(P.NOZZLE_X, ny, P.BAFFLE_Z0 - 1.0, P.BAFFLE_Z1 + 1.0, P.HEATBREAK_CUTOUT_D))

    # E. 2x Front V6 Clamp Bolts (X = +-12.0, Z = +16.25, vertical when printed front-face-down!)
    #    Head counterbore from front face Y = -54.5 to Y = -48.0 so M3x20 SHCS seats at Y = -48.0
    #    and threads right into P1's captive M3 nuts at Y = -30.5..-27.7!
    for sgn in (-1, 1):
        vx = sgn * P.V6_BOLT_X
        cuts.append(ycyl(vx, P.V6_BOLT_Z, yf - 1.0, y_split_front + 1.0, P.M3_CLEAR_D))
        cuts.append(ycyl(vx, P.V6_BOLT_Z, yf - 1.0, -48.0, P.M3_HEAD_D))

    # F. 4x 4010 Fan Bolts (X = +-16.0, Z = -19.0 / +13.0) + rear captive M3 hex nut traps
    for sx in (-1, 1):
        for sz in (-1, 1):
            fx = sx * P.FAN4010_HOLE_DXY / 2.0
            fz = zc + sz * P.FAN4010_HOLE_DXY / 2.0
            cuts.append(ycyl(fx, fz, yf - 1.0, yb_fp + 2.5, P.M3_CLEAR_D))
            # Shallow 2.2 mm nut pocket from rear of 4.2 mm pad -> 2.0 mm solid under nut -> M3x14 fits!
            cuts.append(hex_prism_y(fx, fz, yb_fp - 1.0, yb_fp + 2.0, P.M3_NUT_AF, flat_top=True))

    # G. Trim anything behind y_split_front (-39.2)
    P2 = solid - union(cuts)
    P2 = P2 ^ box(-25.0, 25.0, yf - 1.0, y_split_front, -25.0, 25.0)
    return P2


# --------------------------------------------------------------------------- P3: Uniflow Hollow 5015 Duct
def _rounded_rect_pts(hw, hh, r, n_arc=5):
    """2D CCW rounded rectangle points (u, v) of width 2*hw, height 2*hh, corner radius r."""
    r = min(r, hw * 0.85, hh * 0.85)
    pts = []
    corners = [(hw - r, hh - r, 0.0), (-hw + r, hh - r, math.pi / 2),
               (-hw + r, -hh + r, math.pi), (hw - r, -hh + r, 3 * math.pi / 2)]
    for cx, cy, a0 in corners:
        for k in range(n_arc):
            a = a0 + (math.pi / 2.0) * k / (n_arc - 1)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return np.array(pts, dtype=float)


def _loft_closed_solid(rings):
    """Build a watertight, outward-oriented m3.Manifold from a sequence of 3D closed rings
    (each shape (N, 3)) capped at both ends."""
    K = len(rings)
    N = rings[0].shape[0]
    verts = []
    for r in rings:
        verts.append(r)
    # Cap center points
    c0 = rings[0].mean(axis=0, keepdims=True)
    c1 = rings[-1].mean(axis=0, keepdims=True)
    verts.append(c0)
    verts.append(c1)
    V = np.vstack(verts).astype(np.float64)
    idx_c0 = K * N
    idx_c1 = K * N + 1

    faces = []
    # Side quads
    for k in range(K - 1):
        b0 = k * N
        b1 = (k + 1) * N
        for i in range(N):
            j = (i + 1) % N
            faces.append([b0 + i, b0 + j, b1 + j])
            faces.append([b0 + i, b1 + j, b1 + i])
    # Start cap
    for i in range(N):
        j = (i + 1) % N
        faces.append([idx_c0, j, i])
    # End cap
    b_last = (K - 1) * N
    for i in range(N):
        j = (i + 1) % N
        faces.append([idx_c1, b_last + i, b_last + j])

    tm = trimesh.Trimesh(vertices=V, faces=np.array(faces, dtype=np.int64), process=True)
    trimesh.repair.fix_winding(tm)
    if tm.volume < 0:
        tm.invert()
    assert tm.is_watertight and tm.volume > 0, f"Loft invalid: wt={tm.is_watertight}, vol={tm.volume}"
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(tm.vertices, np.float32),
                               tri_verts=np.asarray(tm.faces, np.uint32)))


def build_p3(P: ToolheadParams):
    """P3: Single-Direction Uniflow Hollow 5015 Duct (1.6 mm uniform walls).

    - Open 15.4 x 20.4 mm top inlet at Z = -13.5 directly under 5015 discharge
    - Sweeps smoothly via cubic Bezier centerline to 16.0 x 4.5 mm converging outlet
      at (X=+16.5, Y=-39.0, Z=-30.5) aimed 22 deg downward below nozzle tip (Z=-35.5)
    - Lowest outer lip at Z >= -33.2 (+2.3 mm safely above nozzle tip; +3.5 mm clear of heater block)
    - 2-screw M3x8 mounting tab at X = +24.3..+27.3, Z = -15.5 bolting cleanly into P1 right flange

    Print orientation: Inlet-down (Z = -13.5 flipped 180 deg onto the build plate).
    """
    # Cubic Bezier centerline from inlet (t=0) to outlet (t=1)
    # Sweeps cleanly rearward above Z=-19.85 (clearing front 2020) and stays outboard of 4010 corner (X=20, Z=-23)!
    p0 = np.array([P.BLOWER_OUT_X_CTR, P.BLOWER_OUT_Y_CTR, P.BLOWER_OUT_Z])     # (31.8, -62.5, -13.5)
    p1 = np.array([32.5, P.BLOWER_OUT_Y_CTR + 15.0, -21.5])                     # stays outboard of 4010 & sweeps back
    p2 = np.array([29.0, P.DUCT_OUT_Y - 2.0, -27.5])                            # cleanly clears 4010 bottom-right corner
    p3 = np.array([P.DUCT_OUT_X, P.DUCT_OUT_Y, P.DUCT_OUT_Z])                   # (18.5, -39.0, -29.0)

    def bez(t):
        u = 1.0 - t
        return (u**3) * p0 + 3 * (u**2) * t * p1 + 3 * u * (t**2) * p2 + (t**3) * p3

    def bez_tan(t):
        u = 1.0 - t
        d = 3 * (u**2) * (p1 - p0) + 6 * u * t * (p2 - p1) + 3 * (t**2) * (p3 - p2)
        return d / np.linalg.norm(d)

    w = P.DUCT_WALL   # 1.60 mm
    K = 24
    ts = np.linspace(0.0, 1.0, K)

    def make_rings(offset_wall, extend_ends=0.0):
        rings = []
        # Parallel-transport frame starting with u0 = +X, v0 = +Y, t0 = -Z
        t_prev = bez_tan(0.0)
        u_vec = np.array([1.0, 0.0, 0.0])
        # Project u_vec orthogonal to t_prev
        u_vec = u_vec - np.dot(u_vec, t_prev) * t_prev
        u_vec /= np.linalg.norm(u_vec)
        v_vec = np.cross(t_prev, u_vec)
        if v_vec[1] < 0:
            v_vec = -v_vec
        u_vec = np.cross(v_vec, t_prev)
        u_vec /= np.linalg.norm(u_vec)

        for idx, t in enumerate(ts):
            c = bez(t)
            tn = bez_tan(t)
            if idx > 0:
                # Transport v_vec gently toward +Y so the wide outlet slot stays aligned with Y!
                target_v = np.array([0.0, 1.0, 0.0])
                v_vec = target_v - np.dot(target_v, tn) * tn
                v_vec /= np.linalg.norm(v_vec)
                u_vec = np.cross(v_vec, tn)
                u_vec /= np.linalg.norm(u_vec)

            # Smoothly interpolate cross-section:
            # Inlet (t=0): u along X (15.4 mm), v along Y (20.4 mm)
            # Outlet (t=1): u along ~Z (4.5 mm), v along Y (16.0 mm)
            s = 3 * t**2 - 2 * t**3   # smoothstep
            du = (1.0 - s) * P.DUCT_INLET_W + s * P.DUCT_OUT_H
            dv = (1.0 - s) * P.DUCT_INLET_L + s * P.DUCT_OUT_W
            r_corner = (1.0 - s) * 2.2 + s * 1.4

            hw = du / 2.0 + offset_wall
            hh = dv / 2.0 + offset_wall
            rc = r_corner + (offset_wall if offset_wall > 0 else 0.0)
            pts2d = _rounded_rect_pts(hw, hh, rc, n_arc=5)

            # Extend end stations along tangent for clean boolean cut of inner cavity
            c_use = c.copy()
            if extend_ends > 0.0:
                if idx == 0:
                    c_use = c_use - tn * extend_ends
                elif idx == K - 1:
                    c_use = c_use + tn * extend_ends
            # Keep top inlet ring perfectly flat at Z = BLOWER_OUT_Z (for outer shell)
            if idx == 0 and extend_ends == 0.0:
                ring = np.array([c_use + np.array([px, py, 0.0]) for px, py in pts2d])
            else:
                ring = np.array([c_use + px * u_vec + py * v_vec for px, py in pts2d])
            rings.append(ring)
        return rings

    outer_solid = _loft_closed_solid(make_rings(offset_wall=w, extend_ends=0.0))
    inner_cavity = _loft_closed_solid(make_rings(offset_wall=0.0, extend_ends=4.0))

    # Trim top flat at Z = BLOWER_OUT_Z (-13.5) so it seals cleanly under 5015 discharge and prints flat
    outer_solid = outer_solid ^ box(-100, 100, -100, 100, -100, P.BLOWER_OUT_Z)

    # 2-Screw Mounting Tab on the -X side (X = +24.3 .. +27.5, Y = -48.5 .. -27.0, Z = -18.8 .. -13.5)
    # Directly below the 5015 blower (Z=-13.5), bolting horizontally into P1's right flange at Z = -15.5!
    # Plus a smooth connecting bridge into the duct wall so it's monolithic and printable inlet-down
    tab = box(P.FLANGE_X1, P.FLANGE_X1 + 3.2, -48.5, -27.0, -18.8, P.BLOWER_OUT_Z)
    # Connect tab cleanly into the duct body (Y = -52 .. -38, X = +24.3 .. +31.0, Z = -22.5 .. -13.5)
    tab_bridge = m3.Manifold.hull_points([
        [P.FLANGE_X1, -51.0, P.BLOWER_OUT_Z],
        [P.FLANGE_X1 + 3.2, -51.0, P.BLOWER_OUT_Z],
        [P.FLANGE_X1, -33.0, P.BLOWER_OUT_Z],
        [P.FLANGE_X1 + 3.2, -33.0, P.BLOWER_OUT_Z],
        [P.FLANGE_X1, -48.5, -18.8],
        [P.FLANGE_X1 + 3.2, -48.5, -18.8],
        [P.FLANGE_X1, -30.0, -18.8],
        [P.FLANGE_X1 + 3.2, -30.0, -18.8],
        [27.5, -49.0, -24.0],
        [27.5, -36.0, -24.0],
        [30.5, -49.0, -21.0],
        [30.5, -39.0, -21.0],
    ])

    body = union([outer_solid, tab, tab_bridge]) - inner_cavity
    # Keep strictly X >= FLANGE_X1 (+24.3) in the mounting tab region (Z > -22) so it mates flush on P1 flange
    # while allowing the converging nozzle below Z=-22 to reach X=+16.5!
    cuts = [box(P.FLANGE_X0 - 5.0, P.FLANGE_X1, -50.0, -25.0, -20.5, P.BLOWER_OUT_Z + 1.0)]
    for my in P.DUCT_MOUNT_YS:
        cuts.append(teardrop_x(my, P.DUCT_MOUNT_Z, P.FLANGE_X1 - 1.0, P.FLANGE_X1 + 6.0,
                               P.M3_CLEAR_D, up_z=-1.0))
    return body - union(cuts)


# --------------------------------------------------------------------------- Optional 5mm -> 3mm Idler Bushings
def build_idler_bushing(height=8.5, od=4.95, id_=3.25):
    """5 mm OD -> 3 mm ID sleeve bushing for reusing HyperCube 300 V2 3 mm-bore idlers
    in stock ZeroG Mercury One.1 towers/X-joints (which expect 5 mm dowel pins)."""
    return zcyl(0.0, 0.0, 0.0, height, od) - zcyl(0.0, 0.0, -0.5, height + 0.5, id_)


# --------------------------------------------------------------------------- Build All
def build_all(out_dir=None, P=None):
    P = P or ToolheadParams()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = out_dir or os.path.join(root, "stl", "toolhead")
    os.makedirs(out_dir, exist_ok=True)

    p1 = build_p1(P)
    p1b = build_p1b(P)
    p2 = build_p2(P)
    p3 = build_p3(P)
    bushing = build_idler_bushing(height=30.0)   # Full 30 mm pin replacement sleeve (5 mm OD -> 3 mm ID)

    installed = {
        "p1_unified_top_front_body": p1,
        "p1b_2screw_belt_clamp": p1b,
        "p2_merged_v6_4010_shroud": p2,
        "p3_uniflow_5015_hollow_duct": p3,
        "idler_bushing_5to3_30mm_x8": bushing,
    }
    # Print orientations (optimized for zero/minimal support on Bambu Lab X1C):
    #   - P1  : Upside-down (rotate 180 deg around X -> top MGN12H saddle & flange top flat on bed!)
    #   - P1b : Flat on clamping face (rotate -90 deg around X -> nut traps facing up!)
    #   - P2  : Front 4010 faceplate flat on bed (rotate +90 deg around X -> all holes vertical!)
    #   - P3  : Inlet-down (rotate 180 deg around X -> flat top inlet & mounting tab on bed!)
    #   - Bushing : Upright on bed
    printed = {
        "p1_unified_top_front_body": drop_to_bed(p1.rotate([180, 0, 0])),
        "p1b_2screw_belt_clamp": drop_to_bed(p1b.rotate([-90, 0, 0])),
        "p2_merged_v6_4010_shroud": drop_to_bed(p2.rotate([90, 0, 0])),
        "p3_uniflow_5015_hollow_duct": drop_to_bed(p3.rotate([180, 0, 0])),
        "idler_bushing_5to3_30mm_x8": drop_to_bed(bushing),
    }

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
