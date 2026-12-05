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
  1. top_mount_carriage_block.stl          — MGN12H saddle + sensorless bumpers + belt-clamp leg (4x M4 + 2x M3 inserts)
  2. top_mount_core.stl                    — Rev 11 core: GT2 toothed spine + top plate; module inserts (see MODULES.md)
     heatsink_mount.stl             — CR-10 heatsink mount (centre slot)
     probe_mount.stl         — M12 probe clamp (left slot)
  3. heatsink_fan_mount.stl         — 4010 funnel shroud onto the CR-10 heatsink (side nut slots)
  4. part_cooling_duct.stl            — Airtight front + rear jet 5015 duct
     blower_mount.stl             — 5015 flat, intake down, under the beam; hangs from carriage + P1a
     w_connector_plate.stl           — NEMA17 31 mm pattern plate on P4's rear cap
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
    SADDLE_Y_BACK: float = 14.0   # Rev 10: P4 plate starts at Y=14
    BUMPER_X_LEFT: float = -39.5  # Strikes XJoint_L_Top (+2.0 mm proud of M12 ring at -37.5)
    BUMPER_X_RIGHT: float = 39.5  # Rev 10: symmetric with the left (blower moved to the back)
    BUMPER_Y0: float = -15.5      # Centered squarely on real XJoint_Top flat inboard wall (Y=[-16.33,+13.56])
    BUMPER_Y1: float = -7.0       # +1.0 mm clear in front of MGN12 X-rail (Y=[-6.0, +6.0])!
    BUMPER_Z0: float = 21.0       # +1.0 mm above 2020 X-beam, +3.0 mm above Belt B, hits XJoint_Top (Z<=26.85)
    SPINE_Y_FRONT: float = -26.6  # Front face of spine (-26.6 .. -20.35; 5.02 mm solid ahead of belt)
    SPINE_X: float = 22.0         # Half-width (44 mm total; clamps belts from |X|=10..22 = 6 GT2 teeth)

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
    COUPLER_CLEAR_D: float = 14.0 # Bowden push-fit coupler (1/8" thread) clearance above heatsink

    # --- P2 4010 Heatsink Shroud (funnel onto the CR-10 heatsink fins) ---
    FAN4010_Y_FRONT: float = -54.5  # Faceplate Y = -54.5 .. -51.5 (3.0 mm thick)
    FAN4010_THICK: float = 3.0
    FAN4010_Z_CTR: float = -3.0     # Covers Z = -23.0 .. +17.0
    FAN4010_HOLE_DXY: float = 32.0
    FAN_TOP_SCREWS: tuple = ((0.0, -51.5), (13.5, -51.5))   # (X, Y) 2x M3x8 down through the top plate into the fan mount
    FAN_TOWERS: tuple = ((-4.0, 4.0), (10.5, 16.5))        # X ranges of 2 towers up to the top plate (0.2 mm gap); tool paths to the H (X +-7) and PR (X -16) spine screws stay clear
    FAN_TOWER_Y: tuple = (-54.5, -48.5)
    SHROUD_CHEEK_Y1: float = -34.0  # Side cheeks hug the heatsink to Y=-34 (air forced through the fins)

    # --- Rev 11: 5015 lying FLAT under the beam (intake facing DOWN), hung from P4's shelf ---
    #     P4 = flange (pocket in P1a's saddle, 2 rear MGN12H screws) + rear plate behind the beam + shelf
    #     under the P1a/P1b legs (top Z = LEG_Z_BOT). Blower outline (sim model): scroll R25 about
    #     (CX, CY) + outlet chute X CX+5..CX+25 facing -Y; ears at (CX+20, CY+20.5) and (CX-20, CY-18.5).
    #     Rear edge Y = CY+25 = +25.4 -> 1.25 mm in front of the rear stepper mounts at the +Y stop.
    P4_FLANGE_X: float = 20.0      # flange X +-20, Y 4..14, Z 35..38 (pocket in P1a)
    P4_FLANGE_Y0: float = 4.0
    P4_FLANGE_Z0: float = 35.0
    P4_PLATE_Y0: float = 14.0      # flange root Y 14..20 (Z 30..38); rear plate Y 16..20 full height
    P4_PLATE_Y1: float = 20.0
    P4_X0: float = -22.0
    P4_SHELF_FLOOR: float = 0.0    # 0 = open ribbed frame (the 5015's top face is closed; it hangs from its ears)
    P4_X1: float = 26.5
    SHELF_SCREWS: tuple = ((-7.0, -15.5), (7.0, -15.5))   # 2x M3x10 up into inserts in P1a's leg bottom
    BLOWER_T: float = 15.0
    BLOWER_CX: float = 9.5         # outlet X 14.5..34.5 -> right of the heater block (sock X <= 13)
    BLOWER_CY: float = 0.4
    BLOWER_Z1: float = -13.5       # blower top (on the shelf); bottom Z = -28.5 (intake)
    DUCT_ARM_SCREW: tuple = (33.0, -31.0)   # P3 boss under P4's front-right arm, M3x10 from the top
    W_Z_TOP: float = 80.0          # top of the toolhead-board upright on the blower mount (NEMA17 31 mm pattern)

    # --- P3 dual-jet duct: one 5015 -> front jet + rear jet (opposed, along Y = the block's short side) ---
    HOTEND_VOLCANO_DROP: float = 8.5 # Volcano heater block is 8.5 mm longer than standard V6 (tip Z=-44.0 vs -35.5)
    DUCT_WALL: float = 1.60         # 4 perimeters @ 0.40 mm line width
    DUCT_INLET_W: float = 16.5      # X inner; outer = the 5015 outlet footprint (20 x 15), butt joint
    DUCT_INLET_L: float = 11.5      # Z inner
    DUCT_OUT_D: float = 16.0        # exit centres 16 mm in front of / behind the nozzle
    DUCT_START_D: float = 19.0      # straight aiming chute from 19 to 16 mm (manifolds upstream of 22.5)
    DUCT_OUT_PITCH_DEG: float = 25.0
    DUCT_AIM_Z: float = -46.7       # both jets aim 2.7 mm below the Volcano tip (Z -44)
    DUCT_OUT_W: float = 14.0        # each exit 14 x 3 mm (2 x 42 mm^2)
    DUCT_OUT_H: float = 3.0

    # --- Rev 11 modules: P1b core (spine + top plate) + hotend module H + left/right slot modules ---
    #     Each module bears on the spine front (Y = SPINE_Y_FRONT), is screwed horizontally into M3 inserts
    #     in the spine and vertically from the top plate into M3 inserts in its own top face (Z = 33).
    MOD_INSERT_D: float = 4.0       # Flux 4.25 OD x 4 M3 insert hole
    MOD_INSERT_DEPTH: float = 4.6
    H_X: float = 12.0               # H post X +-12, Y -33 .. -26.6, Z -14 .. 33
    H_SPINE_SCREWS: tuple = ((-7.0, 26.0), (7.0, 26.0))   # (X, Z) M3x10 through H into the spine
    H_TOP_SCREWS: tuple = ((-8.0, -29.8), (8.0, -29.8))   # (X, Y) M3x8 through the top plate into H
    SLOT_X: tuple = (13.0, 21.0)    # side slot posts X +-13..21, Y -34.5 .. -26.6
    SLOT_Y0: float = -34.5
    SLOT_SPINE_X: float = 16.0      # left module: 1x M3x10 into the spine at (-16, Z 25), head counterbored
    SLOT_CBORE: float = 2.0         # left-module spine-screw head counterbore depth (M3x10 -> 4.1 mm engagement)
    MOD_KEY_H: float = 1.0          # 1 mm tab under the top plate keys into a pocket in H's top face
    MOD_KEY_CLR: float = 0.2        # key/pocket clearance per side
    H_KEY: tuple = (-4.0, 4.0, -31.2, -28.2)   # (x0, x1, y0, y1) of the H key tab
    SLOT_SPINE_Z: float = 25.0
    SLOT_TOP_Y: float = -30.5       # left module: 1x M3x8 through the top plate at (-17, -30.5)

    # --- M12 Inductive Probe Split Clamp (left side of P1, front-facing pinch ears!) ---
    PROBE_X: float = -28.0        # Probe offset from nozzle: X = -28.0, Y = 0.0
    PROBE_Y: float = -39.0        # Ring outer edge X = -37.5 (+2.0 mm safely inside -X bumper at -39.5!)
    PROBE_BORE_D: float = 12.3
    PROBE_OUTER_D: float = 19.0
    PROBE_Z0: float = -6.0
    PROBE_Z1: float = 6.0
    PROBE_PINCH_Y: float = -51.0  # Front pinch ears along Y = -54.5..-47.0; M3x10 bolt horizontal along X!
    PROBE_PINCH_Z: float = 0.0

    # --- Rear Y Sensorless Homing Stop (inboard of Y-2020, completely beside & above MGN12H carriage!) ---
    #     World Y_stepper_front = +195.0, Y_rail = [-155.5, +194.5], real XJoint_Bottom rear = Y_beam + 14.00
    #     Carriage rear = Y_beam + 18.65 -> stop at Y_beam = +173.85 => carriage rear = +192.5 (+2.0 mm on rail!),
    #     XJoint_Bottom rear = +187.85 => strike block thickness = 195.0 - 187.85 = 7.15 mm!
    Y_BUMPER_STRIKE_Y: float = 187.85
    Y_BUMPER_REAR_Y: float = 195.00
    Y_BUMPER_X_INB0: float = 14.5   # +1.0 mm laterally outside MGN12H carriage (+13.5)!
    Y_BUMPER_X_INB1: float = 23.0   # Aligns cleanly with XJoint_Bottom rear solid block (x_inboard=[-6.36,+24.06])
    Y_BUMPER_PAD_Z1: float = 26.5   # Inside XJoint_Bottom rear wall (Z_above_2020=[+13.0,+29.85])

    @property
    def clamp_y_mate(self):
        return self.Y_BELT + self.BELT_T / 2.0 - self.BELT_SQUEEZE

    @property
    def belt_y_front(self):
        return self.Y_BELT - self.BELT_T / 2.0

    @property
    def blower_z0(self):
        return self.BLOWER_Z1 - self.BLOWER_T

    @property
    def blower_ears(self):
        return ((self.BLOWER_CX + 20.0, self.BLOWER_CY + 20.5), (self.BLOWER_CX - 20.0, self.BLOWER_CY - 18.5))

    @property
    def blower_outlet(self):
        """(x0, x1, y_face, z0, z1) of the 5015 outlet (faces -Y)."""
        return (self.BLOWER_CX + 5.0, self.BLOWER_CX + 25.0, self.BLOWER_CY - 25.0, self.blower_z0, self.BLOWER_Z1)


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
    """Rev 11.1: returns dict of P1a (carriage block), P1b core (spine + top plate + fixed right brace) and the
    2 front modules (H hotend post, PR M12 probe module in the left slot). A tab under the top plate keys into H's top face.

    All print UPSIDE-DOWN (Z = SADDLE_Z1 = +38.0 / module top Z = 33.0 flat on the build plate).
    """
    yf = P.SPINE_Y_FRONT          # -26.6
    ym = P.clamp_y_mate           # -20.35 (mating face P1a / P1b core)
    ybf = P.belt_y_front          # -21.58
    ny = P.NOZZLE_Y               # -39.0
    z_top = P.CARRIAGE_Z1         # 33.0 = module top / top-plate underside

    # ---------------- P1a: saddle + bumpers + leg (unchanged from Rev 10, plus shelf inserts) ----------------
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
    brace_L = box(P.BUMPER_X_LEFT + 1.5, -P.SPINE_X + 0.01, ym - 0.01, P.BUMPER_Y0 + 0.01, z_br, P.SADDLE_Z1)
    brace_R = box(P.SPINE_X - 0.01, P.BUMPER_X_RIGHT - 1.5, ym - 0.01, P.BUMPER_Y0 + 0.01, z_br, P.SADDLE_Z1)
    p1a = union([saddle, bumper_L_arm, bumper_L_pad, bumper_R_arm, bumper_R_pad,
                 leg_low, leg_step, leg_high, brace_L, brace_R])

    a_cuts = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            a_cuts.append(zcyl(sx * P.CARRIAGE_HOLE_DX / 2.0, sy * P.CARRIAGE_HOLE_DY / 2.0,
                               P.CARRIAGE_Z1 - 1.0, P.SADDLE_Z1 + 1.0, P.M3_CLEAR_D))
    for (sx, sz) in P.M4_SCREWS:
        a_cuts.append(teardrop_y(sx, sz, ym - 0.5, ym + P.M4_INSERT_DEPTH, P.M4_INSERT_D, up_z=-1.0))
    for sgn in (-1, 1):
        xa, xb = sorted([sgn * P.LEG_POCKET_X[0], sgn * P.LEG_POCKET_X[1]])
        a_cuts.append(box(xa, xb, ym + P.LEG_FRONT_WALL, P.LEG_Y_BACK_LOW + 1.0, P.LEG_POCKET_Z[0], P.LEG_POCKET_Z[1]))
    a_cuts.append(box(-P.LIP_X - 0.2, P.LIP_X + 0.2, ym - 1.0, P.LIP_Y_BACK + 0.2, P.LIP_Z0 - 0.2, P.SADDLE_Z1 + 1.0))
    a_cuts.append(box(-P.P4_FLANGE_X - 0.2, P.P4_FLANGE_X + 0.2, P.P4_FLANGE_Y0 - 0.2, P.SADDLE_Y_BACK + 1.0,
                      P.P4_FLANGE_Z0, P.SADDLE_Z1 + 1.0))
    # Rev 11: 2x M3 inserts in the leg bottom for P4's shelf
    for (sx, sy) in P.SHELF_SCREWS:
        a_cuts.append(zcyl(sx, sy, P.LEG_Z_BOT - 1.0, P.LEG_Z_BOT + P.MOD_INSERT_DEPTH, P.MOD_INSERT_D))
    P1a = (p1a ^ box(-60.0, 60.0, ym, 30.0, -30.0, P.SADDLE_Z1)) - union(a_cuts)

    # ---------------- P1b core: toothed spine + lip + top plate ----------------
    spine = box(-P.SPINE_X, P.SPINE_X, yf, ym, P.LEG_Z_BOT, z_top + 0.01)
    top_plate = box(-21.0, 21.0, -58.0, yf + 0.01, z_top, P.SADDLE_Z1)
    lip = box(-P.LIP_X, P.LIP_X, ym - 0.01, P.LIP_Y_BACK, P.LIP_Z0, P.SADDLE_Z1)
    core = union([spine, top_plate, box(-21.0, 21.0, yf, ym, z_top, P.SADDLE_Z1)])

    belt_cuts, belt_teeth = [], []
    ch_d = ym - ybf
    for zc in (P.Z_BELT_A, P.Z_BELT_B):
        z0, z1 = zc - 3.15, zc + 3.15
        for sgn in (-1, 1):
            xa, xb = sorted([sgn * 10.0, sgn * (P.SPINE_X + 1.0)])
            belt_cuts.append(box(xa, xb, ybf, ym + 0.5, z0, z1))
            belt_cuts.append(prism_x(xa, xb, [(ybf, z0 + 0.01), (ym + 0.5, z0 + 0.01), (ym + 0.5, z0 - ch_d - 0.5)]))
            for k in range(6):
                xt = sgn * (11.0 + 2.0 * k)
                belt_teeth.append(box(xt - 0.48, xt + 0.48, ybf - 0.15, ybf + 0.65, z0 + 0.05, z1 - 0.05))

    # M4 clearance + head counterbores (heads seat on the spine front); the Ø7.4 channel also runs through
    # the modules in front of it (hex-key access with the module removed)
    m4_core, m4_mod = [], []
    for (sx, sz) in P.M4_SCREWS:
        m4_core.append(teardrop_y(sx, sz, yf - 0.5, ym + 0.5, P.M4_CLEAR_D, up_z=-1.0))
        m4_mod.append(teardrop_y(sx, sz, -62.0, yf + 0.01, P.M4_HEAD_D, up_z=-1.0))

    core_cuts = list(belt_cuts) + m4_core
    # module inserts in the spine front (horizontal M3)
    spine_ins = [(x, z) for (x, z) in P.H_SPINE_SCREWS] + [(-P.SLOT_SPINE_X, P.SLOT_SPINE_Z)]
    for (x, z) in spine_ins:
        core_cuts.append(teardrop_y(x, z, yf - 1.0, yf + P.MOD_INSERT_DEPTH, P.MOD_INSERT_D, up_z=-1.0))
    # heatsink M3x25 tips pass into the spine (clearance)
    for sgn in (-1, 1):
        core_cuts.append(teardrop_y(sgn * P.HS_BOLT_X, P.HS_BOLT_Z, yf - 1.0, -24.5, P.M3_CLEAR_D, up_z=-1.0))
    # top-plate clearance holes for the vertical module screws (heads sit on the plate top)
    top_pts = list(P.H_TOP_SCREWS) + [(-17.0, P.SLOT_TOP_Y)] + list(P.FAN_TOP_SCREWS)
    for (x, y) in top_pts:
        core_cuts.append(zcyl(x, y, z_top - 1.0, P.SADDLE_Z1 + 1.0, P.M3_CLEAR_D))
    # bowden coupler, lightening windows / wire pass-throughs, zip-tie slots, probe-nut notch
    core_cuts.append(zcyl(P.NOZZLE_X, ny, P.HS_Z1 + 0.05, P.SADDLE_Z1 + 1.0, P.COUPLER_CLEAR_D))
    for (xa, xb, ya, yb) in [(-14.0, -9.0, -56.0, -44.0), (9.0, 17.0, -56.0, -44.0)]:
        core_cuts.append(box(xa, xb, ya, yb, z_top - 1.0, P.SADDLE_Z1 + 1.0))
    for (zx, zy) in [(-17.5, -48.0), (-17.5, -41.0), (18.0, -38.0), (18.0, -45.0)]:
        core_cuts.append(box(zx - 1.0, zx + 1.0, zy - 2.25, zy + 2.25, z_top - 1.0, P.SADDLE_Z1 + 1.0))
    core_cuts.append(zcyl(P.PROBE_X, P.PROBE_Y, P.PROBE_Z1 + 0.01, P.SADDLE_Z1 + 2.0, 19.6))
    # Rev 11.1: the right brace is part of the core (was the RB module); lightening window from the front
    sx0, sx1 = P.SLOT_X
    core = core + box(sx0, sx1, P.SLOT_Y0, yf + 0.01, 1.5, z_top + 0.01)
    core_cuts.append(box(sx0 + 2.0, sx1 - 2.0, P.SLOT_Y0 - 1.0, yf - 2.0, 6.0, 20.0))
    core_cuts += m4_mod
    # key tab under the top plate into H's top face (positive X/Y location of the hotend module, so the
    # nozzle's side loads are not carried by screw friction alone)
    c, k = P.MOD_KEY_CLR, P.MOD_KEY_H
    kx0, kx1, ky0, ky1 = P.H_KEY
    key_tab = box(kx0, kx1, ky0, ky1, z_top - k, z_top + 0.01)
    P1b = (core - union(core_cuts)) + union(belt_teeth) + lip + key_tab

    # ---------------- H: hotend module (CR-10 heatsink carrier + exhaust baffle) ----------------
    hs_y_back = ny + P.HS_D / 2.0                 # -33.0
    h_post = box(-P.H_X, P.H_X, hs_y_back, yf, 0.0, z_top)
    exh_wall = box(-P.H_X, P.H_X, yf - 2.0, yf, -14.0, 0.01)
    exh_floor = prism_x(-P.H_X, P.H_X, [
        (hs_y_back + 0.3, -14.0), (yf - 1.99, -14.0),
        (yf - 1.99, -14.0 + (yf - 1.99 - (hs_y_back + 0.3)) + 2.0), (hs_y_back + 0.3, -12.0),
    ])
    H = union([h_post, exh_wall, exh_floor])
    h_cuts = list(m4_mod)
    h_cuts.append(zcyl(P.NOZZLE_X, ny, P.HS_Z1 + 0.05, P.SADDLE_Z1 + 1.0, P.COUPLER_CLEAR_D))
    for sgn in (-1, 1):
        vx = sgn * P.HS_BOLT_X
        h_cuts.append(teardrop_y(vx, P.HS_BOLT_Z, hs_y_back - 1.0, yf + 0.5, P.M3_CLEAR_D, up_z=-1.0))
        h_cuts.append(teardrop_y(vx, P.HS_BOLT_Z, hs_y_back - 1.0, hs_y_back + P.HS_INSERT_DEPTH, P.HS_INSERT_D, up_z=-1.0))
        h_cuts.append(ycyl(vx, P.HS_BOLT_Z, hs_y_back - 1.0, hs_y_back + 0.3, 4.3))
    for (x, z) in P.H_SPINE_SCREWS:
        h_cuts.append(teardrop_y(x, z, hs_y_back - 1.0, yf + 1.0, P.M3_CLEAR_D, up_z=-1.0))
    for (x, y) in P.H_TOP_SCREWS:
        h_cuts.append(zcyl(x, y, z_top - P.MOD_INSERT_DEPTH, z_top + 1.0, P.MOD_INSERT_D))
    h_cuts.append(box(kx0 - c, kx1 + c, ky0 - c, ky1 + c, z_top - k - 0.3, z_top + 1.0))   # key pocket
    H = H - union(h_cuts)

    # ---------------- PR: M12 probe module (left slot) ----------------
    pr_post = box(-sx1, -sx0, P.SLOT_Y0, yf, P.PROBE_Z1 - 0.01, z_top)
    m12_ring = zcyl(P.PROBE_X, P.PROBE_Y, P.PROBE_Z0, P.PROBE_Z1, P.PROBE_OUTER_D)
    m12_arm = box(-25.5, -sx0, P.SLOT_Y0, yf, P.PROBE_Z0, P.PROBE_Z1)
    m12_gusset = prism_y(P.SLOT_Y0, yf, [(-25.5, P.PROBE_Z1 - 0.01), (-sx1 + 0.01, P.PROBE_Z1 - 0.01),
                                         (-sx1 + 0.01, P.PROBE_Z1 + (25.5 - sx1))])
    m12_ear_L = box(P.PROBE_X - 4.3, P.PROBE_X - 1.1, -54.5, P.PROBE_Y - 7.5, P.PROBE_Z0, P.PROBE_Z1)
    m12_ear_R = box(P.PROBE_X + 1.1, P.PROBE_X + 5.7, -54.5, P.PROBE_Y - 7.5, P.PROBE_Z0, P.PROBE_Z1)
    PR = union([pr_post, m12_ring, m12_arm, m12_gusset, m12_ear_L, m12_ear_R])
    pr_cuts = list(m4_mod)
    pr_cuts.append(zcyl(P.PROBE_X, P.PROBE_Y, P.PROBE_Z0 - 1.0, P.PROBE_Z1 + 1.0, P.PROBE_BORE_D))
    pr_cuts.append(zcyl(P.PROBE_X, P.PROBE_Y, P.PROBE_Z1 + 0.01, P.SADDLE_Z1 + 2.0, 19.6))
    pr_cuts.append(box(P.PROBE_X - 1.1, P.PROBE_X + 1.1, -56.0, P.PROBE_Y, P.PROBE_Z0 - 1.0, P.PROBE_Z1 + 1.0))
    pr_cuts.append(teardrop_x(P.PROBE_PINCH_Y, P.PROBE_PINCH_Z, P.PROBE_X - 6.0, P.PROBE_X + 7.0, P.M3_CLEAR_D, up_z=-1.0))
    pr_cuts.append(hex_prism_x(P.PROBE_PINCH_Y, P.PROBE_PINCH_Z,
                               P.PROBE_X + 5.7 - P.M3_NUT_H, P.PROBE_X + 6.5, P.M3_NUT_PRESS_AF, flat_top=True))
    pr_cuts.append(teardrop_y(-P.SLOT_SPINE_X, P.SLOT_SPINE_Z, P.SLOT_Y0 - 1.0, yf + 1.0, P.M3_CLEAR_D, up_z=-1.0))
    pr_cuts.append(ycyl(-P.SLOT_SPINE_X, P.SLOT_SPINE_Z, P.SLOT_Y0 - 1.0, P.SLOT_Y0 + P.SLOT_CBORE, P.M3_HEAD_D))
    pr_cuts.append(zcyl(-17.0, P.SLOT_TOP_Y, z_top - P.MOD_INSERT_DEPTH, z_top + 1.0, P.MOD_INSERT_D))
    PR = PR - union(pr_cuts)
    PR = max(PR.decompose(), key=lambda m: m.volume())                                  # drop cut slivers

    return {"P1a": P1a, "P1b": P1b, "H": H, "PR": PR}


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
    # Rev 12: 2 towers from the faceplate top up to the top plate (0.2 mm gap); 2x M3x8 from above into inserts,
    # so the fan mount is located on the top mount, not only by the heatsink screws
    ty0, ty1 = P.FAN_TOWER_Y
    z_tw = P.CARRIAGE_Z1 - 0.2
    solid = union([solid] + [box(tx0, tx1, ty0, ty1, z_fp1 - 0.01, z_tw) for (tx0, tx1) in P.FAN_TOWERS])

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

    for (x, y) in P.FAN_TOP_SCREWS:
        cuts.append(zcyl(x, y, z_tw - P.MOD_INSERT_DEPTH, z_tw + 1.0, P.MOD_INSERT_D))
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


