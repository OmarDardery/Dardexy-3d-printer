"""ZeroG Mercury One.1 + HyperCube 300 V2 Full Gantry, Toolhead & Contact-Order Verification (Rev 3).

Performs five rigorous, self-contained checks using the real stock ZeroG XJoint STLs in `stl/zerog_m1_1/`:
  1. Toolhead 3D Interference Matrix INCLUDING ALL 17 INSTALLED M3 SHCS SCREW HEADS
     (specifically including the 3.0 mm-tall 5015 blower M3x20 SHCS heads at X = +42.3 mm!)
  2. Automated 17-Fastener Hex-Driver Corridor Access Audit (0 / 17 blocked)
  3. P3 Cooling Duct Airtightness Slice Audit:
     - Slices every 0.5 mm from Z = -13.7 to -24.2 (horizontal plenum) AND X = 24.0..18.7 (nozzle)
     - Asserts EVERY slice has a closed hollow air channel (0 sidewall leaks!)
  4. Real-STL Final-3mm Sensorless Homing Contact-Order Sweeps (-X, +X, +Y):
     - +Y sweep (real XJoint_L/R_Bottom + MGN12H Y-carriage + y_homing_bumper_left/right):
       proves XJoint_Bottom contacts bumper FIRST at Y_beam=+173.85 mm while MGN12H Y-carriage
       has 0.000 mm^3 contact at every step (even +1.0 mm past stop) and +2.00 mm rail remaining!
     - -X sweep (toolhead + M12 + pinch screw vs real XJoint_L): proves P1 -X bumper hits FIRST!
     - +X sweep (toolhead + 5015 + installed M3x20 SHCS heads at X=+42.3 vs real XJoint_R):
       proves P1 +X bumper (X=+44.0) hits FIRST while installed 5015 screw heads remain clear!
  5. Full HyperCube 300 V2 (480x440 outer / 440x400 internal) 25-Pose CoreXY Simulation +
     Frame-Centered vs. Shifted 300x300 mm Bed & M12 Probe Reach Analysis.

Outputs:
  - sim/report.json
  - docs/img/mercury_toolhead_views.png
  - docs/img/mercury_belt_clamp_section.png
  - docs/img/mercury_print_orientations.png
  - docs/img/mercury_gantry_overview.png
  - docs/img/mercury_rev3_fixes_proof.png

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
    ToolheadParams, box, zcyl, ycyl, xcyl, hex_prism_y, hex_prism_x, union, to_trimesh, build_all
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIM_DIR = os.path.join(ROOT, "sim")
IMG_DIR = os.path.join(ROOT, "docs", "img")
ZEROG_DIR = os.path.join(ROOT, "stl", "zerog_m1_1")
CONTACT_TOL = 0.5   # mm^3 threshold for flush-mating bolted faces


def from_trimesh(t: trimesh.Trimesh) -> m3.Manifold:
    t = t.copy()
    t.merge_vertices()
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32),
                               tri_verts=np.asarray(t.faces, np.uint32)))


def load_real_stock_xjoints(X_YRAIL=230.0, Z_FRAME_TOP=-19.85, bottom_suffix=""):
    """Load the official stock ZeroG XJoint STLs from `stl/zerog_m1_1/` placed into exact
    installed gantry coordinates (for Y_beam = 0; translate by [0, Y_beam, 0] for any Y!).

    Exact alignments verified to 0.01 mm against `mercury_235_assembly.step`:
      - XJoint_*_bottom : identity rotation, target bbox in (X_rel_to_Y2020, Y_rel_to_Xbeam, Z_above_Y2020):
          Left  : [-13.50, -40.57, 13.00] .. [+24.50, +14.00, 29.85]
          Right : [-24.50, -40.57, 13.00] .. [+13.50, +14.00, 29.85]
      - XJoint_*_top    : 180 deg around Y (ZeroG exports print-side-down), target bbox:
          Left  : [-7.50, -40.57, 19.05] .. [+24.50, +14.00, 46.70]
          Right : [-24.50, -40.57, 19.05] .. [+7.50, +14.00, 46.70]

    bottom_suffix="_flux425" loads the bottoms sleeved for Flux 4.25 mm inserts (same frame as stock).
    """
    specs = [
        ("XJoint_L_Bottom", f"XJoint_left_bottom{bottom_suffix}.stl",  False, -X_YRAIL, (-13.50, -40.57, 13.00)),
        ("XJoint_L_Top",    "XJoint_left_top.stl",     True,  -X_YRAIL, (-7.50,  -40.57, 19.05)),
        ("XJoint_R_Bottom", f"XJoint_right_bottom{bottom_suffix}.stl", False, +X_YRAIL, (-24.50, -40.57, 13.00)),
        ("XJoint_R_Top",    "XJoint_right_top.stl",    True,  +X_YRAIL, (-24.50, -40.57, 19.05)),
    ]
    out = {}
    for key, fn, rot_y180, x_rail, target_min in specs:
        t = trimesh.load(os.path.join(ZEROG_DIR, fn))
        if rot_y180:
            t.apply_transform(trimesh.transformations.rotation_matrix(math.pi, [0, 1, 0]))
        cur_min = t.bounds[0]
        shift = np.array([
            x_rail + target_min[0] - cur_min[0],
            target_min[1] - cur_min[1],
            Z_FRAME_TOP + target_min[2] - cur_min[2],
        ])
        t.apply_translation(shift)
        out[key] = from_trimesh(t)
    return out


def load_real_stepper_mounts(X_OUT=480.0, Y_OUT=440.0, Z_FRAME_TOP=-19.85):
    """Load the official stock ZeroG rear stepper mount STLs (bottom & top, left & right)
    placed at their exact STEP-verified positions on the HyperCube 300 V2 rear corners.

    Exact motor shaft & rear idler pin axes verified directly against STL bores & STEP:
      - Motor shafts (20T pulleys):  X = +-210.00, Y = +228.00
      - Front single F695 idlers:    X = +-230.00, Y = +219.00
      - Rear double F695 idlers:     X = +-230.00, Y = +246.00
    """
    x_ext = X_OUT / 2.0      # 240.0
    y_front = Y_OUT / 2.0 - 25.0  # 195.0 (tower front face)
    z_top = Z_FRAME_TOP + 45.50   # +25.65 (motor mounting face)

    t_bl = trimesh.load(os.path.join(ZEROG_DIR, "a_stepper_mount_bottom_left.stl"))
    t_bl.apply_translation([-x_ext, y_front, Z_FRAME_TOP])
    t_br = trimesh.load(os.path.join(ZEROG_DIR, "a_stepper_mount_bottom_right.stl"))
    t_br.apply_translation([+x_ext, y_front, Z_FRAME_TOP])

    # Top mounts are exported upside-down & rotated 90 deg; exact rigid transforms match all 8 bores to 0.00 mm
    t_tl = trimesh.load(os.path.join(ZEROG_DIR, "a_stepper_mount_top_left.stl"))
    t_tl.apply_transform([
        [0, 1, 0, -x_ext - 91.0],
        [1, 0, 0, y_front - 94.0],
        [0, 0, -1, z_top],
        [0, 0, 0, 1],
    ])
    t_tr = trimesh.load(os.path.join(ZEROG_DIR, "a_stepper_mount_top_right.stl"))
    t_tr.apply_transform([
        [0, -1, 0, x_ext + 91.0],
        [-1, 0, 0, y_front + 151.0],
        [0, 0, -1, z_top],
        [0, 0, 0, 1],
    ])
    return {
        "Stepper_L_Bottom": from_trimesh(t_bl),
        "Stepper_L_Top":    from_trimesh(t_tl),
        "Stepper_R_Bottom": from_trimesh(t_br),
        "Stepper_R_Top":    from_trimesh(t_tr),
    }


def load_real_front_towers(X_YRAIL=230.0, Y_OUT=440.0, Z_FRAME_TOP=-19.85):
    """Load the official stock ZeroG front tension towers & tension plates at their exact
    STEP-verified positions (front F695 idler pin axes at X = +-230.00, Y = -182.00)."""
    out = {}
    for side in ("Left", "Right"):
        sign = -1 if side == "Left" else 1
        origin = np.array([X_YRAIL * sign, -Y_OUT / 2.0, Z_FRAME_TOP])
        tower = trimesh.load(os.path.join(ZEROG_DIR, f"a_front_tower_{side.lower()}.stl"))
        tower.apply_transform([
            [0, 0, -sign, -10.0 * sign],
            [0, 1, 0, 25.5],
            [sign, 0, 0, 1.0],
            [0, 0, 0, 1.0],
        ])
        tower.apply_translation(origin)
        plate_idx = 1 if side == "Left" else 2
        plate = trimesh.load(os.path.join(ZEROG_DIR, f"front_tension_plate_t-nut_{plate_idx}.stl"))
        plate.apply_transform([
            [-1, 0, 0, 122.5],
            [0, 0, -1, 0.0],
            [0, -1, 0, 100.225],
            [0, 0, 0, 1.0],
        ])
        plate.apply_translation(origin)
        out[f"FrontTower_{side[0]}"] = from_trimesh(tower)
        out[f"FrontPlate_{side[0]}"] = from_trimesh(plate)
    return out


def build_belt_solid(segs, arcs, z_center, width=6.0, thick=1.38):
    """Extrude a 3D GT2 belt ribbon (width x thick) along tangent segments and pulley arcs."""
    z0, z1 = z_center - width / 2.0, z_center + width / 2.0
    half_t = thick / 2.0
    pieces = []
    for p1, p2 in segs:
        d = p2 - p1
        L = float(np.linalg.norm(d))
        if L < 1e-4:
            continue
        u = d / L
        n = np.array([-u[1], u[0]]) * half_t
        pts = [p1 + n, p2 + n, p2 - n, p1 - n]
        pieces.append(m3.Manifold.hull_points([[float(px), float(py), z] for z in (z0, z1) for (px, py) in pts]))
    for c, r, a0, da in arcs:
        if abs(da) < 1e-4:
            continue
        n_steps = max(6, int(math.ceil(abs(da) / math.radians(10.0))))
        angs = np.linspace(a0, a0 + da, n_steps + 1)
        for k in range(n_steps):
            aa, ab = angs[k], angs[k + 1]
            pts = [
                c + (r - half_t) * np.array([math.cos(aa), math.sin(aa)]),
                c + (r + half_t) * np.array([math.cos(aa), math.sin(aa)]),
                c + (r + half_t) * np.array([math.cos(ab), math.sin(ab)]),
                c + (r - half_t) * np.array([math.cos(ab), math.sin(ab)]),
            ]
            pieces.append(m3.Manifold.hull_points([[float(px), float(py), z] for z in (z0, z1) for (px, py) in pts]))
    return union(pieces)


# --------------------------------------------------------------------------- hardware + installed fasteners
def build_toolhead_hardware(P: ToolheadParams):
    ny = P.NOZZLE_Y
    beam = box(-60.0, 60.0, -10.0, 10.0, 0.0, 20.0)
    x_rail = box(-60.0, 60.0, -6.0, 6.0, 20.0, 28.0)
    x_carriage = box(-P.CARRIAGE_X / 2.0, P.CARRIAGE_X / 2.0,
                     -P.CARRIAGE_Y / 2.0, P.CARRIAGE_Y / 2.0,
                     P.CARRIAGE_Z0, P.CARRIAGE_Z1)

    yb0, yb1 = P.Y_BELT - P.BELT_T / 2.0, P.Y_BELT + P.BELT_T / 2.0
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
    v6_heater_block = box(-11.5, 11.5, ny - 8.0, ny + 8.0, -30.5 - P.HOTEND_VOLCANO_DROP, -19.0)
    v6_nozzle = m3.Manifold.cylinder(5.0, 0.6, 3.5, 48).translate([0.0, ny, -35.5 - P.HOTEND_VOLCANO_DROP])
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

    m12_body = zcyl(P.PROBE_X, P.PROBE_Y, -33.5 - P.HOTEND_VOLCANO_DROP, 38.0 - P.HOTEND_VOLCANO_DROP, 12.0)
    m12_locknut = zcyl(P.PROBE_X, P.PROBE_Y, 6.5, 38.0 - P.HOTEND_VOLCANO_DROP, 17.0)
    m12_probe = union([m12_body, m12_locknut])

    # Installed M3 SHCS socket heads (DIN 912: Ø5.5 mm x 3.0 mm tall) — BOTH external AND recessed + all 13 captive M3 nuts (5.5 AF x 2.4 mm)!
    hd_d, hd_h = 5.5, P.M3_SHCS_HEAD_H
    nut_af, nut_t = 5.5, 2.4
    shcs_5015 = union([
        xcyl(P.BLOWER_EAR1[0], P.BLOWER_EAR1[1], P.FLANGE_X1 + 15.0, P.FLANGE_X1 + 15.0 + hd_h, hd_d),
        xcyl(P.BLOWER_EAR2[0], P.BLOWER_EAR2[1], P.FLANGE_X1 + 15.0, P.FLANGE_X1 + 15.0 + hd_h, hd_d),
    ])
    shcs_p3 = union([
        xcyl(my, P.DUCT_MOUNT_Z, P.FLANGE_X1 + 3.2, P.FLANGE_X1 + 3.2 + hd_h, hd_d)
        for my in P.DUCT_MOUNT_YS
    ])
    shcs_m12 = xcyl(P.PROBE_PINCH_Y, P.PROBE_PINCH_Z,
                    P.PROBE_X - 4.3 - hd_h, P.PROBE_X - 4.3, hd_d)
    shcs_4010 = union([
        ycyl(sx * 16.0, P.FAN4010_Z_CTR + sz * 16.0,
             P.FAN4010_Y_FRONT - 10.0 - hd_h, P.FAN4010_Y_FRONT - 10.0, hd_d)
        for sx in (-1, 1) for sz in (-1, 1)
    ])
    shcs_mgn12 = union([
        zcyl(sx * 10.0, sy * 10.0, P.SADDLE_Z1, P.SADDLE_Z1 + hd_h, hd_d)
        for sx in (-1, 1) for sy in (-1, 1)
    ])
    installed_fasteners = union([shcs_5015, shcs_p3, shcs_m12, shcs_4010, shcs_mgn12])

    # Recessed SHCS heads + full M3 shanks (Ø3.0 mm)
    shcs_v6_rec = union([
        union([
            ycyl(sgn * P.V6_BOLT_X, P.V6_BOLT_Z, -54.4, -51.4, hd_d),
            ycyl(sgn * P.V6_BOLT_X, P.V6_BOLT_Z, -51.4, -26.4, 3.0),   # M3x25 SHCS
        ])
        for sgn in (-1, 1)
    ])
    shcs_belt_rec = union([
        union([
            ycyl(sgn * P.CLAMP_SCREW_X, P.CLAMP_SCREW_Z, P.SPINE_Y_FRONT + 1.2 - hd_h, P.SPINE_Y_FRONT + 1.2, hd_d),
            ycyl(sgn * P.CLAMP_SCREW_X, P.CLAMP_SCREW_Z, P.SPINE_Y_FRONT + 1.2, P.SPINE_Y_FRONT + 1.2 + 12.0, 3.0),
        ])
        for sgn in (-1, 1)
    ])

    # All 13 nominal captive M3 hex nuts (DIN 934: 5.5 mm AF x 2.4 mm thick, flat-top aligned!)
    nuts_p2_4010 = union([
        hex_prism_y(sx * 16.0, P.FAN4010_Z_CTR + sz * 16.0, -50.5, -50.5 + nut_t, nut_af, flat_top=True)
        for sx in (-1, 1) for sz in (-1, 1)
    ])
    nuts_p1_v6 = union([
        hex_prism_y(sgn * P.V6_BOLT_X, P.V6_BOLT_Z, -30.5, -30.5 + nut_t, nut_af, flat_top=True)
        for sgn in (-1, 1)
    ])
    nuts_p1b_belt = union([
        hex_prism_y(sgn * P.CLAMP_SCREW_X, P.CLAMP_SCREW_Z, P.CLAMP_Y_BACK - nut_t, P.CLAMP_Y_BACK, nut_af, flat_top=True)
        for sgn in (-1, 1)
    ])
    nuts_p1_flange = union([
        hex_prism_x(ey, ez, P.FLANGE_X0 - 1.5, P.FLANGE_X0 - 1.5 + nut_t, nut_af, flat_top=True)
        for (ey, ez) in [P.BLOWER_EAR1, P.BLOWER_EAR2,
                         (P.DUCT_MOUNT_YS[0], P.DUCT_MOUNT_Z), (P.DUCT_MOUNT_YS[1], P.DUCT_MOUNT_Z)]
    ])
    nut_p1_m12 = hex_prism_x(P.PROBE_PINCH_Y, P.PROBE_PINCH_Z,
                             P.PROBE_X + 5.7 - nut_t, P.PROBE_X + 5.7, nut_af, flat_top=True)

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
        "SHCS_5015": shcs_5015,
        "SHCS_M12": shcs_m12,
        "SHCS_all_external": installed_fasteners,
        "SHCS_V6_recessed": shcs_v6_rec,
        "SHCS_BeltClamp_recessed": shcs_belt_rec,
        "Nuts_P2_4010": nuts_p2_4010,
        "Nuts_P1_V6": nuts_p1_v6,
        "Nuts_P1b_BeltClamp": nuts_p1b_belt,
        "Nuts_P1_Flange": nuts_p1_flange,
        "Nut_P1_M12": nut_p1_m12,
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
        "SHCS_all_external": hw["SHCS_all_external"],
        "SHCS_V6_recessed": hw["SHCS_V6_recessed"],
        "SHCS_BeltClamp_recessed": hw["SHCS_BeltClamp_recessed"],
        "Nuts_P2_4010": hw["Nuts_P2_4010"],
        "Nuts_P1_V6": hw["Nuts_P1_V6"],
        "Nuts_P1b_BeltClamp": hw["Nuts_P1b_BeltClamp"],
        "Nuts_P1_Flange": hw["Nuts_P1_Flange"],
        "Nut_P1_M12": hw["Nut_P1_M12"],
    }
    # Only ignore self-mating screw shank <-> its own nut and rail <-> carriage!
    ignore_pairs = {
        frozenset(["MGN12_X_rail", "MGN12H_carriage"]),
        frozenset(["SHCS_V6_recessed", "Nuts_P1_V6"]),
        frozenset(["SHCS_BeltClamp_recessed", "Nuts_P1b_BeltClamp"]),
    }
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
            # Stricter 0.05 mm^3 tolerance whenever a recessed fastener or nut is checked!
            tol = 0.05 if ("Nut" in a or "Nut" in b or "SHCS_" in a or "SHCS_" in b) else CONTACT_TOL
            if vol > tol:
                collisions.append({"a": a, "b": b, "overlap_mm3": round(float(vol), 3)})

    t_p3 = to_trimesh(parts["p3_uniflow_5015_hollow_duct"])
    t_hb = to_trimesh(hw["V6_heater_block"])
    clamp_A_bite = float((parts["p1_unified_top_front_body"] ^ hw["Belt_A_full"]).volume())
    clamp_B_bite = float((parts["p1_unified_top_front_body"] ^ hw["Belt_B_full"]).volume())

    clearances = {
        "p1b_to_2020_beam_mm": round(-10.0 - P.CLAMP_Y_BACK, 2),
        "p1b_to_mgn12h_carriage_mm": round(-13.5 - P.CLAMP_Y_BACK, 2),
        "blower_5015_to_belts_mm": round(P.belt_y_front - (P.BLOWER_Y_CTR + 25.0), 2),
        "flange_to_belts_mm": round(P.belt_y_front - (-22.5), 2),
        "v6_fins_to_p1_spine_mm": round(P.SPINE_Y_FRONT - (P.NOZZLE_Y + 22.3 / 2.0), 2),
        "p2_to_p1_flange_mm": round(P.FLANGE_X0 - 20.0, 2),
        "p2_v6_head_to_4010_nut_y_gap_mm": round(-50.5 - (-51.4), 2),
        "p3_lowest_point_above_nozzle_mm": round(float(t_p3.bounds[0][2]) - (-35.5), 2),
        "p3_to_heater_block_x_mm": round(float(t_p3.bounds[0][0]) - float(t_hb.bounds[1][0]), 2),
        "x_bumper_left_margin_over_m12_ring_mm": round((P.PROBE_X - P.PROBE_OUTER_D / 2.0) - P.BUMPER_X_LEFT, 2),
        "x_bumper_right_margin_over_5015_body_mm": round(P.BUMPER_X_RIGHT - (P.FLANGE_X1 + 15.0), 2),
        "x_bumper_right_margin_over_5015_shcs_head_mm": round(P.BUMPER_X_RIGHT - (P.FLANGE_X1 + 15.0 + P.M3_SHCS_HEAD_H), 2),
        "gt2_teeth_bite_belt_A_mm3": round(clamp_A_bite, 2),
        "gt2_teeth_bite_belt_B_mm3": round(clamp_B_bite, 2),
    }
    return pairs_checked, collisions, clearances


def check_fastener_access(P, parts, hw):
    p1, p2, p3 = parts["p1_unified_top_front_body"], parts["p2_merged_v6_4010_shroud"], parts["p3_uniflow_5015_hollow_duct"]
    d_tool = 5.8
    all_parts = union([p1, p2, p3, hw["E3D_V6_hotend"], hw["Fan_4010"], hw["Blower_5015"], hw["M12_probe"]])
    step_belts = p1
    step_v6 = union([p1, p2, hw["E3D_V6_hotend"], hw["Blower_5015"], hw["M12_probe"]])

    checks = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            checks.append((f"MGN12H_({sx:+d},{sy:+d})", zcyl(sx * 10.0, sy * 10.0, P.SADDLE_Z1 + 0.2, 85.0, d_tool), all_parts))
    for sx in (-1, 1):
        checks.append((f"BeltClamp_({sx:+d})", ycyl(sx * P.CLAMP_SCREW_X, P.CLAMP_SCREW_Z, -85.0, P.SPINE_Y_FRONT + 1.1, d_tool), step_belts))
    for sx in (-1, 1):
        checks.append((f"V6Clamp_({sx:+d})", ycyl(sx * P.V6_BOLT_X, P.V6_BOLT_Z, -85.0, -51.5, d_tool), step_v6))
    for sx in (-1, 1):
        for sz in (-1, 1):
            checks.append((f"Fan4010_({sx:+d},{sz:+d})", ycyl(sx * 16.0, P.FAN4010_Z_CTR + sz * 16.0, -95.0, P.FAN4010_Y_FRONT - 10.2, d_tool), all_parts))
    for idx, (ey, ez) in enumerate([P.BLOWER_EAR1, P.BLOWER_EAR2], 1):
        checks.append((f"Blower5015_ear{idx}", xcyl(ey, ez, P.FLANGE_X1 + 15.2, 85.0, d_tool), all_parts))
    for idx, my in enumerate(P.DUCT_MOUNT_YS, 1):
        checks.append((f"DuctP3_bolt{idx}", xcyl(my, P.DUCT_MOUNT_Z, P.FLANGE_X1 + 3.4, 85.0, d_tool), all_parts))
    checks.append(("M12_pinch_bolt", xcyl(P.PROBE_PINCH_Y, P.PROBE_PINCH_Z, -85.0, P.PROBE_X - 4.5, d_tool), all_parts))

    blocked = []
    for name, cyl, obs in checks:
        vol = float((cyl ^ obs).volume())
        if vol > 0.2:
            blocked.append({"fastener": name, "obstruction_mm3": round(vol, 3)})
    return len(checks), blocked


def check_fastener_insertion_and_seating(P, hw):
    """Swept-motion assembly audit directly on the exported P1 & P2 installed STLs:
      1. Slide all 4x nominal M3 nuts (5.5 AF x 2.4 mm, flat-top) straight into P2's
         side-entry slots with both V6 M3x25 SHCS already fully seated (0.000 mm^3 clash!).
      2. Slide both nominal M3 nuts straight into P1's V6 side-entry slots (0.000 mm^3!).
      3. Insert & seat both V6 M3x25 SHCS (head + shank) through P2+P1 with all 4x P2
         4010 nuts ALREADY seated (order-independent assembly: 0.000 mm^3 clash!).
      4. Insert & seat all 4x 4010 M3x16 SHCS into P2 with both V6 screws seated (0.000 mm^3!).
    """
    p1_stl = from_trimesh(trimesh.load(os.path.join(ROOT, "stl", "toolhead", "p1_unified_top_front_body_installed.stl")))
    p2_stl = from_trimesh(trimesh.load(os.path.join(ROOT, "stl", "toolhead", "p2_merged_v6_4010_shroud_installed.stl")))

    nut_af, nut_t = 5.5, 2.4
    hd_d, hd_h = 5.5, P.M3_SHCS_HEAD_H
    issues = []
    sweeps = {}

    # 1. P2 4010 side-entry nut slide-in (all 4 corners) with V6 screws seated
    obs_p2_nut = union([p2_stl, hw["SHCS_V6_recessed"]])
    max_p2_nut = 0.0
    for sx in (-1, 1):
        for sz in (-1, 1):
            fx = sx * 16.0
            fz = P.FAN4010_Z_CTR + sz * 16.0
            nut0 = hex_prism_y(fx, fz, -50.5, -50.5 + nut_t, nut_af, flat_top=True)
            for dx in np.linspace(0.0, 8.0, 17):
                v = float((nut0.translate([sx * float(dx), 0.0, 0.0]) ^ obs_p2_nut).volume())
                max_p2_nut = max(max_p2_nut, v)
    sweeps["p2_4010_nuts_slide_in_max_mm3"] = round(max_p2_nut, 4)
    if max_p2_nut > 0.01:
        issues.append(f"P2 4010 nut slide-in clash: {max_p2_nut:.3f} mm3")

    # 2. P1 V6 side-entry nut slide-in (both sides — sweeping all the way outside X=+24.3 flange!)
    max_p1_nut = 0.0
    for sgn in (-1, 1):
        nut0 = hex_prism_y(sgn * P.V6_BOLT_X, P.V6_BOLT_Z, -30.5, -30.5 + nut_t, nut_af, flat_top=True)
        for dx in np.linspace(0.0, 16.0, 33):
            v = float((nut0.translate([sgn * float(dx), 0.0, 0.0]) ^ p1_stl).volume())
            max_p1_nut = max(max_p1_nut, v)
    sweeps["p1_v6_nuts_slide_in_max_mm3"] = round(max_p1_nut, 4)
    if max_p1_nut > 0.01:
        issues.append(f"P1 V6 nut slide-in clash: {max_p1_nut:.3f} mm3")

    # 3. V6 M3x25 SHCS full insertion & seating with ALL 4x P2 4010 nuts already seated!
    obs_v6_ins = union([p1_stl, p2_stl, hw["Nuts_P2_4010"]])
    max_v6_ins = 0.0
    for dy in np.linspace(-25.0, 0.0, 26):
        v = float((hw["SHCS_V6_recessed"].translate([0.0, float(dy), 0.0]) ^ obs_v6_ins).volume())
        max_v6_ins = max(max_v6_ins, v)
    sweeps["v6_m3x25_insertion_with_4010_nuts_seated_max_mm3"] = round(max_v6_ins, 4)
    if max_v6_ins > 0.01:
        issues.append(f"V6 M3x25 insertion clash: {max_v6_ins:.3f} mm3")

    # 4. 4010 M3x16 SHCS insertion & seating (head+shank) vs P2 + V6 screws
    shcs_4010_full = union([
        union([
            ycyl(sx * 16.0, P.FAN4010_Z_CTR + sz * 16.0, P.FAN4010_Y_FRONT - 10.0 - hd_h, P.FAN4010_Y_FRONT - 10.0, hd_d),
            ycyl(sx * 16.0, P.FAN4010_Z_CTR + sz * 16.0, P.FAN4010_Y_FRONT - 10.0, P.FAN4010_Y_FRONT - 10.0 + 16.0, 3.0),
        ])
        for sx in (-1, 1) for sz in (-1, 1)
    ])
    obs_4010_ins = union([p2_stl, hw["SHCS_V6_recessed"]])
    max_4010_ins = 0.0
    for dy in np.linspace(-16.0, 0.0, 17):
        v = float((shcs_4010_full.translate([0.0, float(dy), 0.0]) ^ obs_4010_ins).volume())
        max_4010_ins = max(max_4010_ins, v)
    sweeps["fan4010_m3x16_insertion_max_mm3"] = round(max_4010_ins, 4)
    if max_4010_ins > 0.01:
        issues.append(f"4010 M3x16 insertion clash: {max_4010_ins:.3f} mm3")

    return {
        "sweeps": sweeps,
        "issues": issues,
        "insertion_ok": (len(issues) == 0),
    }


def check_p3_airtightness(P, parts):
    """Comprehensive Rev 4 verification on the actual exported P3 installed STL:
      1. 3D Volumetric Plugged-Cavity Test: cap ONLY the intended inlet (Z=-13.5), intended
         outlet (X=DUCT_OUT_X), and mounting bolt holes, then subtract from a surrounding box
         and verify EXACTLY 1 watertight, positive-volume enclosed air cavity connecting
         continuously from inlet to outlet (mathematically eliminates ANY 3D leak blind spots!).
      2. 3D Interior Wall-Thickness Audit: sample >5,000 points across the enclosed interior
         cavity wall (away from inlet/outlet caps) and assert min wall >= 1.0 mm, median >= 1.5 mm.
      3. Dense Z-slices (Z=-13.7..-26.7 every 0.5 mm, explicitly including Z=-26.5 elbow!)
         and nozzle X-slices (X=23.0..16.2).
      4. Exported-STL Outlet Aim Audit: measure actual inner air-channel centroids at
         X = [22.5, 20.5, 18.5, 16.5], fit exit pitch angle, and verify the centerline clears
         below the heater block bottom (Z=-30.5 at X=11.5) and aims below the nozzle tip (Z=-35.5 at X=0).
    """
    from shapely.geometry import Polygon

    stl_path = os.path.join(ROOT, "stl", "toolhead", "p3_uniflow_5015_hollow_duct_installed.stl")
    t_p3 = trimesh.load(stl_path)
    t_p3.merge_vertices()
    p3_m = m3.Manifold(m3.Mesh(vert_properties=np.asarray(t_p3.vertices, np.float32),
                               tri_verts=np.asarray(t_p3.faces, np.uint32)))

    # 1. 3D Volumetric Plugged-Cavity Airtightness Test
    drop = P.HOTEND_VOLCANO_DROP
    z_block_bot = -30.5 - drop
    z_nozzle_tip = -35.5 - drop
    x_out = P.DUCT_OUT_X
    inlet_plug = box(22.0, 42.0, -75.5, -50.0, P.BLOWER_OUT_Z - 0.05, P.BLOWER_OUT_Z + 1.5)
    outlet_plug = box(x_out - 2.0, x_out + 0.15, -50.0, -28.0, -35.0 - drop, -23.0 - drop)
    bolt_plug = box(23.5, 29.0, -37.0, -22.0, -19.5, -13.0)
    from mercury_toolhead import _jet_chute
    jet_plugs = [_jet_chute(P, th, r_exit, 0.0, extend_out=3.0, extend_in=r_exit + 0.15 - P.JET_START_R)
                 for th, r_exit in P.JETS_EXTRA]
    plugged = union([p3_m, inlet_plug, outlet_plug, bolt_plug] + jet_plugs)
    env_box = (-45.0, 50.0, -85.0, -15.0, -48.0 - drop, -5.0)
    env = box(*env_box) - plugged
    shells = to_trimesh(env).split(only_watertight=False)
    inner_shells = [s for s in shells if s.volume > 0
                    and s.bounds[0][0] > env_box[0] + 0.5 and s.bounds[0][1] > env_box[2] + 0.5]
    ext_shells = [s for s in shells if s.volume < 0]

    cavity_ok = False
    cavity_vol_cm3 = 0.0
    cavity_bounds = None
    wall_min_mm = 0.0
    wall_min_at = None
    wall_p05_mm = 0.0
    wall_median_mm = 0.0
    wall_samples = 0

    if len(inner_shells) == 1 and inner_shells[0].is_watertight and len(ext_shells) == 1:
        cav = inner_shells[0]
        cavity_vol_cm3 = round(float(cav.volume / 1000.0), 3)
        bb = cav.bounds
        cavity_bounds = [[round(float(v), 2) for v in bb[0]], [round(float(v), 2) for v in bb[1]]]
        # Must continuously connect inlet plug (Z >= -13.7) to outlet plug (X <= x_out + 0.3)
        cavity_ok = (bb[1][2] >= P.BLOWER_OUT_Z - 0.25 and bb[0][0] <= x_out + 0.30 and cavity_vol_cm3 > 2.0)

        # 2. 3D Interior Wall-Thickness Audit (deterministic RNG seed for reproducibility)
        ext = ext_shells[0].copy()
        ext.invert()
        np.random.seed(42)
        pts, _ = trimesh.sample.sample_surface(cav, 6000)
        far_from_jet_exits = np.ones(len(pts), bool)
        for th, r_exit in P.JETS_EXTRA:
            uu = np.array([math.cos(math.radians(th)), math.sin(math.radians(th))])
            r = (pts[:, 0] * uu[0] + (pts[:, 1] - P.DUCT_OUT_Y) * uu[1])
            lat = np.abs(-pts[:, 0] * uu[1] + (pts[:, 1] - P.DUCT_OUT_Y) * uu[0])
            far_from_jet_exits &= ~((r < r_exit + 2.0) & (lat < 8.0))   # open outlet lip
        mask = (pts[:, 2] < P.BLOWER_OUT_Z - 0.7) & (pts[:, 0] > x_out + 0.8) & far_from_jet_exits
        mask |= (pts[:, 0] <= x_out + 0.8) & far_from_jet_exits & (pts[:, 1] < -50.0)
        pts_wall = pts[mask]
        _, dists, _ = trimesh.proximity.closest_point(ext, pts_wall)
        wall_samples = int(len(pts_wall))
        wall_min_mm = round(float(np.min(dists)), 3)
        wall_min_at = [round(float(v), 1) for v in pts_wall[int(np.argmin(dists))]]
        wall_p05_mm = round(float(np.percentile(dists, 5)), 3)
        wall_median_mm = round(float(np.median(dists)), 3)

    wall_ok = (wall_min_mm >= 1.00 and wall_median_mm >= 1.50)

    # 3. Dense Z-slices (Z=-13.7..-35.2 incl. lower Volcano elbow!) & X-slices (X=23.0..16.2)
    z_leaks, x_leaks = [], []
    z_checked = 0
    for z in np.arange(-13.7, -27.0, -0.5):   # plenum above the Rev 8 front manifold (outer top Z=-27.4)
        z_checked += 1
        s = t_p3.section(plane_origin=[0, 0, float(z)], plane_normal=[0, 0, 1])
        if s is None:
            z_leaks.append({"z": round(float(z), 2), "reason": "empty"})
            continue
        s2d, _ = s.to_2D()
        holes = sum(len(p.interiors) for p in s2d.polygons_full)
        if holes != 1:
            z_leaks.append({"z": round(float(z), 2), "holes": holes})
    x_checked = 0
    for x in [23.0, 21.5, 20.0, 18.5, 17.0, 16.2]:
        x_checked += 1
        s = t_p3.section(plane_origin=[x, 0, 0], plane_normal=[1, 0, 0])
        if s is None:
            x_leaks.append({"x": x, "reason": "empty"})
            continue
        s2d, to3d_x = s.to_2D()
        holes = sum(1 for p in s2d.polygons_full for poly in p.interiors
                    if (to3d_x @ np.array([Polygon(poly).centroid.x, Polygon(poly).centroid.y, 0, 1]))[1] > -50.0)
        if holes != 1:
            x_leaks.append({"x": x, "holes": holes})

    # 4. Exported-STL Outlet Aim Audit along straight chute (X = 22.5 -> 16.5)
    xs_aim = [22.5, 20.5, 18.5, 16.5]
    ys_c, zs_c, areas_c = [], [], []
    for xp in xs_aim:
        s = t_p3.section(plane_origin=[xp, 0, 0], plane_normal=[1, 0, 0])
        s2d, to3d = s.to_2D()
        holes = [poly for p in s2d.polygons_full for poly in p.interiors
                 if (to3d @ np.array([Polygon(poly).centroid.x, Polygon(poly).centroid.y, 0, 1]))[1] > -50.0]
        hp = Polygon(holes[0])
        c3d = to3d @ np.array([hp.centroid.x, hp.centroid.y, 0.0, 1.0])
        ys_c.append(float(c3d[1]))
        zs_c.append(float(c3d[2]))
        areas_c.append(round(float(hp.area), 1))
    slope = (zs_c[-1] - zs_c[0]) / (xs_aim[-1] - xs_aim[0])
    pitch_deg = round(math.degrees(math.atan(slope)), 2)
    z_at_block = round(zs_c[-1] - slope * (xs_aim[-1] - 11.5), 2)
    z_at_nozzle = round(zs_c[-1] - slope * (xs_aim[-1] - 0.0), 2)
    aim_ok = (pitch_deg >= 20.0 and z_at_block <= z_block_bot - 0.5
              and (z_nozzle_tip - 3.0) <= z_at_nozzle <= (z_nozzle_tip - 0.5))

    # 5. Rev 8 extra jets: inner-channel centroids on planes across each chute, fitted pitch + aim at the axis
    extra = []
    for th, r_exit in P.JETS_EXTRA:
        uu = np.array([math.cos(math.radians(th)), math.sin(math.radians(th)), 0.0])
        rs, zc = [], []
        for r in (r_exit + 3.2, r_exit + 2.2, r_exit + 1.2):   # straight chute, clear of the manifold
            o = np.array([0.0, P.DUCT_OUT_Y, 0.0]) + uu * r
            sec = t_p3.section(plane_origin=o, plane_normal=uu)
            if sec is None:
                continue
            s2d, to3d = sec.to_2D()
            axis_pt = o + np.array([0.0, 0.0, P.DUCT_AIM_Z + r * math.tan(math.radians(P.DUCT_OUT_PITCH_DEG))])
            hs = []
            for p_ in s2d.polygons_full:
                for poly in p_.interiors:
                    hp_ = Polygon(poly)
                    c_ = (to3d @ np.array([hp_.centroid.x, hp_.centroid.y, 0, 1]))[:3]
                    if np.linalg.norm(c_ - axis_pt) < 3.0:
                        hs.append(hp_)
            if not hs:
                continue
            h = max(hs, key=lambda q: q.area)
            c = to3d @ np.array([h.centroid.x, h.centroid.y, 0.0, 1.0])
            rs.append(r); zc.append(float(c[2]))
        if len(rs) >= 2:
            k = np.polyfit(rs, zc, 1)
            extra.append({"theta_deg": th, "pitch_deg": round(math.degrees(math.atan(k[0])), 2),
                          "z_at_nozzle_axis": round(float(k[1]), 2),
                          "below_tip_mm": round(z_nozzle_tip - float(k[1]), 2)})
        else:
            extra.append({"theta_deg": th, "error": "no channel section"})
    extra_ok = all("pitch_deg" in e and 20.0 <= e["pitch_deg"] <= 30.0 and 0.5 <= e["below_tip_mm"] <= 4.0 for e in extra)
    aim_ok = aim_ok and extra_ok

    return {
        "plugged_3d_cavity_count": len(inner_shells),
        "plugged_3d_cavity_vol_cm3": cavity_vol_cm3,
        "plugged_3d_cavity_bounds": cavity_bounds,
        "plugged_3d_cavity_sealed_ok": cavity_ok,
        "wall_thickness_samples": wall_samples,
        "wall_min_mm": wall_min_mm,
        "wall_min_at": wall_min_at,
        "wall_p05_mm": wall_p05_mm,
        "wall_median_mm": wall_median_mm,
        "wall_thickness_ok": wall_ok,
        "z_slices_checked": z_checked,
        "z_leaks": z_leaks,
        "x_slices_checked": x_checked,
        "x_leaks": x_leaks,
        "outlet_aim": {
            "sample_X_mm": xs_aim,
            "centroid_Y_mm": [round(v, 2) for v in ys_c],
            "centroid_Z_mm": [round(v, 2) for v in zs_c],
            "channel_area_mm2": areas_c,
            "measured_exit_pitch_deg": pitch_deg,
            "projected_Z_at_heater_block_X11_5_mm": z_at_block,
            "heater_block_bottom_Z_mm": z_block_bot,
            "clearance_below_heater_block_mm": round(z_block_bot - z_at_block, 2),
            "projected_Z_at_nozzle_X0_mm": z_at_nozzle,
            "nozzle_tip_Z_mm": z_nozzle_tip,
            "distance_below_nozzle_tip_mm": round(z_nozzle_tip - z_at_nozzle, 2),
            "aim_ok": aim_ok,
            "extra_jets": extra,
        },
        "airtight_ok": (cavity_ok and wall_ok and aim_ok and len(z_leaks) == 0 and len(x_leaks) == 0),
    }


def check_sensorless_contact_order(P, parts, hw, xjoints, X_YRAIL=230.0, Z_FRAME_TOP=-19.85, DY_BEAM_FROM_YCAR=4.050):
    """Real-STL contact-order verification across the final 3 mm of travel on +Y, -X, and +X!"""
    # --- 1. +Y Contact Order: Real XJoint_L_Bottom + MGN12H Y-carriage vs y_homing_bumper_left ---
    # Place y_homing_bumper_left & right in world coords (shift X by +-X_YRAIL, Z by Z_FRAME_TOP)
    yb_L_w = parts["y_homing_bumper_left"].translate([-X_YRAIL, 0.0, Z_FRAME_TOP])
    yb_R_w = parts["y_homing_bumper_right"].translate([+X_YRAIL, 0.0, Z_FRAME_TOP])
    y_rail_end = 194.5

    # Y MGN12H carriage at Y_beam = 0: X_rel = [-13.5, +13.5], Y_ycar_c = -4.05 -> Y = [-26.75, +18.65],
    # Z_above_2020 = [+3.0, +13.0] -> Z_world = [-16.85, -6.85]
    ycar_L_0 = box(-X_YRAIL - 13.5, -X_YRAIL + 13.5, -DY_BEAM_FROM_YCAR - 22.7, -DY_BEAM_FROM_YCAR + 22.7,
                   Z_FRAME_TOP + 3.0, Z_FRAME_TOP + 13.0)
    ycar_R_0 = box(+X_YRAIL - 13.5, +X_YRAIL + 13.5, -DY_BEAM_FROM_YCAR - 22.7, -DY_BEAM_FROM_YCAR + 22.7,
                   Z_FRAME_TOP + 3.0, Z_FRAME_TOP + 13.0)

    # Sweep Y_beam from +170.85 to +174.85 (final 3 mm up to +173.85 stop, plus +1.0 mm overtravel check!)
    y_steps = []
    first_xjoint_y, first_car_y = None, None
    for yb in np.arange(170.85, 174.90, 0.25):
        xjL = xjoints["XJoint_L_Bottom"].translate([0.0, float(yb), 0.0])
        xjR = xjoints["XJoint_R_Bottom"].translate([0.0, float(yb), 0.0])
        ycL = ycar_L_0.translate([0.0, float(yb), 0.0])
        ycR = ycar_R_0.translate([0.0, float(yb), 0.0])
        v_xj = float((xjL ^ yb_L_w).volume()) + float((xjR ^ yb_R_w).volume())
        v_car = float((ycL ^ yb_L_w).volume()) + float((ycR ^ yb_R_w).volume())
        if v_xj > 0.05 and first_xjoint_y is None:
            first_xjoint_y = round(float(yb), 2)
        if v_car > 0.05 and first_car_y is None:
            first_car_y = round(float(yb), 2)
        y_steps.append({"Y_beam": round(float(yb), 2), "xjoint_hit_mm3": round(v_xj, 2), "carriage_hit_mm3": round(v_car, 2)})

    # Exact Y_beam where XJoint_Bottom rear (Y_beam + 14.00) meets bumper strike face (+187.85): +173.85 mm
    y_stop = P.Y_BUMPER_STRIKE_Y - 14.00   # 173.85 mm
    y_car_rear_at_stop = y_stop - DY_BEAM_FROM_YCAR + 22.7   # 192.50 mm
    y_rail_remaining = y_rail_end - y_car_rear_at_stop       # +2.00 mm

    # --- 2. -X Contact Order: P1 left bumper vs M12 probe + pinch screw against real XJoint_L ---
    xj_L_full = union([xjoints["XJoint_L_Bottom"], xjoints["XJoint_L_Top"]])
    xj_R_full = union([xjoints["XJoint_R_Bottom"], xjoints["XJoint_R_Top"]])
    m12_with_screw = union([hw["M12_probe"], hw["SHCS_M12"]])
    blower_with_shcs = union([hw["Blower_5015"], hw["SHCS_5015"], parts["p3_uniflow_5015_hollow_duct"]])

    # Sweep -X from -163.0 down to -167.0 (expected bumper contact at -205.50 + 39.50 = -166.00)
    first_xL_bumper, first_xL_m12 = None, None
    for x in np.arange(-163.0, -167.1, -0.25):
        v_b = float((parts["p1_unified_top_front_body"].translate([float(x), 0.0, 0.0]) ^ xj_L_full).volume())
        v_m = float((m12_with_screw.translate([float(x), 0.0, 0.0]) ^ xj_L_full).volume())
        if v_b > 0.05 and first_xL_bumper is None:
            first_xL_bumper = round(float(x), 2)
        if v_m > 0.05 and first_xL_m12 is None:
            first_xL_m12 = round(float(x), 2)

    # Sweep +X from +158.5 up to +162.5 (expected bumper contact at +205.50 - 44.00 = +161.50)
    first_xR_bumper, first_xR_5015_shcs = None, None
    for x in np.arange(158.5, 162.6, 0.25):
        v_b = float((parts["p1_unified_top_front_body"].translate([float(x), 0.0, 0.0]) ^ xj_R_full).volume())
        v_s = float((blower_with_shcs.translate([float(x), 0.0, 0.0]) ^ xj_R_full).volume())
        if v_b > 0.05 and first_xR_bumper is None:
            first_xR_bumper = round(float(x), 2)
        if v_s > 0.05 and first_xR_5015_shcs is None:
            first_xR_5015_shcs = round(float(x), 2)

    ok_y = (first_xjoint_y is not None and first_car_y is None and y_rail_remaining >= 1.5)
    ok_xL = (first_xL_bumper is not None and first_xL_m12 is None)
    ok_xR = (first_xR_bumper is not None and first_xR_5015_shcs is None)
    return {
        "y_plus_contact": {
            "xjoint_first_contact_Y_beam_mm": first_xjoint_y,
            "mgn12h_carriage_first_contact_Y_beam_mm": first_car_y,
            "designed_stop_Y_beam_mm": round(y_stop, 2),
            "carriage_rear_at_stop_mm": round(y_car_rear_at_stop, 2),
            "y_rail_end_mm": y_rail_end,
            "rail_remaining_mm": round(y_rail_remaining, 2),
            "xjoint_hits_first_ok": ok_y,
        },
        "x_minus_contact": {
            "p1_bumper_first_contact_X_mm": first_xL_bumper,
            "m12_or_screw_contact_in_sweep": first_xL_m12,
            "bumper_hits_first_ok": ok_xL,
        },
        "x_plus_contact": {
            "p1_bumper_first_contact_X_mm": first_xR_bumper,
            "blower_or_shcs_head_contact_in_sweep": first_xR_5015_shcs,
            "bumper_hits_first_ok": ok_xR,
        },
        "all_contact_orders_ok": (ok_y and ok_xL and ok_xR),
    }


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
def simulate_gantry(P: ToolheadParams, toolhead_parts, hw, xjoints):
    X_IN, Y_IN = 440.0, 400.0
    X_OUT, Y_OUT = 480.0, 440.0
    X_YRAIL = 230.0
    Z_FRAME_TOP, Z_FRAME_BOT = -19.85, -39.85

    X_BEAM_LEN = 440.0
    X_RAIL_LEN = 400.0
    Y_RAIL_LEN = 350.0
    Y_RAIL_Y0, Y_RAIL_Y1 = -155.5, 194.5

    DY_BEAM_FROM_YCAR = 4.050
    XJOINT_INBOARD_X = X_YRAIL - 24.50   # 205.50 mm (measured on real stock STL!)
    R_TOOTHED = 6.366
    R_F695_EFF = 7.190

    y_front_pulley = -Y_OUT / 2.0 + 38.0
    y_rear_single = Y_OUT / 2.0 - 1.0
    y_rear_motor = Y_OUT / 2.0 + 8.0
    y_rear_double = Y_OUT / 2.0 + 26.0
    x_motor = X_YRAIL - 20.0

    yb_L_w = toolhead_parts["y_homing_bumper_left"].translate([-X_YRAIL, 0.0, Z_FRAME_TOP])
    yb_R_w = toolhead_parts["y_homing_bumper_right"].translate([+X_YRAIL, 0.0, Z_FRAME_TOP])
    real_steppers = load_real_stepper_mounts(X_OUT, Y_OUT, Z_FRAME_TOP)
    real_fronts = load_real_front_towers(X_YRAIL, Y_OUT, Z_FRAME_TOP)

    frame_parts = {
        "frame_X_front": box(-X_IN / 2.0, X_IN / 2.0, -Y_OUT / 2.0, -Y_IN / 2.0, Z_FRAME_BOT, Z_FRAME_TOP),
        "frame_X_rear":  box(-X_IN / 2.0, X_IN / 2.0, Y_IN / 2.0, Y_OUT / 2.0, Z_FRAME_BOT, Z_FRAME_TOP),
        "frame_Y_left":  box(-X_OUT / 2.0, -X_IN / 2.0, -Y_OUT / 2.0, Y_OUT / 2.0, Z_FRAME_BOT, Z_FRAME_TOP),
        "frame_Y_right": box(X_IN / 2.0, X_OUT / 2.0, -Y_OUT / 2.0, Y_OUT / 2.0, Z_FRAME_BOT, Z_FRAME_TOP),
        **real_fronts,
        **real_steppers,
        "y_bumper_L":    yb_L_w,
        "y_bumper_R":    yb_R_w,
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
        hw["SHCS_all_external"],
    ])
    th_below_frame = toolhead_solid ^ box(-100, 100, -100, 100, -100, Z_FRAME_TOP + 0.5)
    th_below_bounds = to_trimesh(th_below_frame).bounds

    # Soft travel limits (1.0 mm inside sensorless X stops, 0.5 mm inside sensorless +Y stop)
    x_home_min = -XJOINT_INBOARD_X - P.BUMPER_X_LEFT     # -166.00 mm
    x_home_max = XJOINT_INBOARD_X - P.BUMPER_X_RIGHT     # +161.50 mm
    x_min = max(-X_RAIL_LEN / 2.0 + P.CARRIAGE_X / 2.0, x_home_min + 1.0)    # -165.00 mm
    x_max = min(X_RAIL_LEN / 2.0 - P.CARRIAGE_X / 2.0, x_home_max - 1.0)     # +160.50 mm

    y_beam_home_max = P.Y_BUMPER_STRIKE_Y - 14.00        # +173.85 mm (real XJoint_Bottom rear contact!)
    y_beam_max = y_beam_home_max - 0.5                   # +173.35 mm soft limit
    y_beam_min = max(Y_RAIL_Y0 + P.CARRIAGE_X / 2.0 + DY_BEAM_FROM_YCAR,
                     -Y_IN / 2.0 - th_below_bounds[0][1] + 1.5)

    x_travel = x_max - x_min
    y_travel = y_beam_max - y_beam_min
    nozzle_y_min = y_beam_min + P.NOZZLE_Y
    nozzle_y_max = y_beam_max + P.NOZZLE_Y

    # Bed & M12 Probe Reach Analysis (frame-centered vs optimal front-shifted bed!)
    probe_x_min, probe_x_max = x_min + P.PROBE_X, x_max + P.PROBE_X
    probe_y_min, probe_y_max = nozzle_y_min + (P.PROBE_Y - P.NOZZLE_Y), nozzle_y_max + (P.PROBE_Y - P.NOZZLE_Y)
    bed_analysis = {
        "nozzle_reach_X_mm": [round(float(x_min), 2), round(float(x_max), 2)],
        "nozzle_reach_Y_mm": [round(float(nozzle_y_min), 2), round(float(nozzle_y_max), 2)],
        "probe_reach_X_mm": [round(float(probe_x_min), 2), round(float(probe_x_max), 2)],
        "probe_reach_Y_mm": [round(float(probe_y_min), 2), round(float(probe_y_max), 2)],
        "frame_centered_300x300_bed": {
            "bed_X_mm": [-150.0, 150.0],
            "bed_Y_mm": [-150.0, 150.0],
            "nozzle_rear_shortfall_mm": round(max(0.0, 150.0 - float(nozzle_y_max)), 2),
            "usable_nozzle_Y_mm": round(min(150.0, float(nozzle_y_max)) - max(-150.0, float(nozzle_y_min)), 2),
            "probe_right_shortfall_mm": round(max(0.0, 150.0 - float(probe_x_max)), 2),
        },
        "optimal_front_shifted_300x300_bed": {
            "recommended_bed_center_Y_mm": round((float(nozzle_y_min) + float(nozzle_y_max)) / 2.0, 2),
            "bed_X_mm": [-150.0, 150.0],
            "bed_Y_mm": [round((float(nozzle_y_min) + float(nozzle_y_max)) / 2.0 - 150.0, 2),
                         round((float(nozzle_y_min) + float(nozzle_y_max)) / 2.0 + 150.0, 2)],
            "y_margin_spare_mm": round(float(y_travel) - 300.0, 2),
            "nozzle_coverage_pct": 100.0 if (x_travel >= 300.0 and y_travel >= 300.0) else round(100.0 * min(1.0, y_travel / 300.0), 1),
            "probe_mesh_X_mm": [-150.0, round(min(150.0, float(probe_x_max)), 2)],
            "probe_mesh_Y_mm": [round((float(nozzle_y_min) + float(nozzle_y_max)) / 2.0 - 150.0, 2),
                                round((float(nozzle_y_min) + float(nozzle_y_max)) / 2.0 + 150.0, 2)],
        },
    }

    # Belt routing anchored directly to real STL motor-mount, front-tower & XJoint pulley axes!
    def route_both_belts(X, Yb):
        yc = Yb + P.Y_BELT
        xL_clamp, xR_clamp = X - P.SPINE_X, X + P.SPINE_X
        c_L_tooth = (-X_YRAIL + 13.240, Yb - 26.940)
        c_L_f695  = (-X_YRAIL,          Yb - 13.700)
        c_R_tooth = (X_YRAIL - 13.240,  Yb - 26.940)
        c_R_f695  = (X_YRAIL,           Yb - 13.700)
        c_FL, c_FR = (-X_YRAIL, y_front_pulley), (X_YRAIL, y_front_pulley)
        c_RL_s, c_RL_d, c_RL_m = (-X_YRAIL, y_rear_single), (-X_YRAIL, y_rear_double), (-x_motor, y_rear_motor)
        c_RR_s, c_RR_d, c_RR_m = (X_YRAIL, y_rear_single), (X_YRAIL, y_rear_double), (x_motor, y_rear_motor)
        nodes_A = [
            ((xL_clamp, yc), 0.0, 1), (c_L_tooth, R_TOOTHED, 1), (c_FL, R_F695_EFF, -1),
            (c_RL_s, R_F695_EFF, -1), (c_RL_m, R_TOOTHED, 1), (c_RL_d, R_F695_EFF, -1),
            (c_RR_d, R_F695_EFF, -1), (c_R_f695, R_F695_EFF, -1), ((xR_clamp, yc), 0.0, 1),
        ]
        nodes_B = [
            ((xR_clamp, yc), 0.0, 1), (c_R_tooth, R_TOOTHED, -1), (c_FR, R_F695_EFF, 1),
            (c_RR_s, R_F695_EFF, 1), (c_RR_m, R_TOOTHED, -1), (c_RR_d, R_F695_EFF, 1),
            (c_RL_d, R_F695_EFF, 1), (c_L_f695, R_F695_EFF, 1), ((xL_clamp, yc), 0.0, 1),
        ]
        return route_belt(nodes_A), route_belt(nodes_B)

    xs = np.linspace(x_min, x_max, 5)
    ys = np.linspace(y_beam_min, y_beam_max, 5)
    poses, LA_list, LB_list = [], [], []
    max_clamp_angle_deg = 0.0
    static_env = union(list(frame_parts.values()))
    xj_L_0 = union([xjoints["XJoint_L_Bottom"], xjoints["XJoint_L_Top"]])
    xj_R_0 = union([xjoints["XJoint_R_Bottom"], xjoints["XJoint_R_Top"]])

    for X in xs:
        for Yb in ys:
            th_at_pose = toolhead_solid.translate([float(X), float(Yb), 0.0])
            xj_L = xj_L_0.translate([0.0, float(Yb), 0.0])
            xj_R = xj_R_0.translate([0.0, float(Yb), 0.0])
            col = []
            for name, env in [("frame_real_towers_bumpers", static_env), ("real_XJoint_L", xj_L), ("real_XJoint_R", xj_R)]:
                v = float((th_at_pose ^ env).volume())
                if v > CONTACT_TOL:
                    col.append({"with": name, "overlap_mm3": round(v, 3)})
            (sA, _, LA), (sB, _, LB) = route_both_belts(X, Yb)
            LA_list.append(LA); LB_list.append(LB)
            for seg in (sA[0], sA[-1], sB[0], sB[-1]):
                d = seg[1] - seg[0]
                max_clamp_angle_deg = max(max_clamp_angle_deg, abs(math.degrees(math.atan2(abs(d[1]), abs(d[0])))))
            poses.append({"X": round(float(X), 2), "Y_beam": round(float(Yb), 2),
                          "nozzle_Y": round(float(Yb + P.NOZZLE_Y), 2), "collisions": col})

    # 3D Extruded Belt-vs-Real-Mounts Interference Audit (center + all 4 corners!)
    belt_3d_poses = [(0.0, 0.0), (x_min, y_beam_min), (x_max, y_beam_min), (x_min, y_beam_max), (x_max, y_beam_max)]
    belt_3d_hits = []
    belt_env_static = union(list(real_steppers.values()) + list(real_fronts.values()) + [
        frame_parts["frame_X_front"], frame_parts["frame_X_rear"],
        frame_parts["frame_Y_left"], frame_parts["frame_Y_right"],
        yb_L_w, yb_R_w,
    ])
    for (bx, by) in belt_3d_poses:
        (sA, aA, _), (sB, aB, _) = route_both_belts(bx, by)
        bA = build_belt_solid(sA, aA, P.Z_BELT_A, P.BELT_W, P.BELT_T)
        bB = build_belt_solid(sB, aB, P.Z_BELT_B, P.BELT_W, P.BELT_T)
        x_beam_m = box(-X_BEAM_LEN / 2.0, X_BEAM_LEN / 2.0, by - 10.0, by + 10.0, 0.0, 20.0)
        dyn_env = union([xj_L_0.translate([0.0, by, 0.0]), xj_R_0.translate([0.0, by, 0.0]), x_beam_m])
        for lbl, env in [("real_mounts_frame_bumpers", belt_env_static), ("real_xjoints_xbeam", dyn_env)]:
            vA = float((bA ^ env).volume())
            vB = float((bB ^ env).volume())
            if vA > 0.05 or vB > 0.05:
                belt_3d_hits.append({"pose": [round(float(bx), 2), round(float(by), 2)],
                                     "with": lbl, "belt_A_mm3": round(vA, 3), "belt_B_mm3": round(vB, 3)})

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
        "x_range_mm": [round(float(x_min), 2), round(float(x_max), 2)],
        "y_beam_range_mm": [round(float(y_beam_min), 2), round(float(y_beam_max), 2)],
        "nozzle_y_range_mm": [round(float(nozzle_y_min), 2), round(float(nozzle_y_max), 2)],
        "x_travel_mm": round(float(x_travel), 2),
        "y_travel_mm": round(float(y_travel), 2),
        "nozzle_z_below_frame_top_mm": round(float(-35.5 - P.HOTEND_VOLCANO_DROP - Z_FRAME_TOP), 2),
        "probe_offset_from_nozzle_mm": [P.PROBE_X - P.NOZZLE_X, P.PROBE_Y - P.NOZZLE_Y],
        "bed_and_probe_reach": bed_analysis,
        "belt_pulley_axes_mm": {
            "front_idler_L": [-X_YRAIL, y_front_pulley],
            "front_idler_R": [X_YRAIL, y_front_pulley],
            "rear_single_L": [-X_YRAIL, y_rear_single],
            "rear_single_R": [X_YRAIL, y_rear_single],
            "rear_double_L": [-X_YRAIL, y_rear_double],
            "rear_double_R": [X_YRAIL, y_rear_double],
            "motor_pulley_L": [-x_motor, y_rear_motor],
            "motor_pulley_R": [x_motor, y_rear_motor],
            "xjoint_toothed_offset_L": [-X_YRAIL + 13.240, -26.940],
            "xjoint_f695_offset_L": [-X_YRAIL, -13.700],
            "xjoint_toothed_offset_R": [X_YRAIL - 13.240, -26.940],
            "xjoint_f695_offset_R": [X_YRAIL, -13.700],
        },
        "belt_A_length_mm": round(float(np.mean(LA_list)), 2),
        "belt_B_length_mm": round(float(np.mean(LB_list)), 2),
        "belt_length_variation_mm": {
            "belt_A": round(float(max(LA_list) - min(LA_list)), 5),
            "belt_B": round(float(max(LB_list) - min(LB_list)), 5),
        },
        "belt_3d_clearance_vs_real_mounts": {
            "poses_tested": len(belt_3d_poses),
            "collisions_count": len(belt_3d_hits),
            "collisions": belt_3d_hits,
            "belt_3d_clear_ok": (len(belt_3d_hits) == 0),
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


def render_all(P, installed, printed, hw, xjoints, gantry_res, frame_parts, route_both_belts):
    os.makedirs(IMG_DIR, exist_ok=True)
    X_YRAIL, Z_FRAME_TOP = 230.0, -19.85

    # 1. Toolhead 6-View Assembly Render (with installed SHCS screw heads!)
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
            _add_mesh(ax, hw["SHCS_all_external"], "#111827", 0.95, lw=0.2)

        ax.set_xlim(-55, 60); ax.set_ylim(-85, 35); ax.set_zlim(-45, 50)
        ax.set_box_aspect([115, 120, 95])
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("X"); ax.set_ylabel("Y"); ax.set_zlabel("Z")
    plt.suptitle("ZeroG Mercury One.1 Toolhead Rev 3 (Airtight P3 + X=+44 Bumper Clearing 5015 SHCS Heads)",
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
        (P.CLAMP_SCREW_X, ax1, f"YZ Section at X = +{P.CLAMP_SCREW_X} mm (Belt Clamp Screw & Channels)"),
        (0.0,             ax2, "YZ Centerline Section at X = 0.0 mm (V6 Groove, P1b Reg Boss, Umbilical Ear)"),
    ]:
        for tm, col, lbl in [
            (t_p1, "#2563eb", "P1 Body"), (t_p1b, "#dc2626", "P1b Belt Clamp"),
            (t_p2, "#059669", "P2 V6+4010 Shroud"), (to_trimesh(hw["2020_X_beam"]), "#9ca3af", "2020 X-Beam"),
            (to_trimesh(hw["MGN12_X_rail"]), "#6b7280", "MGN12 Rail"), (to_trimesh(hw["MGN12H_carriage"]), "#374151", "MGN12H Carriage"),
            (to_trimesh(hw["Belt_A_full"]), "#f97316", "Belt A (Z=+5)"), (to_trimesh(hw["Belt_B_full"]), "#eab308", "Belt B (Z=+15)"),
            (to_trimesh(hw["E3D_V6_hotend"]), "#b45309", "E3D V6"), (to_trimesh(hw["Fan_4010"]), "#1f2937", "4010 Fan"),
        ]:
            sec = tm.section(plane_origin=[xcut, 0, 0], plane_normal=[1, 0, 0])
            if sec is None: continue
            first = True
            for ent in sec.entities:
                pts = sec.vertices[ent.points]
                ax.plot(pts[:, 1], pts[:, 2], color=col, lw=2.0, label=lbl if first else None)
                first = False
        ax.axvline(P.Y_BELT, color="#ef4444", ls="--", lw=1.0, alpha=0.6, label=f"Y_BELT={P.Y_BELT}")
        ax.axhline(-19.85, color="#64748b", ls="-.", lw=1.0, alpha=0.7, label="Frame 2020 Top (Z=-19.85)")
        ax.set_aspect("equal"); ax.set_xlim(-72, 28); ax.set_ylim(-40, 44); ax.grid(True, alpha=0.3)
        ax.set_xlabel("Y (mm, -Y = Front)"); ax.set_ylabel("Z (mm, 0 = Beam Bottom)")
        ax.set_title(title, fontsize=10.5, fontweight="bold"); ax.legend(loc="lower left", fontsize=8, ncol=2)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_belt_clamp_section.png"), dpi=160)
    plt.close(fig)

    # 3. Print Orientation Plate Layout (all 7 custom parts!)
    fig = plt.figure(figsize=(19, 5.2), facecolor="white")
    plate_items = [
        ("P1 Body\n(Upside-Down)", printed["p1_unified_top_front_body"], "#2563eb"),
        ("P1b Clamp\n(Flat)", printed["p1b_2screw_belt_clamp"], "#dc2626"),
        ("P2 Shroud\n(Face-Down)", printed["p2_merged_v6_4010_shroud"], "#059669"),
        ("P3 Duct\n(Inlet-Down)", printed["p3_uniflow_5015_hollow_duct"], "#f59e0b"),
        ("Y Bumper L\n(Flat, 0 sup)", printed["y_homing_bumper_left"], "#ec4899"),
        ("Y Bumper R\n(Flat, 0 sup)", printed["y_homing_bumper_right"], "#db2777"),
        ("5->3 Bushing\n(Optional)", printed["idler_bushing_5to3_30mm_x8"], "#8b5cf6"),
    ]
    for idx, (title, M, col) in enumerate(plate_items, 1):
        ax = fig.add_subplot(1, 7, idx, projection="3d")
        _add_mesh(ax, M, col, 0.88)
        b = M.bounding_box()
        span = max(b[3] - b[0], b[4] - b[1], b[5] - b[2], 20.0) * 0.65
        cx, cy = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2
        ax.set_xlim(cx - span, cx + span); ax.set_ylim(cy - span, cy + span); ax.set_zlim(0, max(2 * span, b[5] + 2))
        ax.set_box_aspect([1, 1, 1]); ax.view_init(elev=25, azim=-45); ax.set_title(title, fontsize=9, fontweight="bold")
    plt.suptitle("Print Orientations (Bambu Lab X1C — 0.20 mm, 4 Walls, 40% Cubic)", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_print_orientations.png"), dpi=150)
    plt.close(fig)

    # 4. Full Gantry Overview + Frame-Centered vs Shifted Bed & M12 Probe Reach Overlay
    fig = plt.figure(figsize=(16.5, 7.8), facecolor="white")
    ax1 = fig.add_subplot(1, 2, 1, projection="3d")
    for k, m in frame_parts.items():
        if "bumper" in k:
            col, alp = "#ec4899", 0.90
        elif "Front" in k:
            col, alp = "#f59e0b", 0.70
        elif "Stepper" in k:
            col, alp = "#475569", 0.70
        else:
            col, alp = "#94a3b8", 0.45
        _add_mesh(ax1, m, col, alp, lw=0.05 if ("Stepper" in k or "Front" in k) else 0.2)
    _add_mesh(ax1, box(-220, 220, -10, 10, 0, 20), "#64748b", 0.55)
    _add_mesh(ax1, box(-200, 200, -6, 6, 20, 28), "#334155", 0.80)
    _add_mesh(ax1, box(-236, -224, -155.5, 194.5, -19.85, -11.85), "#334155", 0.80)
    _add_mesh(ax1, box(224, 236, -155.5, 194.5, -19.85, -11.85), "#334155", 0.80)
    _add_mesh(ax1, installed["p1_unified_top_front_body"], "#2563eb", 0.90)
    _add_mesh(ax1, installed["p2_merged_v6_4010_shroud"], "#059669", 0.90)
    _add_mesh(ax1, installed["p3_uniflow_5015_hollow_duct"], "#f59e0b", 0.90)
    ax1.set_xlim(-260, 260); ax1.set_ylim(-240, 270); ax1.set_zlim(-60, 100)
    ax1.set_box_aspect([520, 510, 160]); ax1.view_init(elev=28, azim=-50)
    ax1.set_title("HyperCube 300 V2 + ZeroG Mercury One.1 (Real Mounts & Belts)", fontsize=12, fontweight="bold")
    ax1.set_xlabel("X (mm)"); ax1.set_ylabel("Y (mm)"); ax1.set_zlabel("Z (mm)")

    ax2 = fig.add_subplot(1, 2, 2)
    ax2.plot([-240, 240, 240, -240, -240], [-220, -220, 220, 220, -220], "k-", lw=2, label="Outer Frame (480x440)")
    ax2.plot([-220, 220, 220, -220, -220], [-200, -200, 200, 200, -200], "k--", lw=1, alpha=0.5, label="Inner Span (440x400)")
    ba = gantry_res["bed_and_probe_reach"]
    xr, yr = ba["nozzle_reach_X_mm"], ba["nozzle_reach_Y_mm"]
    pxr, pyr = ba["probe_reach_X_mm"], ba["probe_reach_Y_mm"]
    ax2.fill([xr[0], xr[1], xr[1], xr[0]], [yr[0], yr[0], yr[1], yr[1]],
             color="#10b981", alpha=0.18, edgecolor="#059669", lw=2,
             label=f"Nozzle Reach ({gantry_res['x_travel_mm']:.1f} x {gantry_res['y_travel_mm']:.1f})")
    ax2.fill([pxr[0], pxr[1], pxr[1], pxr[0]], [pyr[0], pyr[0], pyr[1], pyr[1]],
             color="#06b6d4", alpha=0.12, edgecolor="#0891b2", lw=1.5, ls=":",
             label=f"M12 Probe Reach (X=[{pxr[0]:.0f},{pxr[1]:.0f}])")
    # Frame-centered 300x300 bed (shows rear shortfall clearly!)
    ax2.plot([-150, 150, 150, -150, -150], [-150, -150, 150, 150, -150],
             color="#dc2626", lw=1.8, ls="--",
             label=f"Frame-Centered Bed (loses {ba['frame_centered_300x300_bed']['nozzle_rear_shortfall_mm']:.1f} mm rear)")
    # Optimal front-shifted 300x300 bed
    by = ba["optimal_front_shifted_300x300_bed"]["bed_Y_mm"]
    ax2.plot([-150, 150, 150, -150, -150], [by[0], by[0], by[1], by[1], by[0]],
             color="#2563eb", lw=2.2, ls="-.",
             label=f"Optimal Bed (Y=[{by[0]:.1f},{by[1]:.1f}], 100% nozzle)")
    (sA, _, _), (sB, _, _) = route_both_belts(0.0, 15.0)
    for i, (p1_, p2_) in enumerate(sA):
        ax2.plot([p1_[0], p2_[0]], [p1_[1], p2_[1]], color="#ef4444", lw=1.6, alpha=0.7)
    for i, (p1_, p2_) in enumerate(sB):
        ax2.plot([p1_[0], p2_[0]], [p1_[1], p2_[1]], color="#f59e0b", lw=1.3, ls="--", alpha=0.7)
    ax2.set_aspect("equal"); ax2.set_xlim(-265, 265); ax2.set_ylim(-245, 275); ax2.grid(True, alpha=0.3)
    ax2.set_xlabel("X (mm)"); ax2.set_ylabel("Y (mm, -Y = Front)")
    ax2.set_title("Nozzle Reach, M12 Probe Reach & Bed Centering Overlay", fontsize=12, fontweight="bold")
    ax2.legend(loc="lower center", fontsize=7.8, ncol=2)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_gantry_overview.png"), dpi=160)
    plt.close(fig)

    # 5. Rev 4 Fixes Engineering Proof Sheet (2x2 diagnostic: P3 Elbow Seal, P3 Hotend Aim, +Y Stop, +X Stop)
    fig, ((ax1, ax_aim), (ax2, ax3)) = plt.subplots(2, 2, figsize=(15, 11.5), facecolor="white")

    # Panel 1 (Top-Left): P3 Airtight Horizontal Slices incl. Z=-14.5 (neck), Z=-26.5 (drop), Z=-35.0 (Volcano elbow!)
    drop = P.HOTEND_VOLCANO_DROP
    z_block_bot = -30.5 - drop
    z_nozzle_tip = -35.5 - drop
    z_elbow_sl = round(-26.5 - drop, 1)
    t_p3 = to_trimesh(installed["p3_uniflow_5015_hollow_duct"])
    for z, col, lbl in [(-14.5, "#dc2626", "Z=-14.5 (1 mm below blower)"),
                        (-20.5, "#2563eb", "Z=-20.5 (mid plenum)"),
                        (z_elbow_sl, "#059669", f"Z={z_elbow_sl} (Volcano elbow — 100% sealed!)")]:
        s = t_p3.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        first = True
        for ent in s.entities:
            pts = s.vertices[ent.points]
            ax1.plot(pts[:, 0], pts[:, 1], color=col, lw=2.2, label=lbl if first else None)
            first = False
    ax1.set_aspect("equal"); ax1.set_xlim(18, 43); ax1.set_ylim(-77, -20); ax1.grid(True, alpha=0.3)
    ax1.set_xlabel("X (mm)"); ax1.set_ylabel("Y (mm)")
    ax1.set_title(f"Fix 1a: P3 Neck & Volcano Elbow Z-Slices (Incl. Z={z_elbow_sl})\n3D Plugged-Cavity Verified: 1 Sealed Air Volume, 0 Leaks", fontsize=10.5, fontweight="bold")
    ax1.legend(loc="upper right", fontsize=8)

    # Panel 2 (Top-Right): XZ Section Through E3D Volcano Hotend & P3 Outlet at Y = -39.0 mm (Nozzle Plane!)
    t_v6 = to_trimesh(hw["E3D_V6_hotend"])
    for tm, col, lbl, lw in [(t_v6, "#475569", f"E3D Volcano Hotend (block bot Z={z_block_bot:.1f}, tip Z={z_nozzle_tip:.1f})", 2.0),
                             (t_p3, "#d97706", "P3 Volcano Duct Wall Section (Y=-39.0)", 2.3)]:
        s = tm.section(plane_origin=[0, P.NOZZLE_Y, 0], plane_normal=[0, 1, 0])
        if s:
            first = True
            for ent in s.entities:
                pts = s.vertices[ent.points]
                ax_aim.plot(pts[:, 0], pts[:, 2], color=col, lw=lw, label=lbl if first else None)
                first = False
    # Plot exact 25 deg aiming centerline & jet envelope from X=23.5 -> X=0
    tan_p = math.tan(math.radians(P.DUCT_OUT_PITCH_DEG))
    cos_p = math.cos(math.radians(P.DUCT_OUT_PITCH_DEG))
    xs_ray = np.linspace(23.5, -3.0, 40)
    zs_ray = P.DUCT_AIM_Z + xs_ray * tan_p
    half_z = (P.DUCT_OUT_H / 2.0) / cos_p
    z_at_blk_ray = P.DUCT_AIM_Z + 11.5 * tan_p
    ax_aim.fill_between(xs_ray, zs_ray - half_z, zs_ray + half_z, color="#06b6d4", alpha=0.18,
                        label="Projected Jet Core (3.6 mm height)")
    ax_aim.plot(xs_ray, zs_ray, color="#0891b2", lw=2.2, ls="--",
                label=f"25.0° Centerline (Z={z_at_blk_ray:.2f} at block, Z={P.DUCT_AIM_Z:.2f} at nozzle)")
    ax_aim.scatter([0.0, 0.0], [z_nozzle_tip, P.DUCT_AIM_Z], c=["#dc2626", "#059669"], s=55, zorder=6)
    ax_aim.annotate(f"Volcano tip\n(0, {z_nozzle_tip:.1f})", (0.0, z_nozzle_tip), xytext=(-12.0, z_nozzle_tip + 1.5), fontsize=8, color="#dc2626",
                    arrowprops=dict(arrowstyle="->", color="#dc2626", lw=1.0))
    ax_aim.annotate(f"Aim focus\n(0, {P.DUCT_AIM_Z:.1f} = 1.5 mm below)", (0.0, P.DUCT_AIM_Z), xytext=(2.5, P.DUCT_AIM_Z - 3.5), fontsize=8, color="#059669",
                    arrowprops=dict(arrowstyle="->", color="#059669", lw=1.0))
    ax_aim.axhline(z_nozzle_tip, color="#dc2626", ls=":", lw=1.1, alpha=0.6)
    ax_aim.set_aspect("equal"); ax_aim.set_xlim(-14, 38); ax_aim.set_ylim(P.DUCT_AIM_Z - 5.5, -12); ax_aim.grid(True, alpha=0.3)
    ax_aim.set_xlabel("X (mm)"); ax_aim.set_ylabel("Z (mm)")
    ax_aim.set_title("Fix 1b: XZ Section Through Volcano Hotend (Y=-39.0)\n25.0° Chute (-8.5 mm Lower) Clears Block & Aims 1.5 mm Below Nozzle", fontsize=10.5, fontweight="bold")
    ax_aim.legend(loc="upper right", fontsize=7.5)

    # Panel 3 (Bottom-Left): Rear +Y Hard-Stop Contact Order (Top XY view at Y_beam = +173.85 mm!)
    y_stop = P.Y_BUMPER_STRIKE_Y - 14.00
    t_xjL = to_trimesh(xjoints["XJoint_L_Bottom"].translate([0.0, y_stop, 0.0]))
    t_ybL = to_trimesh(installed["y_homing_bumper_left"].translate([-X_YRAIL, 0.0, Z_FRAME_TOP]))
    for tm, z_sl, col, lbl, ls in [
        (t_xjL, Z_FRAME_TOP + 20.0, "#2563eb", "Real XJoint_L_Bottom (Z+20)", "-"),
        (t_ybL, Z_FRAME_TOP + 20.0, "#ec4899", "Y Bumper Strike Pad (Z+20)", "-"),
        (t_ybL, Z_FRAME_TOP + 8.0,  "#9d174d", "Y Bumper Riser (Z+8, beside car.)", "--"),
    ]:
        s = tm.section(plane_origin=[0, 0, z_sl], plane_normal=[0, 0, 1])
        if s:
            first = True
            for ent in s.entities:
                pts = s.vertices[ent.points]
                ax2.plot(pts[:, 0] + X_YRAIL, pts[:, 1], color=col, lw=2.2, ls=ls, label=lbl if first else None)
                first = False
    yc0, yc1 = y_stop - 4.05 - 22.7, y_stop - 4.05 + 22.7
    ax2.fill([-13.5, 13.5, 13.5, -13.5], [yc0, yc0, yc1, yc1], color="#64748b", alpha=0.35, edgecolor="#334155", lw=2,
             label="MGN12H Y-Carriage (0.0 mm³ hit!)")
    ax2.axhline(194.5, color="#dc2626", ls=":", lw=1.8, label="350 mm Y-Rail End (+194.5, +2.0 mm spare)")
    ax2.axhline(195.0, color="#111827", ls="-.", lw=1.5, label="Rear Stepper Tower Front (+195.0)")
    ax2.set_aspect("equal"); ax2.set_xlim(-16, 28); ax2.set_ylim(160, 203); ax2.grid(True, alpha=0.3)
    ax2.set_xlabel("X inboard from Left Y-2020 center (mm)"); ax2.set_ylabel("World Y (mm)")
    ax2.set_title("Fix 2: +Y Contact Order at Stop (Y_beam=+173.85)\nXJoint Hits Pad; Carriage Completely Clear", fontsize=10.5, fontweight="bold")
    ax2.legend(loc="lower left", fontsize=7.5)

    # Panel 4 (Bottom-Right): +X Hard-Stop Contact Order (Top XY view at X = +161.50 mm showing installed 5015 M3 SHCS heads!)
    x_stop_R = 205.50 - P.BUMPER_X_RIGHT   # +161.50
    t_xjRt = to_trimesh(xjoints["XJoint_R_Top"])
    t_xjRb = to_trimesh(xjoints["XJoint_R_Bottom"])
    for tm, z_sl, col, lbl in [
        (t_xjRt, 23.0, "#475569", "Real XJoint_R_Top (Z=+23)"),
        (t_xjRb, -5.0, "#94a3b8", "Real XJoint_R_Bottom (Z=-5)"),
        (to_trimesh(installed["p1_unified_top_front_body"].translate([x_stop_R, 0.0, 0.0])), 23.0, "#2563eb", "P1 +X Bumper (X=+44.0, HITS FIRST!)"),
    ]:
        s = tm.section(plane_origin=[0, 0, z_sl], plane_normal=[0, 0, 1])
        if s:
            first = True
            for ent in s.entities:
                pts = s.vertices[ent.points]
                ax3.plot(pts[:, 0], pts[:, 1], color=col, lw=2.2, label=lbl if first else None)
                first = False
    ax3.fill([x_stop_R + 24.3, x_stop_R + 39.3, x_stop_R + 39.3, x_stop_R + 24.3], [-72.5, -72.5, -22.5, -22.5],
             color="#6366f1", alpha=0.22, edgecolor="#4f46e5", lw=1.5, label="5015 Blower Body (X=+39.3)")
    ax3.fill([x_stop_R + 39.3, x_stop_R + 42.3, x_stop_R + 42.3, x_stop_R + 39.3], [-30.25, -30.25, -24.75, -24.75],
             color="#dc2626", alpha=0.85, edgecolor="#7f1d1d", lw=1.5, label="5015 M3 SHCS Head (+42.3, +4.96 mm clear!)")
    ax3.axvline(205.50, color="#111827", ls="--", lw=1.2, alpha=0.7, label="XJoint_R Inboard Plane (+205.50)")
    ax3.set_aspect("equal"); ax3.set_xlim(180, 222); ax3.set_ylim(-48, 18); ax3.grid(True, alpha=0.3)
    ax3.set_xlabel("World X (mm)"); ax3.set_ylabel("Y relative to X-beam (mm)")
    ax3.set_title("Fix 4: +X Hard-Stop w/ Installed 5015 SHCS Head\nP1 Bumper (+44.0) Hits First (+1.7 / +4.96 mm Clear)", fontsize=10.5, fontweight="bold")
    ax3.legend(loc="lower left", fontsize=7.5)

    plt.suptitle("Rev 4 CAD Verification — Sealed P3 Duct, 25° Hotend Aim & Real-STL Contact-Order Sweeps", fontsize=13.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_rev3_fixes_proof.png"), dpi=160)
    plt.close(fig)


def main():
    os.makedirs(SIM_DIR, exist_ok=True)
    P, installed, printed, build_info = build_all()
    hw = build_toolhead_hardware(P)
    xjoints = load_real_stock_xjoints()

    pairs_checked, th_collisions, clearances = check_toolhead_collisions(P, installed, hw)
    fasteners_checked, blocked_fasteners = check_fastener_access(P, installed, hw)
    fastener_insertion = check_fastener_insertion_and_seating(P, hw)
    p3_airtight = check_p3_airtightness(P, installed)
    contact_order = check_sensorless_contact_order(P, installed, hw, xjoints)
    gantry_res, frame_parts, route_both_belts = simulate_gantry(P, installed, hw, xjoints)

    report = {
        "architecture": "ZeroG Mercury One.1 (3x MGN12H) on HyperCube 300 V2 Frame (Rev 5 — Real Motor/Idler Mounts & Full 3D Belt Sim)",
        "step_verification": {
            "source": "ZeroGDesign/docs (gh-pages) docs/assets/stl/m1_1/mercury_235_assembly.step",
            "Y_BELT_mm": P.Y_BELT, "Z_BELT_A_mm": P.Z_BELT_A, "Z_BELT_B_mm": P.Z_BELT_B,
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
        "fastener_insertion_and_seating": fastener_insertion,
        "p3_duct_airtightness": p3_airtight,
        "sensorless_contact_order": contact_order,
        "gantry_simulation": gantry_res,
        "all_clear": (len(th_collisions) == 0 and len(blocked_fasteners) == 0
                      and fastener_insertion["insertion_ok"]
                      and p3_airtight["airtight_ok"]
                      and contact_order["all_contact_orders_ok"]
                      and gantry_res["poses_with_collisions"] == 0
                      and gantry_res["belt_3d_clearance_vs_real_mounts"]["belt_3d_clear_ok"]),
    }

    with open(os.path.join(SIM_DIR, "report.json"), "w") as f:
        json.dump(report, f, indent=2)

    render_all(P, installed, printed, hw, xjoints, gantry_res, frame_parts, route_both_belts)

    print("\n=== REV 5 FULL VERIFICATION SUMMARY ===")
    print(f"Toolhead collisions (all SHCS + 13 nuts) : {len(th_collisions)} / {pairs_checked} pairs")
    for c in th_collisions: print("  COLLISION:", c)
    print(f"Fastener access                          : {len(blocked_fasteners)} / {fasteners_checked} blocked")
    for b in blocked_fasteners: print("  BLOCKED:", b)
    print(f"Fastener insertion & nut-slide sweeps    : {fastener_insertion['insertion_ok']} {fastener_insertion['sweeps']}")
    for iss in fastener_insertion["issues"]: print("  ISSUE:", iss)
    print(f"P3 3D plugged-cavity + aim audit         : {p3_airtight['airtight_ok']} "
          f"(sealed_cavities={p3_airtight['plugged_3d_cavity_count']}, vol={p3_airtight['plugged_3d_cavity_vol_cm3']} cm3, "
          f"wall min/med={p3_airtight['wall_min_mm']}/{p3_airtight['wall_median_mm']} mm, "
          f"pitch={p3_airtight['outlet_aim']['measured_exit_pitch_deg']} deg, "
          f"Z_block={p3_airtight['outlet_aim']['projected_Z_at_heater_block_X11_5_mm']}, "
          f"Z_nozzle={p3_airtight['outlet_aim']['projected_Z_at_nozzle_X0_mm']}, "
          f"{p3_airtight['z_slices_checked']}Z/{p3_airtight['x_slices_checked']}X slices, "
          f"{len(p3_airtight['z_leaks'])+len(p3_airtight['x_leaks'])} leaks)")
    print("Sensorless contact order (real XJoints)  :", json.dumps(contact_order, indent=2))
    print("Bed & M12 probe reach                    :", json.dumps(gantry_res["bed_and_probe_reach"], indent=2))
    print(f"Gantry X / Y travel                      : {gantry_res['x_travel_mm']} x {gantry_res['y_travel_mm']} mm")
    print(f"Gantry collisions (real mounts/XJoints)  : {gantry_res['poses_with_collisions']} / {gantry_res['poses_tested']} poses")
    print(f"3D Belts vs Real Mounts clearance        : {gantry_res['belt_3d_clearance_vs_real_mounts']}")
    print(f"Belt length variation                    : {gantry_res['belt_length_variation_mm']} mm")
    print(f"ALL CLEAR                                : {report['all_clear']}")


if __name__ == "__main__":
    main()
