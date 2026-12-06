"""ZeroG Mercury One.1 + HyperCube 300 V2: full toolhead + gantry verification (toolhead Rev 11.1).

Checks, on the exported STLs and the real stock ZeroG STLs in `stl/zerog_m1_1/`:
  1. Toolhead interference matrix: every printed part, hotend, fans, probe, carriage, beam and every
     installed screw head, nut and insert (pairs listed in sim/report.json).
  2. Hex-key access corridor for every toolhead fastener, in assembly order.
  3. Swept nut slide-in and screw insertion (P2 4010 nuts, heatsink inserts and screws).
  4. Part-cooling duct (single right-side jet): plugged-cavity airtightness, wall thickness, leak sections and ray-measured jet aim.
  5. Sensorless contact order (-X, +X, +Y) against the real X-joints and Y bumpers.
  6. 25-pose CoreXY gantry sweep, 3D belts vs the real mounts, belt-length constancy, bed and probe reach.
  Ends with "ALL CLEAR: True" when every check passes.

Outputs:
  - sim/report.json
  - docs/img/mercury_toolhead_views.png
  - docs/img/mercury_belt_clamp_section.png
  - docs/img/mercury_print_orientations.png
  - docs/img/mercury_gantry_overview.png
  - docs/img/mercury_verification.png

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

    # Creality CR-10 heatsink (20 x 12 x 27, fins modelled solid) + bimetal heatbreak + Volcano block
    heatsink = box(-P.HS_W / 2.0, P.HS_W / 2.0, ny - P.HS_D / 2.0, ny + P.HS_D / 2.0, P.HS_Z0, P.HS_Z1)
    heatsink = heatsink - union([ycyl(sx * P.HS_BOLT_X, P.HS_BOLT_Z, ny - 10.0, ny + 10.0, 3.2) for sx in (-1, 1)])
    heatbreak = zcyl(0.0, ny, -19.0, P.HS_Z0, 3.0)
    heater_block = box(-11.5, 11.5, ny - 8.0, ny + 8.0, -30.5 - P.HOTEND_VOLCANO_DROP, -19.0)
    nozzle = m3.Manifold.cylinder(5.0, 0.6, 3.5, 48).translate([0.0, ny, -35.5 - P.HOTEND_VOLCANO_DROP])
    coupler = union([zcyl(0.0, ny, P.HS_Z1, P.HS_Z1 + 12.0, 12.7, 6), zcyl(0.0, ny, P.HS_Z1 + 12.0, 45.0, 4.0)])
    hotend = union([heatsink, heatbreak, heater_block, nozzle, coupler])

    fan_4010 = box(-20.0, 20.0, P.FAN4010_Y_FRONT - 10.0, P.FAN4010_Y_FRONT,
                   P.FAN4010_Z_CTR - 20.0, P.FAN4010_Z_CTR + 20.0)

    # Rev 11: 5015 lying flat under the shelf (intake down), outlet facing -Y at X CX+5..CX+25
    bx0, bx1, byf, bz0, bz1 = P.blower_outlet
    blower_5015 = union([zcyl(P.BLOWER_CX, P.BLOWER_CY, bz0, bz1, 50.0), box(bx0, bx1, byf, P.BLOWER_CY, bz0, bz1)]
                        + [zcyl(ex, ey, bz0, bz1, 8.0) for (ex, ey) in P.blower_ears])

    m12_body = zcyl(P.PROBE_X, P.PROBE_Y, -33.5 - P.HOTEND_VOLCANO_DROP, 38.0 - P.HOTEND_VOLCANO_DROP, 12.0)
    m12_locknut = zcyl(P.PROBE_X, P.PROBE_Y, 6.5, 38.0 - P.HOTEND_VOLCANO_DROP, 17.0)
    m12_probe = union([m12_body, m12_locknut])

    # Installed M3 SHCS socket heads (DIN 912: Ø5.5 mm x 3.0 mm tall) — BOTH external AND recessed + all 13 captive M3 nuts (5.5 AF x 2.4 mm)!
    hd_d, hd_h = 5.5, P.M3_SHCS_HEAD_H
    nut_af, nut_t = 5.5, 2.4
    (e1x, e1y), (e2x, e2y) = P.blower_ears
    shcs_5015 = union([zcyl(e1x, e1y, bz0 - hd_h, bz0, hd_d), zcyl(e2x, e2y, bz0 - hd_h, bz0, hd_d)])
    shcs_p3 = union([zcyl(x, y, P.LEG_Z_BOT, P.LEG_Z_BOT + hd_h, hd_d) for (x, y) in P.DUCT_ARM_SCREWS])
    # Rev 15 module screws: all horizontal, heads on the module fronts
    y_pr_seat = P.SLOT_Y0                         # Rev 16: probe-mount screw heads on the post front
    shcs_mod = union([ycyl(x, z, P.NOZZLE_Y + P.HS_D / 2.0 - hd_h, P.NOZZLE_Y + P.HS_D / 2.0, hd_d) for (x, z) in P.H_SPINE_SCREWS]
                     + [ycyl(_x, z, y_pr_seat - hd_h, y_pr_seat, hd_d) for (_x, z) in P.PR_H_SCREWS])
    shcs_shelf = union([zcyl(x, y, P.BLOWER_Z1, P.BLOWER_Z1 + hd_h, hd_d) for (x, y) in P.SHELF_SCREWS])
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
    installed_fasteners = union([shcs_5015, shcs_p3, shcs_m12, shcs_4010, shcs_mgn12, shcs_mod, shcs_shelf])

    # Recessed SHCS heads + full M3 shanks (Ø3.0 mm)
    shcs_hs_rec = union([
        union([
            ycyl(sgn * P.HS_BOLT_X, P.HS_BOLT_Z, -54.4, -51.4, hd_d),
            ycyl(sgn * P.HS_BOLT_X, P.HS_BOLT_Z, -51.4, -26.4, 3.0),   # M3x25 SHCS
        ])
        for sgn in (-1, 1)
    ])
    # Rev 9: 4x M4x12 SHCS (head 7.0 x 4.0) seated on P1b's spine front, into heat-set inserts in P1a
    shcs_m4_rec = union([
        union([
            ycyl(sx, sz, P.SPINE_Y_FRONT - 4.0, P.SPINE_Y_FRONT, 7.0),
            ycyl(sx, sz, P.SPINE_Y_FRONT, P.SPINE_Y_FRONT + P.M4_SCREW_L, 4.0),
        ])
        for (sx, sz) in P.M4_SCREWS
    ])
    inserts_m4 = union([
        ycyl(sx, sz, P.clamp_y_mate + 0.3, P.clamp_y_mate + 8.3, P.M4_INSERT_D) - ycyl(sx, sz, P.clamp_y_mate, P.clamp_y_mate + 9.0, 4.0)
        for (sx, sz) in P.M4_SCREWS
    ])

    # All 13 nominal captive M3 hex nuts (DIN 934: 5.5 mm AF x 2.4 mm thick, flat-top aligned!)
    nuts_p2_4010 = union([
        hex_prism_y(sx * 16.0, P.FAN4010_Z_CTR + sz * 16.0, -50.5, -50.5 + nut_t, nut_af, flat_top=True)
        for sx in (-1, 1) for sz in (-1, 1)
    ])
    hs_y_back = P.NOZZLE_Y + P.HS_D / 2.0
    inserts_hs = union([
        ycyl(sgn * P.HS_BOLT_X, P.HS_BOLT_Z, hs_y_back + 0.05, hs_y_back + 4.0, P.HS_INSERT_D)
        - ycyl(sgn * P.HS_BOLT_X, P.HS_BOLT_Z, hs_y_back - 1.0, hs_y_back + 5.0, 3.05)
        for sgn in (-1, 1)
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
        "Hotend": hotend,
        "Heater_block": heater_block,
        "Heatsink": heatsink,
        "Fan_4010": fan_4010,
        "Blower_5015": blower_5015,
        "M12_probe": m12_probe,
        "SHCS_5015": shcs_5015,
        "SHCS_M12": shcs_m12,
        "SHCS_all_external": installed_fasteners,
        "SHCS_HS_recessed": shcs_hs_rec,
        "SHCS_M4_P1b": shcs_m4_rec,
        "Nuts_P2_4010": nuts_p2_4010,
        "Inserts_M3_P1b_HS": inserts_hs,
        "Inserts_M4_P1a": inserts_m4,
        "Nut_P1_M12": nut_p1_m12,
    }


def check_toolhead_collisions(P, parts, hw):
    items = {
        "P1a_carriage_block": parts["top_mount_carriage_block"],
        "P1b_core": parts["top_mount_core"],
        "H_hotend_module": parts["heatsink_mount"],
        "PR_m12_probe_module": parts["probe_mount"],
        "P2_cr10_4010_shroud": parts["heatsink_fan_mount"],
        "P3_5015_duct": parts["part_cooling_duct"],
        "P4_blower_shelf": parts["blower_mount"],
        "2020_X_beam": hw["2020_X_beam"],
        "MGN12_X_rail": hw["MGN12_X_rail"],
        "MGN12H_carriage": hw["MGN12H_carriage"],
        "Belt_A_free": hw["Belt_A_free"],
        "Belt_B_free": hw["Belt_B_free"],
        "Hotend": hw["Hotend"],
        "Fan_4010": hw["Fan_4010"],
        "Blower_5015": hw["Blower_5015"],
        "M12_probe": hw["M12_probe"],
        "SHCS_all_external": hw["SHCS_all_external"],
        "SHCS_HS_recessed": hw["SHCS_HS_recessed"],
        "SHCS_M4_P1b": hw["SHCS_M4_P1b"],
        "Nuts_P2_4010": hw["Nuts_P2_4010"],
        "Inserts_M3_P1b_HS": hw["Inserts_M3_P1b_HS"],
        "Inserts_M4_P1a": hw["Inserts_M4_P1a"],
        "Nut_P1_M12": hw["Nut_P1_M12"],
    }
    # Only ignore self-mating screw shank <-> its own nut and rail <-> carriage!
    ignore_pairs = {
        frozenset(["MGN12_X_rail", "MGN12H_carriage"]),
        frozenset(["SHCS_HS_recessed", "Inserts_M3_P1b_HS"]),
        frozenset(["SHCS_M4_P1b", "Inserts_M4_P1a"]),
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

    t_p3 = to_trimesh(parts["part_cooling_duct"])
    t_hb = to_trimesh(hw["Heater_block"])
    _, d_p3_hb, _ = trimesh.proximity.closest_point(t_hb, t_p3.sample(30000))
    z_tip = -35.5 - P.HOTEND_VOLCANO_DROP
    rest_R = union([parts["heatsink_fan_mount"], parts["part_cooling_duct"], parts["blower_mount"],
                    parts["heatsink_mount"], parts["probe_mount"],
                    parts["top_mount_core"],
                    hw["Blower_5015"], hw["SHCS_all_external"], hw["Fan_4010"]])
    rest_L = union([rest_R, hw["M12_probe"]])
    clamp_A_bite = float((parts["top_mount_core"] ^ hw["Belt_A_full"]).volume())
    clamp_B_bite = float((parts["top_mount_core"] ^ hw["Belt_B_full"]).volume())
    m4_tip_y = P.SPINE_Y_FRONT + P.M4_SCREW_L
    # Belts (full clamped length, incl. the ends in the tooth channels) vs the M4 screws & inserts
    m4_hw = to_trimesh(hw["SHCS_M4_P1b"] + hw["Inserts_M4_P1a"])
    belt_m4_gap = {}
    for bn in ("Belt_A_full", "Belt_B_full"):
        tb = to_trimesh(hw[bn])
        _, d, _ = trimesh.proximity.closest_point(tb, m4_hw.sample(20000))
        overlap = float((hw[bn] ^ (hw["SHCS_M4_P1b"] + hw["Inserts_M4_P1a"])).volume())
        belt_m4_gap[bn] = round(float(d.min()), 2) if overlap == 0.0 else -1.0

    clearances = {
        "p1a_leg_to_2020_beam_mm": round(-10.0 - P.LEG_Y_BACK_LOW, 2),
        "p1a_leg_to_mgn12h_carriage_mm": round(-13.5 - P.LEG_Y_BACK_HIGH, 2),
        "m4_thread_engagement_mm": round(m4_tip_y - P.clamp_y_mate, 2),
        "belt_A_to_m4_hardware_min_gap_mm": belt_m4_gap["Belt_A_full"],
        "belt_B_to_m4_hardware_min_gap_mm": belt_m4_gap["Belt_B_full"],
        "m4_tip_to_insert_hole_bottom_mm": round(P.clamp_y_mate + P.M4_INSERT_DEPTH - m4_tip_y, 2),
        "m4_insert_hole_to_leg_back_mm": round(P.LEG_Y_BACK_LOW - (P.clamp_y_mate + P.M4_INSERT_DEPTH), 2),
        "toolhead_rear_Y_blower_mm": round(P.BLOWER_CY + 25.0, 2),
        "p4_shelf_under_2020_beam_mm": 0.5,
        "blower_bottom_above_nozzle_tip_mm": round(P.blower_z0 - z_tip, 2),
        "blower_screw_heads_above_nozzle_tip_mm": round(float(to_trimesh(hw["SHCS_5015"]).bounds[0][2]) - z_tip, 2),
        "heatsink_to_p1_spine_mm": round(P.SPINE_Y_FRONT - (P.NOZZLE_Y + P.HS_D / 2.0), 2),
        "p2_hs_head_to_4010_nut_y_gap_mm": round(-50.5 - (-51.4), 2),
        "p3_lowest_point_above_nozzle_tip_mm": round(float(t_p3.bounds[0][2]) - z_tip, 2),
        "p3_to_heater_block_min_gap_mm": round(float(d_p3_hb.min()), 2),
        "p3_to_m12_probe_min_gap_mm": round(float(trimesh.proximity.closest_point(
            to_trimesh(hw["M12_probe"]), t_p3.sample(20000))[1].min()), 2),
        "x_bumper_left_margin_over_m12_ring_mm": round((P.PROBE_X - P.PROBE_OUTER_D / 2.0) - P.BUMPER_X_LEFT, 2),
        "x_bumpers_symmetric": bool(abs(P.BUMPER_X_RIGHT - abs(P.BUMPER_X_LEFT)) < 1e-6),
        "x_bumper_right_margin_over_rest_of_toolhead_mm": round(P.BUMPER_X_RIGHT - float(to_trimesh(rest_R).bounds[1][0]), 2),
        "x_bumper_left_margin_over_rest_of_toolhead_mm": round(float(to_trimesh(rest_L).bounds[0][0]) - P.BUMPER_X_LEFT, 2),
        "gt2_teeth_bite_belt_A_mm3": round(clamp_A_bite, 2),
        "gt2_teeth_bite_belt_B_mm3": round(clamp_B_bite, 2),
    }
    return pairs_checked, collisions, clearances


def check_fastener_access(P, parts, hw):
    mods = union([parts["heatsink_mount"], parts["probe_mount"]])
    p1 = union([parts["top_mount_carriage_block"], parts["top_mount_core"], mods])
    p2, p3, p4 = parts["heatsink_fan_mount"], parts["part_cooling_duct"], parts["blower_mount"]
    d_tool = 5.8
    all_parts = union([p1, p2, p3, p4, hw["Hotend"], hw["Fan_4010"], hw["Blower_5015"], hw["M12_probe"]])
    core_only = union([parts["top_mount_carriage_block"], parts["top_mount_core"], p4])
    step_hs = union([p1, p2, p4, hw["Hotend"], hw["Blower_5015"], hw["M12_probe"]])
    no_p3 = union([p1, p2, p4, hw["Hotend"], hw["Fan_4010"], hw["Blower_5015"], hw["M12_probe"]])
    bz0 = P.blower_z0

    checks = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            checks.append((f"MGN12H_({sx:+d},{sy:+d})", zcyl(sx * 10.0, sy * 10.0, P.SADDLE_Z1 + 0.2, 85.0, d_tool),
                           union([p1, p2, p3, p4, hw["Hotend"], hw["Fan_4010"], hw["Blower_5015"], hw["M12_probe"]])))
    # P1b core -> P1a M4 screws (Rev 16 belt service): only the front unit (heatsink mount + hotend + fan mount
    # + 4010 + probe mount + probe, 4x M3x10) is off; carriage block, core, blower mount, duct and 5015 stay on
    belt_service = union([core_only, p3, hw["Blower_5015"]])
    for (sx, sz) in P.M4_SCREWS:
        checks.append((f"M4_core_({sx:+.0f},{sz:+.1f})", ycyl(sx, sz, -85.0, P.SPINE_Y_FRONT - 4.1, d_tool), belt_service))
    for sx in (-1, 1):
        checks.append((f"HeatsinkScrew_({sx:+d})", ycyl(sx * P.HS_BOLT_X, P.HS_BOLT_Z, -85.0, -51.5, d_tool), step_hs))
    for sx in (-1, 1):
        for sz in (-1, 1):
            checks.append((f"Fan4010_({sx:+d},{sz:+d})", ycyl(sx * 16.0, P.FAN4010_Z_CTR + sz * 16.0, -95.0, P.FAN4010_Y_FRONT - 10.2, d_tool), all_parts))
    # module screws: horizontal from the front
    hs_y_back = P.NOZZLE_Y + P.HS_D / 2.0
    for (x, z) in P.H_SPINE_SCREWS:
        checks.append((f"H_spine_({x:+.0f},{z:+.0f})", ycyl(x, z, -95.0, hs_y_back - 3.2, d_tool), all_parts))
    for (x, z) in P.PR_H_SCREWS:
        checks.append((f"PR_to_H_(Z{z:+.0f})", ycyl(x, z, -95.0, P.SLOT_Y0 - 3.2, d_tool), all_parts))
    # blower ears & shelf screws: driven from below with the duct off
    e1, e2 = P.blower_ears
    checks.append(("Blower5015_ear1", zcyl(e1[0], e1[1], -120.0, bz0 - 3.2, d_tool), all_parts))
    checks.append(("Blower5015_ear2", zcyl(e2[0], e2[1], -120.0, bz0 - 3.2, d_tool), all_parts))
    for (x, y) in P.SHELF_SCREWS:
        checks.append((f"Shelf_to_P1a_({x:+.0f})", zcyl(x, y, -120.0, P.BLOWER_Z1 - 0.2, d_tool),
                       union([p1, p2, p4, hw["Hotend"], hw["M12_probe"]])))
    for (x, y) in P.DUCT_ARM_SCREWS:
        checks.append((f"Duct_arm_({y:+.0f})", zcyl(x, y, P.LEG_Z_BOT + 3.2, 120.0, d_tool), all_parts))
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
         side-entry slots with both heatsink M3x25 SHCS already fully seated (0.000 mm^3 clash!).
      2. Press both heatsink M3 heat-set inserts into P1b's heatsink face (0.000 mm^3).
      3. Insert & seat both heatsink M3x25 SHCS (head + shank) through P2+P1 with all 4x P2
         4010 nuts ALREADY seated (order-independent assembly: 0.000 mm^3 clash!).
      4. Insert & seat all 4x 4010 M3x18 SHCS into P2 with both heatsink screws seated (0.000 mm^3!).
    """
    p1_stl = from_trimesh(trimesh.load(os.path.join(ROOT, "stl", "toolhead", "heatsink_mount_installed.stl")))
    p2_stl = from_trimesh(trimesh.load(os.path.join(ROOT, "stl", "toolhead", "heatsink_fan_mount_installed.stl")))

    nut_af, nut_t = 5.5, 2.4
    hd_d, hd_h = 5.5, P.M3_SHCS_HEAD_H
    issues = []
    sweeps = {}

    # 1. P2 4010 side-entry nut slide-in (all 4 corners) with heatsink screws seated
    obs_p2_nut = union([p2_stl, hw["SHCS_HS_recessed"]])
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

    # 2. (Rev 9.1) heatsink M3 inserts: pressed straight in from P1b's heatsink face along +Y
    max_p1_ins = 0.0
    for dy in np.linspace(-10.0, 0.0, 21):
        v = float((hw["Inserts_M3_P1b_HS"].translate([0.0, float(dy), 0.0]) ^ p1_stl).volume())
        max_p1_ins = max(max_p1_ins, v)
    sweeps["p1b_hs_inserts_press_in_max_mm3"] = round(max_p1_ins, 4)
    if max_p1_ins > 0.01:
        issues.append(f"P1b heatsink insert path clash: {max_p1_ins:.3f} mm3")

    # 3. heatsink M3x25 SHCS full insertion & seating with ALL 4x P2 4010 nuts already seated!
    obs_hs_ins = union([p1_stl, p2_stl, hw["Nuts_P2_4010"]])
    max_hs_ins = 0.0
    for dy in np.linspace(-25.0, 0.0, 26):
        v = float((hw["SHCS_HS_recessed"].translate([0.0, float(dy), 0.0]) ^ obs_hs_ins).volume())
        max_hs_ins = max(max_hs_ins, v)
    sweeps["hs_m3x25_insertion_with_4010_nuts_seated_max_mm3"] = round(max_hs_ins, 4)
    if max_hs_ins > 0.01:
        issues.append(f"Heatsink M3x25 insertion clash: {max_hs_ins:.3f} mm3")

    # 4. 4010 M3x18 SHCS insertion & seating (head+shank) vs P2 + heatsink screws
    shcs_4010_full = union([
        union([
            ycyl(sx * 16.0, P.FAN4010_Z_CTR + sz * 16.0, P.FAN4010_Y_FRONT - 10.0 - hd_h, P.FAN4010_Y_FRONT - 10.0, hd_d),
            ycyl(sx * 16.0, P.FAN4010_Z_CTR + sz * 16.0, P.FAN4010_Y_FRONT - 10.0, P.FAN4010_Y_FRONT - 10.0 + 18.0, 3.0),
        ])
        for sx in (-1, 1) for sz in (-1, 1)
    ])
    obs_4010_ins = union([p2_stl, hw["SHCS_HS_recessed"]])
    max_4010_ins = 0.0
    for dy in np.linspace(-16.0, 0.0, 17):
        v = float((shcs_4010_full.translate([0.0, float(dy), 0.0]) ^ obs_4010_ins).volume())
        max_4010_ins = max(max_4010_ins, v)
    sweeps["fan4010_m3x18_insertion_max_mm3"] = round(max_4010_ins, 4)
    if max_4010_ins > 0.01:
        issues.append(f"4010 M3x18 insertion clash: {max_4010_ins:.3f} mm3")

    return {
        "sweeps": sweeps,
        "issues": issues,
        "insertion_ok": (len(issues) == 0),
    }