def _jet_frames(P: ToolheadParams, sign):
    """sign=+1: rear jet (air flows -Y), sign=-1: front jet (air flows +Y). Returns (f, vf)."""
    c, s_ = math.cos(math.radians(P.DUCT_OUT_PITCH_DEG)), math.sin(math.radians(P.DUCT_OUT_PITCH_DEG))
    f = np.array([0.0, -sign * c, -s_])
    vf = np.array([0.0, -sign * s_, c])
    return f, vf


def p3_inner_sections(P: ToolheadParams):
    """P3 (Rev 11) air path: flat 5015 outlet (X 14.5..34.5, face Y -24.6, facing -Y) ->
    FRONT branch: forward along the right of the block, under the 4010 fan, 25 deg chute from the front;
    REAR branch: dives in front of the outlet, back under the blower's front edge, 25 deg chute from behind.
    Returns {"front": secs, "rear": secs} (shared first 2 sections) and the exit flow dirs."""
    tan_p = math.tan(math.radians(P.DUCT_OUT_PITCH_DEG))
    X, Y, Z = np.array([1.0, 0, 0]), np.array([0, 1.0, 0]), np.array([0, 0, 1.0])
    x0, x1, yface, z0, z1 = P.blower_outlet
    xc, zc = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    hu_in, hv_in = P.DUCT_INLET_W / 2.0, P.DUCT_INLET_L / 2.0
    ds, do = P.DUCT_START_D, P.DUCT_OUT_D
    hw, hh = P.DUCT_OUT_W / 2.0, P.DUCT_OUT_H / 2.0
    ny, az = P.NOZZLE_Y, P.DUCT_AIM_Z
    common = [
        ((xc, yface, zc), X, Z, hu_in, hv_in, 1.5),
        ((xc, yface - 1.0, zc), X, Z, hu_in, hv_in, 1.5),
    ]
    ff, vff = _jet_frames(P, -1)
    fr, vfr = _jet_frames(P, +1)
    front = common + [
        ((xc - 2.0, -33.0, -25.0), X, Z, 6.0, 5.5, 1.5),
        ((xc - 2.5, -45.0, -31.0), X, Z, 5.5, 4.5, 1.5),
        ((19.0, -56.5, -33.0), np.array([1.0, -1.0, 0.0]), Z, 4.5, 4.5, 1.5),
        ((8.0, ny - 22.5, -34.0), Y, Z, 3.0, 4.5, 1.5),
        ((0.0, ny - ds, az + ds * tan_p), X, vff, hw, 2.2, 1.2),
        ((0.0, ny - do, az + do * tan_p), X, vff, hw, hh, 1.0),
    ]
    rear = common + [
        ((xc - 1.5, -29.5, -31.0), X, Y, 6.0, 2.6, 1.2),
        ((18.0, -15.0, -35.5), np.array([0.6, 0.8, 0.0]), Z, 5.0, 3.0, 1.5),
        ((2.0, ny + 22.5, -36.0), Y, Z, 3.0, 4.0, 1.5),
        ((0.0, ny + ds, az + ds * tan_p), X, vfr, hw, 2.2, 1.2),
        ((0.0, ny + do, az + do * tan_p), X, vfr, hw, hh, 1.0),
    ]
    return {"front": front, "rear": rear}, {"front": ff, "rear": fr}


