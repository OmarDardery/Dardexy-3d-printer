"""ZeroG Mercury One.1 + HyperCube 300 V2 Full Gantry, Toolhead, Fastener-Access & Sensorless-Homing Verification.

Performs four rigorous checks:
  1. Toolhead 3D Interference Matrix (77 pairs via manifold3d boolean volume)
  2. Automated Hex-Driver & Screw-Head Tool-Access Audit (all 17 toolhead fasteners!)
  3. Sensorless Homing Hard-Stop Priority Audit (-X bumper vs M12, +X bumper vs 5015, +Y bumper vs Y-rail end)
  4. Full HyperCube 300 V2 (480x440 outer / 440x400 internal) + Stock ZeroG Mercury One.1
     CoreXY 25-Pose Kinematic & Workspace Collision Sweep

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


# --------------------------------------------------------------------------- hardware models
def build_toolhead_hardware(P: ToolheadParams):
    ny = P.NOZZLE_Y   # -39.0
    beam = box(-60.0, 60.0, -10.0, 10.0, 0.0, 20.0)
    x_rail = box(-60.0, 60.0, -6.0, 6.0, 20.0, 28.0)
    x_carriage = box(-P.CARRIAGE_X / 2.0, P.CARRIAGE_X / 2.0,
                     -P.CARRIAGE_Y / 2.0, P.CARRIAGE_Y / 2.0,
                     P.CARRIAGE_Z0, P.CARRIAGE_Z1)

    yb0 = P.Y_BELT - P.BELT_T / 2.0   # -21.58
    yb1 = P.Y_BELT + P.BELT_T / 2.0   # -20.20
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

    v6_groove = union([
        zcyl(0.0, ny, 19.0, 22.7, 16.0),
        zcyl(0.0, ny, 13.0, 19.0, 12.0),
        zcyl(0.0, ny, 10.0, 13.0, 16.0),
    ])
    v6_heatsink = zcyl(0.0, ny, -16.0, 10.0, 22.3)
    v6_heatbreak = zcyl(0.0, ny, -19.0, -16.0, 3.5)
    v6_heater_block = box(-11.5, 11.5, ny - 8.0, ny + 8.0, -30.5, -19.0)
    v6_nozzle = m3.Manifold.cylinder(5.0, 0.6, 3.5, 48).translate([0.0, ny, -35.5])
    v6_collet = zcyl(0.0, ny, 22.7, 45.0, 8.0)
    e3d_v6 = union([v6_groove, v6_heatsink, v6_heatbreak, v6_heater_block, v6_nozzle, v6_collet])

    fan_4010 = box(-20.0, 20.0, P.FAN4010_Y_FRONT - 10.0, P.FAN4010_Y_FRONT,
                   P.FAN4010_Z_CTR - 20.0, P.FAN4010_Z_CTR + 20.0)

    blower_scroll = xcyl(P.BLOWER_Y_CTR, P.BLOWER_Z_CTR, P.FLANGE_X1, P.FLANGE_X1 + 15.0, 50.0)
    blower_chute = box(P.FLANGE_X1, P.FLANGE_X1 + 15.0,
                       P.BLOWER_OUT_Y_CTR - 10.0, P.BLOWER_OUT_Y_CTR + 10.0,
                       P.BLOWER_OUT_Z, P.BLOWER_Z_CTR)
    ear1 = xcyl(P.BLOWER_EAR1[0], P.BLOWER_EAR1[1], P.FLANGE_X1, P.FLANGE_X1 + 15.0, 8.0)
    ear2 = xcyl(P.BLOWER_EAR2[0], P.BLOWER_EAR2[1], P.FLANGE_X1, P.FLANGE_X1 + 15.0, 8.0)
    blower_5015 = union([blower_scroll, blower_chute, ear1, ear2])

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

    t_p3 = to_trimesh(parts["p3_uniflow_5015_hollow_duct"])
    t_hb = to_trimesh(hw["V6_heater_block"])
    p3_min_z = float(t_p3.bounds[0][2])
    hb_x_max = float(t_hb.bounds[1][0])
    p3_min_x = float(t_p3.bounds[0][0])

    clamp_A_bite = float((parts["p1_unified_top_front_body"] ^ hw["Belt_A_full"]).volume())
    clamp_B_bite = float((parts["p1_unified_top_front_body"] ^ hw["Belt_B_full"]).volume())

    clearances = {
        "p1b_to_2020_beam_mm": round(-10.0 - P.CLAMP_Y_BACK, 2),
        "p1b_to_mgn12h_carriage_mm": round(-13.5 - P.CLAMP_Y_BACK, 2),
        "blower_5015_to_belts_mm": round(P.belt_y_front - (P.BLOWER_Y_CTR + 25.0), 2),
        "flange_to_belts_mm": round(P.belt_y_front - (-22.5), 2),
        "v6_fins_to_p1_spine_mm": round(P.SPINE_Y_FRONT - (P.NOZZLE_Y + 22.3 / 2.0), 2),
        "p2_to_p1_flange_mm": round(P.FLANGE_X0 - 20.0, 2),
        "p3_lowest_point_above_nozzle_mm": round(p3_min_z - (-35.5), 2),
        "p3_to_heater_block_x_mm": round(p3_min_x - hb_x_max, 2),
        "x_bumper_left_margin_over_m12_mm": round((P.PROBE_X - P.PROBE_OUTER_D / 2.0) - P.BUMPER_X_LEFT, 2),
        "x_bumper_right_margin_over_5015_mm": round(P.BUMPER_X_RIGHT - (P.FLANGE_X1 + 15.0), 2),
        "gt2_teeth_bite_belt_A_mm3": round(clamp_A_bite, 2),
        "gt2_teeth_bite_belt_B_mm3": round(clamp_B_bite, 2),
    }
    return pairs_checked, collisions, clearances


def check_fastener_access(P, parts, hw):
    """Verify every one of the 17 toolhead screws has an unobstructed Ø5.8 mm screw-head/hex-key corridor."""
    p1 = parts["p1_unified_top_front_body"]
    p2 = parts["p2_merged_v6_4010_shroud"]
    p3 = parts["p3_uniflow_5015_hollow_duct"]
    d_tool = 5.8   # M3 SHCS head = 5.5 mm + 0.3 clearance

    # (name, access_corridor_solid, obstacles_present_at_assembly_step)
    all_parts = union([p1, p2, p3, hw["E3D_V6_hotend"], hw["Fan_4010"], hw["Blower_5015"], hw["M12_probe"]])
    step_belts = union([p1])   # belts clamped BEFORE P2/hotend installed
    step_v6 = union([p1, p2, hw["E3D_V6_hotend"], hw["Blower_5015"], hw["M12_probe"]])  # 4010 bolted after V6 clamp
    step_duct = union([p1, p2, p3, hw["E3D_V6_hotend"], hw["Fan_4010"], hw["Blower_5015"], hw["M12_probe"]])

    checks = []
    # 4x MGN12H top bolts (from +Z above saddle)
    for sx in (-1, 1):
        for sy in (-1, 1):
            checks.append((f"MGN12H_({sx:+d},{sy:+d})",
                           zcyl(sx * 10.0, sy * 10.0, P.SADDLE_Z1 + 0.2, 85.0, d_tool), all_parts))
    # 2x Belt clamp bolts (from -Y front, before P2 installed)
    for sx in (-1, 1):
        checks.append((f"BeltClamp_({sx:+d})",
                       ycyl(sx * P.CLAMP_SCREW_X, P.CLAMP_SCREW_Z, -85.0, P.SPINE_Y_FRONT + 1.1, d_tool), step_belts))
    # 2x V6 clamp bolts (from -Y front, before 4010 installed; wait: Z=+16.25 is right at 4010 top edge Z=+17)
    for sx in (-1, 1):
        checks.append((f"V6Clamp_({sx:+d})",
                       ycyl(sx * P.V6_BOLT_X, P.V6_BOLT_Z, -85.0, -48.1, d_tool), step_v6))
    # 4x 4010 fan bolts (from -Y front of 4010 fan)
    for sx in (-1, 1):
        for sz in (-1, 1):
            checks.append((f"Fan4010_({sx:+d},{sz:+d})",
                           ycyl(sx * 16.0, P.FAN4010_Z_CTR + sz * 16.0, -95.0, P.FAN4010_Y_FRONT - 10.2, d_tool), all_parts))
    # 2x 5015 blower bolts (from +X open right side)
    for idx, (ey, ez) in enumerate([P.BLOWER_EAR1, P.BLOWER_EAR2], 1):
        checks.append((f"Blower5015_ear{idx}",
                       xcyl(ey, ez, P.FLANGE_X1 + 15.2, 85.0, d_tool), all_parts))
    # 2x P3 duct bolts (from +X open right side, clearing P3 duct & 5015!)
    for idx, my in enumerate(P.DUCT_MOUNT_YS, 1):
        checks.append((f"DuctP3_bolt{idx}",
                       xcyl(my, P.DUCT_MOUNT_Z, P.FLANGE_X1 + 3.4, 85.0, d_tool), step_duct))
    # 1x M12 pinch bolt (from -X open left side!)
    checks.append(("M12_pinch_bolt",
                   xcyl(P.PROBE_PINCH_Y, P.PROBE_PINCH_Z, -85.0, P.PROBE_X - 4.5, d_tool), all_parts))

    blocked = []
    for name, cyl, obs in checks:
        vol = float((cyl ^ obs).volume())
        if vol > 0.2:
            blocked.append({"fastener": name, "obstruction_mm3": round(vol, 3)})
    return len(checks), blocked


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
    raise RuntimeError(f"No tangent between {c1} and {c2}")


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


# --------------------------------------------------------------------------- Full Gantry Simulation
def simulate_gantry(P: ToolheadParams, toolhead_parts, hw):
    X_IN, Y_IN = 440.0, 400.0
    X_OUT, Y_OUT = 480.0, 440.0
    X_YRAIL = 230.0
    Z_FRAME_TOP, Z_FRAME_BOT = -19.85, -39.85

    X_BEAM_LEN = 440.0
    X_RAIL_LEN = 400.0
    Y_RAIL_LEN = 350.0
    # Y-rail placed at [-156.0, +194.0] (+19 mm from Front Tower, +1 mm from Rear Tower),
    # with 4.5 mm sensorless +Y auto-squaring bumpers (strike face at Y=+190.5)!
    Y_RAIL_Y0, Y_RAIL_Y1 = -156.0, 194.0
    Y_BUMPER_STRIKE_Y = 190.5

    DY_BEAM_FROM_YCAR = 4.050
    XJOINT_INBOARD_X = X_YRAIL - 24.508    # 205.492 mm
    R_TOOTHED = 6.366
    R_F695_EFF = 7.190

    y_front_pulley = -Y_OUT / 2.0 + 38.0   # -182.0
    y_rear_single = Y_OUT / 2.0 - 1.0      # +219.0
    y_rear_motor = Y_OUT / 2.0 + 8.0       # +228.0
    y_rear_double = Y_OUT / 2.0 + 26.0     # +246.0
    x_motor = X_YRAIL - 20.0               # 210.0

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
    th_below_frame = toolhead_solid ^ box(-100, 100, -100, 100, -100, Z_FRAME_TOP + 0.5)
    th_below_bounds = to_trimesh(th_below_frame).bounds

    # Sensorless homing stops:
    #   -X home: P1 left bumper (X=-39.5) strikes XJoint_L_Top (-205.492) -> X_home_min = -165.99 mm
    #   +X home: P1 right bumper (X=+41.0) strikes XJoint_R_Top (+205.492) -> X_home_max = +164.49 mm
    #   Leave 1.0 mm soft-stop inside sensorless hard-stops for normal workspace sweep:
    x_home_min = -XJOINT_INBOARD_X - P.BUMPER_X_LEFT    # -165.992 mm
    x_home_max = XJOINT_INBOARD_X - P.BUMPER_X_RIGHT    # +164.492 mm
    x_min = max(-X_RAIL_LEN / 2.0 + P.CARRIAGE_X / 2.0, x_home_min + 1.0)
    x_max = min(X_RAIL_LEN / 2.0 - P.CARRIAGE_X / 2.0, x_home_max - 1.0)

    # +Y sensorless home: XJoint rear (Y_beam + 17.2) strikes Y_BUMPER_STRIKE_Y (+190.5) -> Y_beam_home = +173.3 mm
    #   Check Y MGN12H carriage rear at Y_beam_home: 173.3 - 4.05 + 22.7 = +191.95 mm <= +194.0 mm (+2.05 mm safely on rail!)
    y_beam_home_max = Y_BUMPER_STRIKE_Y - 17.2          # +173.30 mm
    y_car_rear_at_home = y_beam_home_max - DY_BEAM_FROM_YCAR + P.CARRIAGE_X / 2.0
    y_rail_margin_at_home = Y_RAIL_Y1 - y_car_rear_at_home   # +2.05 mm safely on rail!
    y_beam_max = y_beam_home_max - 0.5                  # +172.80 mm soft limit
    y_beam_min = max(Y_RAIL_Y0 + P.CARRIAGE_X / 2.0 + DY_BEAM_FROM_YCAR,
                     -Y_IN / 2.0 - th_below_bounds[0][1] + 1.5)

    x_travel = x_max - x_min
    y_travel = y_beam_max - y_beam_min

    def route_both_belts(X, Yb):
        yc = Yb + P.Y_BELT
        xL_clamp, xR_clamp = X - P.CLAMP_SCREW_X, X + P.CLAMP_SCREW_X
        c_L_tooth = (-X_YRAIL + 13.240, Yb - 26.940)
        c_L_f695  = (-X_YRAIL,          Yb - 13.700)
        c_R_tooth = (X_YRAIL - 13.240,  Yb - 26.940)
        c_R_f695  = (X_YRAIL,           Yb - 13.700)
        c_FL, c_FR = (-X_YRAIL, y_front_pulley), (X_YRAIL, y_front_pulley)
        c_RL_s, c_RL_d, c_RL_m = (-X_YRAIL, y_rear_single), (-X_YRAIL, y_rear_double), (-x_motor, y_rear_motor)
        c_RR_s, c_RR_d, c_RR_m = (X_YRAIL, y_rear_single), (X_YRAIL, y_rear_double), (x_motor, y_rear_motor)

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
        return route_belt(nodes_A), route_belt(nodes_B)

    xs = np.linspace(x_min, x_max, 5)
    ys = np.linspace(y_beam_min, y_beam_max, 5)
    poses, LA_list, LB_list = [], [], []
    max_clamp_angle_deg = 0.0
    static_env = union(list(frame_parts.values()))

    for X in xs:
        for Yb in ys:
            th_at_pose = toolhead_solid.translate([float(X), float(Yb), 0.0])
            xj_L = box(-X_YRAIL - 13.8, -XJOINT_INBOARD_X, Yb - 41.6, Yb + 17.2, -6.85, 26.85)
            xj_R = box(XJOINT_INBOARD_X, X_YRAIL + 13.8, Yb - 41.6, Yb + 17.2, -6.85, 26.85)

            col = []
            for name, env in [("frame_and_towers", static_env), ("XJoint_L", xj_L), ("XJoint_R", xj_R)]:
                v = float((th_at_pose ^ env).volume())
                if v > CONTACT_TOL:
                    col.append({"with": name, "overlap_mm3": round(v, 3)})

            (sA, _, LA), (sB, _, LB) = route_both_belts(X, Yb)
            LA_list.append(LA); LB_list.append(LB)
            for seg in (sA[0], sA[-1], sB[0], sB[-1]):
                d = seg[1] - seg[0]
                max_clamp_angle_deg = max(max_clamp_angle_deg, abs(math.degrees(math.atan2(abs(d[1]), abs(d[0])))))
            poses.append({
                "X": round(float(X), 2), "Y_beam": round(float(Yb), 2),
                "nozzle_Y": round(float(Yb + P.NOZZLE_Y), 2), "collisions": col,
            })

    def motor_half_len(X, Yb):
        (sA, aA, _), (sB, aB, _) = route_both_belts(X, Yb)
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
        "sensorless_homing": {
            "x_min_hard_stop_mm": round(float(x_home_min), 2),
            "x_max_hard_stop_mm": round(float(x_home_max), 2),
            "x_min_m12_safety_margin_mm": round(float((P.PROBE_X - P.PROBE_OUTER_D / 2.0) - P.BUMPER_X_LEFT), 2),
            "x_max_5015_safety_margin_mm": round(float(P.BUMPER_X_RIGHT - (P.FLANGE_X1 + 15.0)), 2),
            "y_max_hard_stop_beam_mm": round(float(y_beam_home_max), 2),
            "y_carriage_margin_on_350mm_rail_at_home_mm": round(float(y_rail_margin_at_home), 2),
        },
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


# --------------------------------------------------------------------------- Renders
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
        ("Isometric Rear-Left (Umbilical + Bumpers)", 22, 135, False),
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

        ax.set_xlim(-55, 60); ax.set_ylim(-85, 35); ax.set_zlim(-45, 50)
        ax.set_box_aspect([115, 120, 95])
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("X"); ax.set_ylabel("Y"); ax.set_zlabel("Z")
    plt.suptitle("ZeroG Mercury One.1 Toolhead Rev 2 (Sensorless Bumpers + Umbilical Ear + Verified Belt Plane Y=-20.89)",
                 fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_toolhead_views.png"), dpi=160)
    plt.close(fig)

    # 2. Belt Clamp & YZ Cross-Section Proof Render
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7), facecolor="white")
    t_p1 = to_trimesh(installed["p1_unified_top_front_body"])
    t_p1b = to_trimesh(installed["p1b_2screw_belt_clamp"])
    t_p2 = to_trimesh(installed["p2_merged_v6_4010_shroud"])
    for xcut, ax, title in [
        (P.CLAMP_SCREW_X, ax1, f"YZ Section at X = +{P.CLAMP_SCREW_X} mm (Unobstructed Belt Clamp Screw & Channels)"),
        (0.0,             ax2, "YZ Centerline Section at X = 0.0 mm (V6 Groove, P1b Reg Boss, Umbilical Ear)"),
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
        ax.set_xlim(-72, 28); ax.set_ylim(-40, 44)
        ax.grid(True, alpha=0.3)
        ax.set_xlabel("Y (mm, -Y = Front)"); ax.set_ylabel("Z (mm, 0 = Beam Bottom)")
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.legend(loc="lower left", fontsize=8, ncol=2)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_belt_clamp_section.png"), dpi=160)
    plt.close(fig)

    # 3. Print Orientation Plate Layout (all 6 custom parts)
    fig = plt.figure(figsize=(18, 5.5), facecolor="white")
    plate_items = [
        ("P1 Body (Upside-Down)", printed["p1_unified_top_front_body"], "#2563eb"),
        ("P1b Clamp (Flat)", printed["p1b_2screw_belt_clamp"], "#dc2626"),
        ("P2 Shroud (Face-Down)", printed["p2_merged_v6_4010_shroud"], "#059669"),
        ("P3 Duct (Inlet-Down)", printed["p3_uniflow_5015_hollow_duct"], "#f59e0b"),
        ("Y Bumper x2 (Flat)", printed["y_homing_bumper_x2"], "#ec4899"),
        ("5->3 mm Bushing", printed["idler_bushing_5to3_30mm_x8"], "#8b5cf6"),
    ]
    for idx, (title, M, col) in enumerate(plate_items, 1):
        ax = fig.add_subplot(1, 6, idx, projection="3d")
        _add_mesh(ax, M, col, 0.88)
        b = M.bounding_box()
        span = max(b[3] - b[0], b[4] - b[1], b[5] - b[2], 20.0) * 0.65
        cx, cy = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2
        ax.set_xlim(cx - span, cx + span)
        ax.set_ylim(cy - span, cy + span)
        ax.set_zlim(0, max(2 * span, b[5] + 2))
        ax.set_box_aspect([1, 1, 1])
        ax.view_init(elev=25, azim=-45)
        ax.set_title(title, fontsize=9.5, fontweight="bold")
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
    _add_mesh(ax1, box(-220, 220, -10, 10, 0, 20), "#64748b", 0.55)
    _add_mesh(ax1, box(-200, 200, -6, 6, 20, 28), "#334155", 0.80)
    _add_mesh(ax1, box(-236, -224, -156, 194, -19.85, -11.85), "#334155", 0.80)
    _add_mesh(ax1, box(224, 236, -156, 194, -19.85, -11.85), "#334155", 0.80)
    _add_mesh(ax1, installed["p1_unified_top_front_body"], "#2563eb", 0.90)
    _add_mesh(ax1, installed["p2_merged_v6_4010_shroud"], "#059669", 0.90)
    _add_mesh(ax1, installed["p3_uniflow_5015_hollow_duct"], "#f59e0b", 0.90)
    ax1.set_xlim(-260, 260); ax1.set_ylim(-240, 270); ax1.set_zlim(-60, 100)
    ax1.set_box_aspect([520, 510, 160])
    ax1.view_init(elev=28, azim=-50)
    ax1.set_title("HyperCube 300 V2 + ZeroG Mercury One.1 (3x MGN12H)", fontsize=12, fontweight="bold")
    ax1.set_xlabel("X (mm)"); ax1.set_ylabel("Y (mm)"); ax1.set_zlabel("Z (mm)")

    ax2 = fig.add_subplot(1, 2, 2)
    ax2.plot([-240, 240, 240, -240, -240], [-220, -220, 220, 220, -220], "k-", lw=2, label="Outer 2020 Frame (480x440)")
    ax2.plot([-220, 220, 220, -220, -220], [-200, -200, 200, 200, -200], "k--", lw=1, alpha=0.6, label="Inner Span (440x400)")
    xr = gantry_res["x_range_mm"]
    yr = gantry_res["nozzle_y_range_mm"]
    ax2.fill([xr[0], xr[1], xr[1], xr[0]], [yr[0], yr[0], yr[1], yr[1]],
             color="#10b981", alpha=0.20, edgecolor="#059669", lw=2,
             label=f"Nozzle Travel: {gantry_res['x_travel_mm']:.1f} x {gantry_res['y_travel_mm']:.1f} mm")
    bx0, bx1 = -150.0, 150.0
    by_mid = (yr[0] + yr[1]) / 2.0
    ax2.plot([bx0, bx1, bx1, bx0, bx0], [by_mid - 150, by_mid - 150, by_mid + 150, by_mid + 150, by_mid - 150],
             color="#2563eb", lw=2.2, ls="-.", label="300 x 300 mm Print Area")
    (sA, _, _), (sB, _, _) = route_both_belts(0.0, 15.0)
    for i, (p1_, p2_) in enumerate(sA):
        ax2.plot([p1_[0], p2_[0]], [p1_[1], p2_[1]], color="#ef4444", lw=2.0, label="Belt A (Lower Z=+5)" if i == 0 else None)
    for i, (p1_, p2_) in enumerate(sB):
        ax2.plot([p1_[0], p2_[0]], [p1_[1], p2_[1]], color="#f59e0b", lw=1.6, ls="--", label="Belt B (Upper Z=+15)" if i == 0 else None)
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
    fasteners_checked, blocked_fasteners = check_fastener_access(P, installed, hw)
    gantry_res, frame_parts, route_both_belts = simulate_gantry(P, installed, hw)

    report = {
        "architecture": "ZeroG Mercury One.1 (3x MGN12H) on HyperCube 300 V2 Frame (Rev 2 — Sensorless + M12)",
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
        "fastener_access_audit": {
            "fasteners_checked": fasteners_checked,
            "blocked_count": len(blocked_fasteners),
            "blocked": blocked_fasteners,
        },
        "gantry_simulation": gantry_res,
        "all_clear": (len(th_collisions) == 0 and len(blocked_fasteners) == 0
                      and gantry_res["poses_with_collisions"] == 0),
    }

    with open(os.path.join(SIM_DIR, "report.json"), "w") as f:
        json.dump(report, f, indent=2)

    render_all(P, installed, printed, hw, gantry_res, frame_parts, route_both_belts)

    print("\n=== REV 2 SIMULATION & AUDIT SUMMARY ===")
    print(f"Toolhead collisions : {len(th_collisions)} / {pairs_checked} pairs")
    for c in th_collisions:
        print("  COLLISION:", c)
    print(f"Fastener access     : {len(blocked_fasteners)} / {fasteners_checked} blocked")
    for b in blocked_fasteners:
        print("  BLOCKED:", b)
    print("Toolhead clearances :", json.dumps(clearances, indent=2))
    print("Sensorless homing   :", json.dumps(gantry_res["sensorless_homing"], indent=2))
    print(f"Gantry X travel     : {gantry_res['x_travel_mm']} mm  {gantry_res['x_range_mm']}")
    print(f"Gantry Y travel     : {gantry_res['y_travel_mm']} mm  (nozzle Y {gantry_res['nozzle_y_range_mm']})")
    print(f"Gantry collisions   : {gantry_res['poses_with_collisions']} / {gantry_res['poses_tested']} poses")
    print(f"Belt len variation  : {gantry_res['belt_length_variation_mm']} mm")
    print(f"Max clamp angle     : {gantry_res['max_clamp_entry_angle_deg']} deg")
    print(f"CoreXY per 10 mm    : {gantry_res['corexy_kinematics_per_10mm']}")
    print(f"ALL CLEAR           : {report['all_clear']}")


if __name__ == "__main__":
    main()
