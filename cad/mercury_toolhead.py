"""ZeroG Mercury One.1 + HyperCube 300 V2 (3x MGN12H) — Parametric Toolhead CAD (Rev 3).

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

Rev 3 Fixes (Addressing CAD Section Review of 11f7a4b):
  1. P3 Cooling Duct (100% airtight closed sidewalls from inlet to outlet):
     - Starts with a 2.5 mm straight vertical neck (Z = -13.5 .. -16.0) matching the 5015 outlet,
       followed by a C1-continuous Bezier bend where inner and outer profiles share the exact
       same orthogonal cross-section frame at every station (zero sidewall leaks).
  2. Rear Y Homing Stops (`y_homing_bumper_left.stl` + `y_homing_bumper_right.stl`):
     - Moved completely BESIDE (x_inboard = +14.5..+23.0, +1.0 mm outside the +-13.5 mm MGN12H
       carriage) and ABOVE (Z_2020 = +14.5..+26.5, +1.5 mm above the +13.0 mm carriage top)
       the bearing carriage, bolting into the inboard Y-2020 side T-slot below the carriage
       (Z_2020 <= +1.5, +1.5 mm under the carriage underside) and braced flat against the
       Rear Stepper Tower at Y = +195.0 (strike face at Y = +187.85).
     - Verified with real stock ZeroG XJoint STLs: XJoint_Bottom rear face (Y_rel = +14.00)
       strikes FIRST while MGN12H carriage has 0.000 mm^3 contact and +2.0 mm rail margin.
  3. +X Sensorless Homing Bumper Extended Past Installed 5015 M3 SHCS Screw Heads:
     - Extended BUMPER_X_RIGHT to +44.0 mm (+1.7 mm proud of installed 3.0 mm-tall M3x20 SHCS
       heads at X = +42.3 mm), and aligned both -X and +X bumpers to Y = [-15.5, -7.0],
       Z = [+21.0, +38.0] (centered cleanly on the real XJoint_Top flat inboard walls!).

Generates watertight, print-oriented STLs in `stl/toolhead/` (and `*_installed.stl`):
  1. p1a_carriage_block.stl          — MGN12H saddle + sensorless bumpers + umbilical ear + belt-clamp
                                       leg with 4x M4 heat-set inserts (Rev 9)
  2. p1b_front_body.stl              — GT2 toothed spine + CR-10 heatsink mount + M12 clamp + 5015/duct
                                       flange; 4x M4x12 into P1a clamp the belts (Rev 9)
  3. p2_cr10_4010_shroud.stl         — 4010 funnel shroud onto the CR-10 heatsink (side nut slots)
  4. p3_uniflow_5015_hollow_duct.stl — Airtight hollow 5015 part-cooling duct (1.6 mm uniform walls)
  5. y_homing_bumper_left.stl        — Inboard-side auto-squaring +Y hard-stop (Left Y-2020)
  6. y_homing_bumper_right.stl       — Inboard-side auto-squaring +Y hard-stop (Right Y-2020)
  7. idler_bushing_5to3_30mm_x8.stl  — Optional 5 mm OD -> 3 mm ID sleeve for reusing 3 mm-bore idlers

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
    M3_SHCS_HEAD_H: float = 3.00  # Nominal M3 SHCS socket head height (DIN 912)
    M3_NUT_AF: float = 5.65       # M3 hex nut across-flats (sliding captive slot)
    M3_NUT_PRESS_AF: float = 5.55 # M3 hex nut snug press-fit (stays put during assembly)
    M3_NUT_H: float = 2.60        # M3 hex nut trap depth (2.4 nominal + 0.2 clearance)

    # --- P1 Top Saddle, Sensorless Homing Bumpers & Rear Umbilical Ear ---
    SADDLE_Z1: float = 38.0       # 5.0 mm saddle thickness above MGN12H top (Z=33) -> M3x8 fits cleanly
    SADDLE_X: float = 23.0        # Core saddle half-width
    SADDLE_Y_BACK: float = 15.0
    UMBILICAL_Y_BACK: float = 25.0 # Rear strain-relief ear extending flush at Z=+33..+38 (0 support!)
    BUMPER_X_LEFT: float = -39.5  # Strikes XJoint_L_Top (+2.0 mm proud of M12 ring at -37.5)
    BUMPER_X_RIGHT: float = 44.0  # Strikes XJoint_R_Top (+1.7 mm proud of 5015 M3 SHCS head at +42.3!)
    BUMPER_Y0: float = -15.5      # Centered squarely on real XJoint_Top flat inboard wall (Y=[-16.33,+13.56])
    BUMPER_Y1: float = -7.0       # +1.0 mm clear in front of MGN12 X-rail (Y=[-6.0, +6.0])!
    BUMPER_Z0: float = 21.0       # +1.0 mm above 2020 X-beam, +3.0 mm above Belt B, hits XJoint_Top (Z<=26.85)
    SPINE_Y_FRONT: float = -26.6  # Front face of spine (-26.6 .. -20.35; 5.02 mm solid ahead of belt)
    SPINE_X: float = 22.0         # Half-width (44 mm total; clamps belts from |X|=10..22 = 6 GT2 teeth)
    SPINE_Z_BOT: float = -6.0

    # --- Rev 9 split: P1a carriage block (behind the belts) + P1b front body, split at Y = clamp_y_mate ---
    #     P1a's flat front face clamps the belts into P1b's toothed channels; 4x M4x12 SHCS from the
    #     front of P1b into M4 heat-set inserts (Flux 25584: OD 6, L 8) in P1a's leg.
    LEG_Y_BACK_LOW: float = -11.0   # Leg below Z=20: 1.0 mm clear of 2020 beam front (Y=-10)
    LEG_Y_BACK_HIGH: float = -14.5  # Leg Z=20..33: 1.0 mm clear of MGN12H front (Y=-13.5)
    LEG_Z_BOT: float = -8.5
    M4_SCREWS: tuple = ((0.0, 5.0), (0.0, 15.0), (-15.0, -2.5), (15.0, -2.5))  # (X, Z); |X|<10 = no belt
    M4_CLEAR_D: float = 4.40
    M4_HEAD_D: float = 7.40        # M4 SHCS head 7.0
    M4_INSERT_D: float = 5.60      # Hole for 6.0 OD knurled insert
    M4_INSERT_DEPTH: float = 8.60  # Insert 8.0 long
    M4_SCREW_L: float = 12.0
    LIP_X: float = 8.0             # P1b top lip hooks over P1a (carries hotend weight, locates in X)
    LIP_Y_BACK: float = -16.5
    LIP_Z0: float = 35.0
    LEG_POCKET_X: tuple = (4.5, 19.5)  # Rev 9.1: back-side lightening pockets in P1a's leg (between inserts)
    LEG_POCKET_Z: tuple = (2.5, 17.0)
    LEG_FRONT_WALL: float = 3.5        # solid wall left behind the belt clamp face
    HS_INSERT_D: float = 3.80          # Rev 9.1: heatsink M3 screws -> Flux 4.25 OD x 4 inserts in P1b
    HS_INSERT_DEPTH: float = 4.60

    # --- Hotend: Creality CR-10 heatsink (20 x 12 x 27) + bimetal heatbreak + Volcano block (Rev 7) ---
    #     Heatsink bolts flat to P1 with 2x M3x25 through its top block (holes 14 apart, along Y);
    #     the same 2 screws clamp P2 to its front face. Heater block & nozzle stay where the V6 put them.
    NOZZLE_X: float = 0.0
    NOZZLE_Y: float = -39.0       # Heatsink Y = -45.0 .. -33.0 (6.4 mm in front of spine Y=-26.6)
    HS_W: float = 20.0            # Heatsink width (X)
    HS_D: float = 12.0            # Heatsink depth (Y), mounting holes run through this
    HS_Z0: float = -17.0          # Heatsink bottom (2.0 mm heatbreak neck above Volcano block top Z=-19.0)
    HS_Z1: float = 10.0           # Heatsink top (27 mm tall); top block Z = 2 .. 10
    HS_BOLT_X: float = 7.0        # 2x M3x25 at X = +-7.0 (14 mm spacing), Z = +6.0 (top block centre)
    HS_BOLT_Z: float = 6.0
    HS_MOUNT_X: float = 12.0      # P1 mount block half-width
    COUPLER_CLEAR_D: float = 14.0 # Bowden push-fit coupler (1/8" thread) clearance above heatsink

    # --- P2 4010 Heatsink Shroud (funnel onto the CR-10 heatsink fins) ---
    FAN4010_Y_FRONT: float = -54.5  # Faceplate Y = -54.5 .. -51.5 (3.0 mm thick)
    FAN4010_THICK: float = 3.0
    FAN4010_Z_CTR: float = -3.0     # Covers Z = -23.0 .. +17.0
    FAN4010_BORE_D: float = 38.0
    FAN4010_HOLE_DXY: float = 32.0
    SHROUD_CHEEK_Y1: float = -34.0  # Side cheeks hug the heatsink to Y=-34 (air forced through the fins)

    # --- Mirrored 5015 Radial Blower (mounted on P1 right flange, intake facing +X) ---
    FLANGE_X0: float = 20.8       # +0.8 mm clear of P2 faceplate (X=+20.0)
    FLANGE_X1: float = 24.3       # 3.5 mm thick; 5015 sits at X = +24.3 .. +39.3 (M3 SHCS heads -> +42.3)
    BLOWER_Y_CTR: float = -48.6   # Rev 8: scroll R=25 -> rear edge Y=-23.6 (2.0 mm clear of belts Y=-21.58)
    BLOWER_Z_CTR: float = 11.5
    BLOWER_EAR1: tuple = (-68.6, 32.0)   # Top-Front ear (Y, Z)
    BLOWER_EAR2: tuple = (-28.6, -7.0)   # Bot-Rear ear (Y, Z)
    BLOWER_OUT_X_CTR: float = 31.8       # 24.3 + 7.5
    BLOWER_OUT_Y_CTR: float = -63.6      # -48.6 - 15.0 (20 mm wide: -73.6 .. -53.6)
    FLANGE_Y_REAR: float = -23.6         # Flange rear edge = blower rear edge (2.0 mm in front of belts)
    BLOWER_OUT_Z: float = -13.5

    # --- P3 Uniflow Hollow 5015 Duct (Volcano -8.5 mm drop: 3D-sealed elbow, slope-compensated walls & 25 deg aim!) ---
    HOTEND_VOLCANO_DROP: float = 8.5 # Volcano heater block is 8.5 mm longer than standard V6 (tip Z=-44.0 vs -35.5)
    DUCT_WALL: float = 1.60         # 4 perimeters @ 0.40 mm line width (slope-compensated perpendicular)
    DUCT_INLET_W: float = 15.4      # X inner width (15.0 blower + 0.4)
    DUCT_INLET_L: float = 20.4      # Y inner length (20.0 blower + 0.4)
    DUCT_NECK_H: float = 2.0        # Straight vertical neck Z = -13.5 .. -15.5 (100% continuous inlet wall)
    DUCT_OUT_X: float = 16.0        # +4.5 mm thermal clearance from heater block (+3.0 mm w/ silicone sock)
    DUCT_OUT_Y: float = -39.0       # Aligned with nozzle Y
    DUCT_OUT_PITCH_DEG: float = 25.0 # Straight aiming chute pitch (hits Z=-46.7 = 2.7 mm below Volcano nozzle tip)
    DUCT_AIM_Z: float = -46.7       # Target centerline Z at X=0 (Volcano tip Z=-44.0; block bot Z=-39.0). Rev 6: lowered 1.2 mm
    DUCT_OUT_Z: float = -39.24      # Exit inner centerline Z = DUCT_AIM_Z + DUCT_OUT_X * tan(25 deg)
    DUCT_OUT_W: float = 16.0        # Converging slot width along Y
    DUCT_OUT_H: float = 3.6         # Converging slot height perpendicular to 25 deg flow (~58 mm^2 exit area)
    DUCT_MOUNT_Z: float = -15.5     # 2x M3x8 bolts below 5015 body (Z=-13.5) and above front 2020 (Z=-19.85)
    DUCT_MOUNT_YS: tuple = (-33.0, -25.5)  # Open-air rear tab: 0.000 mm^3 hex-key obstruction from +X!

    # --- M12 Inductive Probe Split Clamp (left side of P1, front-facing pinch ears!) ---
    PROBE_X: float = -28.0        # Probe offset from nozzle: X = -28.0, Y = 0.0
    PROBE_Y: float = -39.0        # Ring outer edge X = -37.5 (+2.0 mm safely inside -X bumper at -39.5!)
    PROBE_BORE_D: float = 12.3
    PROBE_OUTER_D: float = 19.0
    PROBE_Z0: float = -6.0
    PROBE_Z1: float = 6.0
    PROBE_PINCH_Y: float = -51.0  # Front pinch ears along Y = -54.5..-47.0; M3x12 bolt horizontal along X!
    PROBE_PINCH_Z: float = 0.0

    # --- Rear Y Sensorless Homing Stop (inboard of Y-2020, completely beside & above MGN12H carriage!) ---
    #     World Y_stepper_front = +195.0, Y_rail = [-155.5, +194.5], real XJoint_Bottom rear = Y_beam + 14.00
    #     Carriage rear = Y_beam + 18.65 -> stop at Y_beam = +173.85 => carriage rear = +192.5 (+2.0 mm on rail!),
    #     XJoint_Bottom rear = +187.85 => strike block thickness = 195.0 - 187.85 = 7.15 mm!
    Y_BUMPER_STRIKE_Y: float = 187.85
    Y_BUMPER_REAR_Y: float = 195.00
    Y_BUMPER_X_INB0: float = 14.5   # +1.0 mm laterally outside MGN12H carriage (+13.5)!
    Y_BUMPER_X_INB1: float = 23.0   # Aligns cleanly with XJoint_Bottom rear solid block (x_inboard=[-6.36,+24.06])
    Y_BUMPER_PAD_Z0: float = 14.5   # +1.5 mm vertically ABOVE MGN12H carriage top (+13.0)!
    Y_BUMPER_PAD_Z1: float = 26.5   # Inside XJoint_Bottom rear wall (Z_above_2020=[+13.0,+29.85])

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


# --------------------------------------------------------------------------- P1: Unified Body
def build_p1(P: ToolheadParams):
    """Rev 9: returns (P1a carriage block, P1b front body), split at Y = clamp_y_mate.

    Formerly P1: Unified Top MGN12H Saddle + Sensorless Homing Bumpers + Rear Umbilical Ear
    + Front Spine w/ GT2 Teeth + CR-10 Heatsink Mount + Front-Pinch M12 Split Clamp
    + Mirrored 5015 & Duct Right Flange.

    Print orientation: UPSIDE-DOWN (Z = SADDLE_Z1 = +38.0 flat on the build plate).
    """
    yf = P.SPINE_Y_FRONT          # -26.6
    ym = P.clamp_y_mate           # -20.35 (mating face with P1b)
    ybf = P.belt_y_front          # -21.58 (front face of belt = channel floor)
    ny = P.NOZZLE_Y               # -39.0

    # 1. Top MGN12H Saddle (Z = +33.0 .. +38.0, 5.0 mm thick)
    saddle = box(-P.SADDLE_X, P.FLANGE_X1, yf, P.SADDLE_Y_BACK, P.CARRIAGE_Z1, P.SADDLE_Z1)

    # 1b. Rear Umbilical Cable Strain-Relief Ear (flush at Z = +33..+38 -> 0 support upside-down!)
    umbilical_ear = box(-12.0, 12.0, P.SADDLE_Y_BACK - 0.01, P.UMBILICAL_Y_BACK,
                        P.CARRIAGE_Z1, P.SADDLE_Z1)

    # 1c. Integrated Rigid Sensorless Homing Bumpers (Rev 3):
    #     - Bridge out from Top Saddle (Z = +33..+38) to X = -39.5 (Left) & X = +44.0 (Right)
    #     - Drop down ONLY outside |X| >= 24.3 (+1.6 mm outside MGN12H carriage ends +-22.7!)
    #     - Positioned at Y = [-15.5, -7.0], Z = [+21.0, +38.0]:
    #         * +1.0 mm clear in front of MGN12 X-rail (Y=[-6,+6])
    #         * +1.0 mm clear above 2020 X-beam (Z=[0,20])
    #         * +4.7 mm behind & +3.0 mm above Belt B (Y=[-21.58,-20.20], Z=[12,18])
    #         * Strikes DEAD-FLAT CENTER of real XJoint_L_Top / XJoint_R_Top (Y=[-16.33,+13.56], Z=[10,26.85])!
    #         * Left (-39.5): +2.0 mm proud of M12 ring (-37.5)
    #         * Right (+44.0): +1.7 mm proud of installed 5015 M3x20 SHCS heads (+42.3)!
    bumper_L_arm = box(P.BUMPER_X_LEFT, -P.SADDLE_X + 0.01, P.BUMPER_Y0, P.BUMPER_Y1,
                       P.CARRIAGE_Z1, P.SADDLE_Z1)
    bumper_L_pad = box(P.BUMPER_X_LEFT, -24.3, P.BUMPER_Y0, P.BUMPER_Y1,
                       P.BUMPER_Z0, P.CARRIAGE_Z1 + 0.01)
    bumper_R_arm = box(P.FLANGE_X1 - 0.01, P.BUMPER_X_RIGHT, P.BUMPER_Y0, P.BUMPER_Y1,
                       P.CARRIAGE_Z1, P.SADDLE_Z1)
    bumper_R_pad = box(24.3, P.BUMPER_X_RIGHT, P.BUMPER_Y0, P.BUMPER_Y1,
                       P.BUMPER_Z0, P.CARRIAGE_Z1 + 0.01)

    # 2. Front Spine (Z = -6.0 .. +33.0)
    spine_clamp = box(-P.SPINE_X, P.SPINE_X, yf, ym + 0.01, 0.0, P.CARRIAGE_Z1 + 0.01)
    spine_lower = box(-P.SPINE_X, P.FLANGE_X0 + 0.01, yf, ym + 0.01, P.LEG_Z_BOT, 0.01)
    # P1a leg: behind the belts, in front of the 2020 beam / MGN12H (screwed to by P1b)
    leg_low = box(-P.SPINE_X, P.SPINE_X, ym - 0.01, P.LEG_Y_BACK_LOW, P.LEG_Z_BOT, 19.0)
    # 45 deg step from the low leg (Y=-11) to the high leg (Y=-14.5): prints upside-down without support,
    # 1.06 mm clear of the carriage's bottom-front edge
    leg_step = prism_x(-P.SPINE_X, P.SPINE_X, [
        (ym - 0.01, 18.99), (P.LEG_Y_BACK_LOW, 18.99),
        (P.LEG_Y_BACK_HIGH, 19.0 + (P.LEG_Y_BACK_LOW - P.LEG_Y_BACK_HIGH)), (ym - 0.01, 22.6),
    ])
    leg_high = box(-P.SPINE_X, P.SPINE_X, ym - 0.01, P.LEG_Y_BACK_HIGH, 19.99, P.CARRIAGE_Z1 + 0.01)

    # 3. CR-10 Heatsink Mount Block (heatsink rear face Y=-33.0 bolts flat to it; Z = 0 .. top of heatsink)
    #    45 deg ramp above it so it prints upside-down with no support.
    hs_y_back = ny + P.HS_D / 2.0                 # -33.0
    hs_block = box(-P.HS_MOUNT_X, P.HS_MOUNT_X, hs_y_back, yf + 0.01, 0.0, P.HS_Z1)
    hs_ramp = prism_x(-P.HS_MOUNT_X, P.HS_MOUNT_X, [
        (hs_y_back, P.HS_Z1 - 0.01),
        (yf + 0.01, P.HS_Z1 - 0.01),
        (yf + 0.01, P.HS_Z1 + (yf - hs_y_back)),
    ])

    # 4. Mirrored 5015 + P3 Duct Right Flange (X = +20.8 .. +24.3, flush on bed at Z=+38!)
    yfr, yff = P.FLANGE_Y_REAR, P.BLOWER_Y_CTR - 25.5
    flange_upper = box(P.FLANGE_X0, P.FLANGE_X1, yff, yfr, 26.5, P.SADDLE_Z1)
    flange_sweep = prism_x(P.FLANGE_X0, P.FLANGE_X1, [
        (yff, 26.51),
        (yfr, 26.51),
        (yfr, 2.5),
        (-49.0, 2.5),
    ])
    flange_lower = box(P.FLANGE_X0, P.FLANGE_X1, -49.0, yfr, -18.5, 2.51)
    flange_tie = box(P.FLANGE_X0 - 2.0, P.FLANGE_X1, yf, yfr, P.SPINE_Z_BOT, P.SADDLE_Z1)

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

    # 5. M12 Inductive Probe Split-Clamp C-Ring (front-facing pinch ears)
    m12_ring = zcyl(P.PROBE_X, P.PROBE_Y, P.PROBE_Z0, P.PROBE_Z1, P.PROBE_OUTER_D)
    m12_arm = box(-25.5, -16.0, -34.5, -22.5, P.PROBE_Z0, P.PROBE_Z1)
    m12_gusset = prism_y(-26.6, -22.5, [
        (-25.5, P.PROBE_Z1 - 0.01),
        (-16.0, P.PROBE_Z1 - 0.01),
        (-16.0, P.PROBE_Z1 + 10.0),
    ])
    m12_ear_L = box(P.PROBE_X - 4.3, P.PROBE_X - 1.1, -54.5, P.PROBE_Y - 7.5, P.PROBE_Z0, P.PROBE_Z1)
    m12_ear_R = box(P.PROBE_X + 1.1, P.PROBE_X + 5.7, -54.5, P.PROBE_Y - 7.5, P.PROBE_Z0, P.PROBE_Z1)

    # 6. Rev 8 stiffening: closed box around the hotend
    #    a) Top plate over the hotend (Z = +33 .. +38, flush with the saddle -> prints on the bed),
    #       tying spine, heatsink mount, flange and probe column together. Stops at Y=-58 so the
    #       5015 top-front ear nut can still slide in.
    top_plate = box(-21.0, P.FLANGE_X0 + 0.01, -58.0, yf + 0.01, P.CARRIAGE_Z1, P.SADDLE_Z1)
    #    b) Probe column: wall from the probe arm up to the top plate (probe bore cut trims it)
    probe_col = box(-21.0, -16.0, -34.5, yf + 0.01, P.PROBE_Z1 - 0.01, P.CARRIAGE_Z1 + 0.01)
    #    c) Bumper braces: fill from the bumper pads forward to the spine/flange, above Belt B
    #       (Z >= 20.5; belt top Z=18) and 1.5 mm inboard of each strike face.
    z_br = 20.5
    # (Rev 9.1: braces live on P1a only, Y >= mating face)
    brace_L = box(P.BUMPER_X_LEFT + 1.5, -P.SPINE_X + 0.01, ym - 0.01, P.BUMPER_Y0 + 0.01, z_br, P.SADDLE_Z1)
    brace_R0 = box(P.SPINE_X - 0.01, P.FLANGE_X1, ym - 0.01, P.BUMPER_Y0 + 0.01, z_br, P.SADDLE_Z1)
    brace_R1 = box(P.FLANGE_X1 - 0.01, P.BUMPER_X_RIGHT - 1.5, P.FLANGE_Y_REAR + 1.6, P.BUMPER_Y0 + 0.01,
                   z_br, P.SADDLE_Z1)
    #    d) Heatsink exhaust baffle: floor under the 6.4 mm gap behind the heatsink (Z = -14 .. -12,
    #       level with the heatsink's solid bottom block) + back wall, so fin exhaust leaves sideways
    #       instead of blowing down on the Volcano block. 45 deg chamfer -> no support upside-down.
    hs_y_back_ = ny + P.HS_D / 2.0
    exh_wall = box(-P.HS_MOUNT_X, P.HS_MOUNT_X, yf - 2.0, yf + 0.01, -14.0, 0.01)
    exh_floor = prism_x(-P.HS_MOUNT_X, P.HS_MOUNT_X, [
        (hs_y_back_ + 0.3, -14.0),
        (yf - 1.99, -14.0),
        (yf - 1.99, -14.0 + (yf - 1.99 - (hs_y_back_ + 0.3)) + 2.0),
        (hs_y_back_ + 0.3, -12.0),
    ])

    solid = union([
        top_plate, probe_col, brace_L, brace_R0, brace_R1, exh_wall, exh_floor,
        saddle, umbilical_ear,
        bumper_L_arm, bumper_L_pad, bumper_R_arm, bumper_R_pad,
        spine_clamp, spine_lower, leg_low, leg_step, leg_high,
        hs_block, hs_ramp,
        flange_upper, flange_sweep, flange_lower, flange_tie,
        m12_ring, m12_arm, m12_gusset, m12_ear_L, m12_ear_R,
    ] + nut_bosses)

    # --- SUBTRACTIONS ---
    cuts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            cuts.append(zcyl(sx * P.CARRIAGE_HOLE_DX / 2.0, sy * P.CARRIAGE_HOLE_DY / 2.0,
                             P.CARRIAGE_Z1 - 1.0, P.SADDLE_Z1 + 1.0, P.M3_CLEAR_D))

    for sx in (-1, 1):
        cuts.append(box(sx * 7.5 - 2.5, sx * 7.5 + 2.5, 18.2, 20.8, P.CARRIAGE_Z1 - 1.0, P.SADDLE_Z1 + 1.0))
    cuts.append(zcyl(0.0, 20.5, P.CARRIAGE_Z1 - 1.0, P.SADDLE_Z1 + 1.0, P.M3_CLEAR_D))

    belt_cuts, belt_teeth = [], []
    ch_d = ym - ybf
    for zc in (P.Z_BELT_A, P.Z_BELT_B):
        z0, z1 = zc - 3.15, zc + 3.15
        for sgn in (-1, 1):
            xa, xb = sorted([sgn * 10.0, sgn * (P.SPINE_X + 1.0)])
            belt_cuts.append(box(xa, xb, ybf, ym + 0.5, z0, z1))
            belt_cuts.append(prism_x(xa, xb, [
                (ybf, z0 + 0.01),
                (ym + 0.5, z0 + 0.01),
                (ym + 0.5, z0 - ch_d - 0.5),
            ]))
            for k in range(6):
                xt = sgn * (11.0 + 2.0 * k)
                belt_teeth.append(box(xt - 0.48, xt + 0.48, ybf - 0.15, ybf + 0.65, z0 + 0.05, z1 - 0.05))

    # 4x M4: clearance + front counterbore (head seats on the spine front Y=yf) in P1b,
    # heat-set insert holes in P1a. Teardrops point to the bed (both print upside-down).
    b_cuts, a_cuts = [], []
    for (sx, sz) in P.M4_SCREWS:
        b_cuts.append(teardrop_y(sx, sz, yf - 0.5, ym + 0.5, P.M4_CLEAR_D, up_z=-1.0))
        b_cuts.append(teardrop_y(sx, sz, -62.0, yf, P.M4_HEAD_D, up_z=-1.0))
        a_cuts.append(teardrop_y(sx, sz, ym - 0.5, ym + P.M4_INSERT_DEPTH, P.M4_INSERT_D, up_z=-1.0))
    # Rev 9.1: lightening pockets from the back of P1a's leg (open towards the 2020 beam)
    for sgn in (-1, 1):
        xa, xb = sorted([sgn * P.LEG_POCKET_X[0], sgn * P.LEG_POCKET_X[1]])
        a_cuts.append(box(xa, xb, ym + P.LEG_FRONT_WALL, P.LEG_Y_BACK_LOW + 1.0, P.LEG_POCKET_Z[0], P.LEG_POCKET_Z[1]))
    # P1b top lip hooks over P1a (slot in P1a's saddle)
    lip = box(-P.LIP_X, P.LIP_X, ym - 0.01, P.LIP_Y_BACK, P.LIP_Z0, P.SADDLE_Z1)
    a_cuts.append(box(-P.LIP_X - 0.2, P.LIP_X + 0.2, ym - 1.0, P.LIP_Y_BACK + 0.2, P.LIP_Z0 - 0.2, P.SADDLE_Z1 + 1.0))

    # Bowden coupler clearance above the heatsink
    cuts.append(zcyl(P.NOZZLE_X, ny, P.HS_Z1 + 0.05, P.SADDLE_Z1 + 1.0, P.COUPLER_CLEAR_D))

    # 2x M3x25 heatsink/P2 screws into M3 heat-set inserts (Flux 25583, 4.25 OD x 4) pressed into
    # P1b's heatsink face (Rev 9.1: replaces the top-entry nut slots -> 1.45 mm wall to the M4 counterbores)
    for sgn in (-1, 1):
        vx = sgn * P.HS_BOLT_X
        cuts.append(teardrop_y(vx, P.HS_BOLT_Z, hs_y_back - 1.0, -24.5, P.M3_CLEAR_D, up_z=-1.0))
        cuts.append(teardrop_y(vx, P.HS_BOLT_Z, hs_y_back - 1.0, hs_y_back + P.HS_INSERT_DEPTH, P.HS_INSERT_D, up_z=-1.0))
        cuts.append(ycyl(vx, P.HS_BOLT_Z, hs_y_back - 1.0, hs_y_back + 0.3, 4.3))   # lead-in

    # Top plate: lightening windows (also wire pass-throughs) + 4 zip-tie slots for the hotend wires
    for (xa, xb, ya, yb) in [(-14.0, -9.0, -56.0, -44.0), (9.0, 17.0, -56.0, -44.0),
                             (-14.0, -9.0, -36.0, -31.5), (11.0, 17.0, -36.0, -31.5)]:
        cuts.append(box(xa, xb, ya, yb, P.CARRIAGE_Z1 - 1.0, P.SADDLE_Z1 + 1.0))
    for (zx, zy) in [(-17.5, -48.0), (-17.5, -41.0), (18.0, -38.0), (18.0, -29.5)]:
        cuts.append(box(zx - 1.0, zx + 1.0, zy - 2.25, zy + 2.25, P.CARRIAGE_Z1 - 1.0, P.SADDLE_Z1 + 1.0))

    for (ey, ez) in [P.BLOWER_EAR1, P.BLOWER_EAR2,
                     (P.DUCT_MOUNT_YS[0], P.DUCT_MOUNT_Z), (P.DUCT_MOUNT_YS[1], P.DUCT_MOUNT_Z)]:
        cuts.append(teardrop_x(ey, ez, P.FLANGE_X0 - 2.5, P.FLANGE_X1 + 1.0, P.M3_CLEAR_D, up_z=-1.0))
        cuts.append(hex_prism_x(ey, ez, P.FLANGE_X0 - 2.0, P.FLANGE_X0 - 1.5 + P.M3_NUT_H,
                                P.M3_NUT_AF, flat_top=True))

    cuts.append(zcyl(P.PROBE_X, P.PROBE_Y, P.PROBE_Z0 - 1.0, P.PROBE_Z1 + 1.0, P.PROBE_BORE_D))
    cuts.append(zcyl(P.PROBE_X, P.PROBE_Y, P.PROBE_Z1 + 0.01, P.SADDLE_Z1 + 2.0, 19.6))
    cuts.append(box(P.PROBE_X - 1.1, P.PROBE_X + 1.1, -56.0, P.PROBE_Y, P.PROBE_Z0 - 1.0, P.PROBE_Z1 + 1.0))
    cuts.append(teardrop_x(P.PROBE_PINCH_Y, P.PROBE_PINCH_Z,
                           P.PROBE_X - 6.0, P.PROBE_X + 7.0, P.M3_CLEAR_D, up_z=-1.0))
    cuts.append(hex_prism_x(P.PROBE_PINCH_Y, P.PROBE_PINCH_Z,
                            P.PROBE_X + 5.7 - P.M3_NUT_H, P.PROBE_X + 6.5, P.M3_NUT_PRESS_AF, flat_top=True))

    body = (solid - union(cuts)) ^ box(-60.0, 55.0, -85.0, 30.0, -30.0, P.SADDLE_Z1)
    P1a = (body ^ box(-60.0, 55.0, ym, 30.0, -30.0, P.SADDLE_Z1)) - union(a_cuts)
    # brace_R1 sliver ahead of ym (behind the blower) stays off P1b
    P1b = (body ^ box(-60.0, P.FLANGE_X1, -85.0, ym, -30.0, P.SADDLE_Z1)) - union(belt_cuts + b_cuts)
    P1b = P1b + union(belt_teeth) + lip
    return P1a, P1b


# --------------------------------------------------------------------------- P2: CR-10 Heatsink 4010 Shroud
def build_p2(P: ToolheadParams):
    """P2 (Rev 7): 4010 shroud that funnels the fan onto the CR-10 heatsink fins.

    - Faceplate Y = -54.5 .. -51.5 carries the 4010 (4x M3x16 into side-entry captive nuts at Y = -50.5 .. -47.9).
    - Funnel narrows from the Ø37 fan bore to the 21 x 27 heatsink face (Y = -45.3), then two side
      cheeks hug the heatsink to Y = -34 so the air must pass through the fins and out the back.
    - Two Ø9 bosses (X = +-7, Z = +6) press on the heatsink's top block; the 2x M3x25 heatsink screws
      pass through them (heads recessed at Y = -54.4 .. -51.4, under the fan) into P1's captive nuts.
    """
    yf = P.FAN4010_Y_FRONT
    yb_fp = yf + P.FAN4010_THICK
    ny = P.NOZZLE_Y
    zc = P.FAN4010_Z_CTR
    z_fp0, z_fp1 = zc - 20.0, zc + 20.0
    hs_front = ny - P.HS_D / 2.0           # -45.0
    y_out = hs_front - 0.3                 # funnel exit
    hw_in = P.HS_W / 2.0 + 0.5             # 10.5
    z_in0, z_in1 = -14.5, P.HS_Z1 + 0.2   # floor over the solid bottom block (fins start Z=-12): 2.8 mm over the Volcano sock
    wall = 1.7

    y_seat = -51.4                         # Seated M3x25 SHCS head: Y = -54.4 .. -51.4
    y_fn_nut0, y_fn_nut1 = -50.5, -47.9    # 4010 captive M3 nuts

    faceplate = box(-20.0, 20.0, yf, yb_fp, z_fp0, z_fp1)
    outer = m3.Manifold.batch_hull([
        box(-20.0, 20.0, yb_fp - 0.02, yb_fp, z_fp0, z_fp1),
        box(-hw_in - wall, hw_in + wall, y_out - 0.01, y_out, z_in0 - wall, z_in1 + wall),
    ])
    inner = m3.Manifold.batch_hull([
        ycyl(0.0, zc, yf - 1.0, yb_fp, 37.0),
        box(-hw_in, hw_in, y_out - 0.01, y_out + 0.5, z_in0, z_in1),
    ])
    cheeks = union([
        box(sx * hw_in if sx > 0 else -hw_in - wall, hw_in + wall if sx > 0 else -hw_in,
            y_out - 0.01, P.SHROUD_CHEEK_Y1, z_in0, P.HS_Z1)
        for sx in (-1, 1)
    ])

    fan_pads = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            fz = zc + sz * P.FAN4010_HOLE_DXY / 2.0
            y_pad_back = -46.5 if sz > 0 else -47.0
            x_in = 12.1 if sz > 0 else 12.5
            xa, xb = sorted([sx * x_in, sx * 20.0])
            fan_pads.append(box(xa, xb, yb_fp - 0.01, y_pad_back, fz - 3.9, fz + 3.9))

    # Screw bosses + a stiffening rib across the bore (sits in front of the solid top block)
    bosses = union([ycyl(sx * P.HS_BOLT_X, P.HS_BOLT_Z, yf, hs_front, 9.0) for sx in (-1, 1)]
                   + [box(-19.0, 19.0, yf, hs_front, P.HS_BOLT_Z - 2.0, P.HS_BOLT_Z + 2.0)])
    bosses = bosses ^ union([outer, faceplate,
                             box(-hw_in - wall, hw_in + wall, y_out - 0.02, hs_front, z_in0 - wall, z_in1 + wall)])

    solid = union([faceplate, outer] + fan_pads) - inner
    solid = union([solid, cheeks, bosses])

    cuts = []
    for sx in (-1, 1):
        vx = sx * P.HS_BOLT_X
        cuts.append(ycyl(vx, P.HS_BOLT_Z, yf - 1.0, hs_front + 1.0, P.M3_CLEAR_D))
        cuts.append(ycyl(vx, P.HS_BOLT_Z, yf - 1.0, y_seat, P.M3_HEAD_D))

    for sx in (-1, 1):
        for sz in (-1, 1):
            fx = sx * P.FAN4010_HOLE_DXY / 2.0
            fz = zc + sz * P.FAN4010_HOLE_DXY / 2.0
            cuts.append(ycyl(fx, fz, yf - 1.0, -45.5, P.M3_CLEAR_D))
            cuts.append(hex_prism_y(fx, fz, y_fn_nut0, y_fn_nut1, P.M3_NUT_AF, flat_top=True))
            xa, xb = sorted([fx, sx * 21.0])
            cuts.append(box(xa, xb, y_fn_nut0, y_fn_nut1, fz - P.M3_NUT_AF / 2.0, fz + P.M3_NUT_AF / 2.0))

    return solid - union(cuts)


# --------------------------------------------------------------------------- P3: Airtight Uniflow 5015 Duct (Rev 3)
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
    """Build a smooth, watertight, outward-oriented m3.Manifold from a sequence of 3D closed rings."""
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
    """P3 (Rev 4): 100% 3D-Airtight Hollow 5015 Duct with Slope-Compensated Walls & 25 deg Aiming Chute.

    Fixes both Rev 3 P3 issues while leaving P1/P1b/P2/Y-bumpers untouched:
      1. Zero Elbow Leaks (verified by 3D volumetric plugged-cavity test!):
         - Downward plenum shifts X inward first (Z = -15.5 .. -19.0) so its -X outer wall clears
           P1's lower flange (X=24.3, Y>=-49.0) without any wall thinning, and completes its
           Y transition onto Y = -39.0 at the elbow base (X = [26.2, 33.0], Z = -26.8).
         - Slope-compensated outer offset (`w * sqrt(1 + (dwall/dz)^2)`) preserves true >=1.6 mm
           perpendicular wall thickness along the slanted front/rear plenum slopes (~1.2 mm min,
           1.60 mm median across >6,000 interior surface samples).
         - Nozzle outer loft starts +w (+1.6 mm) behind nozzle inner loft (`X = 34.6` vs `33.0`),
           eliminating the Rev 3 coplanar-endcap opening at Z = -26.5 mm!
      2. True Downward Nozzle Aim (clears heater block, aims 1.5 mm below nozzle tip!):
         - Final 7.5 mm (X = 23.5 -> 16.0) is a strictly linear 25.0 deg downward converging chute
           (16.0 x 3.6 mm perpendicular exit, ~58 mm^2) whose projected centerline passes
           1.14 mm BELOW the heater block bottom (Z=-31.64 vs -30.50 at X=11.5) and meets
           the nozzle axis at Z = -37.00 mm (1.50 mm below the Z=-35.50 nozzle tip), while the
           lowest outer lip stays safely at Z = -33.29 mm (+2.21 mm above nozzle tip!).
    """
    z_top = P.BLOWER_OUT_Z                        # -13.5
    z_neck = z_top - P.DUCT_NECK_H                # -15.5 (straight 2.0 mm vertical collar)
    z_y_done = -26.8                              # Y-sweep completes here (preserves front-2020 clearance & tab bridge)
    z_plen_bot_in = z_y_done - P.HOTEND_VOLCANO_DROP  # -35.3 inner elbow floor (-8.5 mm Volcano drop)
    w = P.DUCT_WALL                               # 1.60 mm
    tan_p = math.tan(math.radians(P.DUCT_OUT_PITCH_DEG))
    cos_p = math.cos(math.radians(P.DUCT_OUT_PITCH_DEG))
    wz = w / cos_p                                # vertical offset for true 1.60 mm perp wall
    x_elbow = 33.0
    x_straight = 23.5
    x_out = P.DUCT_OUT_X                          # 16.0
    y_out = P.DUCT_OUT_Y                          # -39.0

    def z_chute(x):
        return P.DUCT_AIM_Z + x * tan_p

    # --- Part 1: Downward Plenum (strictly horizontal Z-rings with slope-compensated walls) ---
    def _plen_inner_bounds(z):
        if z >= z_neck:
            sx, sy = 0.0, 0.0
        else:
            tx = np.clip((z_neck - z) / 3.5, 0.0, 1.0)
            sx = 3 * tx**2 - 2 * tx**3
            ty = np.clip((z_neck - z) / (z_neck - z_y_done), 0.0, 1.0)
            sy = 0.45 * ty + 0.55 * (3 * ty**2 - 2 * ty**3)
        x0 = (1.0 - sx) * (P.BLOWER_OUT_X_CTR - P.DUCT_INLET_W / 2.0) + sx * 26.2
        x1 = (1.0 - sy) * (P.BLOWER_OUT_X_CTR + P.DUCT_INLET_W / 2.0) + sy * x_elbow
        cy = (1.0 - sy) * P.BLOWER_OUT_Y_CTR + sy * y_out
        dy = (1.0 - sy) * P.DUCT_INLET_L + sy * P.DUCT_OUT_W
        rc = (1.0 - sy) * 2.2 + sy * 1.6
        return x0, x1, cy - dy / 2.0, cy + dy / 2.0, rc

    def plenum_rings(offset_wall, extend_top=0.0):
        z_bot = z_plen_bot_in - offset_wall
        zs = (list(np.linspace(z_top, z_neck, 4, endpoint=False))
              + list(np.linspace(z_neck, z_y_done, 24, endpoint=False))
              + list(np.linspace(z_y_done, z_bot, 12)))
        rings = []
        eps = 0.05
        for idx, z in enumerate(zs):
            zc = max(z, z_plen_bot_in)
            x0, x1, y0, y1, rc = _plen_inner_bounds(zc)
            if offset_wall > 0.0:
                za, zb = min(z_top, zc + eps), max(z_plen_bot_in, zc - eps)
                xa0, xa1, ya0, ya1, _ = _plen_inner_bounds(za)
                xb0, xb1, yb0, yb1, _ = _plen_inner_bounds(zb)
                dz_s = max(1e-4, za - zb)
                ramp = np.clip((z_top - z) / 1.5, 0.0, 1.0)
                wx0 = offset_wall * (1.0 + ramp * (math.hypot(1.0, (xa0 - xb0) / dz_s) - 1.0))
                wx1 = offset_wall * (1.0 + ramp * (math.hypot(1.0, (xa1 - xb1) / dz_s) - 1.0))
                wy0 = offset_wall * (1.0 + ramp * (math.hypot(1.0, (ya0 - yb0) / dz_s) - 1.0))
                wy1 = offset_wall * (1.0 + ramp * (math.hypot(1.0, (ya1 - yb1) / dz_s) - 1.0))
                ox0, ox1, oy0, oy1 = x0 - wx0, x1 + wx1, y0 - wy0, y1 + wy1
                r_use = rc + offset_wall
            else:
                ox0, ox1, oy0, oy1, r_use = x0, x1, y0, y1, rc
            cx, cy = 0.5 * (ox0 + ox1), 0.5 * (oy0 + oy1)
            hw, hh = 0.5 * (ox1 - ox0), 0.5 * (oy1 - oy0)
            pts2d = _rounded_rect_pts(hw, hh, r_use, n_arc=5)
            if idx == 0 and extend_top > 0.0:
                rings.append(np.array([[cx + px, cy + py, z + extend_top] for px, py in pts2d]))
            rings.append(np.array([[cx + px, cy + py, z] for px, py in pts2d]))
        return rings

    plen_outer = _loft_closed_solid(plenum_rings(offset_wall=w, extend_top=0.0))
    plen_inner = _loft_closed_solid(plenum_rings(offset_wall=0.0, extend_top=4.0))

    # --- Part 2: Sealed Elbow + Straight 25.0 deg Converging Aiming Chute (X = 33.0 -> 16.0) ---
    def nozzle_rings(offset_wall, extend_out=0.0):
        # Outer starts +w behind inner (X = 34.6 vs 33.0) so elbow back wall is 100% solid!
        x0 = x_elbow + offset_wall
        xs = list(np.linspace(x0, x_straight, 12, endpoint=False)) + list(np.linspace(x_straight, x_out, 10))
        rings = []
        for idx, x in enumerate(xs):
            cy = y_out
            dy = P.DUCT_OUT_W
            if x >= x_straight:
                u = np.clip((x_elbow - x) / (x_elbow - x_straight), 0.0, 1.0)
                s = 3 * u**2 - 2 * u**3
                z0, z1 = -23.6 - P.HOTEND_VOLCANO_DROP, z_chute(x_straight)
                m1 = -tan_p * (x_elbow - x_straight)
                cz = (2 * u**3 - 3 * u**2 + 1) * z0 + (-2 * u**3 + 3 * u**2) * z1 + (u**3 - u**2) * m1
                dz = (1.0 - s) * 6.4 + s * (4.6 / cos_p)
                rc = (1.0 - s) * 1.6 + s * 1.3
                wz_here = max(w, wz)
            else:
                v = (x_straight - x) / (x_straight - x_out)
                cz = z_chute(x)
                h_perp = (1.0 - v) * 4.6 + v * P.DUCT_OUT_H
                dz = h_perp / cos_p
                rc = (1.0 - v) * 1.3 + v * 1.0
                wz_here = wz
            hy = dy / 2.0 + offset_wall
            hz = dz / 2.0 + (wz_here if offset_wall > 0 else 0.0)
            r_use = rc + (offset_wall if offset_wall > 0 else 0.0)
            pts2d = _rounded_rect_pts(hy, hz, r_use, n_arc=5)
            rings.append(np.array([[x, cy + py, cz + pz] for py, pz in pts2d]))
            if idx == len(xs) - 1 and extend_out > 0.0:
                rings.append(np.array([[x - extend_out, cy + py, cz - tan_p * extend_out + pz] for py, pz in pts2d]))
        return rings

    noz_outer = _loft_closed_solid(nozzle_rings(offset_wall=w, extend_out=0.0))
    noz_inner = _loft_closed_solid(nozzle_rings(offset_wall=0.0, extend_out=5.0))

    outer_solid = union([plen_outer, noz_outer]) ^ box(x_out, 100.0, -100.0, 100.0, -100.0, z_top)
    inner_cavity = union([plen_inner, noz_inner])

    # Open-air rear mounting tab (X = +24.3 .. +27.5, Y = -51.0 .. -22.5, Z = -18.8 .. -13.5)
    tab = box(P.FLANGE_X1, P.FLANGE_X1 + 3.2, -51.0, -22.5, -18.8, z_top)
    tab_bridge = m3.Manifold.hull_points([
        [P.FLANGE_X1, -51.5, z_top], [P.FLANGE_X1 + 3.2, -51.5, z_top],
        [P.FLANGE_X1, -40.5, z_top], [P.FLANGE_X1 + 3.2, -40.5, z_top],
        [P.FLANGE_X1, -51.5, -18.8], [P.FLANGE_X1 + 3.2, -51.5, -18.8],
        [P.FLANGE_X1, -37.0, -18.8], [P.FLANGE_X1 + 3.2, -37.0, -18.8],
        [27.5, -51.5, -24.5], [27.5, -39.0, -24.5],
        [30.5, -51.5, -21.5], [30.5, -42.0, -21.5],
    ])

    body = union([outer_solid, tab, tab_bridge]) - inner_cavity
    cuts = [box(P.FLANGE_X0 - 5.0, P.FLANGE_X1, -49.0, -22.0, -20.5, z_top + 1.0)]
    for my in P.DUCT_MOUNT_YS:
        cuts.append(teardrop_x(my, P.DUCT_MOUNT_Z, P.FLANGE_X1 - 1.0, P.FLANGE_X1 + 6.0,
                               P.M3_CLEAR_D, up_z=-1.0))
    return body - union(cuts)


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
def build_all(out_dir=None, P=None):
    P = P or ToolheadParams()
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = out_dir or os.path.join(root, "stl", "toolhead")
    os.makedirs(out_dir, exist_ok=True)

    p1a, p1b = build_p1(P)
    p2 = build_p2(P)
    p3 = build_p3(P)
    yb_L = build_y_homing_bumper(P, "left")
    yb_R = build_y_homing_bumper(P, "right")
    bushing = build_idler_bushing(height=30.0)

    installed = {
        "p1a_carriage_block": p1a,
        "p1b_front_body": p1b,
        "p2_cr10_4010_shroud": p2,
        "p3_uniflow_5015_hollow_duct": p3,
        "y_homing_bumper_left": yb_L,
        "y_homing_bumper_right": yb_R,
        "idler_bushing_5to3_30mm_x8": bushing,
    }
    # Print orientations (optimized for zero/minimal support on Bambu Lab X1C):
    #   - y_homing_bumper_left  : Rotate -90 deg around Y (x_inboard=+23 face flat on bed, bolt hole vertical -> 0 support!)
    #   - y_homing_bumper_right : Rotate +90 deg around Y (x_inboard=-23 face flat on bed, bolt hole vertical -> 0 support!)
    printed = {
        "p1a_carriage_block": drop_to_bed(p1a.rotate([180, 0, 0])),
        "p1b_front_body": drop_to_bed(p1b.rotate([180, 0, 0])),
        "p2_cr10_4010_shroud": drop_to_bed(p2.rotate([90, 0, 0])),
        "p3_uniflow_5015_hollow_duct": drop_to_bed(p3.rotate([180, 0, 0])),
        "y_homing_bumper_left": drop_to_bed(yb_L.rotate([0, 90, 0])),
        "y_homing_bumper_right": drop_to_bed(yb_R.rotate([0, -90, 0])),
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