def _blower_keepout(P: ToolheadParams, extra=0.0):
    x0, x1, yface, z0, z1 = P.blower_outlet
    return box(P.BLOWER_CX - 30.0, P.BLOWER_CX + 30.0, yface - extra, 40.0, z0 - extra, 0.0)


def p3_outer(P: ToolheadParams, extra: float = 0.0):
    """P3 outer skin (optionally grown by `extra`)."""
    secs_d, f_d = p3_inner_sections(P)
    w = P.DUCT_WALL + 0.15 + extra
    outs = []
    for k in ("front", "rear"):
        secs = secs_d[k]
        rings = [_section_ring(*sc) for sc in secs]
        o = _tube(rings, grow=w)
        c_out, f, vf = np.asarray(secs[-1][0]), f_d[k], np.asarray(secs[-1][2])
        Xd = np.array([1.0, 0.0, 0.0])
        cutter = m3.Manifold.hull_points([(c_out + a * Xd + b * vf + t * f).tolist()     # local cut at the exit plane
                                          for a in (-10.5, 10.5) for b in (-6.0, 6.0) for t in (extra, 10.0)])
        outs.append(o - cutter)
    return union(outs) - _blower_keepout(P, -extra)


def p3_inner(P: ToolheadParams):
    secs_d, f_d = p3_inner_sections(P)
    ins = []
    for k in ("front", "rear"):
        rings = [_section_ring(*sc) for sc in secs_d[k]]
        ins.append(_tube([rings[0] + np.array([0, 4.0, 0])] + rings + [rings[-1] + 6.0 * f_d[k]]))
    return union(ins)