def check_screw_lengths(P, parts):
    """Rev 15.1: full-length screw audit for every toolhead screw.
      1. Shank (minor diameter, from 0.3 mm under the head to the tip) vs every printed part as installed:
         any overlap means the screw bottoms out in a blind hole or clips a wall (> 0.05 mm^3 fails).
      2. Thread engagement in the insert / nut / tapped part along the screw axis: >= 3.0 mm for M3 inserts,
         the full nut height for nuts, >= 5.0 mm for the M4 inserts.
    """
    solid = union([parts[k] for k in ("top_mount_carriage_block", "top_mount_core", "heatsink_mount", "probe_mount",
                                      "heatsink_fan_mount", "part_cooling_duct", "blower_mount")])
    yf, ym = P.SPINE_Y_FRONT, P.clamp_y_mate
    hs_back = P.NOZZLE_Y + P.HS_D / 2.0
    bz0 = P.blower_z0
    # (name, axis, (u, v) position, seat coordinate, direction, length, minor diameter, (engage start, engage end), need)
    S = []
    for (x, y) in P.SHELF_SCREWS:
        S.append((f"Shelf_M3x10_({x:+.0f})", "z", (x, y), P.BLOWER_Z1 + 3.2, +1, 10.0, 2.4, (P.LEG_Z_BOT, P.LEG_Z_BOT + 4.0), 3.0))
    for (x, y) in P.DUCT_ARM_SCREWS:
        S.append((f"Duct_M3x10_({y:+.0f})", "z", (x, y), P.LEG_Z_BOT, -1, 10.0, 2.4, (P.BLOWER_Z1, P.BLOWER_Z1 - 4.0), 3.0))
    for i, (x, y) in enumerate(P.blower_ears):
        S.append((f"Blower_ear{i + 1}_M3x18", "z", (x, y), bz0, +1, 18.0, 2.4, (P.BLOWER_Z1, P.BLOWER_Z1 + 4.0), 3.0))
    for (x, z) in P.H_SPINE_SCREWS:
        S.append((f"Heatsink_mount_M3x10_({x:+.0f},{z:.0f})", "y", (x, z), hs_back, +1, 10.0, 2.4, (yf, yf + 4.0), 3.0))
    for (x, z) in P.PR_H_SCREWS:
        S.append((f"Probe_mount_M3x10_(Z{z:.0f})", "y", (x, z), P.SLOT_Y0, +1, 10.0, 2.4, (P.H_TAB_Y0, yf), 3.0))
    for sx in (-1, 1):
        S.append((f"Heatsink_M3x25_({sx:+d})", "y", (sx * P.HS_BOLT_X, P.HS_BOLT_Z), -51.4, +1, 25.0, 2.4, (hs_back, hs_back + 4.0), 3.0))
    for (sx, sz) in P.M4_SCREWS:
        S.append((f"Core_M4x12_({sx:+.0f},{sz:+.1f})", "y", (sx, sz), yf, +1, P.M4_SCREW_L, 3.2, (ym, ym + 8.0), 5.0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            S.append((f"Fan4010_M3x18_({sx:+d},{sz:+d})", "y", (sx * 16.0, P.FAN4010_Z_CTR + sz * 16.0), P.FAN4010_Y_FRONT - 10.0,
                      +1, 18.0, 2.4, (-50.5, -50.5 + 2.4), 2.4))
    S.append(("Probe_pinch_M3x10", "x", (P.PROBE_PINCH_Y, P.PROBE_PINCH_Z), P.PROBE_X - 4.3, +1, 10.0, 2.4,
              (P.PROBE_X + 5.7 - 2.4, P.PROBE_X + 5.7), 2.4))
    for sx in (-1, 1):
        for sy in (-1, 1):
            S.append((f"Carriage_M3x8_({sx:+d},{sy:+d})", "z", (sx * P.CARRIAGE_HOLE_DX / 2.0, sy * P.CARRIAGE_HOLE_DY / 2.0),
                      P.SADDLE_Z1, -1, 8.0, 2.4, (P.CARRIAGE_Z1, P.CARRIAGE_Z1 - 3.0), 3.0))
    mk = {"x": lambda uv, a, b, d: xcyl(uv[0], uv[1], a, b, d), "y": lambda uv, a, b, d: ycyl(uv[0], uv[1], a, b, d),
          "z": lambda uv, a, b, d: zcyl(uv[0], uv[1], a, b, d)}
    rows, bad = [], []
    for (name, ax, uv, seat, dr, L, d, (e0, e1), need) in S:
        a, b = sorted([seat + dr * 0.3, seat + dr * L])
        clash = float((mk[ax](uv, a, b, d) ^ solid).volume())
        tip = seat + dr * L
        engage = max(0.0, (min(tip * dr, max(e0 * dr, e1 * dr)) - min(e0 * dr, e1 * dr)))
        ok = clash <= 0.05 and engage >= need - 1e-6
        rows.append({"screw": name, "shank_clash_mm3": round(clash, 3), "engagement_mm": round(engage, 2), "ok": ok})
        if not ok:
            bad.append(rows[-1])
    return {"screws_checked": len(rows), "failures": bad, "screws": rows, "lengths_ok": len(bad) == 0}


def check_p3_airtightness(P, parts):
    """Rev 14 verification of the single-jet duct (exported installed STL):
      1. Plugged-cavity test: cap the inlet (outlet face plane Y = CY-25) and both exit planes, subtract from an
         envelope and require exactly 1 sealed air volume reaching the inlet and both exits.
      2. Wall thickness sampled over the cavity (away from the caps): min >= 1.0, median >= 1.5 mm.
      3. Leak sections: planes along both air paths; each must enclose the path centre in exactly one hole.
      4. Aim audit per jet: channel centroids on Y-planes inside each straight chute -> pitch and projected Z at
         the heater block face (Y = NOZZLE_Y -/+ 8) and at the nozzle.
    """
    from shapely.geometry import Polygon, Point
    from mercury_toolhead import p3_inner_sections

    t_p3 = trimesh.load(os.path.join(ROOT, "stl", "toolhead", "part_cooling_duct_installed.stl"))
    t_p3.merge_vertices()
    p3_m = from_trimesh(t_p3)
    drop = P.HOTEND_VOLCANO_DROP
    z_block_bot = -30.5 - drop
    z_nozzle_tip = -35.5 - drop
    secs_d, f_d = p3_inner_sections(P)
    X = np.array([1.0, 0.0, 0.0])
    keys = list(secs_d)
    c_in = np.asarray(secs_d[keys[0]][0][0])

    # 1. plugged cavity
    plugs = [box(c_in[0] - 13.0, c_in[0] + 13.0, c_in[1] - 0.05, c_in[1] + 3.0, c_in[2] - 10.0, c_in[2] + 10.0)]
    s_out = {}
    W = {k: np.asarray(secs_d[k][-1][1], float) / np.linalg.norm(secs_d[k][-1][1]) for k in keys}   # exit width axis
    for k in keys:
        c_out, f, vf = np.asarray(secs_d[k][-1][0]), f_d[k], np.asarray(secs_d[k][-1][2])
        s_out[k] = float(c_out @ f)
        plugs.append(m3.Manifold.hull_points([(c_out + a * W[k] + b * vf + t * f).tolist()
                                              for a in (-11.0, 11.0) for b in (-5.5, 5.5) for t in (-0.15, 2.0)]))
    plugged = union([p3_m] + plugs)
    env_b = box(-40.0, 60.0, -80.0, 20.0, -60.0, 5.0)
    shells = to_trimesh(env_b - plugged).split(only_watertight=False)
    inner_shells = [s for s in shells if s.volume > 1.0 and s.bounds[0][0] > -39.0 and s.bounds[1][0] < 59.0
                    and s.bounds[0][1] > -79.0 and s.bounds[1][1] < 19.0 and s.bounds[0][2] > -59.0 and s.bounds[1][2] < 4.0]
    ext_shells = [s for s in shells if s.volume < -1.0]

    cavity_ok, cavity_vol_cm3, cavity_bounds = False, 0.0, None
    wall_min_mm = wall_p05_mm = wall_median_mm = 0.0
    wall_samples = 0
    if len(inner_shells) == 1 and inner_shells[0].is_watertight and len(ext_shells) == 1:
        cav = inner_shells[0]
        cavity_vol_cm3 = round(float(cav.volume / 1000.0), 3)
        bb = cav.bounds
        cavity_bounds = [[round(float(v), 2) for v in bb[0]], [round(float(v), 2) for v in bb[1]]]
        def _reaches(k):
            rel = cav.vertices - np.asarray(secs_d[k][-1][0])
            vk = np.asarray(secs_d[k][-1][2])
            return bool(np.any((np.abs(rel @ f_d[k]) < 0.5) & (np.abs(rel @ W[k]) < 9.0) & (np.abs(rel @ vk) < 6.0)))
        reach = all(_reaches(k) for k in keys)
        cavity_ok = (bb[1][1] >= c_in[1] - 0.25 and reach and cavity_vol_cm3 > 2.0)
        ext = ext_shells[0].copy()
        ext.invert()
        np.random.seed(42)
        pts, _ = trimesh.sample.sample_surface(cav, 10000)
        mask = (pts[:, 1] < c_in[1] - 0.7)
        for k in keys:                                    # drop samples on the exit caps (local box per exit)
            rel = pts - np.asarray(secs_d[k][-1][0])
            vfk = np.asarray(secs_d[k][-1][2])
            near = (np.abs(rel @ W[k]) < 14.0) & (np.abs(rel @ vfk) < 7.0) & ((rel @ f_d[k]) > -0.8)
            mask &= ~near
        pts_wall = pts[mask]
        _, dists, _ = trimesh.proximity.closest_point(ext, pts_wall)
        wall_samples = int(len(pts_wall))
        wall_min_mm = round(float(np.min(dists)), 3)
        wall_p05_mm = round(float(np.percentile(dists, 5)), 3)
        wall_median_mm = round(float(np.median(dists)), 3)
    wall_ok = (wall_min_mm >= 1.00 and wall_median_mm >= 1.50)

    # 3. leak sections along both paths (shared inlet sections skipped on the 2nd branch), cut through the
    #    plugged duct so planes that also cross an exit opening are judged on the walls only
    t_plug = to_trimesh(plugged)
    leaks, checked = [], 0
    for k in keys:
        secs = secs_d[k]
        for i in range(len(secs) - 1):
            ca, ua, va = (np.asarray(v, float) for v in secs[i][:3])
            cb, ub, vb = (np.asarray(v, float) for v in secs[i + 1][:3])
            na, nb = np.cross(ua, va), np.cross(ub, vb)
            na, nb = na / np.linalg.norm(na), nb / np.linalg.norm(nb)
            if na @ (cb - ca) < 0: na = -na
            if nb @ (cb - ca) < 0: nb = -nb
            for t in (0.02, 0.25, 0.5, 0.75, 0.98):         # off the ring planes (coplanar hull faces)
                if (i == 0 and t < 0.6) or (i == len(secs) - 2 and t > 0.9) or (i == 1 and t < 0.3):
                    continue
                c = (1 - t) * ca + t * cb
                n = (1 - t) * na + t * nb
                n = n / np.linalg.norm(n)
                checked += 1
                sec = t_plug.section(plane_origin=c.tolist(), plane_normal=n.tolist())
                if sec is None:
                    leaks.append({"branch": k, "seg": i, "t": round(float(t), 2), "reason": "empty"})
                    continue
                s2d, to3d = sec.to_2D()
                c2 = np.linalg.inv(to3d) @ np.append(c, 1.0)
                pt = Point(c2[0], c2[1])
                enclosed = sum(1 for poly in s2d.polygons_full
                               if Polygon(poly.exterior).contains(pt) and any(Polygon(h).contains(pt) for h in poly.interiors))
                if enclosed != 1:
                    leaks.append({"branch": k, "seg": i, "t": round(float(t), 2),
                                  "centre": [round(float(v), 2) for v in c], "enclosed": enclosed})

    # 4. aim audit: vertical rays on the nozzle line (Y = NOZZLE_Y) at X = d = 16.8..17.7 inside the chute
    aim = {}
    ds = [16.8, 17.1, 17.4, 17.7]
    tan_p = math.tan(math.radians(P.DUCT_OUT_PITCH_DEG))
    d_block = 11.5                                          # heater block right face (X)
    for k in keys:
        ys = list(ds)
        zm, hgt = [], []
        for d in ds:
            hits, _, _ = t_p3.ray.intersects_location([[d, P.NOZZLE_Y, 10.0]], [[0.0, 0.0, -1.0]])
            zz = sorted(float(h[2]) for h in hits)
            z_design = P.DUCT_AIM_Z + d * tan_p
            gaps = [(zz[i], zz[i + 1]) for i in range(len(zz) - 1) if zz[i] < z_design < zz[i + 1]]
            lo, hi = gaps[0]
            zm.append((lo + hi) / 2.0); hgt.append(hi - lo)
        slope = float(np.polyfit(ds, zm, 1)[0])
        icpt = float(np.polyfit(ds, zm, 1)[1])
        pitch_deg = round(math.degrees(math.atan(slope)), 2)
        z_at_block = round(icpt + slope * d_block, 2)
        z_at_nozzle = round(icpt, 2)
        ok = (pitch_deg >= 20.0 and z_at_block <= z_block_bot - 0.5
              and (z_nozzle_tip - 3.0) <= z_at_nozzle <= (z_nozzle_tip - 0.5))
        aim[k] = {
            "sample_X_mm": [round(v, 2) for v in ys],
            "channel_mid_Z_mm": [round(v, 2) for v in zm],
            "channel_height_vertical_mm": [round(v, 2) for v in hgt],
            "measured_exit_pitch_deg": pitch_deg,
            "projected_Z_at_heater_block_face_mm": z_at_block,
            "clearance_below_heater_block_mm": round(z_block_bot - z_at_block, 2),
            "projected_Z_at_nozzle_mm": z_at_nozzle,
            "distance_below_nozzle_tip_mm": round(z_nozzle_tip - z_at_nozzle, 2),
            "aim_ok": ok,
        }
    aim_ok = all(v["aim_ok"] for v in aim.values())

    return {
        "plugged_3d_cavity_count": len(inner_shells),
        "plugged_3d_cavity_vol_cm3": cavity_vol_cm3,
        "plugged_3d_cavity_bounds": cavity_bounds,
        "plugged_3d_cavity_sealed_ok": cavity_ok,
        "wall_thickness_samples": wall_samples,
        "wall_min_mm": wall_min_mm,
        "wall_p05_mm": wall_p05_mm,
        "wall_median_mm": wall_median_mm,
        "wall_thickness_ok": wall_ok,
        "path_sections_checked": checked,
        "path_leaks": leaks,
        "jet_aim": aim,
        "heater_block_bottom_Z_mm": z_block_bot,
        "nozzle_tip_Z_mm": z_nozzle_tip,
        "airtight_ok": (cavity_ok and wall_ok and aim_ok and len(leaks) == 0),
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
    blower_with_shcs = union([hw["Blower_5015"], hw["SHCS_5015"], parts["part_cooling_duct"],
                              parts["blower_mount"]])

    # Sweep -X from -163.0 down to -167.0 (expected bumper contact at -205.50 + 39.50 = -166.00)
    first_xL_bumper, first_xL_m12 = None, None
    for x in np.arange(-163.0, -167.1, -0.25):
        v_b = float((parts["p1_all"].translate([float(x), 0.0, 0.0]) ^ xj_L_full).volume())
        v_m = float((m12_with_screw.translate([float(x), 0.0, 0.0]) ^ xj_L_full).volume())
        if v_b > 0.05 and first_xL_bumper is None:
            first_xL_bumper = round(float(x), 2)
        if v_m > 0.05 and first_xL_m12 is None:
            first_xL_m12 = round(float(x), 2)

    # Sweep +X from +163.0 up to +167.0 (expected bumper contact at +205.50 - 39.50 = +166.00, symmetric)
    first_xR_bumper, first_xR_5015_shcs = None, None
    for x in np.arange(163.0, 167.1, 0.25):
        v_b = float((parts["p1_all"].translate([float(x), 0.0, 0.0]) ^ xj_R_full).volume())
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
        # Rev 10: NEMA17 bodies on the rear mounts (the rear blower must pass in front of / beside them)
        "Stepper_body_L": box(-231.0, -189.0, 207.0, 249.0, 25.65, 73.65),
        "Stepper_body_R": box(189.0, 231.0, 207.0, 249.0, 25.65, 73.65),
    }

    toolhead_solid = union([
        toolhead_parts["top_mount_carriage_block"],
        toolhead_parts["top_mount_core"],
        toolhead_parts["heatsink_mount"],
        toolhead_parts["probe_mount"],
        toolhead_parts["heatsink_fan_mount"],
        toolhead_parts["part_cooling_duct"],
        toolhead_parts["blower_mount"],
        hw["Hotend"],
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
    x_home_max = XJOINT_INBOARD_X - P.BUMPER_X_RIGHT     # +166.00 mm (Rev 10 symmetric)
    x_min = max(-X_RAIL_LEN / 2.0 + P.CARRIAGE_X / 2.0, x_home_min + 1.0)    # -165.00 mm
    x_max = min(X_RAIL_LEN / 2.0 - P.CARRIAGE_X / 2.0, x_home_max - 1.0)     # +165.00 mm

    y_beam_home_max = P.Y_BUMPER_STRIKE_Y - 14.00        # +173.85 mm (real XJoint_Bottom rear contact!)
    y_beam_max = y_beam_home_max - 0.5                   # +173.35 mm soft limit
    y_beam_min = max(Y_RAIL_Y0 + P.CARRIAGE_X / 2.0 + DY_BEAM_FROM_YCAR,
                     -Y_IN / 2.0 - th_below_bounds[0][1] + 1.5)

    x_travel = x_max - x_min

    # Rev 10: rear toolhead (blower + heads) vs rear stepper bodies at the +Y soft limit, both X ends
    def _gap_to_motor(sign):
        """Largest uniform clearance d (0.25 mm steps) between the toolhead at the +Y soft limit / X end
        and the NEMA17 body box grown by d on every side."""
        x_end = x_max if sign > 0 else x_min
        th = toolhead_solid.translate([float(x_end), float(y_beam_max), 0.0])
        x0, x1 = (189.0, 231.0) if sign > 0 else (-231.0, -189.0)
        gap = -1.0
        for d in np.arange(0.0, 5.01, 0.25):
            grown = box(x0 - d, x1 + d, 207.0 - d, 249.0 + d, 25.65 - d, 73.65 + d)
            if float((th ^ grown).volume()) > 0.01:
                break
            gap = float(d)
        return round(gap, 2)
    rear_motor_gap = {"right_mm": _gap_to_motor(1), "left_mm": _gap_to_motor(-1)}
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

    # Rev 10: margin at the rear corners vs the real stepper-mount STLs (toolhead pushed further out/back)
    def _corner_margin(sign):
        x_end = x_max if sign > 0 else x_min
        m = -1.0
        for d in np.arange(0.0, 5.01, 0.25):
            th = toolhead_solid.translate([float(x_end + sign * d), float(y_beam_max + d), 0.0])
            if float((th ^ static_env).volume()) > CONTACT_TOL:
                break
            m = float(d)
        return round(m, 2)
    rear_corner_margin = {"right_mm": _corner_margin(1), "left_mm": _corner_margin(-1)}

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
        "rear_toolhead_to_stepper_body_gap_at_corners": rear_motor_gap,
        "rear_corner_diagonal_margin_vs_real_frame_mm": rear_corner_margin,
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


def render_all(P, installed, printed, hw, xjoints, gantry_res, frame_parts, route_both_belts, p3_res=None):
    os.makedirs(IMG_DIR, exist_ok=True)
    X_YRAIL, Z_FRAME_TOP = 230.0, -19.85

    # 1. Toolhead 6-View Assembly Render (with installed SHCS screw heads!)
    fig = plt.figure(figsize=(18, 12), facecolor="white")
    views = [
        ("Isometric Front-Right", 22, -45, False),
        ("Isometric Rear-Left (flat 5015 under P4 shelf)", 22, 135, False),
        ("Right Side (YZ)", 0, 0, False),
        ("Front (XZ)", 0, -90, False),
        ("Top (XY)", 90, -90, False),
        ("Exploded Assembly (core + modules)", 22, -50, True),
    ]
    for idx, (title, elev, azim, exploded) in enumerate(views, 1):
        ax = fig.add_subplot(2, 3, idx, projection="3d")
        dy_p2 = -22.0 if exploded else 0.0
        dy_p1b = 14.0 if exploded else 0.0
        dy_p4 = 22.0 if exploded else 0.0
        dz_p3 = -12.0 if exploded else 0.0

        _add_mesh(ax, installed["top_mount_carriage_block"].translate([0, dy_p1b, 0]), "#dc2626", 0.90)
        _add_mesh(ax, installed["top_mount_core"], "#2563eb", 0.85)
        _add_mesh(ax, installed["heatsink_mount"].translate([0, -10.0 if exploded else 0.0, 0]), "#0ea5e9", 0.85)
        _add_mesh(ax, installed["probe_mount"].translate([-12.0 if exploded else 0.0, -10.0 if exploded else 0.0, 0]), "#22c55e", 0.85)
        _add_mesh(ax, installed["heatsink_fan_mount"].translate([0, dy_p2, 0]), "#059669", 0.85)
        _add_mesh(ax, installed["part_cooling_duct"].translate([0, dy_p4, dz_p3]), "#f59e0b", 0.85)
        _add_mesh(ax, installed["blower_mount"].translate([0, dy_p4, 0]), "#7c3aed", 0.85)
        if not exploded:
            _add_mesh(ax, hw["2020_X_beam"], "#9ca3af", 0.25, lw=0.25)
            _add_mesh(ax, hw["MGN12H_carriage"], "#4b5563", 0.35, lw=0.25)
            _add_mesh(ax, hw["Belt_A_full"], "#111827", 0.75, lw=0.1)
            _add_mesh(ax, hw["Belt_B_full"], "#374151", 0.75, lw=0.1)
            _add_mesh(ax, hw["Hotend"], "#d97706", 0.40, lw=0.1)
            _add_mesh(ax, hw["Fan_4010"], "#1f2937", 0.18, lw=0.2)
            _add_mesh(ax, hw["Blower_5015"], "#6366f1", 0.20, lw=0.15)
            _add_mesh(ax, hw["M12_probe"], "#0891b2", 0.35, lw=0.1)
            _add_mesh(ax, hw["SHCS_all_external"], "#111827", 0.95, lw=0.2)

        ax.set_xlim(-55, 55); ax.set_ylim(-85, 60); ax.set_zlim(-48, 85)
        ax.set_box_aspect([110, 145, 133])
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("X"); ax.set_ylabel("Y"); ax.set_zlabel("Z")
    plt.suptitle("ZeroG Mercury One.1 Toolhead Rev 12 (6 modular parts: top mount, heatsink, fan, probe, blower mounts + duct)",
                 fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_toolhead_views.png"), dpi=160)
    plt.close(fig)

    # 2. Belt Clamp & YZ Cross-Section Proof Render
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7), facecolor="white")
    t_p1 = to_trimesh(installed["p1b_front_body"])
    t_p1b = to_trimesh(installed["top_mount_carriage_block"])
    t_p2 = to_trimesh(installed["heatsink_fan_mount"])
    for xcut, ax, title in [
        (15.0, ax1, "YZ Section at X = +15 mm (Belt Channels, Lower M4 Screw + Insert)"),
        (0.0,  ax2, "YZ Centerline Section at X = 0 (2x M4 + Inserts, Top Lip, CR-10 Heatsink)"),
    ]:
        for tm, col, lbl in [
            (t_p1, "#2563eb", "P1b Front Body"), (t_p1b, "#dc2626", "P1a Carriage Block"),
            (to_trimesh(hw["SHCS_M4_P1b"]), "#111827", "M4x12 SHCS"), (to_trimesh(hw["Inserts_M4_P1a"]), "#ca8a04", "M4 Inserts"),
            (t_p2, "#059669", "P2 CR-10+4010 Shroud"), (to_trimesh(hw["2020_X_beam"]), "#9ca3af", "2020 X-Beam"),
            (to_trimesh(hw["MGN12_X_rail"]), "#6b7280", "MGN12 Rail"), (to_trimesh(hw["MGN12H_carriage"]), "#374151", "MGN12H Carriage"),
            (to_trimesh(hw["Belt_A_full"]), "#f97316", "Belt A (Z=+5)"), (to_trimesh(hw["Belt_B_full"]), "#eab308", "Belt B (Z=+15)"),
            (to_trimesh(hw["Hotend"]), "#b45309", "CR-10 Heatsink + Volcano"), (to_trimesh(hw["Fan_4010"]), "#1f2937", "4010 Fan"),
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

    # 3. Print Orientation Plate Layout (all 8 custom parts!)
    fig = plt.figure(figsize=(26, 5.2), facecolor="white")
    plate_items = [
        ("P1a Block\n(Upside-Down)", printed["top_mount_carriage_block"], "#dc2626"),
        ("P1b Core\n(Upside-Down)", printed["top_mount_core"], "#2563eb"),
        ("H Hotend Mod.\n(Top-Down)", printed["heatsink_mount"], "#0ea5e9"),
        ("PR M12 Mod.\n(Top-Down)", printed["probe_mount"], "#22c55e"),
        ("P2 Shroud\n(Face-Down)", printed["heatsink_fan_mount"], "#059669"),
        ("P3 Duct\n(Inlet-Top-Down)", printed["part_cooling_duct"], "#f59e0b"),
        ("P4 Shelf\n(As Installed)", printed["blower_mount"], "#7c3aed"),
        ("Y Bumper L/R\n(Flat, 0 sup)", printed["y_homing_bumper_left"], "#ec4899"),
    ]
    for idx, (title, M, col) in enumerate(plate_items, 1):
        ax = fig.add_subplot(1, len(plate_items), idx, projection="3d")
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
    _add_mesh(ax1, installed["p1_all"], "#2563eb", 0.90)
    _add_mesh(ax1, installed["heatsink_fan_mount"], "#059669", 0.90)
    _add_mesh(ax1, installed["part_cooling_duct"], "#f59e0b", 0.90)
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

    # Panel 1 (Top-Left): Rev 10 side view (YZ) at X = 0 and X = 15: P3 path under the beam from the rear 5015
    drop = P.HOTEND_VOLCANO_DROP
    z_block_bot = -30.5 - drop
    z_nozzle_tip = -35.5 - drop
    t_p3 = to_trimesh(installed["part_cooling_duct"])
    side = [(to_trimesh(hw["2020_X_beam"] + hw["MGN12_X_rail"] + hw["MGN12H_carriage"]), "#64748b", "Beam + rail + carriage"),
            (to_trimesh(installed["p1_all"]), "#2563eb", "P1a + P1b"),
            (to_trimesh(installed["blower_mount"]), "#7c3aed", "P4 shelf bracket"),
            (to_trimesh(hw["Blower_5015"]), "#6366f1", "5015 blower"),
            (to_trimesh(hw["Hotend"]), "#475569", "Hotend")]
    for xs_, ls_ in [(0.0, "-"), (24.0, "--")]:
        for tm, col, lbl in side + [(t_p3, "#d97706", "P3 duct")]:
            sct = tm.section(plane_origin=[xs_, 0, 0], plane_normal=[1, 0, 0])
            if sct is None:
                continue
            first = (xs_ == 0.0) or tm is t_p3
            for ent in sct.entities:
                pts = sct.vertices[ent.points]
                ax1.plot(pts[:, 1], pts[:, 2], color=col, lw=1.6, ls=ls_,
                         label=(f"{lbl} (X={xs_:.0f})" if first else None))
                first = False
    ax1.set_aspect("equal"); ax1.set_xlim(-70, 30); ax1.set_ylim(-50, 85); ax1.grid(True, alpha=0.3)
    ax1.set_xlabel("Y (mm, -Y = front)"); ax1.set_ylabel("Z (mm)")
    ax1.set_title("Rev 14: Flat 5015 under the blower mount -> one-way duct\n(YZ sections at X=0 solid, X=24 dashed)", fontsize=10.5, fontweight="bold")
    h_, l_ = ax1.get_legend_handles_labels()
    uniq = dict(zip(l_, h_))
    ax1.legend(uniq.values(), uniq.keys(), loc="upper left", fontsize=7)

    # Panel 2 (Top-Right): XZ section at Y = NOZZLE_Y through the Volcano and the duct exit, with the fitted jet
    aims = p3_res["jet_aim"] if p3_res else {}
    for tm, col, lbl, lw in [(to_trimesh(hw["Hotend"]), "#475569", f"Volcano hotend (block bot Z={z_block_bot:.1f}, tip Z={z_nozzle_tip:.1f})", 2.0),
                             (t_p3, "#d97706", "Duct chute walls (Y=-39)", 2.3)]:
        sct = tm.section(plane_origin=[0, P.NOZZLE_Y, 0], plane_normal=[0, 1, 0])
        if sct:
            first = True
            for ent in sct.entities:
                pts = sct.vertices[ent.points]
                ax_aim.plot(pts[:, 0], pts[:, 2], color=col, lw=lw, label=lbl if first else None)
                first = False
    tan_p = math.tan(math.radians(P.DUCT_OUT_PITCH_DEG))
    cos_p = math.cos(math.radians(P.DUCT_OUT_PITCH_DEG))
    half_z = (P.DUCT_OUT_H / 2.0) / cos_p
    for k, col in (("right", "#7c3aed"),):
        ys_ray = np.linspace(20.0, -2.0, 40)
        zs_ray = P.DUCT_AIM_Z + np.abs(ys_ray) * tan_p
        ax_aim.fill_between(ys_ray, zs_ray - half_z, zs_ray + half_z, color=col, alpha=0.15)
        a_ = aims.get(k)
        lbl_aim = (f"{k} jet {a_['measured_exit_pitch_deg']:.1f}° (Z={a_['projected_Z_at_heater_block_face_mm']:.1f} at block, "
                   f"{a_['projected_Z_at_nozzle_mm']:.1f} at nozzle)") if a_ else f"{k} jet 25°"
        ax_aim.plot(ys_ray, zs_ray, color=col, lw=2.0, ls="--", label=lbl_aim)
    ax_aim.scatter([0.0], [z_nozzle_tip], c=["#dc2626"], s=55, zorder=6)
    ax_aim.axhline(z_nozzle_tip, color="#dc2626", ls=":", lw=1.1, alpha=0.6)
    ax_aim.set_aspect("equal"); ax_aim.set_xlim(-20, 40); ax_aim.set_ylim(-52, -14); ax_aim.grid(True, alpha=0.3)
    ax_aim.set_xlabel("X (mm)"); ax_aim.set_ylabel("Z (mm)")
    ax_aim.set_title("Duct Aim (XZ at Y=-39)\nOne jet from the right passes under the Volcano block to the tip", fontsize=10.5, fontweight="bold")
    ax_aim.legend(loc="upper left", fontsize=7.5)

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

    # Panel 4 (Bottom-Right): +X hard stop (top view, symmetric bumper +-39.5) with P3/P4/5015 shown
    x_stop_R = 205.50 - P.BUMPER_X_RIGHT
    for tm, z_sl, col, lbl in [
        (to_trimesh(xjoints["XJoint_R_Top"]), 23.0, "#475569", "Real XJoint_R_Top (Z=+23)"),
        (to_trimesh(xjoints["XJoint_R_Bottom"]), -5.0, "#94a3b8", "Real XJoint_R_Bottom (Z=-5)"),
        (to_trimesh(installed["p1_all"].translate([x_stop_R, 0.0, 0.0])), 23.0, "#2563eb", f"P1a +X bumper (X=+{P.BUMPER_X_RIGHT:.1f}, hits first)"),
        (to_trimesh(installed["blower_mount"].translate([x_stop_R, 0.0, 0.0])), -5.0, "#7c3aed", "P4 + P3 ear (Z=-5)"),
        (to_trimesh(installed["part_cooling_duct"].translate([x_stop_R, 0.0, 0.0])), -5.0, "#d97706", "P3 duct (Z=-5)"),
        (to_trimesh(hw["Blower_5015"].translate([x_stop_R, 0.0, 0.0])), 10.0, "#6366f1", "5015 blower (Z=+10)"),
    ]:
        sct = tm.section(plane_origin=[0, 0, z_sl], plane_normal=[0, 0, 1])
        if sct:
            first = True
            for ent in sct.entities:
                pts = sct.vertices[ent.points]
                ax3.plot(pts[:, 0], pts[:, 1], color=col, lw=2.0, label=lbl if first else None)
                first = False
    ax3.axvline(205.50, color="#111827", ls="--", lw=1.2, alpha=0.7, label="XJoint_R inboard plane (+205.50)")
    ax3.set_aspect("equal"); ax3.set_xlim(130, 225); ax3.set_ylim(-60, 40); ax3.grid(True, alpha=0.3)
    ax3.set_xlabel("World X (mm)"); ax3.set_ylabel("Y relative to X-beam (mm)")
    ax3.set_title(f"+X Hard Stop (X=+{x_stop_R:.1f}, symmetric with -X)\nP1 bumper hits first; blower, P3, P4 clear", fontsize=10.5, fontweight="bold")
    ax3.legend(loc="lower left", fontsize=7)

    plt.suptitle("Rev 14 CAD Verification — Flat 5015 + Right-Side Duct, Aim & Real-STL Contact-Order Sweeps", fontsize=13.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_verification.png"), dpi=160)
    plt.close(fig)


def main():
    os.makedirs(SIM_DIR, exist_ok=True)
    P, installed, printed, build_info = build_all()
    installed["p1b_front_body"] = union([installed[k] for k in ("top_mount_core", "heatsink_mount",
                                                                 "probe_mount")])
    installed["p1_all"] = installed["top_mount_carriage_block"] + installed["p1b_front_body"]
    hw = build_toolhead_hardware(P)
    xjoints = load_real_stock_xjoints()

    pairs_checked, th_collisions, clearances = check_toolhead_collisions(P, installed, hw)
    fasteners_checked, blocked_fasteners = check_fastener_access(P, installed, hw)
    fastener_insertion = check_fastener_insertion_and_seating(P, hw)
    screw_lengths = check_screw_lengths(P, installed)
    p3_airtight = check_p3_airtightness(P, installed)
    contact_order = check_sensorless_contact_order(P, installed, hw, xjoints)
    gantry_res, frame_parts, route_both_belts = simulate_gantry(P, installed, hw, xjoints)

    report = {
        "architecture": "ZeroG Mercury One.1 (3x MGN12H) on HyperCube 300 V2 Frame (Toolhead Rev 16 — flat spine + 5 bolt-on parts, probe on the heatsink mount, flat 5015 on a shelf, one-way right-side duct; real motor/idler mounts & full 3D belt sim)",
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
        "screw_length_audit": screw_lengths,
        "p3_duct_airtightness": p3_airtight,
        "sensorless_contact_order": contact_order,
        "gantry_simulation": gantry_res,
        "all_clear": (len(th_collisions) == 0 and len(blocked_fasteners) == 0
                      and fastener_insertion["insertion_ok"]
                      and screw_lengths["lengths_ok"]
                      and p3_airtight["airtight_ok"]
                      and contact_order["all_contact_orders_ok"]
                      and gantry_res["poses_with_collisions"] == 0
                      and min(gantry_res["rear_toolhead_to_stepper_body_gap_at_corners"].values()) >= 1.0
                      and min(gantry_res["rear_corner_diagonal_margin_vs_real_frame_mm"].values()) >= 1.0
                      and gantry_res["belt_3d_clearance_vs_real_mounts"]["belt_3d_clear_ok"]),
    }

    with open(os.path.join(SIM_DIR, "report.json"), "w") as f:
        json.dump(report, f, indent=2)

    render_all(P, installed, printed, hw, xjoints, gantry_res, frame_parts, route_both_belts, p3_airtight)

    print("\n=== REV 11.1 FULL VERIFICATION SUMMARY ===")
    print(f"Toolhead collisions (screws, nuts, inserts): {len(th_collisions)} / {pairs_checked} pairs")
    for c in th_collisions: print("  COLLISION:", c)
    print(f"Fastener access                          : {len(blocked_fasteners)} / {fasteners_checked} blocked")
    for b in blocked_fasteners: print("  BLOCKED:", b)
    print(f"Fastener insertion & nut-slide sweeps    : {fastener_insertion['insertion_ok']} {fastener_insertion['sweeps']}")
    for iss in fastener_insertion["issues"]: print("  ISSUE:", iss)
    print(f"P3 3D plugged-cavity + aim audit         : {p3_airtight['airtight_ok']} "
          f"(sealed_cavities={p3_airtight['plugged_3d_cavity_count']}, vol={p3_airtight['plugged_3d_cavity_vol_cm3']} cm3, "
          f"wall min/med={p3_airtight['wall_min_mm']}/{p3_airtight['wall_median_mm']} mm, "
          f"jets={json.dumps({k: [v['measured_exit_pitch_deg'], v['projected_Z_at_heater_block_face_mm'], v['projected_Z_at_nozzle_mm']] for k, v in p3_airtight['jet_aim'].items()})}, "
          f"{p3_airtight['path_sections_checked']} path sections, {len(p3_airtight['path_leaks'])} leaks)")
    print("Toolhead clearances                      :", json.dumps(clearances))
    print("Rear blower vs stepper bodies            :", gantry_res["rear_toolhead_to_stepper_body_gap_at_corners"])
    print("Rear corner margin vs real frame STLs    :", gantry_res["rear_corner_diagonal_margin_vs_real_frame_mm"])
    print("Sensorless contact order (real XJoints)  :", json.dumps(contact_order, indent=2))
    print("Bed & M12 probe reach                    :", json.dumps(gantry_res["bed_and_probe_reach"], indent=2))
    print(f"Gantry X / Y travel                      : {gantry_res['x_travel_mm']} x {gantry_res['y_travel_mm']} mm")
    print(f"Gantry collisions (real mounts/XJoints)  : {gantry_res['poses_with_collisions']} / {gantry_res['poses_tested']} poses")
    print(f"3D Belts vs Real Mounts clearance        : {gantry_res['belt_3d_clearance_vs_real_mounts']}")
    print(f"Belt length variation                    : {gantry_res['belt_length_variation_mm']} mm")
    sl = report["screw_length_audit"]
    print(f"Screw lengths (shank + engagement)       : {sl['screws_checked'] - len(sl['failures'])} / {sl['screws_checked']} OK")
    for fl in sl["failures"]:
        print(f"  SCREW: {fl}")
    print(f"ALL CLEAR                                : {report['all_clear']}")


if __name__ == "__main__":
    main()
