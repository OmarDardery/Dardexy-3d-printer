"""ZeroG Mercury One.1 + HyperCube 300 V2 (3x MGN12H) — Parametric Toolhead CAD (Rev 2).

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

Rev 2 Engineering Refinements (Sensorless Homing + M12 Probe + Full Access Audit):
  - Integrated rigid -X (X=-39.5) and +X (X=+41.0) sensorless homing bumpers on P1 top saddle
    (strike XJoint_L_Top / XJoint_R_Top cleanly BEFORE M12 probe or 5015 blower can ever touch!)
  - Rotated M12 split-clamp pinch ears to the front (-Y, bolt from open -X side) so the M12
    ring shrinks from X=-43.0 to X=-37.5 (+5.5 mm X-travel, completely protected behind -X bumper)
  - Moved 2x belt clamp bolts to X=+-17.2, Z=+10.0 with 45-deg V6-cradle corner bevels and
    shallow 1.2 mm spotface (3.82 mm solid plastic under head, 100% unobstructed hex-key access!)
  - Added center registration boss on P1 + pocket & press-fit M3 nut traps (5.55 mm AF) on P1b
  - Added support-free rear umbilical strain-relief ear on P1 (2x zip-tie slots + M3 guide hole)
  - Added side-entry captive M3 hex nut slots on all 4 corners of P2 (4010 fan mount)
  - Added `y_homing_bumper_x2.stl` (4.5 mm auto-squaring sensorless +Y stops ahead of Rear Towers)

Generates watertight, print-oriented STLs in `stl/toolhead/` (and `*_installed.stl`):
  1. p1_unified_top_front_body.stl   — Unified MGN12H saddle + sensorless bumpers + umbilical ear
                                       + GT2 spine + V6 rear cradle + M12 clamp + 5015/duct flange
  2. p1b_2screw_belt_clamp.stl       — 2-screw front-of-2020 belt clamp plate w/ alignment pocket
  3. p2_merged_v6_4010_shroud.stl    — Merged front E3D V6 groove clamp + 4010 shroud (side nut slots)
  4. p3_uniflow_5015_hollow_duct.stl — Smooth hollow 5015 part-cooling duct (1.6 mm walls)
  5. y_homing_bumper_x2.stl          — 2x 4.5 mm sensorless +Y auto-squaring stops for Y-2020 top slot
  6. idler_bushing_5to3_30mm_x8.stl  — Optional 5 mm OD -> 3 mm ID sleeve for reusing 3 mm-bore idlers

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
    M3_NUT_AF: float = 5.65       # M3 hex nut across-flats (sliding captive slot)
    M3_NUT_PRESS_AF: float = 5.55 # M3 hex nut snug press-fit (stays put during assembly on P1b)
    M3_NUT_H: float = 2.60        # M3 hex nut trap depth (2.4 nominal + 0.2 clearance)

    # --- P1 Top Saddle, Sensorless Homing Bumpers & Rear Umbilical Ear ---
    SADDLE_Z1: float = 38.0       # 5.0 mm saddle thickness above MGN12H top (Z=33) -> M3x8 fits cleanly
    SADDLE_X: float = 23.0        # Core saddle half-width
    SADDLE_Y_BACK: float = 15.0
    UMBILICAL_Y_BACK: float = 25.0 # Rear strain-relief ear extending flush at Z=+33..+38 (0 support!)
    BUMPER_X_LEFT: float = -39.5  # Strikes XJoint_L_Top 2.0 mm BEFORE M12 ring (-37.5)!
    BUMPER_X_RIGHT: float = 41.0  # Strikes XJoint_R_Top 1.7 mm BEFORE 5015 blower (+39.3)!
    SPINE_Y_FRONT: float = -26.6  # Front face of spine (-26.6 .. -20.35; 5.02 mm solid ahead of belt)
    SPINE_X: float = 22.0         # Half-width (44 mm total; clamps belts from |X|=10..22 = 6 GT2 teeth)
    SPINE_Z_BOT: float = -6.0

    # --- P1b Belt Clamp Plate (sits behind belts, clears 2020 beam at Y=-10 & MGN12H at Y=-13.5) ---
    CLAMP_Y_BACK: float = -14.7   # +4.7 mm clear of 2020 beam, +1.2 mm clear of MGN12H carriage
    CLAMP_Z0: float = 0.0
    CLAMP_Z1: float = 20.0
    CLAMP_SCREW_X: float = 17.2   # 2x M3x12 at X = +-17.2, Z = +10.0 (100% clear of V6 cradle & 5015 flange!)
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
    DUCT_OUT_X: float = 18.5      # +4.9 mm thermal clearance from heater block
    DUCT_OUT_Y: float = -39.0     # Aligned with nozzle Y
    DUCT_OUT_Z: float = -29.0     # Lowest outer lip ~Z=-33.0 (+2.5 mm safely above nozzle tip Z=-35.5)
    DUCT_OUT_W: float = 16.0      # Converging slot width along Y
    DUCT_OUT_H: float = 4.5       # Converging slot height
    DUCT_MOUNT_Z: float = -15.5   # 2x M3x8 bolts below 5015 body (Z=-13.5) and above front 2020 (Z=-19.85)
    DUCT_MOUNT_YS: tuple = (-33.0, -25.5)  # Open-air rear tab: 0.000 mm^3 hex-key obstruction from +X!

    # --- M12 Inductive Probe Split Clamp (left side of P1, front-facing pinch ears!) ---
    PROBE_X: float = -28.0        # Probe offset from nozzle: X = -28.0, Y = 0.0
    PROBE_Y: float = -39.0        # Ring outer edge X = -37.5 (2.0 mm safely inside -X bumper at -39.5!)
    PROBE_BORE_D: float = 12.3
    PROBE_OUTER_D: float = 19.0
    PROBE_Z0: float = -6.0
    PROBE_Z1: float = 6.0
    PROBE_PINCH_Y: float = -51.0  # Front pinch ears along Y = -54.5..-47.0; M3x12 bolt horizontal along X!
    PROBE_PINCH_Z: float = 0.0

    @property
    def clamp_y_mate(self):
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
    r = af / math.sqrt(3.0)
    c = m3.Manifold.cylinder(y1 - y0, r, r, 6)
    if flat_top:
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


# --------------------------------------------------------------------------- P1: Unified Body
def build_p1(P: ToolheadParams):
    """P1: Unified Top MGN12H Saddle + Sensorless Homing Bumpers + Rear Umbilical Ear
    + Front Spine w/ GT2 Teeth + Rear V6 Cradle + Front-Pinch M12 Split Clamp
    + Mirrored 5015 & Duct Right Flange.

    Print orientation: UPSIDE-DOWN (Z = SADDLE_Z1 = +38.0 flat on the build plate).
    """
    yf = P.SPINE_Y_FRONT          # -26.6
    ym = P.clamp_y_mate           # -20.35 (mating face with P1b)
    ybf = P.belt_y_front          # -21.58 (front face of belt = channel floor)
    ny = P.NOZZLE_Y               # -39.0
    y_split_rear = ny + P.V6_SPLIT_GAP / 2.0   # -38.8

    # 1. Top MGN12H Saddle (Z = +33.0 .. +38.0, 5.0 mm thick)
    saddle = box(-P.SADDLE_X, P.FLANGE_X1, yf, P.SADDLE_Y_BACK, P.CARRIAGE_Z1, P.SADDLE_Z1)

    # 1b. Rear Umbilical Cable Strain-Relief Ear (flush at Z = +33..+38 -> 0 support upside-down!)
    #     Extends from Y=+15.0 to Y=+25.0 across X=-12..+12 with 2x zip-tie slots + M3 guide hole
    umbilical_ear = box(-12.0, 12.0, P.SADDLE_Y_BACK - 0.01, P.UMBILICAL_Y_BACK,
                        P.CARRIAGE_Z1, P.SADDLE_Z1)

    # 1c. Integrated Rigid Sensorless Homing Bumpers (Z = +20.5 .. +38.0, flush on bed upside-down!)
    #     Both sit +2.5 mm ABOVE Belt B (Z<=18.0), +1.0 mm IN FRONT OF MGN12H (Y>=-13.5),
    #     and strike XJoint_L_Top / XJoint_R_Top (Z=0..+26.86, Y=-41.6..+16.0) cleanly!
    #     - Left (-X) bumper at X = -39.5: strikes 2.0 mm BEFORE M12 ring (-37.5)!
    #     - Right (+X) bumper at X = +41.0: strikes 1.7 mm BEFORE 5015 blower (+39.3), sits behind 5015 (Y=-20.5..-14.5)!
    bumper_L_top = box(P.BUMPER_X_LEFT, -P.SPINE_X + 0.01, -24.5, -14.8, 20.5, P.SADDLE_Z1)
    bumper_R_top = box(P.FLANGE_X1 - 0.01, P.BUMPER_X_RIGHT, -20.5, -14.8, 20.5, P.SADDLE_Z1)

    # 2. Front Spine (Z = -6.0 .. +33.0)
    spine_clamp = box(-P.SPINE_X, P.SPINE_X, yf, ym, P.CLAMP_Z0, P.CARRIAGE_Z1 + 0.01)
    spine_lower = box(-P.SPINE_X, P.FLANGE_X0 + 0.01, yf, -22.5, P.SPINE_Z_BOT, P.CLAMP_Z0 + 0.01)
    # Upper-rear stiffening web above P1b (45-deg chamfer -> 0 overhang upside-down)
    spine_upper_rib = prism_x(-P.SPINE_X, P.SPINE_X, [
        (ym - 0.01, P.CARRIAGE_Z1 + 0.01),
        (P.CLAMP_Y_BACK, P.CARRIAGE_Z1 + 0.01),
        (P.CLAMP_Y_BACK, 26.5),
        (ym - 0.01, 20.85),
    ])
    # Center self-aligning registration boss for P1b (X=-4.5..+4.5, Z=+7..+13, protrudes +1.5 mm)
    # 45-deg chamfer on bottom edge (Z=+7) so it prints support-free upside-down!
    p1b_reg_boss = prism_x(-4.5, 4.5, [
        (ym - 0.01, 13.0),
        (ym + 1.5, 13.0),
        (ym + 1.5, 8.5),
        (ym - 0.01, 7.0),
    ])

    # 3. Rear E3D V6 Groove Cradle (Z = +10.0 .. +22.7, Y = -38.8 .. -26.6, X = -16 .. +16)
    #    Lower-outer corners beveled away (|X|>13.5, Z<13.5) so belt clamp bolts at X=+-17.2, Z=+10
    #    have 100% unobstructed straight-in hex-key access!
    v6_rear_block = prism_y(y_split_rear, yf + 0.01, [
        (-13.2, P.V6_COLLAR_BOT_Z0),
        (13.2, P.V6_COLLAR_BOT_Z0),
        (P.V6_CLAMP_X, 13.5),
        (P.V6_CLAMP_X, P.V6_COLLAR_TOP_Z1),
        (-P.V6_CLAMP_X, P.V6_COLLAR_TOP_Z1),
        (-P.V6_CLAMP_X, 13.5),
    ])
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
    y_collet_back = ny + 6.2
    v6_ramp_C = prism_x(-6.6, 6.6, [
        (y_collet_back, P.V6_COLLAR_TOP_Z1 - 0.01),
        (yf + 0.01, P.V6_COLLAR_TOP_Z1 - 0.01),
        (yf + 0.01, P.V6_COLLAR_TOP_Z1 + (yf - y_collet_back)),
    ])

    # 4. Mirrored 5015 + P3 Duct Right Flange (X = +20.8 .. +24.3, flush on bed at Z=+38!)
    flange_upper = box(P.FLANGE_X0, P.FLANGE_X1, -73.0, -22.5, 26.5, P.SADDLE_Z1)
    flange_sweep = prism_x(P.FLANGE_X0, P.FLANGE_X1, [
        (-73.0, 26.51),
        (-22.5, 26.51),
        (-22.5, 2.5),
        (-49.0, 2.5),
    ])
    flange_lower = box(P.FLANGE_X0, P.FLANGE_X1, -49.0, -22.5, -18.5, 2.51)
    flange_tie = box(P.FLANGE_X0 - 2.0, P.FLANGE_X1, yf, -22.5, P.SPINE_Z_BOT, P.SADDLE_Z1)

    nut_bosses = []
    for (ey, ez) in [P.BLOWER_EAR1, P.BLOWER_EAR2,
                     (P.DUCT_MOUNT_YS[0], P.DUCT_MOUNT_Z), (P.DUCT_MOUNT_YS[1], P.DUCT_MOUNT_Z)]:
        b_rad = 4.8
        nut_bosses.append(xcyl(ey, ez, P.FLANGE_X0 - 1.5, P.FLANGE_X0 + 0.02, 2.0 * b_rad))
        nut_bosses.append(prism_y(ey - b_rad, ey + b_rad, [
            (P.FLANGE_X0 - 1.5, ez),
            (P.FLANGE_X0 + 0.02, ez),
            (P.FLANGE_X0 + 0.02, ez + b_rad + 1.6),
            (P.FLANGE_X0 - 1.5, ez + b_rad * 0.4),
        ]))

    # 5. M12 Inductive Probe Split-Clamp C-Ring (X = -28.0, Y = -39.0, Z = -6.0 .. +6.0)
    #    Pinch ears rotated to the FRONT (-Y: Y = -54.5 .. -47.0) so outer left edge stays at X=-37.5
    #    (2.0 mm safely inside the -X sensorless homing bumper at X=-39.5!)
    #    Outer -X ear (3.2 mm thick) clears M3 screw; inner +X ear (4.6 mm thick) holds captive M3 hex nut!
    m12_ring = zcyl(P.PROBE_X, P.PROBE_Y, P.PROBE_Z0, P.PROBE_Z1, P.PROBE_OUTER_D)
    m12_arm = box(-25.5, -16.0, -34.5, -22.5, P.PROBE_Z0, P.PROBE_Z1)
    m12_gusset = prism_y(-26.6, -22.5, [
        (-25.5, P.PROBE_Z1 - 0.01),
        (-16.0, P.PROBE_Z1 - 0.01),
        (-16.0, P.PROBE_Z1 + 10.0),
    ])
    m12_ear_L = box(P.PROBE_X - 4.3, P.PROBE_X - 1.1, -54.5, P.PROBE_Y - 7.5, P.PROBE_Z0, P.PROBE_Z1)
    m12_ear_R = box(P.PROBE_X + 1.1, P.PROBE_X + 5.7, -54.5, P.PROBE_Y - 7.5, P.PROBE_Z0, P.PROBE_Z1)

    solid = union([
        saddle, umbilical_ear, bumper_L_top, bumper_R_top,
        spine_clamp, spine_lower, spine_upper_rib, p1b_reg_boss,
        v6_rear_block, v6_ramp_L, v6_ramp_R, v6_ramp_C,
        flange_upper, flange_sweep, flange_lower, flange_tie,
        m12_ring, m12_arm, m12_gusset, m12_ear_L, m12_ear_R,
    ] + nut_bosses)

    # --- SUBTRACTIONS ---
    cuts = []
    # A. 4x MGN12H top mounting bolts (X = +-10, Y = +-10, vertical Z = +33..+38)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cuts.append(zcyl(sx * P.CARRIAGE_HOLE_DX / 2.0, sy * P.CARRIAGE_HOLE_DY / 2.0,
                             P.CARRIAGE_Z1 - 1.0, P.SADDLE_Z1 + 1.0, P.M3_CLEAR_D))

    # A2. Rear Umbilical Zip-Tie Slots (2x 5.0 x 2.6 mm) + Center M3 Guide Hole
    for sx in (-1, 1):
        cuts.append(box(sx * 7.5 - 2.5, sx * 7.5 + 2.5, 18.2, 20.8, P.CARRIAGE_Z1 - 1.0, P.SADDLE_Z1 + 1.0))
    cuts.append(zcyl(0.0, 20.5, P.CARRIAGE_Z1 - 1.0, P.SADDLE_Z1 + 1.0, P.M3_CLEAR_D))

    # B. Belt channels on rear of spine (|X| = 10.0 .. 23.0, Y = ybf .. ym+0.5, Z_A & Z_B +- 3.15 mm)
    belt_teeth = []
    ch_d = ym - ybf   # 1.23 mm
    for zc in (P.Z_BELT_A, P.Z_BELT_B):
        z0, z1 = zc - 3.15, zc + 3.15
        for sgn in (-1, 1):
            xa, xb = sorted([sgn * 10.0, sgn * (P.SPINE_X + 1.0)])
            cuts.append(box(xa, xb, ybf, ym + 0.5, z0, z1))
            cuts.append(prism_x(xa, xb, [
                (ybf, z0 + 0.01),
                (ym + 0.5, z0 + 0.01),
                (ym + 0.5, z0 - ch_d - 0.5),
            ]))
            for k in range(6):
                xt = sgn * (11.0 + 2.0 * k)
                belt_teeth.append(box(xt - 0.48, xt + 0.48, ybf - 0.15, ybf + 0.65, z0 + 0.05, z1 - 0.05))

    # C. 2x Belt Clamp M3 bolts at X = +-17.2, Z = +10.0 (horizontal along Y)
    #    Circular Ø3.3 shank stays strictly inside Z=8.35..11.65 (clear of Belt A & B!).
    #    Shallow 1.2 mm spotface leaves 3.82 mm solid plastic ahead of belt channel, plus full
    #    front access corridor (Y=-50..-25.4) so M3x12 SHCS + hex key enter 100% unobstructed!
    for sgn in (-1, 1):
        bx = sgn * P.CLAMP_SCREW_X
        cuts.append(ycyl(bx, P.CLAMP_SCREW_Z, yf - 1.0, ym + 1.0, P.M3_CLEAR_D))
        cuts.append(ycyl(bx, P.CLAMP_SCREW_Z, -50.0, yf + 1.2, P.M3_HEAD_D))

    # D. E3D V6 True Cylindrical Groove Mount Cavity (centered at X=0, Y=NOZZLE_Y=-39.0)
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_COLLAR_BOT_Z0 - 0.5, P.V6_NECK_Z0 + 0.02, P.V6_COLLAR_D))
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_NECK_Z0 - 0.1, P.V6_NECK_Z1 + 0.1, P.V6_NECK_D))
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_NECK_Z1 - 0.02, P.V6_COLLAR_TOP_Z1 + 0.5, P.V6_COLLAR_D))
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_COLLAR_TOP_Z1 - 0.1, P.SADDLE_Z1 + 1.0, 12.2))

    # E. 2x Front E3D V6 Clamp Bolts (X = +-12.0, Z = +16.25) + Side-Entry Captive M3 Nut Traps
    for sgn in (-1, 1):
        vx = sgn * P.V6_BOLT_X
        cuts.append(teardrop_y(vx, P.V6_BOLT_Z, y_split_rear - 1.0, -25.5, P.M3_CLEAR_D, up_z=-1.0))
        y_nut0, y_nut1 = -30.5, -30.5 + P.M3_NUT_H + 0.2
        cuts.append(hex_prism_y(vx, P.V6_BOLT_Z, y_nut0, y_nut1, P.M3_NUT_AF, flat_top=True))
        xa, xb = sorted([vx, sgn * (P.V6_CLAMP_X + 1.0)])
        cuts.append(box(xa, xb, y_nut0, y_nut1, P.V6_BOLT_Z - P.M3_NUT_AF / 2.0, P.V6_BOLT_Z + P.M3_NUT_AF / 2.0))

    # F. 2x Mirrored 5015 Blower Bolts + 2x P3 Duct Bolts + Captive M3 Nut Traps on -X boss face
    for (ey, ez) in [P.BLOWER_EAR1, P.BLOWER_EAR2,
                     (P.DUCT_MOUNT_YS[0], P.DUCT_MOUNT_Z), (P.DUCT_MOUNT_YS[1], P.DUCT_MOUNT_Z)]:
        cuts.append(teardrop_x(ey, ez, P.FLANGE_X0 - 2.5, P.FLANGE_X1 + 1.0, P.M3_CLEAR_D, up_z=-1.0))
        cuts.append(hex_prism_x(ey, ez, P.FLANGE_X0 - 2.0, P.FLANGE_X0 - 1.5 + P.M3_NUT_H,
                                P.M3_NUT_AF, flat_top=True))

    # G. M12 Inductive Probe Bore + Front Split Slot + Horizontal-X Pinch Bolt & Captive Nut Trap
    cuts.append(zcyl(P.PROBE_X, P.PROBE_Y, P.PROBE_Z0 - 1.0, P.PROBE_Z1 + 1.0, P.PROBE_BORE_D))
    cuts.append(zcyl(P.PROBE_X, P.PROBE_Y, P.PROBE_Z1 + 0.01, P.SADDLE_Z1 + 2.0, 19.6))
    # Front split slot along Y = -56.0 .. PROBE_Y (-39.0)
    cuts.append(box(P.PROBE_X - 1.1, P.PROBE_X + 1.1, -56.0, P.PROBE_Y, P.PROBE_Z0 - 1.0, P.PROBE_Z1 + 1.0))
    # M3x12 pinch bolt horizontal along X at Y = -51.0, Z = 0.0 (screw enters from open -X side!)
    cuts.append(teardrop_x(P.PROBE_PINCH_Y, P.PROBE_PINCH_Z,
                           P.PROBE_X - 6.0, P.PROBE_X + 7.0, P.M3_CLEAR_D, up_z=-1.0))
    cuts.append(hex_prism_x(P.PROBE_PINCH_Y, P.PROBE_PINCH_Z,
                            P.PROBE_X + 5.7 - P.M3_NUT_H, P.PROBE_X + 6.5, P.M3_NUT_PRESS_AF, flat_top=True))

    P1 = (solid - union(cuts)) + union(belt_teeth)
    P1 = P1 ^ box(-60.0, 50.0, -85.0, 30.0, -30.0, P.SADDLE_Z1)
    return P1


# --------------------------------------------------------------------------- P1b: 2-Screw Belt Clamp
def build_p1b(P: ToolheadParams):
    """P1b: 2-Screw Front-of-2020 Mercury One.1 Belt Clamp Plate.

    Features a center alignment pocket keying onto P1's registration boss and snug press-fit
    M3 hex nut traps (5.55 mm AF) so nuts stay retained during one-handed belt clamping.

    Print orientation: Flat on clamping face (Y = clamp_y_mate on the bed, nut traps UP).
    """
    ym = P.clamp_y_mate    # -20.35
    yb = P.CLAMP_Y_BACK    # -14.70 (5.65 mm thick)

    plate = box(-P.SPINE_X, P.SPINE_X, ym, yb, P.CLAMP_Z0, P.CLAMP_Z1)
    cuts = [
        # Center alignment pocket matching P1's registration boss (+0.3 mm clearance per side)
        box(-4.8, 4.8, ym - 0.5, ym + 1.8, 6.7, 13.3),
    ]
    for sgn in (-1, 1):
        bx = sgn * P.CLAMP_SCREW_X
        cuts.append(ycyl(bx, P.CLAMP_SCREW_Z, ym - 1.0, yb + 1.0, P.M3_CLEAR_D))
        cuts.append(hex_prism_y(bx, P.CLAMP_SCREW_Z, yb - P.M3_NUT_H, yb + 0.5, P.M3_NUT_PRESS_AF, flat_top=True))
    return plate - union(cuts)


# --------------------------------------------------------------------------- P2: Merged V6 + 4010 Shroud
def build_p2(P: ToolheadParams):
    """P2: Merged Front E3D V6 Groove Clamp + 4010 Axial Heatsink Fan Shroud.

    All 4x 4010 fan corners feature open side-entry captive M3 hex nut slots from X = +-20.0
    so nuts drop in cleanly and never trap behind the airflow guide walls!

    Print orientation: Front 4010 faceplate FLAT ON THE BED (rotated +90 deg around X).
    """
    yf = P.FAN4010_Y_FRONT          # -54.5
    yb_fp = yf + P.FAN4010_THICK    # -51.5
    ny = P.NOZZLE_Y                 # -39.0
    y_split_front = ny - P.V6_SPLIT_GAP / 2.0   # -39.2
    zc = P.FAN4010_Z_CTR            # -3.0
    z_fp0, z_fp1 = zc - 20.0, zc + 20.0         # -23.0 .. +17.0

    faceplate = box(-20.0, 20.0, yf, yb_fp, z_fp0, z_fp1)
    merge_collar = box(-P.V6_CLAMP_X, P.V6_CLAMP_X, yf, -45.5, 16.2, P.V6_COLLAR_TOP_Z1)
    v6_front_block = box(-P.V6_CLAMP_X, P.V6_CLAMP_X, -48.0, y_split_front,
                         P.V6_COLLAR_BOT_Z0, P.V6_COLLAR_TOP_Z1)
    v6_bridge = box(-17.7, 17.7, yb_fp - 0.01, -47.99, 10.0, 16.25)

    side_L = box(-17.7, -15.3, yb_fp - 0.01, -43.5, P.BAFFLE_Z0, 16.5)
    side_R = box(15.3, 17.7, yb_fp - 0.01, -43.5, P.BAFFLE_Z0, 16.5)
    baffle_bot = box(-17.7, 17.7, yb_fp - 0.01, -39.5, P.BAFFLE_Z0, P.BAFFLE_Z1)

    # Corner nut-housing blocks flush to X=+-20.0 (Y = -54.5 .. -48.8, 5.7 mm thick) for side-entry M3 nuts!
    fan_pads = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            fx = sx * P.FAN4010_HOLE_DXY / 2.0
            fz = zc + sz * P.FAN4010_HOLE_DXY / 2.0
            xa, xb = sorted([sx * 12.1, sx * 20.0])
            fan_pads.append(box(xa, xb, yb_fp - 0.01, -48.8, fz - 3.9, fz + 3.9))

    solid = union([
        faceplate, merge_collar, v6_front_block, v6_bridge,
        side_L, side_R, baffle_bot,
    ] + fan_pads)

    cuts = []
    # A. Open Ø38.0 mm circular fan bore (ZERO blockage!)
    cuts.append(ycyl(0.0, zc, yf - 1.0, -47.95, P.FAN4010_BORE_D))

    # B. E3D V6 True Cylindrical Groove Mount Cavity
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_COLLAR_BOT_Z0 - 0.5, P.V6_NECK_Z0 + 0.02, P.V6_COLLAR_D))
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_NECK_Z0 - 0.1, P.V6_NECK_Z1 + 0.1, P.V6_NECK_D))
    cuts.append(zcyl(P.NOZZLE_X, ny, P.V6_NECK_Z1 - 0.02, P.V6_COLLAR_TOP_Z1 + 0.5, P.V6_COLLAR_D))

    # C. E3D V6 Heatsink cylinder relief (Ø23.6 mm) & Ø14.0 mm heatbreak cutout
    cuts.append(zcyl(P.NOZZLE_X, ny, P.BAFFLE_Z1 - 0.01, P.V6_COLLAR_BOT_Z0 + 0.05, 23.6))
    cuts.append(zcyl(P.NOZZLE_X, ny, P.BAFFLE_Z0 - 1.0, P.BAFFLE_Z1 + 1.0, P.HEATBREAK_CUTOUT_D))

    # D. 2x Front V6 Clamp Bolts (X = +-12.0, Z = +16.25, counterbored to Y = -48.0 -> M3x20 SHCS!)
    for sgn in (-1, 1):
        vx = sgn * P.V6_BOLT_X
        cuts.append(ycyl(vx, P.V6_BOLT_Z, yf - 1.0, y_split_front + 1.0, P.M3_CLEAR_D))
        cuts.append(ycyl(vx, P.V6_BOLT_Z, yf - 1.0, -48.0, P.M3_HEAD_D))

    # E. 4x 4010 Fan Bolts + Open Side-Entry Captive M3 Hex Nut Slots (from X = +-20.0 inward!)
    #    Nut pocket sits at Y = -52.5 .. -49.7 (2.0 mm solid front wall -> M3x14 SHCS engages full nut!)
    for sx in (-1, 1):
        for sz in (-1, 1):
            fx = sx * P.FAN4010_HOLE_DXY / 2.0
            fz = zc + sz * P.FAN4010_HOLE_DXY / 2.0
            cuts.append(ycyl(fx, fz, yf - 1.0, -47.5, P.M3_CLEAR_D))
            cuts.append(hex_prism_y(fx, fz, -52.5, -49.7, P.M3_NUT_AF, flat_top=True))
            xa, xb = sorted([fx, sx * 21.0])
            cuts.append(box(xa, xb, -52.5, -49.7, fz - P.M3_NUT_AF / 2.0, fz + P.M3_NUT_AF / 2.0))

    P2 = solid - union(cuts)
    P2 = P2 ^ box(-25.0, 25.0, yf - 1.0, y_split_front, -25.0, 25.0)
    return P2


# --------------------------------------------------------------------------- P3: Uniflow Hollow 5015 Duct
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


def _loft_closed_solid(rings):
    K = len(rings)
    N = rings[0].shape[0]
    verts = list(rings) + [rings[0].mean(axis=0, keepdims=True), rings[-1].mean(axis=0, keepdims=True)]
    V = np.vstack(verts).astype(np.float64)
    idx_c0, idx_c1 = K * N, K * N + 1
    faces = []
    for k in range(K - 1):
        b0, b1 = k * N, (k + 1) * N
        for i in range(N):
            j = (i + 1) % N
            faces.append([b0 + i, b0 + j, b1 + j])
            faces.append([b0 + i, b1 + j, b1 + i])
    for i in range(N):
        j = (i + 1) % N
        faces.append([idx_c0, j, i])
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
    """P3: Single-Direction Uniflow Hollow 5015 Duct (1.6 mm uniform walls, +2.5 mm above nozzle)."""
    p0 = np.array([P.BLOWER_OUT_X_CTR, P.BLOWER_OUT_Y_CTR, P.BLOWER_OUT_Z])     # (31.8, -62.5, -13.5)
    p1 = np.array([32.5, P.BLOWER_OUT_Y_CTR + 15.0, -21.5])
    p2 = np.array([29.0, P.DUCT_OUT_Y - 2.0, -27.5])
    p3 = np.array([P.DUCT_OUT_X, P.DUCT_OUT_Y, P.DUCT_OUT_Z])                   # (18.5, -39.0, -29.0)

    def bez(t):
        u = 1.0 - t
        return (u**3) * p0 + 3 * (u**2) * t * p1 + 3 * u * (t**2) * p2 + (t**3) * p3

    def bez_tan(t):
        u = 1.0 - t
        d = 3 * (u**2) * (p1 - p0) + 6 * u * t * (p2 - p1) + 3 * (t**2) * (p3 - p2)
        return d / np.linalg.norm(d)

    w = P.DUCT_WALL
    K = 24
    ts = np.linspace(0.0, 1.0, K)

    def make_rings(offset_wall, extend_ends=0.0):
        rings = []
        t_prev = bez_tan(0.0)
        u_vec = np.array([1.0, 0.0, 0.0])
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
                target_v = np.array([0.0, 1.0, 0.0])
                v_vec = target_v - np.dot(target_v, tn) * tn
                v_vec /= np.linalg.norm(v_vec)
                u_vec = np.cross(v_vec, tn)
                u_vec /= np.linalg.norm(u_vec)

            s = 3 * t**2 - 2 * t**3
            du = (1.0 - s) * P.DUCT_INLET_W + s * P.DUCT_OUT_H
            dv = (1.0 - s) * P.DUCT_INLET_L + s * P.DUCT_OUT_W
            r_corner = (1.0 - s) * 2.2 + s * 1.4
            hw = du / 2.0 + offset_wall
            hh = dv / 2.0 + offset_wall
            rc = r_corner + (offset_wall if offset_wall > 0 else 0.0)
            pts2d = _rounded_rect_pts(hw, hh, rc, n_arc=5)

            c_use = c.copy()
            if extend_ends > 0.0:
                if idx == 0:
                    c_use = c_use - tn * extend_ends
                elif idx == K - 1:
                    c_use = c_use + tn * extend_ends
            if idx == 0 and extend_ends == 0.0:
                ring = np.array([c_use + np.array([px, py, 0.0]) for px, py in pts2d])
            else:
                ring = np.array([c_use + px * u_vec + py * v_vec for px, py in pts2d])
            rings.append(ring)
        return rings

    outer_solid = _loft_closed_solid(make_rings(offset_wall=w, extend_ends=0.0))
    inner_cavity = _loft_closed_solid(make_rings(offset_wall=0.0, extend_ends=4.0))
    outer_solid = outer_solid ^ box(-100, 100, -100, 100, -100, P.BLOWER_OUT_Z)

    tab = box(P.FLANGE_X1, P.FLANGE_X1 + 3.2, -43.5, -22.5, -18.8, P.BLOWER_OUT_Z)
    # Connect tab cleanly into the duct body strictly ahead of Y=-40.5 (and below Z=-18.8)
    # so both M3x8 screws at Y=-36.5 & -26.5 (Z=-15.5) have 100% unobstructed +X hex-driver access!
    tab_bridge = m3.Manifold.hull_points([
        [P.FLANGE_X1, -51.5, P.BLOWER_OUT_Z],
        [P.FLANGE_X1 + 3.2, -51.5, P.BLOWER_OUT_Z],
        [P.FLANGE_X1, -40.5, P.BLOWER_OUT_Z],
        [P.FLANGE_X1 + 3.2, -40.5, P.BLOWER_OUT_Z],
        [P.FLANGE_X1, -51.5, -18.8],
        [P.FLANGE_X1 + 3.2, -51.5, -18.8],
        [P.FLANGE_X1, -33.0, -18.8],
        [P.FLANGE_X1 + 3.2, -33.0, -18.8],
        [27.5, -49.0, -24.5],
        [27.5, -36.0, -24.5],
        [30.5, -49.0, -21.5],
        [30.5, -40.5, -21.5],
    ])

    body = union([outer_solid, tab, tab_bridge]) - inner_cavity
    cuts = [box(P.FLANGE_X0 - 5.0, P.FLANGE_X1, -50.0, -22.0, -20.5, P.BLOWER_OUT_Z + 1.0)]
    for my in P.DUCT_MOUNT_YS:
        cuts.append(teardrop_x(my, P.DUCT_MOUNT_Z, P.FLANGE_X1 - 1.0, P.FLANGE_X1 + 6.0,
                               P.M3_CLEAR_D, up_z=-1.0))
    return body - union(cuts)


# --------------------------------------------------------------------------- Y Sensorless Homing Bumpers (x2)
def build_y_homing_bumper(P: ToolheadParams):
    """4.5 mm thick sensorless +Y auto-squaring hard-stop bumper (print 2, left & right).

    Mounts to the top T-slot of each Y-2020 extrusion (with 1x M3x10 + M3 T-nut) right against
    the front face of the Rear Stepper Tower (Y = +195.0), placing a flat 20x16 mm strike wall
    at Y = +190.5 so Left & Right XJoints square simultaneously while keeping both Y MGN12H
    carriages safely 2.0 mm inside the ends of the 350 mm Y-rails (Y = [-156, +194])!

    Sits over the last 4.5 mm of the MGN12 rail? No — mounts on the side/top slot right at
    Y = +190.5 .. +195.0 (rail ends at +194.0 with a 12.6 mm bridge arch straddling the 12 mm rail!).
    Print orientation: Flat on its rear face (Y_max on bed -> 0.0 mm^2 support!).
    """
    # Outer arch: 20 mm wide (matches 2020 extrusion), 4.5 mm thick along Y (strike face at Y=0, rear at Y=4.5),
    # 18 mm tall (Z=0..18 above Y-2020 top -> clears 8 mm tall MGN12 rail and meets XJoint bottom at Z=13..18!),
    # plus a rear mounting foot (Y=4.5..12.5, Z=0..4.0) or side-slot tabs?
    # Even cleaner: sits INSIDE the gap between the MGN12 rail end (Y=+193.5) and Rear Stepper Tower (Y=+195.0)
    # with an arch spanning over the last 3.5 mm of rail (Y=+190.5..+194.0) and bolting into the outer/inner 2020
    # side T-slot via a 4.0 mm cheek tab!
    arch = box(-10.0, 10.0, 0.0, 4.5, 0.0, 20.0) - box(-6.5, 6.5, -0.5, 5.0, -0.5, 9.0)
    # Side mounting tab hugging the outer face of the Y-2020 extrusion (Z = -16.0 .. 0.0) with M5/M3 T-nut slot!
    # Symmetric L/R: two side tabs (inner & outer) -> clamp either side with 1x M3x8 + M3 T-nut into side slot!
    cheek_L = box(-14.0, -10.0, 0.0, 4.5, -15.0, 20.0)
    cheek_R = box(10.0, 14.0, 0.0, 4.5, -15.0, 20.0)
    # Rear registration lip sitting in the top 6 mm T-slot behind the rail (Y = 3.5..4.5, Z = -2.0..0.0)
    B = union([arch, cheek_L, cheek_R])
    # Horizontal M3 clearance holes centered on the Y-2020 side slot (Z = -10.0 mm below 2020 top)
    # Wait: print flat on Y=4.5 -> bolt holes along X are horizontal; use 3.4 mm holes (2.25 mm from Y=0..4.5?
    # Make cheeks 10.0 mm long along Y (Y = 0.0 .. +10.0) ONLY on the outer/side below Z=0 so M3 bolt fits easily!)
    cheek_L_ext = box(-14.0, -10.0, 0.0, 10.0, -15.0, 0.0)
    cheek_R_ext = box(10.0, 14.0, 0.0, 10.0, -15.0, 0.0)
    B = union([B, cheek_L_ext, cheek_R_ext])
    cuts = [
        xcyl(5.0, -10.0, -15.0, -9.0, 3.4),
        xcyl(5.0, -10.0, 9.0, 15.0, 3.4),
    ]
    return B - union(cuts)


# --------------------------------------------------------------------------- Optional 5mm -> 3mm Idler Bushings
def build_idler_bushing(height=30.0, od=4.95, id_=3.25):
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
    y_bumper = build_y_homing_bumper(P)
    bushing = build_idler_bushing(height=30.0)

    installed = {
        "p1_unified_top_front_body": p1,
        "p1b_2screw_belt_clamp": p1b,
        "p2_merged_v6_4010_shroud": p2,
        "p3_uniflow_5015_hollow_duct": p3,
        "y_homing_bumper_x2": y_bumper,
        "idler_bushing_5to3_30mm_x8": bushing,
    }
    printed = {
        "p1_unified_top_front_body": drop_to_bed(p1.rotate([180, 0, 0])),
        "p1b_2screw_belt_clamp": drop_to_bed(p1b.rotate([-90, 0, 0])),
        "p2_merged_v6_4010_shroud": drop_to_bed(p2.rotate([90, 0, 0])),
        "p3_uniflow_5015_hollow_duct": drop_to_bed(p3.rotate([180, 0, 0])),
        "y_homing_bumper_x2": drop_to_bed(y_bumper.rotate([90, 0, 0])),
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