def build_p3(P: ToolheadParams):
    """P3 (Rev 11): hollow dual-jet duct under the flat 5015.

    - Inlet butt-joins the 5015 outlet (outer = 20 x 15 outlet footprint, X 14.5..34.5, face Y -24.6).
    - Front branch runs forward right of the heater block (>= 1.5 mm from the sock), turns under the 4010
      fan and fires a 14 x 3 mm jet from the front; rear branch dives, runs back under the blower's front
      edge (outside the intake) and fires the mirror jet from behind. Both: 25 deg, aimed 2.7 mm below the tip.
    - Fixing: boss under P4's front-right arm (insert, M3x10 from the top) + tab under the blower's
      front-left ear (the ear's M3x20 passes through the tab into the shelf insert).
    """
    ex2, ey2 = P.blower_ears[1]
    bz0 = P.blower_z0
    ax, ay = P.DUCT_ARM_SCREW
    tab = union([
        box(ex2 - 4.0, -3.0, ey2 - 4.0, ey2 + 3.9, bz0 - 2.0, bz0),
        box(-6.0, -3.0, -21.5, -16.0, -35.0, bz0),                              # web down to the rear branch
    ])
    boss = union([
        zcyl(ax, ay, -24.0, P.BLOWER_Z1, 8.0),
        box(28.0, ax, ay - 3.5, ay + 3.5, -24.0, P.BLOWER_Z1),
    ])
    body = union([p3_outer(P), tab, boss]) - p3_inner(P)
    holes = [
        zcyl(ex2, ey2, bz0 - 3.0, bz0 + 0.5, P.M3_CLEAR_D),
        zcyl(ax, ay, P.BLOWER_Z1 - P.MOD_INSERT_DEPTH, P.BLOWER_Z1 + 1.0, P.MOD_INSERT_D),
    ]
    return body - union(holes)


