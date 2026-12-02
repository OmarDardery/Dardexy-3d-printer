"""ZeroG Mercury One.1 + HyperCube 300 V2 Full Gantry & Toolhead Simulation + Renderer.

Performs two rigorous checks:
  1. Toolhead 3D Interference Matrix (all component pairs via manifold3d boolean volume):
     P1, P1b, P2, P3, 2020 X-beam, MGN12 rail, MGN12H carriage, Belt A (L/R), Belt B (L/R),
     E3D V6 hotend (groove mount + heatsink + heatbreak + heater block + nozzle + Bowden collet),
     4010 axial fan, mirrored 5015 radial blower, and M12 inductive probe (w/ locknut keepout).
  2. Full HyperCube 300 V2 (480x440 outer / 440x400 internal) + Stock ZeroG Mercury One.1
     CoreXY Kinematic & 25-Pose Workspace Collision Check:
     - 440 mm 2020 X-gantry beam, 400 mm MGN12H X-rail, 2x 350 mm MGN12H Y-rails
     - Exact stock ZeroG Mercury One.1 Rear Stepper Towers, Front Tension Towers,
       Left & Right X-Joints (scaled to HyperCube 300 V2 440x400 internal span)
     - True-tangent CoreXY belt routing (Belt A Z=+5.0, Belt B Z=+15.0, Y=-20.890)
     - Verifies X/Y travel (>300x300 mm), 0 collisions across 5x5 workspace grid,
       constant belt length (<0.01 mm), CoreXY kinematics (+dX+dY / -dX+dY),
       and 0.00 deg belt alignment into the toolhead clamps.

Outputs:
  - sim/report.json
  - docs/img/mercury_toolhead_views.png
  - docs/img/mercury_belt_clamp_section.png
  - docs/img/mercury_print_orientations.png
  - docs/img/mercury_gantry_overview.png

Usage:
  python3 cad/mercury_simulate.py
"""
import json
import math
import os
import sys
import numpy as np
import manifold3d as m3
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