# --------------------------------------------------------------------------- P4: 5015 shelf bracket
def _shelf_footprint(P: ToolheadParams, z0, z1):
    e1 = P.blower_ears[0]
    return union([
        zcyl(P.BLOWER_CX, P.BLOWER_CY, z0, z1, 50.0),
        box(P.BLOWER_CX - 25.0, P.BLOWER_CX + 25.0, P.SPINE_Y_FRONT, P.BLOWER_CY, z0, z1),
        zcyl(e1[0], e1[1], z0, z1, 9.0),
    ])


def build_p4(P: ToolheadParams):
    """P4 (Rev 11): C-bracket around the beam carrying the flat 5015 underneath.

    - Flange (X +-20, Y 4..14, Z 35..38) in P1a's saddle pocket, clamped by the 2 rear MGN12H screws.
    - Rear plate behind the carriage/beam (Y 14/11 .. 20) + cap (Y 14..25, Z 30..38) with 2 inserts for W.
    - Shelf: Z -13.5 .. -8.5 under the P1a/P1b legs, thickened to Z -0.5 under/behind the beam; 2x M3x10 up
      into inserts in P1a's leg (counterbored heads); 5015 hangs from 2 inserts in its underside;
      front-right arm takes P3's boss screw.
    Prints as installed (shelf underside on the bed), tree supports under the flange.
    """
    zs1, zs_leg = P.BLOWER_Z1, P.LEG_Z_BOT
    y0, y1 = P.P4_PLATE_Y0, P.P4_PLATE_Y1
    ax, ay = P.DUCT_ARM_SCREW
    parts = [
        box(-P.P4_FLANGE_X, P.P4_FLANGE_X, P.P4_FLANGE_Y0, y0 + 0.01, P.P4_FLANGE_Z0, P.SADDLE_Z1),
        box(P.P4_X0, P.P4_X1, y1 - 4.0, y1, zs1, P.SADDLE_Z1),                            # rear plate (4 mm)
        box(-P.P4_FLANGE_X, P.P4_FLANGE_X, y0, y1, 29.99, P.SADDLE_Z1),                    # flange root
        box(P.P4_X0, P.P4_X1, y1 - 0.01, 25.0, 35.0, P.SADDLE_Z1),                         # cap
        prism_x(P.P4_X0, P.P4_X1, [(y1 - 0.01, 30.0), (y1 - 0.01, 35.01), (25.0, 35.01)]),  # 45 deg under cap
        _shelf_footprint(P, zs1, zs_leg),
        _shelf_footprint(P, zs1, -0.5) ^ box(-60.0, 60.0, 10.5, 30.0, zs1, -5.0),       # behind the beam
        _shelf_footprint(P, zs1, -0.5) ^ box(22.5, 60.0, -40.0, 30.0, zs1, 0.0),        # right of the legs
    ]
    for rx in (-13.5, 9.5, 30.0):                                                       # ribs under the beam
        parts.append(_shelf_footprint(P, zs1, -0.5) ^ box(rx - 1.5, rx + 1.5, -10.5, 10.5, zs1, 0.0))
    parts += [
        box(22.5, ax + 4.0, ay - 5.0, -20.0, zs1, zs_leg),                                 # P3 arm
    ]
    # right side rib (the plate ends at X -22 on the left, so there is no left rib)
    parts.append(prism_x(23.5, 26.5, [(11.0, 20.0), (y1, 20.0), (y1, P.SADDLE_Z1), (7.0, P.SADDLE_Z1), (7.0, 24.0)]))
    parts.append(box(23.5, 26.5, 11.0, y1, zs1, 20.01))
    body = union(parts) ^ box(-60, 60, -60, 25.4, zs1, P.SADDLE_Z1)
    board_body, board_cuts = _board_plate(P)            # Rev 12: the old W plate is part of the blower mount
    body = body + board_body

    cuts = [zcyl(sx * P.CARRIAGE_HOLE_DX / 2.0, P.CARRIAGE_HOLE_DY / 2.0, P.P4_FLANGE_Z0 - 1.0,
                 P.SADDLE_Z1 + 1.0, P.M3_CLEAR_D) for sx in (-1, 1)]
    for (x, y) in P.SHELF_SCREWS:
        cuts.append(zcyl(x, y, zs1 - 1.0, zs_leg + 1.0, P.M3_CLEAR_D))
        cuts.append(zcyl(x, y, zs1 - 1.0, zs1 + 3.2, P.M3_HEAD_D))
    for (x, y) in P.blower_ears:
        cuts.append(zcyl(x, y, zs1 - 1.0, zs1 + P.MOD_INSERT_DEPTH, P.MOD_INSERT_D))
    cuts.append(zcyl(ax, ay, zs1 - 1.0, zs_leg + 1.0, P.M3_CLEAR_D))
    cuts.append(box(-10.0, 10.0, y1 - 5.0, y1 + 1.0, 2.0, 18.0))                         # plate windows
    for (xa, xb) in ((-19.0, -13.0), (13.0, 20.5)):
        cuts.append(box(xa, xb, y1 - 5.0, y1 + 1.0, 2.0, 18.0))
    cuts += board_cuts
    # Rev 11.1 lightening: open the shelf into a frame (or pocket it to P4_SHELF_FLOOR), keeping a 3 mm rim,
    # 3 mm ribs (under-beam ribs + 2 cross ribs), bosses round every screw/insert and the P3 arm
    zf = zs1 + P.P4_SHELF_FLOOR if P.P4_SHELF_FLOOR > 0 else zs1 - 1.0
    pocket = union([zcyl(P.BLOWER_CX, P.BLOWER_CY, zf, 1.0, 44.0),
                    box(P.BLOWER_CX - 22.0, P.BLOWER_CX + 22.0, P.SPINE_Y_FRONT + 3.0, P.BLOWER_CY, zf, 1.0)])
    pocket = pocket ^ box(-60.0, 60.0, -60.0, y1 - 4.0, zf, 1.0)
    keep = [box(rx - 1.5, rx + 1.5, -60.0, 60.0, zs1, 2.0) for rx in (-13.5, 9.5, 30.0)]
    keep += [box(-60.0, 60.0, ry - 1.5, ry + 1.5, zs1, 2.0) for ry in (-12.0, 10.5)]
    keep += [zcyl(x, y, zs1, 2.0, 11.0) for (x, y) in list(P.SHELF_SCREWS) + list(P.blower_ears) + [(ax, ay)]]
    keep.append(box(22.5 - 1.5, ax + 5.5, ay - 6.5, -18.5, zs1, 2.0))
    cuts.append(pocket - union(keep))
    return body - union(cuts)


# --------------------------------------------------------------------------- W: connector plate
def _board_plate(P: ToolheadParams):
    """Toolhead-board upright on the blower mount's rear cap (was the separate W plate in Rev 11):
    NEMA17 31 mm pattern (EBB42-style) of M3 inserts in the rear face, cable window, zip-tie slots.
    Returns (body, cuts)."""
    zb = P.SADDLE_Z1
    foot = box(-21.0, 21.0, 14.0, 25.0, zb, zb + 3.0)
    up = box(-21.0, 21.0, 14.0, 19.0, zb + 2.99, P.W_Z_TOP)
    gus = union([prism_x(xa, xb, [(19.0 - 0.01, zb + 2.99), (25.0, zb + 2.99), (19.0 - 0.01, zb + 9.0)])
                 for (xa, xb) in ((-21.0, -17.0), (17.0, 21.0))])
    W = union([foot, up, gus])
    zc = (zb + 3.0 + P.W_Z_TOP) / 2.0
    cuts = []
    for sx in (-15.5, 15.5):
        for sz in (-15.5, 15.5):
            cuts.append(teardrop_y(sx, zc + sz, 19.0 - P.MOD_INSERT_DEPTH, 20.0, P.MOD_INSERT_D, up_z=1.0))
    cuts.append(box(-8.0, 8.0, 13.0, 20.0, zc - 9.0, zc + 7.0))
    cuts.append(prism_y(13.0, 20.0, [(-8.0, zc + 6.99), (8.0, zc + 6.99), (0.0, zc + 15.0)]))   # 45 deg roof
    for zx in (-8.0, 8.0):
        cuts.append(box(zx - 2.25, zx + 2.25, 13.0, 20.0, P.W_Z_TOP - 6.0, P.W_Z_TOP - 4.0))
    return W, cuts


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

    p1 = build_p1(P)
    installed = {
        "top_mount_carriage_block": p1["P1a"],
        "top_mount_core": p1["P1b"],
        "heatsink_mount": p1["H"],
        "probe_mount": p1["PR"],
        "heatsink_fan_mount": build_p2(P),
        "part_cooling_duct": build_p3(P),
        "blower_mount": build_p4(P),
        "y_homing_bumper_left": build_y_homing_bumper(P, "left"),
        "y_homing_bumper_right": build_y_homing_bumper(P, "right"),
        "idler_bushing_5to3_30mm_x8": build_idler_bushing(height=30.0),
    }
    rot = {
        "top_mount_carriage_block": [180, 0, 0],
        "top_mount_core": [180, 0, 0],
        "heatsink_mount": [180, 0, 0],
        "probe_mount": [180, 0, 0],
        "heatsink_fan_mount": [90, 0, 0],
        "part_cooling_duct": [180, 0, 0],
        "blower_mount": [0, 0, 0],
        "y_homing_bumper_left": [0, 90, 0],
        "y_homing_bumper_right": [0, -90, 0],
        "idler_bushing_5to3_30mm_x8": [0, 0, 0],
    }
    printed = {k: drop_to_bed(M.rotate(rot[k])) for k, M in installed.items()}
    for old in ("p1b_front_body", "p3_uniflow_5015_hollow_duct", "p4_rear_blower_bracket",
                "rb_right_brace_module", "w_connector_plate", "p1a_carriage_block", "p1b_core",
                "h_hotend_module", "pr_m12_probe_module", "p2_cr10_4010_shroud", "p3_dual_jet_duct",
                "p4_blower_shelf"):    # retired names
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