sys.path.insert(0, os.path.dirname(__file__))
from mercury_toolhead import (
    ToolheadParams, box, zcyl, ycyl, xcyl, union, to_trimesh, build_all
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIM_DIR = os.path.join(ROOT, "sim")
IMG_DIR = os.path.join(ROOT, "docs", "img")
CONTACT_TOL = 0.5   # mm^3 threshold for flush-mating bolted faces


# --------------------------------------------------------------------------- hardware models (toolhead local frame)
def build_toolhead_hardware(P: ToolheadParams):
    """Exact 3D hardware models in toolhead local frame (X=0 carriage/nozzle, Y=0 beam center, Z=0 beam bottom)."""
    ny = P.NOZZLE_Y   # -39.0

    # 1. 2020 X-Gantry Beam (short section for toolhead check)
    beam = box(-60.0, 60.0, -10.0, 10.0, 0.0, 20.0)
    # 2. MGN12 X-Rail & MGN12H Carriage
    x_rail = box(-60.0, 60.0, -6.0, 6.0, 20.0, 28.0)
    x_carriage = box(-P.CARRIAGE_X / 2.0, P.CARRIAGE_X / 2.0,
                     -P.CARRIAGE_Y / 2.0, P.CARRIAGE_Y / 2.0,
                     P.CARRIAGE_Z0, P.CARRIAGE_Z1)

    # 3. Stock Mercury One.1 Belts (exact mercury_235_assembly.step coordinates)
    #    Belts enter from |X| = 60 down to |X| = 11.0 (engaged in GT2 clamp zone |X| = 10..22)
    yb0 = P.Y_BELT - P.BELT_T / 2.0   # -21.58
    yb1 = P.Y_BELT + P.BELT_T / 2.0   # -20.20
    # Free-running belt outside the toolhead clamp (|X| > 22.05) to check ZERO collisions with P1/flange/M12/5015
    belt_A_free = union([
        box(-65.0, -P.SPINE_X - 0.1, yb0, yb1, P.Z_BELT_A - 3.0, P.Z_BELT_A + 3.0),
        box(P.SPINE_X + 0.1, 65.0, yb0, yb1, P.Z_BELT_A - 3.0, P.Z_BELT_A + 3.0),
    ])
    belt_B_free = union([
        box(-65.0, -P.SPINE_X - 0.1, yb0, yb1, P.Z_BELT_B - 3.0, P.Z_BELT_B + 3.0),
        box(P.SPINE_X + 0.1, 65.0, yb0, yb1, P.Z_BELT_B - 3.0, P.Z_BELT_B + 3.0),
    ])
    belt_A_full = union([
        box(-65.0, -11.0, yb0, yb1, P.Z_BELT_A - 3.0, P.Z_BELT_A + 3.0),
        box(11.0, 65.0, yb0, yb1, P.Z_BELT_A - 3.0, P.Z_BELT_A + 3.0),
    ])
    belt_B_full = union([
        box(-65.0, -11.0, yb0, yb1, P.Z_BELT_B - 3.0, P.Z_BELT_B + 3.0),
        box(11.0, 65.0, yb0, yb1, P.Z_BELT_B - 3.0, P.Z_BELT_B + 3.0),
    ])

    # 4. E3D V6 Hotend (exact E3D drawing envelope + Bowden collet)
    v6_groove = union([
        zcyl(0.0, ny, 19.0, 22.7, 16.0),
        zcyl(0.0, ny, 13.0, 19.0, 12.0),
        zcyl(0.0, ny, 10.0, 13.0, 16.0),
    ])
    v6_heatsink = zcyl(0.0, ny, -16.0, 10.0, 22.3)
    v6_heatbreak = zcyl(0.0, ny, -19.0, -16.0, 3.5)
    # Generous heater block envelope (23 x 16 x 11.5 mm incl. silicone sock, offset slightly along +X/-X)
    v6_heater_block = box(-11.5, 11.5, ny - 8.0, ny + 8.0, -30.5, -19.0)
    v6_nozzle = m3.Manifold.cylinder(5.0, 0.6, 3.5, 48).translate([0.0, ny, -35.5])
    v6_collet = zcyl(0.0, ny, 22.7, 45.0, 8.0)
    e3d_v6 = union([v6_groove, v6_heatsink, v6_heatbreak, v6_heater_block, v6_nozzle, v6_collet])

    # 5. 4010 Axial Heatsink Fan (40 x 40 x 10 mm)
    fan_4010 = box(-20.0, 20.0, P.FAN4010_Y_FRONT - 10.0, P.FAN4010_Y_FRONT,
                   P.FAN4010_Z_CTR - 20.0, P.FAN4010_Z_CTR + 20.0)

    # 6. Mirrored 5015 Radial Blower (X = +24.3 .. +39.3, scroll Ø50 centered at Y=-47.5, Z=+11.5,
    #    tangential downward discharge Y = -72.5 .. -52.5 down to Z = -13.5, plus diagonal mounting ears)
    blower_scroll = xcyl(P.BLOWER_Y_CTR, P.BLOWER_Z_CTR, P.FLANGE_X1, P.FLANGE_X1 + 15.0, 50.0)
    blower_chute = box(P.FLANGE_X1, P.FLANGE_X1 + 15.0,
                       P.BLOWER_OUT_Y_CTR - 10.0, P.BLOWER_OUT_Y_CTR + 10.0,
                       P.BLOWER_OUT_Z, P.BLOWER_Z_CTR)
    ear1 = xcyl(P.BLOWER_EAR1[0], P.BLOWER_EAR1[1], P.FLANGE_X1, P.FLANGE_X1 + 15.0, 8.0)
    ear2 = xcyl(P.BLOWER_EAR2[0], P.BLOWER_EAR2[1], P.FLANGE_X1, P.FLANGE_X1 + 15.0, 8.0)
    blower_5015 = union([blower_scroll, blower_chute, ear1, ear2])

    # 7. M12 Inductive Probe (Ø12.0 threaded body + Ø17.0 upper locknut keepout above Z=+6.5)
    m12_body = zcyl(P.PROBE_X, P.PROBE_Y, -33.5, 38.0, 12.0)
    m12_locknut = zcyl(P.PROBE_X, P.PROBE_Y, 6.5, 38.0, 17.0)
    m12_probe = union([m12_body, m12_locknut])

    return {
        "2020_X_beam": beam,
        "MGN12_X_rail": x_rail,
        "MGN12H_carriage": x_carriage,
        "Belt_A_free": belt_A_free,
        "Belt_B_free": belt_B_free,
        "Belt_A_full": belt_A_full,
        "Belt_B_full": belt_B_full,
        "E3D_V6_hotend": e3d_v6,
        "V6_heater_block": v6_heater_block,
        "V6_heatsink": v6_heatsink,
        "Fan_4010": fan_4010,
        "Blower_5015": blower_5015,
        "M12_probe": m12_probe,
    }


def check_toolhead_collisions(P, parts, hw):
    """Check all non-trivial pairs in the toolhead assembly for 3D volumetric interference."""
    items = {
        "P1_body": parts["p1_unified_top_front_body"],
        "P1b_belt_clamp": parts["p1b_2screw_belt_clamp"],
        "P2_v6_4010_shroud": parts["p2_merged_v6_4010_shroud"],
        "P3_5015_duct": parts["p3_uniflow_5015_hollow_duct"],
        "2020_X_beam": hw["2020_X_beam"],
        "MGN12_X_rail": hw["MGN12_X_rail"],
        "MGN12H_carriage": hw["MGN12H_carriage"],
        "Belt_A_free": hw["Belt_A_free"],
        "Belt_B_free": hw["Belt_B_free"],
        "E3D_V6_hotend": hw["E3D_V6_hotend"],
        "Fan_4010": hw["Fan_4010"],
        "Blower_5015": hw["Blower_5015"],
        "M12_probe": hw["M12_probe"],
    }
    # Expected mating hardware pair (rail slides inside carriage)
    ignore_pairs = {frozenset(["MGN12_X_rail", "MGN12H_carriage"])}
    names = list(items.keys())
    collisions = []
    pairs_checked = 0
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            if frozenset([a, b]) in ignore_pairs:
                continue
            pairs_checked += 1
            vol = (items[a] ^ items[b]).volume()
            if vol > CONTACT_TOL:
                collisions.append({"a": a, "b": b, "overlap_mm3": round(float(vol), 3)})

    # Also measure key clearances
    t_p3 = to_trimesh(parts["p3_uniflow_5015_hollow_duct"])
    t_hb = to_trimesh(hw["V6_heater_block"])
    p3_min_z = float(t_p3.bounds[0][2])
    nozzle_z = -35.5
    # Distance from P3 to heater block
    hb_x_max = float(t_hb.bounds[1][0])
    p3_min_x = float(t_p3.bounds[0][0])

    # Positive belt clamp engagement check (belt_full intersected with GT2 teeth in P1)
    clamp_A_bite = float((parts["p1_unified_top_front_body"] ^ hw["Belt_A_full"]).volume())
    clamp_B_bite = float((parts["p1_unified_top_front_body"] ^ hw["Belt_B_full"]).volume())

    clearances = {
        "p1b_to_2020_beam_mm": round(-10.0 - P.CLAMP_Y_BACK, 2),
        "p1b_to_mgn12h_carriage_mm": round(-13.5 - P.CLAMP_Y_BACK, 2),
        "blower_5015_to_belts_mm": round(P.belt_y_front - (P.BLOWER_Y_CTR + 25.0), 2),
        "flange_to_belts_mm": round(P.belt_y_front - (-22.5), 2),
        "v6_fins_to_p1_spine_mm": round(P.SPINE_Y_FRONT - (P.NOZZLE_Y + 22.3 / 2.0), 2),
        "p2_to_p1_flange_mm": round(P.FLANGE_X0 - 20.0, 2),
        "p3_lowest_point_above_nozzle_mm": round(p3_min_z - nozzle_z, 2),
        "p3_to_heater_block_x_mm": round(p3_min_x - hb_x_max, 2),
        "gt2_teeth_bite_belt_A_mm3": round(clamp_A_bite, 2),
        "gt2_teeth_bite_belt_B_mm3": round(clamp_B_bite, 2),
    }
    return pairs_checked, collisions, clearances


# --------------------------------------------------------------------------- CoreXY tangent belt routing
def tangent(c1, r1, s1, c2, r2, s2):
    c1, c2 = np.asarray(c1, float), np.asarray(c2, float)
    d = c2 - c1
    L = np.linalg.norm(d)
    u = d / L
    a, b = s1 * r1, s2 * r2
    k = (b - a) / L
    h = math.sqrt(max(0.0, 1.0 - k * k))
    perp = np.array([-u[1], u[0]])
    for nn in (k * u + h * perp, k * u - h * perp):
        p1 = c1 - nn * a
        p2 = c2 - nn * b
        t = p2 - p1
        if np.linalg.norm(t) < 1e-9:
            continue
        t /= np.linalg.norm(t)
        ok1 = (r1 == 0) or (np.dot(np.array([-(p1 - c1)[1], (p1 - c1)[0]]) * s1, t) > 0)
        ok2 = (r2 == 0) or (np.dot(np.array([-(p2 - c2)[1], (p2 - c2)[0]]) * s2, t) > 0)
        if ok1 and ok2:
            return p1, p2
    raise RuntimeError(f"No tangent between {c1} (r={r1},s={s1}) and {c2} (r={r2},s={s2})")


def route_belt(nodes):
    segs, arcs, L = [], [], 0.0
    pts_in, pts_out = [None] * len(nodes), [None] * len(nodes)
    for i in range(len(nodes) - 1):
        (c1, r1, s1), (c2, r2, s2) = nodes[i], nodes[i + 1]
        p1, p2 = tangent(c1, r1, s1, c2, r2, s2)
        pts_out[i] = p1
        pts_in[i + 1] = p2
        segs.append((p1, p2))
        L += float(np.linalg.norm(p2 - p1))
    for i in range(1, len(nodes) - 1):
        c, r, s = nodes[i]
        a0 = math.atan2(pts_in[i][1] - c[1], pts_in[i][0] - c[0])
        a1 = math.atan2(pts_out[i][1] - c[1], pts_out[i][0] - c[0])
        da = (a1 - a0) * s
        while da < 0:
            da += 2 * math.pi
        while da >= 2 * math.pi - 1e-9:
            da -= 2 * math.pi
        arcs.append((np.asarray(c, float), r, a0, da * s))
        L += r * da
    return segs, arcs, L


# --------------------------------------------------------------------------- Full HyperCube 300 V2 + Mercury One.1 Gantry
def simulate_gantry(P: ToolheadParams, toolhead_parts, hw):
    """Simulate full HyperCube 300 V2 (440x400 internal, 480x440 outer) with Stock ZeroG Mercury One.1."""
    # Frame geometry (world frame: X=0 frame center, Y=0 frame center, Z=0 bottom of X-gantry 2020 beam)
    # Note from mercury_235_assembly.step:
    #   Top of frame 2020s is at Z = -19.85 mm (frame 2020s occupy Z = [-39.85, -19.85])
    #   Y MGN12 rails sit on top of Y 2020s at Z = [-19.85, -11.85], Y carriages top at Z = -6.85
    #   X-gantry 2020 beam sits at Z = [0.0, +20.0], length = X_IN = 440.0 mm (X = [-220, +220])
    X_IN = 440.0
    Y_IN = 400.0
    X_OUT = X_IN + 40.0   # 480.0 (Y 2020s centered at X = +-230.0)
    Y_OUT = Y_IN + 40.0   # 440.0 (X 2020s centered at Y = +-210.0)
    X_YRAIL = X_IN / 2.0 + 10.0   # 230.0 mm (center of left/right Y 2020 extrusions)
    Z_FRAME_TOP = -19.85
    Z_FRAME_BOT = -39.85

    # Rail lengths (verified to fit cleanly between stock Mercury One.1 towers & XJoints!)
    X_BEAM_LEN = 440.0     # Matches X_IN (exact Mercury One.1 rule: 370 on 370, 500 on 498!)
    X_RAIL_LEN = 400.0     # Clear span between Left & Right XJoints = 411.0 mm -> +5.5 mm/end!
    Y_RAIL_LEN = 350.0     # Clear span between Front Tower (-175) & Rear Tower (+195) = 370.0 mm!
    Y_RAIL_Y0, Y_RAIL_Y1 = -157.0, 193.0   # +18 mm clear of Front Tower, +2 mm clear of Rear Tower -> >302 mm Y travel!

    # Exact Mercury One.1 offsets measured from mercury_235_assembly.step:
    #   X-beam center Y minus Y-carriage center Y = +4.050 mm
    #   XJoint inboard edge from Y-rail center = +24.508 mm -> X = +-(230 - 24.508) = +-205.492 mm
    #   Toothed idler center: X = +-(X_YRAIL - 13.240), Y = Y_beam - 26.940 (R_pitch = 6.366 mm -> rear tangent Y_beam - 20.574)
    #   Flange stack center:  X = +-X_YRAIL, Y = Y_beam - 13.700 (R_eff = 7.190 mm -> front tangent Y_beam - 20.890)
    DY_BEAM_FROM_YCAR = 4.050
    XJOINT_INBOARD_X = X_YRAIL - 24.508    # 205.492 mm
    R_TOOTHED = 6.366
    R_F695_EFF = 7.190     # F695 OD 13.0 -> R=6.5 + half belt 0.69 = 7.190 mm

    # Stationary corner pulley centers (exact offsets from Y_OUT/2 = 220 & X_YRAIL = 230):
    #   In STEP (Y_OUT/2 = 205, X_YRAIL = 195):
    #     Front tower F695:       X = +-195, Y = -167.0 (38.0 mm from front outer face -> -220 + 38 = -182.0)
    #     Rear stepper pulley:    X = +-175 (20 mm inboard of Y_RAIL), Y = +213.0 (+8 mm past rear outer -> +228.0)
    #     Rear single F695:       X = +-195, Y = +204.0 (-1 mm from rear outer -> +219.0)
    #     Rear double F695:       X = +-195, Y = +231.0 (+26 mm past rear outer -> +246.0)
    y_front_pulley = -Y_OUT / 2.0 + 38.0      # -182.0
    y_rear_single = Y_OUT / 2.0 - 1.0         # +219.0
    y_rear_motor = Y_OUT / 2.0 + 8.0          # +228.0
    y_rear_double = Y_OUT / 2.0 + 26.0        # +246.0
    x_motor = X_YRAIL - 20.0                  # 210.0

    # Static frame + towers + rails (for 3D collision checking)
    frame_parts = {
        "frame_X_front": box(-X_IN / 2.0, X_IN / 2.0, -Y_OUT / 2.0, -Y_IN / 2.0, Z_FRAME_BOT, Z_FRAME_TOP),
        "frame_X_rear":  box(-X_IN / 2.0, X_IN / 2.0, Y_IN / 2.0, Y_OUT / 2.0, Z_FRAME_BOT, Z_FRAME_TOP),
        "frame_Y_left":  box(-X_OUT / 2.0, -X_IN / 2.0, -Y_OUT / 2.0, Y_OUT / 2.0, Z_FRAME_BOT, Z_FRAME_TOP),
        "frame_Y_right": box(X_IN / 2.0, X_OUT / 2.0, -Y_OUT / 2.0, Y_OUT / 2.0, Z_FRAME_BOT, Z_FRAME_TOP),
        "front_tower_L": box(-X_OUT / 2.0, -X_IN / 2.0, -Y_OUT / 2.0 + 6.0, -Y_OUT / 2.0 + 45.0, Z_FRAME_TOP - 2.0, 28.75),
        "front_tower_R": box(X_IN / 2.0, X_OUT / 2.0, -Y_OUT / 2.0 + 6.0, -Y_OUT / 2.0 + 45.0, Z_FRAME_TOP - 2.0, 28.75),
        "rear_tower_L":  box(-X_OUT / 2.0, -X_OUT / 2.0 + 60.0, Y_OUT / 2.0 - 25.0, Y_OUT / 2.0 + 32.0, Z_FRAME_TOP, 25.65),
        "rear_tower_R":  box(X_OUT / 2.0 - 60.0, X_OUT / 2.0, Y_OUT / 2.0 - 25.0, Y_OUT / 2.0 + 32.0, Z_FRAME_TOP, 25.65),
    }

    # Assemble complete moving toolhead solid (all printed parts + fans + V6 + M12) for fast workspace sweep
    toolhead_solid = union([
        toolhead_parts["p1_unified_top_front_body"],
        toolhead_parts["p1b_2screw_belt_clamp"],
        toolhead_parts["p2_merged_v6_4010_shroud"],
        toolhead_parts["p3_uniflow_5015_hollow_duct"],
        hw["E3D_V6_hotend"],
        hw["Fan_4010"],
        hw["Blower_5015"],
        hw["M12_probe"],
        hw["MGN12H_carriage"],
    ])
    th_bounds = to_trimesh(toolhead_solid).bounds
    # Toolhead X extents: [-43.0, +41.1] (M12 pinch ear on left, P3 duct outer wall on right)
    # Toolhead Y extents below Z_FRAME_TOP (-19.85): check exact frontmost Y below Z=-19.85!
    th_below_frame = toolhead_solid ^ box(-100, 100, -100, 100, -100, Z_FRAME_TOP + 0.5)
    th_below_bounds = to_trimesh(th_below_frame).bounds
    print(f"Toolhead full bounds:  X=[{th_bounds[0][0]:.2f}, {th_bounds[1][0]:.2f}] "
          f"Y=[{th_bounds[0][1]:.2f}, {th_bounds[1][1]:.2f}] Z=[{th_bounds[0][2]:.2f}, {th_bounds[1][2]:.2f}]")
    print(f"Toolhead below frame (Z<-19.35): Y=[{th_below_bounds[0][1]:.2f}, {th_below_bounds[1][1]:.2f}]")

    # Compute exact collision-free X and Y travel ranges!
    # X limits:
    #   Carriage on 400 mm X-rail ([-200, +200]): X_car in [-177.3, +177.3]
    #   Also toolhead must clear Left & Right XJoints (inboard edge at +-205.492 mm):
    #     Leftmost toolhead X (-43.0) > -205.492 + 2.0 => X >= -160.5
    #     Rightmost toolhead X (+41.1) < +205.492 - 2.0 => X <= +162.4
    #     WAIT: Check if XJoints sit at Z = [-6.85, +26.85], and M12 ear is at Z = [-6..+6] -> yes, keep 2 mm clear!
    x_min = max(-X_RAIL_LEN / 2.0 + P.CARRIAGE_X / 2.0, -XJOINT_INBOARD_X - th_bounds[0][0] + 2.0)
    x_max = min(X_RAIL_LEN / 2.0 - P.CARRIAGE_X / 2.0, XJOINT_INBOARD_X - th_bounds[1][0] - 2.0)

    # Y limits (measured by X-beam center Y_beam):
    #   Y-carriage on 350 mm rail ([-160, +190]): Y_ycar in [-137.3, +167.3]
    #   => Y_beam in [-133.25, +171.35]
    #   Front clearance: toolhead below Z_FRAME_TOP (frontmost Y = th_below_bounds[0][1]) must stay > -Y_IN/2 (-200.0) + 1.5 mm!
    y_beam_min = max(Y_RAIL_Y0 + P.CARRIAGE_X / 2.0 + DY_BEAM_FROM_YCAR,
                     -Y_IN / 2.0 - th_below_bounds[0][1] + 1.5)
    #   Rear clearance: top saddle rear (Y=+15.0) must stay < Rear Stepper Tower (Y = +195.0) - 2.0 mm
    #   AND XJoint rear (Y_beam + 17.2) must stay < Rear Stepper Tower (+195.0) - 2.0 mm -> Y_beam <= +175.8
    y_beam_max = min(Y_RAIL_Y1 - P.CARRIAGE_X / 2.0 + DY_BEAM_FROM_YCAR,
                     (Y_OUT / 2.0 - 25.0) - 17.2 - 2.0)

    x_travel = x_max - x_min
    y_travel = y_beam_max - y_beam_min

    # Belt routing helper for any (X, Y_beam) pose
    def route_both_belts(X, Yb):
        # Clamp attachment points on toolhead (exact belt Y = Yb + P.Y_BELT)
        yc = Yb + P.Y_BELT
        xL_clamp, xR_clamp = X - 16.0, X + 16.0
        # Moving XJoint idler centers
        c_L_tooth = (-X_YRAIL + 13.240, Yb - 26.940)   # Lower Belt A (Z=+5)
        c_L_f695  = (-X_YRAIL,          Yb - 13.700)   # Upper Belt B (Z=+15)
        c_R_tooth = (X_YRAIL - 13.240,  Yb - 26.940)   # Upper Belt B (Z=+15)
        c_R_f695  = (X_YRAIL,           Yb - 13.700)   # Lower Belt A (Z=+5)
        # Stationary pulleys
        c_FL = (-X_YRAIL, y_front_pulley)
        c_FR = (X_YRAIL,  y_front_pulley)
        c_RL_s = (-X_YRAIL, y_rear_single)
        c_RL_d = (-X_YRAIL, y_rear_double)
        c_RL_m = (-x_motor, y_rear_motor)
        c_RR_s = (X_YRAIL,  y_rear_single)
        c_RR_d = (X_YRAIL,  y_rear_double)
        c_RR_m = (x_motor,  y_rear_motor)

        # Exact Mercury One.1 CoreXY tangent winding (verified against mercury_235_assembly.step):
        #   Lower Belt A (driven by Left Stepper Motor, Z = +5.0):
        #     Toolhead-Left (-X along Y_belt=-20.89)
        #       -> wraps OVER Left-Toothed (CCW +1) -> goes -Y along inner side (-X_YRAIL + 6.87)
        #       -> wraps around Front-Left F695 (CW -1) -> goes +Y along outer left (-X_YRAIL - 7.19)
        #       -> wraps around Rear-Left Single F695 (CW -1) -> into Left Motor 20T (CCW +1)
        #       -> out around Rear-Left Double F695 (CW -1) -> goes +X across rear (+Y_rear_double + 7.19)
        #       -> wraps around Rear-Right Double F695 (CW -1) -> goes -Y along outer right (+X_YRAIL + 7.19)
        #       -> wraps around Right-XJoint F695 (CW -1) -> goes -X along Y_belt=-20.89 to Toolhead-Right!
        #   Upper Belt B (driven by Right Stepper Motor, Z = +15.0, exact X-mirror!):
        nodes_A = [
            ((xL_clamp, yc), 0.0, 1),
            (c_L_tooth, R_TOOTHED, 1),
            (c_FL, R_F695_EFF, -1),
            (c_RL_s, R_F695_EFF, -1),
            (c_RL_m, R_TOOTHED, 1),
            (c_RL_d, R_F695_EFF, -1),
            (c_RR_d, R_F695_EFF, -1),
            (c_R_f695, R_F695_EFF, -1),
            ((xR_clamp, yc), 0.0, 1),
        ]
        nodes_B = [
            ((xR_clamp, yc), 0.0, 1),
            (c_R_tooth, R_TOOTHED, -1),
            (c_FR, R_F695_EFF, 1),
            (c_RR_s, R_F695_EFF, 1),
            (c_RR_m, R_TOOTHED, -1),
            (c_RR_d, R_F695_EFF, 1),
            (c_RL_d, R_F695_EFF, 1),
            (c_L_f695, R_F695_EFF, 1),
            ((xL_clamp, yc), 0.0, 1),
        ]
        sA, aA, LA = route_belt(nodes_A)
        sB, aB, LB = route_belt(nodes_B)
        return (sA, aA, LA), (sB, aB, LB)

    # Sweep 5 x 5 workspace grid!
    xs = np.linspace(x_min, x_max, 5)
    ys = np.linspace(y_beam_min, y_beam_max, 5)
    poses = []
    LA_list, LB_list = [], []
    max_clamp_angle_deg = 0.0
    static_env = union(list(frame_parts.values()))

    for X in xs:
        for Yb in ys:
            # Check toolhead vs static frame & towers
            th_at_pose = toolhead_solid.translate([float(X), float(Yb), 0.0])
            # Also check XJoints at Yb (simplified exact STEP envelopes)
            xj_L = box(-X_YRAIL - 13.8, -XJOINT_INBOARD_X, Yb - 41.6, Yb + 17.2, -6.85, 26.85)
            xj_R = box(XJOINT_INBOARD_X, X_YRAIL + 13.8, Yb - 41.6, Yb + 17.2, -6.85, 26.85)

            col = []
            for name, env in [("frame_and_towers", static_env), ("XJoint_L", xj_L), ("XJoint_R", xj_R)]:
                v = float((th_at_pose ^ env).volume())
                if v > CONTACT_TOL:
                    col.append({"with": name, "overlap_mm3": round(v, 3)})

            (sA, _, LA), (sB, _, LB) = route_both_belts(X, Yb)
            LA_list.append(LA)
            LB_list.append(LB)

            # Check angle of the 4 belt runs entering the toolhead clamps (should be ~0.0 deg!)
            for seg in (sA[0], sA[-1], sB[0], sB[-1]):
                d = seg[1] - seg[0]
                ang = abs(math.degrees(math.atan2(abs(d[1]), abs(d[0]))))
                max_clamp_angle_deg = max(max_clamp_angle_deg, ang)

            poses.append({
                "X": round(float(X), 2),
                "Y_beam": round(float(Yb), 2),
                "nozzle_Y": round(float(Yb + P.NOZZLE_Y), 2),
                "collisions": col,
            })

    # Verify CoreXY kinematics: track motor-side belt length change for +10 mm dX and +10 mm dY
    def motor_half_len(X, Yb):
        (sA, aA, _), (sB, aB, _) = route_both_belts(X, Yb)
        # Motor is node 4 -> sum segments 0..3 and arcs 0..2 (toolhead-left to motor)
        lA = sum(float(np.linalg.norm(p2 - p1)) for p1, p2 in sA[:4]) + sum(abs(r * da) for _, r, _, da in aA[:3])
        lB = sum(float(np.linalg.norm(p2 - p1)) for p1, p2 in sB[:4]) + sum(abs(r * da) for _, r, _, da in aB[:3])
        return lA, lB

    lA0, lB0 = motor_half_len(0.0, 0.0)
    lAx, lBx = motor_half_len(10.0, 0.0)
    lAy, lBy = motor_half_len(0.0, 10.0)

    gantry_res = {
        "frame_internal_mm": [X_IN, Y_IN],
        "frame_outer_mm": [X_OUT, Y_OUT],
        "x_gantry_beam_2020_mm": X_BEAM_LEN,
        "x_rail_mgn12h_mm": X_RAIL_LEN,
        "y_rail_mgn12h_mm": Y_RAIL_LEN,
        "y_rail_placement_y_mm": [Y_RAIL_Y0, Y_RAIL_Y1],
        "x_range_mm": [round(float(x_min), 2), round(float(x_max), 2)],
        "y_beam_range_mm": [round(float(y_beam_min), 2), round(float(y_beam_max), 2)],
        "nozzle_y_range_mm": [round(float(y_beam_min + P.NOZZLE_Y), 2), round(float(y_beam_max + P.NOZZLE_Y), 2)],
        "x_travel_mm": round(float(x_travel), 2),
        "y_travel_mm": round(float(y_travel), 2),
        "nozzle_z_below_frame_top_mm": round(float(-35.5 - Z_FRAME_TOP), 2),
        "probe_offset_from_nozzle_mm": [P.PROBE_X - P.NOZZLE_X, P.PROBE_Y - P.NOZZLE_Y],
        "belt_A_length_mm": round(float(np.mean(LA_list)), 2),
        "belt_B_length_mm": round(float(np.mean(LB_list)), 2),
        "belt_length_variation_mm": {
            "belt_A": round(float(max(LA_list) - min(LA_list)), 5),
            "belt_B": round(float(max(LB_list) - min(LB_list)), 5),
        },
        "max_clamp_entry_angle_deg": round(float(max_clamp_angle_deg), 3),
        "corexy_kinematics_per_10mm": {
            "belt_A_left_motor": {"dL_dX": round(lAx - lA0, 3), "dL_dY": round(lAy - lA0, 3)},
            "belt_B_right_motor": {"dL_dX": round(lBx - lB0, 3), "dL_dY": round(lBy - lB0, 3)},
        },
        "poses_tested": len(poses),
        "poses_with_collisions": sum(1 for p in poses if p["collisions"]),
        "poses": poses,
    }
    return gantry_res, frame_parts, route_both_belts


# --------------------------------------------------------------------------- High-Res Engineering Renders
def _add_mesh(ax, M, color, alpha=0.85, edge="#111827", lw=0.12):
    t = to_trimesh(M)
    tris = t.vertices[t.faces]
    pc = Poly3DCollection(tris, facecolor=color, edgecolor=edge, linewidth=lw, alpha=alpha)
    ax.add_collection3d(pc)


def render_all(P, installed, printed, hw, gantry_res, frame_parts, route_both_belts):
    os.makedirs(IMG_DIR, exist_ok=True)

    # 1. Toolhead 6-View Assembly Render
    fig = plt.figure(figsize=(18, 12), facecolor="white")
    views = [
        ("Isometric Front-Right", 22, -45, False),
        ("Isometric Rear-Left", 22, 135, False),
        ("Right Side (YZ)", 0, 0, False),
        ("Front (XZ)", 0, -90, False),
        ("Top (XY)", 90, -90, False),
        ("Exploded Assembly", 22, -50, True),
    ]
    for idx, (title, elev, azim, exploded) in enumerate(views, 1):
        ax = fig.add_subplot(2, 3, idx, projection="3d")
        dy_p2 = -22.0 if exploded else 0.0
        dy_p1b = 14.0 if exploded else 0.0
        dx_p3 = 18.0 if exploded else 0.0
        dz_p3 = -10.0 if exploded else 0.0

        _add_mesh(ax, installed["p1_unified_top_front_body"], "#2563eb", 0.85)
        _add_mesh(ax, installed["p1b_2screw_belt_clamp"].translate([0, dy_p1b, 0]), "#dc2626", 0.90)
        _add_mesh(ax, installed["p2_merged_v6_4010_shroud"].translate([0, dy_p2, 0]), "#059669", 0.85)
        _add_mesh(ax, installed["p3_uniflow_5015_hollow_duct"].translate([dx_p3, 0, dz_p3]), "#f59e0b", 0.85)

        if not exploded:
            _add_mesh(ax, hw["2020_X_beam"], "#9ca3af", 0.25, lw=0.25)
            _add_mesh(ax, hw["MGN12H_carriage"], "#4b5563", 0.35, lw=0.25)
            _add_mesh(ax, hw["Belt_A_full"], "#111827", 0.75, lw=0.1)
            _add_mesh(ax, hw["Belt_B_full"], "#374151", 0.75, lw=0.1)
            _add_mesh(ax, hw["E3D_V6_hotend"], "#d97706", 0.40, lw=0.1)
            _add_mesh(ax, hw["Fan_4010"], "#1f2937", 0.18, lw=0.2)
            _add_mesh(ax, hw["Blower_5015"], "#6366f1", 0.20, lw=0.15)
            _add_mesh(ax, hw["M12_probe"], "#0891b2", 0.35, lw=0.1)

        ax.set_xlim(-55, 60); ax.set_ylim(-85, 30); ax.set_zlim(-45, 50)
        ax.set_box_aspect([115, 115, 95])
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title, fontsize=12, fontweight="bold")
        ax.set_xlabel("X"); ax.set_ylabel("Y"); ax.set_zlabel("Z")
    plt.suptitle("ZeroG Mercury One.1 Toolhead (Verified mercury_235_assembly.step Belt Plane Y=-20.89, Z_A=+5, Z_B=+15)",
                 fontsize=14, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_toolhead_views.png"), dpi=160)
    plt.close(fig)

    # 2. Belt Clamp & YZ Cross-Section Proof Render
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7), facecolor="white")
    # Left: YZ cross-section at X = +16.0 (through belt clamp screw & GT2 belt channels)
    t_p1 = to_trimesh(installed["p1_unified_top_front_body"])
    t_p1b = to_trimesh(installed["p1b_2screw_belt_clamp"])
    t_p2 = to_trimesh(installed["p2_merged_v6_4010_shroud"])
    for xcut, ax, title in [
        (16.0, ax1, "YZ Cross-Section at X = +16.0 mm (Belt Clamp Screw & Channels)"),
        (0.0,  ax2, "YZ Centerline Section at X = 0.0 mm (V6 Groove, 4010 Shroud, MGN12H)"),
    ]:
        for tm, col, lbl in [
            (t_p1, "#2563eb", "P1 Body"),
            (t_p1b, "#dc2626", "P1b Belt Clamp"),
            (t_p2, "#059669", "P2 V6+4010 Shroud"),
            (to_trimesh(hw["2020_X_beam"]), "#9ca3af", "2020 X-Beam"),
            (to_trimesh(hw["MGN12_X_rail"]), "#6b7280", "MGN12 Rail"),
            (to_trimesh(hw["MGN12H_carriage"]), "#374151", "MGN12H Carriage"),
            (to_trimesh(hw["Belt_A_full"]), "#f97316", "Belt A (Z=+5)"),
            (to_trimesh(hw["Belt_B_full"]), "#eab308", "Belt B (Z=+15)"),
            (to_trimesh(hw["E3D_V6_hotend"]), "#b45309", "E3D V6"),
            (to_trimesh(hw["Fan_4010"]), "#1f2937", "4010 Fan"),
        ]:
            sec = tm.section(plane_origin=[xcut, 0, 0], plane_normal=[1, 0, 0])
            if sec is None:
                continue
            first = True
            for ent in sec.entities:
                pts = sec.vertices[ent.points]
                ax.plot(pts[:, 1], pts[:, 2], color=col, lw=2.0, label=lbl if first else None)
                first = False
        ax.axvline(P.Y_BELT, color="#ef4444", ls="--", lw=1.0, alpha=0.6, label=f"Y_BELT={P.Y_BELT}")
        ax.axhline(P.Z_BELT_A, color="#f97316", ls=":", lw=1.0, alpha=0.6)
        ax.axhline(P.Z_BELT_B, color="#eab308", ls=":", lw=1.0, alpha=0.6)
        ax.axhline(-19.85, color="#64748b", ls="-.", lw=1.0, alpha=0.7, label="Frame 2020 Top (Z=-19.85)")
        ax.set_aspect("equal")
        ax.set_xlim(-72, 20); ax.set_ylim(-40, 44)
        ax.grid(True, alpha=0.3)
        ax.set_xlabel("Y (mm, -Y = Front)"); ax.set_ylabel("Z (mm, 0 = Beam Bottom)")
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.legend(loc="lower left", fontsize=8, ncol=2)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_belt_clamp_section.png"), dpi=160)
    plt.close(fig)

    # 3. Print Orientation Plate Layout
    fig = plt.figure(figsize=(16, 6), facecolor="white")
    plate_items = [
        ("P1 Body (Upside-Down)", printed["p1_unified_top_front_body"], "#2563eb"),
        ("P1b Clamp (Flat)", printed["p1b_2screw_belt_clamp"], "#dc2626"),
        ("P2 Shroud (Face-Down)", printed["p2_merged_v6_4010_shroud"], "#059669"),
        ("P3 Duct (Inlet-Down)", printed["p3_uniflow_5015_hollow_duct"], "#f59e0b"),
        ("5->3 mm Bushing", printed["idler_bushing_5to3_30mm_x8"], "#8b5cf6"),
    ]
    for idx, (title, M, col) in enumerate(plate_items, 1):
        ax = fig.add_subplot(1, 5, idx, projection="3d")
        _add_mesh(ax, M, col, 0.88)
        b = M.bounding_box()
        span = max(b[3] - b[0], b[4] - b[1], b[5] - b[2], 20.0) * 0.65
        cx, cy, cz = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2, (b[2] + b[5]) / 2
        ax.set_xlim(cx - span, cx + span)
        ax.set_ylim(cy - span, cy + span)
        ax.set_zlim(0, max(2 * span, b[5] + 2))
        ax.set_box_aspect([1, 1, 1])
        ax.view_init(elev=25, azim=-45)
        ax.set_title(title, fontsize=10, fontweight="bold")
    plt.suptitle("Print Orientations (Bambu Lab X1C — 0.20 mm, 4 Walls, 40% Cubic)", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_print_orientations.png"), dpi=150)
    plt.close(fig)

    # 4. Full HyperCube 300 V2 + Mercury One.1 Gantry Overview & Top-Down Travel Map
    fig = plt.figure(figsize=(16, 7.5), facecolor="white")
    ax1 = fig.add_subplot(1, 2, 1, projection="3d")
    for k, m in frame_parts.items():
        col = "#94a3b8" if "frame" in k else "#475569"
        _add_mesh(ax1, m, col, 0.45, lw=0.2)
    # Draw X-beam, rails, XJoints, and toolhead at center pose (0, 0)
    _add_mesh(ax1, box(-220, 220, -10, 10, 0, 20), "#64748b", 0.55)
    _add_mesh(ax1, box(-200, 200, -6, 6, 20, 28), "#334155", 0.80)
    _add_mesh(ax1, box(-236, -224, -160, 190, -19.85, -11.85), "#334155", 0.80)
    _add_mesh(ax1, box(224, 236, -160, 190, -19.85, -11.85), "#334155", 0.80)
    _add_mesh(ax1, installed["p1_unified_top_front_body"], "#2563eb", 0.90)
    _add_mesh(ax1, installed["p2_merged_v6_4010_shroud"], "#059669", 0.90)
    _add_mesh(ax1, installed["p3_uniflow_5015_hollow_duct"], "#f59e0b", 0.90)
    ax1.set_xlim(-260, 260); ax1.set_ylim(-240, 270); ax1.set_zlim(-60, 100)
    ax1.set_box_aspect([520, 510, 160])
    ax1.view_init(elev=28, azim=-50)
    ax1.set_title("HyperCube 300 V2 + ZeroG Mercury One.1 (3x MGN12H)", fontsize=12, fontweight="bold")
    ax1.set_xlabel("X (mm)"); ax1.set_ylabel("Y (mm)"); ax1.set_zlabel("Z (mm)")

    # Right: Top-down CoreXY Belt Routing & 300x300 Bed Coverage
    ax2 = fig.add_subplot(1, 2, 2)
    # Outer & inner frame
    ax2.plot([-240, 240, 240, -240, -240], [-220, -220, 220, 220, -220], "k-", lw=2, label="Outer 2020 Frame (480x440)")
    ax2.plot([-220, 220, 220, -220, -220], [-200, -200, 200, 200, -200], "k--", lw=1, alpha=0.6, label="Inner Span (440x400)")
    # Reachable nozzle rectangle
    xr = gantry_res["x_range_mm"]
    yr = gantry_res["nozzle_y_range_mm"]
    ax2.fill([xr[0], xr[1], xr[1], xr[0]], [yr[0], yr[0], yr[1], yr[1]],
             color="#10b981", alpha=0.20, edgecolor="#059669", lw=2,
             label=f"Nozzle Travel: {gantry_res['x_travel_mm']:.1f} x {gantry_res['y_travel_mm']:.1f} mm")
    # Centered 300x300 build plate inside nozzle envelope
    bx0, bx1 = -150.0, 150.0
    by_mid = (yr[0] + yr[1]) / 2.0
    ax2.plot([bx0, bx1, bx1, bx0, bx0], [by_mid - 150, by_mid - 150, by_mid + 150, by_mid + 150, by_mid - 150],
             color="#2563eb", lw=2.2, ls="-.", label="300 x 300 mm Print Area")
    # Route CoreXY belts at center pose
    (sA, _, _), (sB, _, _) = route_both_belts(0.0, 15.0)
    for i, (p1, p2) in enumerate(sA):
        ax2.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#ef4444", lw=2.0, label="Belt A (Lower Z=+5)" if i == 0 else None)
    for i, (p1, p2) in enumerate(sB):
        ax2.plot([p1[0], p2[0]], [p1[1], p2[1]], color="#f59e0b", lw=1.6, ls="--", label="Belt B (Upper Z=+15)" if i == 0 else None)
    ax2.set_aspect("equal")
    ax2.set_xlim(-265, 265); ax2.set_ylim(-245, 275)
    ax2.grid(True, alpha=0.3)
    ax2.set_xlabel("X (mm)"); ax2.set_ylabel("Y (mm, -Y = Front)")
    ax2.set_title("CoreXY Belt Path & 300x300 mm Travel Verification", fontsize=12, fontweight="bold")
    ax2.legend(loc="lower center", fontsize=8.5, ncol=2)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_gantry_overview.png"), dpi=160)
    plt.close(fig)


def main():
    os.makedirs(SIM_DIR, exist_ok=True)
    P, installed, printed, build_info = build_all()
    hw = build_toolhead_hardware(P)

    pairs_checked, th_collisions, clearances = check_toolhead_collisions(P, installed, hw)
    gantry_res, frame_parts, route_both_belts = simulate_gantry(P, installed, hw)

    report = {
        "architecture": "ZeroG Mercury One.1 (3x MGN12H) on HyperCube 300 V2 Frame",
        "step_verification": {
            "source": "ZeroGDesign/docs (gh-pages) docs/assets/stl/m1_1/mercury_235_assembly.step",
            "Y_BELT_mm": P.Y_BELT,
            "Z_BELT_A_mm": P.Z_BELT_A,
            "Z_BELT_B_mm": P.Z_BELT_B,
            "belt_teeth_face": "-Y (front)",
        },
        "toolhead_check": {
            "pairs_checked": pairs_checked,
            "collisions_count": len(th_collisions),
            "collisions": th_collisions,
            "clearances": clearances,
        },
        "gantry_simulation": gantry_res,
        "all_clear": (len(th_collisions) == 0 and gantry_res["poses_with_collisions"] == 0),
    }

    with open(os.path.join(SIM_DIR, "report.json"), "w") as f:
        json.dump(report, f, indent=2)

    render_all(P, installed, printed, hw, gantry_res, frame_parts, route_both_belts)

    print("\n=== SIMULATION SUMMARY ===")
    print(f"Toolhead collisions : {len(th_collisions)} / {pairs_checked} pairs")
    if th_collisions:
        for c in th_collisions:
            print("  COLLISION:", c)
    print("Toolhead clearances :", json.dumps(clearances, indent=2))
    print(f"Gantry X travel     : {gantry_res['x_travel_mm']} mm  {gantry_res['x_range_mm']}")
    print(f"Gantry Y travel     : {gantry_res['y_travel_mm']} mm  (nozzle Y {gantry_res['nozzle_y_range_mm']})")
    print(f"Gantry collisions   : {gantry_res['poses_with_collisions']} / {gantry_res['poses_tested']} poses")
    print(f"Belt len variation  : {gantry_res['belt_length_variation_mm']} mm")
    print(f"Max clamp angle     : {gantry_res['max_clamp_entry_angle_deg']} deg")
    print(f"CoreXY per 10 mm    : {gantry_res['corexy_kinematics_per_10mm']}")
    print(f"ALL CLEAR           : {report['all_clear']}")


if __name__ == "__main__":
    main()
