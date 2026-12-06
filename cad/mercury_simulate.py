"""ZeroG Mercury One.1 + HyperCube 300 V2: full toolhead + gantry verification (toolhead Rev 17.1).

Checks, on the exported STLs and the real stock ZeroG STLs in `stl/zerog_m1_1/`:
  1. Toolhead interference matrix: the 3 printed parts, hotend, fans, probe, carriage, beam, belts and every
     screw, nut and insert (pairs listed in sim/report.json), plus key clearances.
  2. Hex-key access corridor for every toolhead fastener, in the assembly state it is driven in.
  3. Swept assembly moves: nut slide-in, insert press-in, screw drive-in, fan-shroud slide-on.
  4. Screw lengths: shank vs printed parts and thread engagement.
  5. Two-sided U duct in the body: plugged-cavity airtightness, wall thickness, leak sections, ray-measured jet aim.
  6. Sensorless contact order (-X, +X, +Y) against the real X-joints and Y bumpers.
  7. 25-pose CoreXY gantry sweep, 3D belts vs the real mounts, belt-length constancy, bed and probe reach.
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
    """Rev 17.1 hardware model (installed toolhead frame). Screws are modelled head + Ø3.0 shank; nuts and
    inserts are hollow so a seated screw does not clash with its own nut / insert."""
    ny = P.NOZZLE_Y
    beam = box(-60.0, 60.0, -10.0, 10.0, 0.0, 20.0)
    x_rail = box(-60.0, 60.0, -6.0, 6.0, 20.0, 28.0)
    x_carriage = box(-P.CARRIAGE_X / 2.0, P.CARRIAGE_X / 2.0, -P.CARRIAGE_Y / 2.0, P.CARRIAGE_Y / 2.0,
                     P.CARRIAGE_Z0, P.CARRIAGE_Z1)
    yb0, yb1 = P.Y_BELT - P.BELT_T / 2.0, P.Y_BELT + P.BELT_T / 2.0
    def _belt(zc, xin):
        return union([box(-65.0, -xin, yb0, yb1, zc - 3.0, zc + 3.0), box(xin, 65.0, yb0, yb1, zc - 3.0, zc + 3.0)])
    belt_A_free, belt_B_free = _belt(P.Z_BELT_A, P.SPINE_X + 0.1), _belt(P.Z_BELT_B, P.SPINE_X + 0.1)
    belt_A_full, belt_B_full = _belt(P.Z_BELT_A, 11.0), _belt(P.Z_BELT_B, 11.0)

    # CR-10 heatsink (fins solid) + heatbreak + Volcano block + nozzle + coupler/PTFE
    hs_front, hs_back = ny - P.HS_D / 2.0, ny + P.HS_D / 2.0
    heatsink = box(-P.HS_W / 2.0, P.HS_W / 2.0, hs_front, hs_back, P.HS_Z0, P.HS_Z1)
    heatsink = heatsink - union([ycyl(sx * P.HS_BOLT_X, P.HS_BOLT_Z, ny - 10.0, ny + 10.0, 3.2) for sx in (-1, 1)])
    heatbreak = zcyl(0.0, ny, -19.0, P.HS_Z0, 3.0)
    heater_block = box(-11.5, 11.5, ny - 8.0, ny + 8.0, -30.5 - P.HOTEND_VOLCANO_DROP, -19.0)
    nozzle = m3.Manifold.cylinder(5.0, 0.6, 3.5, 48).translate([0.0, ny, -35.5 - P.HOTEND_VOLCANO_DROP])
    coupler = union([zcyl(0.0, ny, P.HS_Z1, P.HS_Z1 + 12.0, 12.7, 6), zcyl(0.0, ny, P.HS_Z1 + 12.0, 45.0, 4.0)])
    hotend = union([heatsink, heatbreak, heater_block, nozzle, coupler])

    # 4010 on the fan shroud's faceplate (fan Y fy0..fy1), 4 through holes
    fy0, fy1 = P.FAN4010_Y_FRONT - 10.0, P.FAN4010_Y_FRONT
    zc, hh = P.FAN4010_Z_CTR, P.FAN4010_HOLE_DXY / 2.0
    fan_xz = [(sx * hh, zc + sz * hh) for sx in (-1, 1) for sz in (-1, 1)]
    fan_4010 = box(-20.0, 20.0, fy0, fy1, zc - 20.0, zc + 20.0) - union([ycyl(x, z, fy0 - 1.0, fy1 + 1.0, 3.4) for x, z in fan_xz])

    # 5015 upright on the left, intake face X0 (-X), outlet facing -Z at the rear-bottom
    X0, X1 = P.BLOWER_X0, P.blower_x1
    _, _, oy0, oy1, oz = P.blower_outlet
    ears = P.blower_ears
    blower = union([xcyl(P.BLOWER_YC, P.BLOWER_ZC, X0, X1, 50.0), box(X0, X1, oy0, oy1, oz, P.BLOWER_ZC)]
                   + [xcyl(ey, ez, X0, X1, 8.0) for ey, ez in ears])
    blower = blower - union([xcyl(ey, ez, X0 - 1.0, X1 + 1.0, 3.4) for ey, ez in ears])

    # M12 probe (body + upper locknut stack)
    m12_body = zcyl(P.PROBE_X, P.PROBE_Y, -33.5 - P.HOTEND_VOLCANO_DROP, 38.0 - P.HOTEND_VOLCANO_DROP, 12.0)
    m12_locknut = zcyl(P.PROBE_X, P.PROBE_Y, 6.5, 38.0 - P.HOTEND_VOLCANO_DROP, 17.0)
    m12_probe = union([m12_body, m12_locknut])

    hd_d, hd_h, nut_af, nut_t = 5.5, P.M3_SHCS_HEAD_H, 5.5, 2.4
    px, py_, pz = P.PROBE_X, P.PROBE_PINCH_Y, P.PROBE_PINCH_Z
    # screws: (heads, full = heads + shanks)
    h_5015 = union([xcyl(ey, ez, X0 - hd_h, X0, hd_d) for ey, ez in ears])
    s_5015 = union([h_5015] + [xcyl(ey, ez, X0, X0 + 18.0, 3.0) for ey, ez in ears])
    h_hs = union([ycyl(sx * P.HS_BOLT_X, P.HS_BOLT_Z, hs_front - hd_h, hs_front, hd_d) for sx in (-1, 1)])
    s_hs = union([h_hs] + [ycyl(sx * P.HS_BOLT_X, P.HS_BOLT_Z, hs_front, hs_front + P.HS_SCREW_L, 3.0) for sx in (-1, 1)])
    h_4010 = union([ycyl(x, z, fy0 - hd_h, fy0, hd_d) for x, z in fan_xz])
    s_4010 = union([h_4010] + [ycyl(x, z, fy0, fy0 + 18.0, 3.0) for x, z in fan_xz])
    h_pin = xcyl(py_, pz, px + 4.3, px + 4.3 + hd_h, hd_d)
    s_pin = union([h_pin, xcyl(py_, pz, px - 5.7, px + 4.3, 3.0)])
    h_mgn = union([zcyl(sx * 10.0, sy * 10.0, P.SADDLE_Z1, P.SADDLE_Z1 + hd_h, hd_d) for sx in (-1, 1) for sy in (-1, 1)])
    s_m4 = union([union([ycyl(sx, sz, P.SPINE_Y_FRONT - 4.0, P.SPINE_Y_FRONT, 7.0),
                         ycyl(sx, sz, P.SPINE_Y_FRONT, P.SPINE_Y_FRONT + P.M4_SCREW_L, 4.0)]) for (sx, sz) in P.M4_SCREWS])
    # nuts / inserts
    yn0 = P.FAN4010_Y_FRONT + P.FAN4010_THICK + 1.0 + 0.05            # nut bears on the slot's front face
    nuts_4010 = union([hex_prism_y(x, z, yn0, yn0 + nut_t, nut_af, flat_top=True) - ycyl(x, z, yn0 - 1, yn0 + 3.4, 3.05)
                       for x, z in fan_xz])
    xn1 = px - 5.7 + P.M3_NUT_H - 0.05                               # nut bears on the pocket floor (+X)
    nut_pin = hex_prism_x(py_, pz, xn1 - nut_t, xn1, nut_af, flat_top=True) - xcyl(py_, pz, xn1 - 3.4, xn1 + 1, 3.05)
    ins_hs = union([ycyl(sx * P.HS_BOLT_X, P.HS_BOLT_Z, hs_back + 0.05, hs_back + 4.0, P.HS_INSERT_D)
                    - ycyl(sx * P.HS_BOLT_X, P.HS_BOLT_Z, hs_back - 1.0, hs_back + 5.0, 3.05) for sx in (-1, 1)])
    xb = P.blower_x1
    ins_5015 = union([xcyl(ey, ez, xb + 0.05, xb + 4.0, P.M3_INSERT_D) - xcyl(ey, ez, xb - 1.0, xb + 5.0, 3.05) for ey, ez in ears])
    ins_m4 = union([ycyl(sx, sz, P.clamp_y_mate + 0.3, P.clamp_y_mate + 8.3, P.M4_INSERT_D)
                    - ycyl(sx, sz, P.clamp_y_mate, P.clamp_y_mate + 9.0, 4.0) for (sx, sz) in P.M4_SCREWS])
    # fan shroud: 2x M3x8 down through the top plate into the tab inserts
    tyc = sum(P.SHROUD_TAB_Y) / 2.0
    sh_xy = [(sx * P.SHROUD_TAB_X, tyc) for sx in (-1, 1)]
    h_sh = union([zcyl(x, y, P.SADDLE_Z1, P.SADDLE_Z1 + hd_h, hd_d) for x, y in sh_xy])
    s_sh = union([h_sh] + [zcyl(x, y, P.SADDLE_Z1 - P.SHROUD_SCREW_L, P.SADDLE_Z1, 3.0) for x, y in sh_xy])
    zi1 = P.TOP_Z0 - 0.1 - 0.05
    ins_sh = union([zcyl(x, y, zi1 - 3.95, zi1, P.M3_INSERT_D) - zcyl(x, y, zi1 - 5.0, zi1 + 1.0, 3.05) for x, y in sh_xy])

    return {
        "2020_X_beam": beam, "MGN12_X_rail": x_rail, "MGN12H_carriage": x_carriage,
        "Belt_A_free": belt_A_free, "Belt_B_free": belt_B_free, "Belt_A_full": belt_A_full, "Belt_B_full": belt_B_full,
        "Hotend": hotend, "Heater_block": heater_block, "Heatsink": heatsink,
        "Fan_4010": fan_4010, "Blower_5015": blower, "M12_probe": m12_probe,
        "SHCS_5015": s_5015, "SHCS_HS": s_hs, "SHCS_4010": s_4010, "SHCS_pinch": s_pin, "SHCS_MGN12": h_mgn,
        "SHCS_M4": s_m4,
        "SHCS_shroud": s_sh,
        "SHCS_heads": union([h_5015, h_hs, h_4010, h_pin, h_mgn, h_sh]),
        "Nuts_4010": nuts_4010, "Nut_pinch": nut_pin,
        "Inserts_M3_HS": ins_hs, "Inserts_M3_5015": ins_5015, "Inserts_M4": ins_m4, "Inserts_M3_shroud": ins_sh,
    }


def _min_gap(a, b, n=30000):
    """Closest distance from surface samples of b to the surface of a (both Manifolds)."""
    ta, tb = to_trimesh(a), to_trimesh(b)
    return float(trimesh.proximity.closest_point(ta, tb.sample(n))[1].min())


def check_toolhead_collisions(P, parts, hw):
    items = {"Carriage_block": parts["toolhead_carriage_block"], "Body": parts["toolhead_body"], "Fan_shroud": parts["toolhead_fan_shroud"]}
    for k in ("2020_X_beam", "MGN12_X_rail", "MGN12H_carriage", "Belt_A_free", "Belt_B_free", "Hotend", "Fan_4010",
              "Blower_5015", "M12_probe", "SHCS_5015", "SHCS_HS", "SHCS_4010", "SHCS_pinch", "SHCS_MGN12", "SHCS_M4",
              "SHCS_shroud", "Nuts_4010", "Nut_pinch", "Inserts_M3_HS", "Inserts_M3_5015", "Inserts_M4", "Inserts_M3_shroud"):
        items[k] = hw[k]
    ignore_pairs = {frozenset(["MGN12_X_rail", "MGN12H_carriage"])}
    names = list(items)
    collisions, pairs_checked = [], 0
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            if frozenset([a, b]) in ignore_pairs:
                continue
            pairs_checked += 1
            vol = float((items[a] ^ items[b]).volume())
            tol = 0.05 if any(s in a + b for s in ("Nut", "SHCS_", "Insert")) else CONTACT_TOL
            if vol > tol:
                collisions.append({"a": a, "b": b, "overlap_mm3": round(vol, 3)})

    body, shroud = parts["toolhead_body"], parts["toolhead_fan_shroud"]
    z_tip = -35.5 - P.HOTEND_VOLCANO_DROP
    lower_body = body ^ box(-60.0, 60.0, -90.0, 0.0, -80.0, -19.5)          # the U duct + its struts
    t_body = to_trimesh(body)
    rest = union([body, shroud, hw["Blower_5015"], hw["M12_probe"], hw["Fan_4010"], hw["Hotend"], hw["SHCS_heads"]])
    rb = to_trimesh(rest).bounds
    m4_hw = hw["SHCS_M4"] + hw["Inserts_M4"]
    belt_m4 = {bn: (round(_min_gap(m4_hw, hw[bn], 20000), 2) if float((hw[bn] ^ m4_hw).volume()) == 0.0 else -1.0)
               for bn in ("Belt_A_full", "Belt_B_full")}
    clearances = {
        "leg_to_2020_beam_mm": round(-10.0 - P.LEG_Y_BACK_LOW, 2),
        "leg_to_mgn12h_carriage_mm": round(-13.5 - P.LEG_Y_BACK_HIGH, 2),
        "m4_thread_engagement_mm": round(P.SPINE_Y_FRONT + P.M4_SCREW_L - P.clamp_y_mate, 2),
        "belt_A_to_m4_hardware_min_gap_mm": belt_m4["Belt_A_full"],
        "belt_B_to_m4_hardware_min_gap_mm": belt_m4["Belt_B_full"],
        "duct_to_heater_block_min_gap_mm": round(_min_gap(hw["Heater_block"], lower_body), 2),
        "duct_lowest_point_above_nozzle_tip_mm": round(float(t_body.bounds[0][2]) - z_tip, 2),
        "duct_to_m12_probe_min_gap_mm": round(_min_gap(hw["M12_probe"], lower_body), 2),
        "shroud_to_hotend_min_gap_mm": round(_min_gap(hw["Hotend"], shroud), 2),
        "shroud_to_blower_min_gap_mm": round(_min_gap(hw["Blower_5015"], shroud), 2),
        "shroud_to_m12_probe_min_gap_mm": round(_min_gap(hw["M12_probe"], shroud), 2),
        "blower_bottom_above_nozzle_tip_mm": round(P.blower_z0 - z_tip, 2),
        "toolhead_front_Y_mm": round(float(rb[0][1]), 2),
        "x_bumper_left_margin_mm": round(float(rb[0][0]) - P.BUMPER_X_LEFT, 2),
        "x_bumper_right_margin_mm": round(P.BUMPER_X_RIGHT - float(rb[1][0]), 2),
        "gt2_teeth_bite_belt_A_mm3": round(float((body ^ hw["Belt_A_full"]).volume()), 2),
        "gt2_teeth_bite_belt_B_mm3": round(float((body ^ hw["Belt_B_full"]).volume()), 2),
    }
    ok = (clearances["duct_to_heater_block_min_gap_mm"] >= 2.3 and clearances["duct_lowest_point_above_nozzle_tip_mm"] >= 1.8
          and min(clearances["x_bumper_left_margin_mm"], clearances["x_bumper_right_margin_mm"]) >= 0.3
          and clearances["shroud_to_hotend_min_gap_mm"] >= 0.25    # 4010 funnel lip 0.3 mm off the fins (air seal)
          and min(belt_m4.values()) >= 0.5
          and min(clearances["gt2_teeth_bite_belt_A_mm3"], clearances["gt2_teeth_bite_belt_B_mm3"]) > 1.0)
    clearances["clearances_ok"] = bool(ok)
    return pairs_checked, collisions, clearances


def check_fastener_access(P, parts, hw):
    """Ø5.8 hex-key corridor for every toolhead fastener, in the assembly state it is driven in."""
    blk, body, shroud = parts["toolhead_carriage_block"], parts["toolhead_body"], parts["toolhead_fan_shroud"]
    d_tool, hd_h = 5.8, P.M3_SHCS_HEAD_H
    fitted = union([blk, body, hw["Blower_5015"], hw["M12_probe"], hw["SHCS_5015"], hw["SHCS_pinch"]])
    shroud_off = union([fitted, hw["Hotend"], hw["SHCS_HS"]])
    everything = union([shroud_off, shroud, hw["Fan_4010"], hw["SHCS_4010"], hw["Nuts_4010"], hw["SHCS_shroud"]])
    hs_front = P.NOZZLE_Y - P.HS_D / 2.0
    fy0 = P.FAN4010_Y_FRONT - 10.0
    hh = P.FAN4010_HOLE_DXY / 2.0
    checks = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            checks.append((f"MGN12H_({sx:+d},{sy:+d})", zcyl(sx * 10.0, sy * 10.0, P.SADDLE_Z1 + hd_h + 0.2, 95.0, d_tool), everything))
    # belt service: fan shroud + hotend off, M4s driven from the front through the body's head channels
    for (sx, sz) in P.M4_SCREWS:
        checks.append((f"M4_body_({sx:+.0f},{sz:+.1f})", ycyl(sx, sz, -100.0, P.SPINE_Y_FRONT - 4.1, d_tool), fitted))
    for sx in (-1, 1):
        checks.append((f"Heatsink_M3x16_({sx:+d})", ycyl(sx * P.HS_BOLT_X, P.HS_BOLT_Z, -100.0, hs_front - hd_h - 0.2, d_tool), shroud_off))
    for i, (ey, ez) in enumerate(P.blower_ears):
        checks.append((f"Blower_ear{i + 1}_M3x18", xcyl(ey, ez, -120.0, P.BLOWER_X0 - hd_h - 0.2, d_tool), shroud_off))
    checks.append(("M12_pinch_M3x10", xcyl(P.PROBE_PINCH_Y, P.PROBE_PINCH_Z, P.PROBE_X + 4.3 + hd_h + 0.2, 120.0, d_tool), shroud_off))
    # fan-shroud M3x8: from above with everything fitted; 4010 screws: from the front with everything fitted
    for sx in (-1, 1):
        checks.append((f"Shroud_M3x8_({sx:+d})", zcyl(sx * P.SHROUD_TAB_X, sum(P.SHROUD_TAB_Y) / 2.0,
                                                       P.SADDLE_Z1 + hd_h + 0.2, 95.0, d_tool), everything))
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * hh, P.FAN4010_Z_CTR + sz * hh
            checks.append((f"Fan4010_M3x18_({sx:+d},{sz:+d})", ycyl(x, z, -100.0, fy0 - hd_h - 0.2, d_tool), everything))
    blocked = []
    for name, cyl, obs in checks:
        vol = float((cyl ^ obs).volume())
        if vol > 0.2:
            blocked.append({"fastener": name, "obstruction_mm3": round(vol, 3)})
    return len(checks), blocked


def check_fastener_insertion_and_seating(P, parts, hw):
    """Swept assembly moves on the exported STLs (max overlap along each path must stay <= 0.01 mm^3):
      1. 4010 nuts slide sideways into the fan shroud's slots; shroud tab inserts pressed in from the top.
      2. Heatsink and 5015-ear inserts pressed straight into the body.
      3. Heatsink M3x16 and 5015 M3x18 screws driven home (fan shroud off).
      4. 4010 M3x18 screws driven through the fan into the seated nuts.
      5. Fan shroud (with fan, screws, nuts, inserts) slid on from the front past the fitted hotend, 5015 and probe,
         then 2x M3x8 driven down through the top plate into its tab inserts.
    """
    blk, body, shroud = parts["toolhead_carriage_block"], parts["toolhead_body"], parts["toolhead_fan_shroud"]
    issues, sweeps = [], {}

    def sweep(name, moving, obstacle, vec, ts):
        mx = 0.0
        for t in ts:
            mx = max(mx, float((moving.translate([float(v * t) for v in vec]) ^ obstacle).volume()))
        sweeps[name] = round(mx, 4)
        if mx > 0.01:
            issues.append(f"{name}: {mx:.3f} mm3")

    hh = P.FAN4010_HOLE_DXY / 2.0
    for sx in (-1, 1):
        nuts = hw["Nuts_4010"] ^ (box(0.0, 40.0, -90, 0, -40, 60) if sx > 0 else box(-40.0, 0.0, -90, 0, -40, 60))
        sweep(f"4010_nuts_slide_in_{'R' if sx > 0 else 'L'}", nuts, shroud, (sx, 0, 0), np.linspace(0.0, 8.0, 17))
    sweep("shroud_inserts_press_in", hw["Inserts_M3_shroud"], shroud, (0, 0, 1), np.linspace(0.0, 10.0, 21))
    sweep("heatsink_inserts_press_in", hw["Inserts_M3_HS"], body, (0, -1, 0), np.linspace(0.0, 10.0, 21))
    sweep("blower_ear_inserts_press_in", hw["Inserts_M3_5015"], body, (-1, 0, 0), np.linspace(0.0, 10.0, 21))
    hs_obs = union([blk, body, hw["Hotend"], hw["Blower_5015"], hw["M12_probe"], hw["Inserts_M3_HS"]])
    sweep("heatsink_m3x16_drive_in", hw["SHCS_HS"], hs_obs, (0, -1, 0), np.linspace(0.0, 18.0, 37))
    ear_obs = union([blk, body, hw["Hotend"], hw["Blower_5015"], hw["M12_probe"], hw["Inserts_M3_5015"]])
    sweep("blower_m3x18_drive_in", hw["SHCS_5015"], ear_obs, (-1, 0, 0), np.linspace(0.0, 20.0, 41))
    pin_obs = union([body, hw["M12_probe"], hw["Nut_pinch"]])
    sweep("pinch_m3x10_drive_in", hw["SHCS_pinch"], pin_obs, (1, 0, 0), np.linspace(0.0, 12.0, 25))
    fan_obs = union([shroud, hw["Fan_4010"], hw["Nuts_4010"]])
    sweep("4010_m3x18_drive_in", hw["SHCS_4010"], fan_obs, (0, -1, 0), np.linspace(0.0, 20.0, 41))
    moving = union([shroud, hw["Fan_4010"], hw["SHCS_4010"], hw["Nuts_4010"], hw["Inserts_M3_shroud"]])
    static = union([blk, body, hw["Hotend"], hw["Blower_5015"], hw["M12_probe"], hw["SHCS_5015"], hw["SHCS_HS"],
                    hw["SHCS_pinch"], hw["Belt_A_free"], hw["Belt_B_free"], hw["MGN12H_carriage"]])
    sweep("shroud_slide_on_from_front", moving, static, (0, -1, 0), np.linspace(0.0, 60.0, 121))
    sh_obs = union([body, shroud, hw["Inserts_M3_shroud"], hw["Fan_4010"]])
    sweep("shroud_m3x8_drive_in", hw["SHCS_shroud"], sh_obs, (0, 0, 1), np.linspace(0.0, 10.0, 21))
    return {"sweeps": sweeps, "issues": issues, "insertion_ok": len(issues) == 0}


def check_screw_lengths(P, parts):
    """Full-length screw audit: shank (minor Ø, 0.3 mm under the head to the tip) vs every printed part as installed
    (> 0.05 mm^3 = bottoms out / clips a wall), and thread engagement along the axis (>= 3.0 mm in M3 inserts,
    a full nut for nuts, >= 5.0 mm in the M4 inserts)."""
    solid = union([parts["toolhead_carriage_block"], parts["toolhead_body"], parts["toolhead_fan_shroud"]])
    yf, ym = P.SPINE_Y_FRONT, P.clamp_y_mate
    hs_front, hs_back = P.NOZZLE_Y - P.HS_D / 2.0, P.NOZZLE_Y + P.HS_D / 2.0
    xb, X0, px = P.blower_x1, P.BLOWER_X0, P.PROBE_X
    fy0 = P.FAN4010_Y_FRONT - 10.0
    yn0 = P.FAN4010_Y_FRONT + P.FAN4010_THICK + 1.0 + 0.05
    xn1 = px - 5.7 + P.M3_NUT_H - 0.05
    hh = P.FAN4010_HOLE_DXY / 2.0
    S = []
    for i, (ey, ez) in enumerate(P.blower_ears):
        S.append((f"Blower_ear{i + 1}_M3x18", "x", (ey, ez), X0, +1, 18.0, 2.4, (xb, xb + P.M3_INSERT_DEPTH), 3.0))
    for sx in (-1, 1):
        S.append((f"Heatsink_M3x16_({sx:+d})", "y", (sx * P.HS_BOLT_X, P.HS_BOLT_Z), hs_front, +1, P.HS_SCREW_L, 2.4,
                  (hs_back, hs_back + P.HS_INSERT_DEPTH), 3.0))
    for (sx, sz) in P.M4_SCREWS:
        S.append((f"Body_M4x12_({sx:+.0f},{sz:+.1f})", "y", (sx, sz), yf, +1, P.M4_SCREW_L, 3.2, (ym, ym + 8.0), 5.0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            S.append((f"Fan4010_M3x18_({sx:+d},{sz:+d})", "y", (sx * hh, P.FAN4010_Z_CTR + sz * hh), fy0, +1, 18.0, 2.4,
                      (yn0, yn0 + 2.4), 2.4))
    zi1 = P.TOP_Z0 - 0.1
    for sx in (-1, 1):
        S.append((f"Shroud_M3x8_({sx:+d})", "z", (sx * P.SHROUD_TAB_X, sum(P.SHROUD_TAB_Y) / 2.0), P.SADDLE_Z1, -1,
                  P.SHROUD_SCREW_L, 2.4, (zi1, zi1 - P.M3_INSERT_DEPTH), 3.0))
    S.append(("Probe_pinch_M3x10", "x", (P.PROBE_PINCH_Y, P.PROBE_PINCH_Z), px + 4.3, -1, 10.0, 2.4, (xn1, xn1 - 2.4), 2.4))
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


def _enclosed_in_section(tm, c, n):
    """True if point c (in air) lies in a closed hole of the mesh section through c with normal n. Built from the raw
    plane/triangle segments with shapely.polygonize (robust where trimesh's path stitching drops a loop)."""
    from shapely.geometry import LineString, Point
    from shapely.ops import polygonize, unary_union
    segs = trimesh.intersections.mesh_plane(tm, n, c)
    if len(segs) == 0 or bool(tm.contains([c])[0]):
        return False
    u = _unit3(np.cross(n, [0.0, 0.0, 1.0]) if abs(n[2]) < 0.9 else np.cross(n, [1.0, 0.0, 0.0]))
    v = np.cross(n, u)
    seg2 = np.round(np.stack([(segs - c) @ u, (segs - c) @ v], axis=-1), 5)
    near = np.abs(seg2).max(axis=(1, 2)) < 40.0
    lines = unary_union([LineString(sg) for sg in seg2[near] if np.linalg.norm(sg[1] - sg[0]) > 1e-9])
    return any(poly.contains(Point(0.0, 0.0)) for poly in polygonize(lines))


def check_duct_airtightness(P, parts):
    """U duct inside the body (exported installed STL):
      1. Plugged-cavity test: cap the inlet (5015 outlet plane, Z = blower_z0) and both jet exits; exactly one sealed
         air volume must remain, reaching the inlet and both exits.
      2. Wall thickness sampled over the cavity (away from the caps): min >= 1.0, median >= 1.5 mm.
      3. Leak sections along both branches: each plane must enclose the path centre in exactly one hole.
      4. Aim per jet: vertical rays on the nozzle line inside each chute -> pitch, Z at the heater block face, Z at the nozzle.
    """
    from mercury_toolhead import duct_sections

    t_b = trimesh.load(os.path.join(ROOT, "stl", "toolhead", "toolhead_body_installed.stl"))
    t_b.merge_vertices()
    b_m = from_trimesh(t_b)
    drop = P.HOTEND_VOLCANO_DROP
    z_block_bot, z_nozzle_tip = -30.5 - drop, -35.5 - drop
    secs_d, f_d = duct_sections(P)
    keys = list(secs_d)
    x0, x1, y0, y1, zf = P.blower_outlet

    plugs = [box(x0 - 1.5, x1 + 1.5, y0 - 1.5, y1 + 1.5, zf - 0.05, zf + 3.0)]
    W = {k: _unit3(secs_d[k][-1][1]) for k in keys}
    for k in keys:
        c_out, f, vf = np.asarray(secs_d[k][-1][0]), f_d[k], np.asarray(secs_d[k][-1][2])
        plugs.append(m3.Manifold.hull_points([(c_out + a * W[k] + b * vf + t * f).tolist()
                                              for a in (-11.0, 11.0) for b in (-5.5, 5.5) for t in (-0.15, 2.0)]))
    plugged = union([b_m] + plugs)
    env = (-80.0, 80.0, -110.0, 30.0, -80.0, 70.0)
    shells = to_trimesh(box(*env) - plugged).split(only_watertight=False)
    inner = [s for s in shells if s.volume > 1.0 and all(s.bounds[0][i] > env[2 * i] + 1 and s.bounds[1][i] < env[2 * i + 1] - 1
                                                         for i in range(3))]
    ext = [s for s in shells if s.volume < -1.0]
    cav = None
    for s in inner:                                          # the duct cavity = the void touching the inlet plane
        if abs(s.bounds[1][2] - zf) < 0.5 and s.bounds[0][2] < -30.0:
            cav = s
    cavity_ok, vol, cb = False, 0.0, None
    wmin = wp05 = wmed = 0.0
    nsamp = 0
    if cav is not None and cav.is_watertight and len(ext) == 1:
        vol = round(float(cav.volume / 1000.0), 3)
        cb = [[round(float(v), 2) for v in cav.bounds[0]], [round(float(v), 2) for v in cav.bounds[1]]]
        def _reaches(k):
            rel = cav.vertices - np.asarray(secs_d[k][-1][0])
            vk = np.asarray(secs_d[k][-1][2])
            return bool(np.any((np.abs(rel @ f_d[k]) < 0.5) & (np.abs(rel @ W[k]) < 9.0) & (np.abs(rel @ vk) < 6.0)))
        cavity_ok = all(_reaches(k) for k in keys) and vol > 2.0
        e = ext[0].copy(); e.invert()
        np.random.seed(42)
        pts, _ = trimesh.sample.sample_surface(cav, 12000)
        mask = pts[:, 2] < zf - 0.7
        for k in keys:
            rel = pts - np.asarray(secs_d[k][-1][0])
            vfk = np.asarray(secs_d[k][-1][2])
            mask &= ~((np.abs(rel @ W[k]) < 14.0) & (np.abs(rel @ vfk) < 7.0) & ((rel @ f_d[k]) > -0.8))
        pw = pts[mask]
        _, dists, _ = trimesh.proximity.closest_point(e, pw)
        nsamp = int(len(pw))
        wmin, wp05, wmed = (round(float(v), 3) for v in (np.min(dists), np.percentile(dists, 5), np.median(dists)))
    wall_ok = wmin >= 1.0 and wmed >= 1.5

    t_plug = to_trimesh(plugged)
    leaks, checked = [], 0
    for k in keys:
        secs = secs_d[k]
        for i in range(len(secs) - 1):
            ca, ua, va = (np.asarray(v, float) for v in secs[i][:3])
            cb_, ub, vb = (np.asarray(v, float) for v in secs[i + 1][:3])
            na, nb = _unit3(np.cross(ua, va)), _unit3(np.cross(ub, vb))
            if na @ (cb_ - ca) < 0: na = -na
            if nb @ (cb_ - ca) < 0: nb = -nb
            # off the ring planes (coplanar hull faces); on sharp turns (> 45 deg) only the middle of the segment
            ts = (0.1, 0.25, 0.5, 0.75, 0.9) if abs(float(na @ nb)) > 0.7 else (0.25, 0.5, 0.75)
            for t in ts:
                if (i == 0) or (i == len(secs) - 2 and t > 0.8):
                    continue
                c = (1 - t) * ca + t * cb_
                n = _unit3((1 - t) * na + t * nb)
                checked += 1
                # a real hole shows on neighbouring planes too; a single-plane miss is a coplanar-facet artefact
                if sum(_enclosed_in_section(t_plug, c + d * n, n) for d in (-0.07, 0.0, 0.07)) < 2:
                    leaks.append({"branch": k, "seg": i, "t": t, "centre": [round(float(v), 2) for v in c]})

    aim = {}
    ds = [17.0, 17.3, 17.6, 17.9]
    tan_p = math.tan(math.radians(P.DUCT_OUT_PITCH_DEG))
    for k in keys:
        side = 1.0 if k == "right" else -1.0
        zm, hgt = [], []
        for d in ds:
            hits, _, _ = t_b.ray.intersects_location([[side * d, P.NOZZLE_Y, 10.0]], [[0.0, 0.0, -1.0]])
            zz = sorted(float(h[2]) for h in hits)
            zd = P.DUCT_AIM_Z + d * tan_p
            gaps = [(zz[i], zz[i + 1]) for i in range(len(zz) - 1) if zz[i] < zd < zz[i + 1]]
            lo, hi = gaps[0] if gaps else (zd, zd)
            zm.append((lo + hi) / 2.0); hgt.append(hi - lo)
        slope, icpt = (float(v) for v in np.polyfit(ds, zm, 1))
        pitch = round(math.degrees(math.atan(slope)), 2)
        z_blk, z_noz = round(icpt + slope * 11.5, 2), round(icpt, 2)
        ok = pitch >= 20.0 and z_blk <= z_block_bot - 0.5 and (z_nozzle_tip - 3.0) <= z_noz <= (z_nozzle_tip - 0.5) and min(hgt) > 2.0
        aim[k] = {"sample_abs_X_mm": ds, "channel_mid_Z_mm": [round(v, 2) for v in zm],
                  "channel_height_vertical_mm": [round(v, 2) for v in hgt], "measured_exit_pitch_deg": pitch,
                  "projected_Z_at_heater_block_face_mm": z_blk, "clearance_below_heater_block_mm": round(z_block_bot - z_blk, 2),
                  "projected_Z_at_nozzle_mm": z_noz, "distance_below_nozzle_tip_mm": round(z_nozzle_tip - z_noz, 2), "aim_ok": ok}
    aim_ok = all(v["aim_ok"] for v in aim.values())
    return {
        "sealed_voids_in_body": len(inner), "duct_cavity_found": cav is not None, "duct_cavity_vol_cm3": vol,
        "duct_cavity_bounds": cb, "duct_cavity_sealed_ok": cavity_ok, "wall_thickness_samples": nsamp,
        "wall_min_mm": wmin, "wall_p05_mm": wp05, "wall_median_mm": wmed, "wall_thickness_ok": wall_ok,
        "path_sections_checked": checked, "path_leaks": leaks, "jet_aim": aim,
        "heater_block_bottom_Z_mm": z_block_bot, "nozzle_tip_Z_mm": z_nozzle_tip,
        "airtight_ok": cavity_ok and wall_ok and aim_ok and len(leaks) == 0 and len(inner) == 1,
    }


def _unit3(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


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

    # --- 2/3. -X / +X: the carriage block's bumpers must touch the real X-joints before anything else does ---
    xj_L_full = union([xjoints["XJoint_L_Bottom"], xjoints["XJoint_L_Top"]])
    xj_R_full = union([xjoints["XJoint_R_Bottom"], xjoints["XJoint_R_Top"]])
    blk = parts["toolhead_carriage_block"]
    rest = union([parts["toolhead_body"], parts["toolhead_fan_shroud"], hw["Blower_5015"], hw["SHCS_heads"],
                  hw["M12_probe"], hw["Fan_4010"]])
    x0 = 205.5 - P.BUMPER_X_RIGHT

    def _first(obj, xj, xs):
        for x in xs:
            if float((obj.translate([float(x), 0.0, 0.0]) ^ xj).volume()) > 0.05:
                return round(float(x), 2)
        return None
    xs_L = np.arange(-(x0 - 3.0), -(x0 + 1.1), -0.25)
    xs_R = np.arange(x0 - 3.0, x0 + 1.1, 0.25)
    first_xL_bumper, first_xL_m12 = _first(blk, xj_L_full, xs_L), _first(rest, xj_L_full, xs_L)
    first_xR_bumper, first_xR_5015_shcs = _first(blk, xj_R_full, xs_R), _first(rest, xj_R_full, xs_R)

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
            "bumper_first_contact_X_mm": first_xL_bumper,
            "rest_of_toolhead_contact_in_sweep": first_xL_m12,
            "bumper_hits_first_ok": ok_xL,
        },
        "x_plus_contact": {
            "bumper_first_contact_X_mm": first_xR_bumper,
            "rest_of_toolhead_contact_in_sweep": first_xR_5015_shcs,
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
        toolhead_parts["toolhead_carriage_block"],
        toolhead_parts["toolhead_body"],
        toolhead_parts["toolhead_fan_shroud"],
        hw["Hotend"],
        hw["Fan_4010"],
        hw["Blower_5015"],
        hw["M12_probe"],
        hw["MGN12H_carriage"],
        hw["SHCS_heads"],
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
            "probe_left_shortfall_mm": round(max(0.0, float(probe_x_min) + 150.0), 2),
            "probe_right_shortfall_mm": round(max(0.0, 150.0 - float(probe_x_max)), 2),
        },
        "optimal_front_shifted_300x300_bed": {
            "recommended_bed_center_Y_mm": round((float(nozzle_y_min) + float(nozzle_y_max)) / 2.0, 2),
            "bed_X_mm": [-150.0, 150.0],
            "bed_Y_mm": [round((float(nozzle_y_min) + float(nozzle_y_max)) / 2.0 - 150.0, 2),
                         round((float(nozzle_y_min) + float(nozzle_y_max)) / 2.0 + 150.0, 2)],
            "y_margin_spare_mm": round(float(y_travel) - 300.0, 2),
            "nozzle_coverage_pct": 100.0 if (x_travel >= 300.0 and y_travel >= 300.0) else round(100.0 * min(1.0, y_travel / 300.0), 1),
            "probe_mesh_X_mm": [round(max(-150.0, float(probe_x_min)), 2), round(min(150.0, float(probe_x_max)), 2)],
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


def _section_plot(ax, items, origin, normal, axes, ls="-", lw=1.8, label_suffix=""):
    for tm, col, lbl in items:
        sct = tm.section(plane_origin=origin, plane_normal=normal)
        if sct is None:
            continue
        first = True
        for ent in sct.entities:
            pts = sct.vertices[ent.points]
            ax.plot(pts[:, axes[0]], pts[:, axes[1]], color=col, lw=lw, ls=ls, label=(lbl + label_suffix) if first else None)
            first = False


def render_all(P, installed, printed, hw, xjoints, gantry_res, frame_parts, route_both_belts, duct_res=None):
    os.makedirs(IMG_DIR, exist_ok=True)
    X_YRAIL, Z_FRAME_TOP = 230.0, -19.85
    C_BLK, C_BODY, C_SHROUD = "#dc2626", "#2563eb", "#9ca3af"

    # 1. Toolhead views (assembled, fan shroud hidden, exploded)
    fig = plt.figure(figsize=(18, 12), facecolor="white")
    views = [("Front-right", 22, -50, "on"), ("Front-left (5015 intake)", 22, -130, "on"),
             ("Front-right (fan shroud hidden)", 22, -50, "off"), ("Right side (fan shroud hidden)", 0, 0, "off"),
             ("Front (fan shroud hidden)", 0, -90, "off"), ("Exploded: carriage block / body / fan shroud", 22, -50, "exploded")]
    for idx, (title, elev, azim, mode) in enumerate(views, 1):
        ax = fig.add_subplot(2, 3, idx, projection="3d")
        ex = mode == "exploded"
        _add_mesh(ax, installed["toolhead_carriage_block"].translate([0, 25.0 if ex else 0.0, 0]), C_BLK, 0.9)
        _add_mesh(ax, installed["toolhead_body"], C_BODY, 0.85)
        if mode != "off":
            _add_mesh(ax, installed["toolhead_fan_shroud"].translate([0, -45.0 if ex else 0.0, 0]), C_SHROUD, 0.95, lw=0.15)
            _add_mesh(ax, hw["Fan_4010"].translate([0, -45.0 if ex else 0.0, 0]), "#1f2937", 0.35, lw=0.15)
        if not ex:
            _add_mesh(ax, hw["2020_X_beam"], "#9ca3af", 0.25, lw=0.25)
            _add_mesh(ax, hw["MGN12H_carriage"], "#4b5563", 0.35, lw=0.25)
            _add_mesh(ax, hw["Belt_A_full"], "#111827", 0.75, lw=0.1)
            _add_mesh(ax, hw["Belt_B_full"], "#374151", 0.75, lw=0.1)
        _add_mesh(ax, hw["Hotend"], "#d97706", 0.45, lw=0.1)
        _add_mesh(ax, hw["Blower_5015"], "#6366f1", 0.35, lw=0.1)
        _add_mesh(ax, hw["M12_probe"], "#0891b2", 0.45, lw=0.1)
        ax.set_xlim(-55, 55); ax.set_ylim(-125 if ex else -85, 50 if ex else 25); ax.set_zlim(-48, 45)
        ax.set_box_aspect([110, 175 if ex else 110, 93])
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title, fontsize=11, fontweight="bold")
        ax.set_xlabel("X"); ax.set_ylabel("Y"); ax.set_zlabel("Z")
    plt.suptitle("ZeroG Mercury One.1 Toolhead Rev 17.1 — 3 printed parts: carriage block (red), body (blue), fan shroud (grey)",
                 fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_toolhead_views.png"), dpi=160)
    plt.close(fig)

    # 2. Belt clamp sections
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7), facecolor="white")
    items = [(to_trimesh(installed["toolhead_body"]), C_BODY, "Body"), (to_trimesh(installed["toolhead_carriage_block"]), C_BLK, "Carriage block"),
             (to_trimesh(installed["toolhead_fan_shroud"]), "#6b7280", "Fan shroud"),
             (to_trimesh(hw["SHCS_M4"]), "#111827", "M4x12 SHCS"), (to_trimesh(hw["Inserts_M4"]), "#ca8a04", "M4 inserts"),
             (to_trimesh(hw["2020_X_beam"]), "#9ca3af", "2020 X-beam"), (to_trimesh(hw["MGN12_X_rail"]), "#6b7280", "MGN12 rail"),
             (to_trimesh(hw["MGN12H_carriage"]), "#374151", "MGN12H"), (to_trimesh(hw["Belt_A_full"]), "#f97316", "Belt A (Z=+5)"),
             (to_trimesh(hw["Belt_B_full"]), "#eab308", "Belt B (Z=+15)"), (to_trimesh(hw["Hotend"]), "#b45309", "CR-10 + Volcano"),
             (to_trimesh(hw["Fan_4010"]), "#1f2937", "4010")]
    for xcut, ax, title in [(15.0, ax1, "YZ section at X = +15 (belt channels, lower M4)"),
                            (0.0, ax2, "YZ section at X = 0 (2x M4, lip, heatsink, 4010 funnel)")]:
        _section_plot(ax, items, [xcut, 0, 0], [1, 0, 0], (1, 2))
        ax.axvline(P.Y_BELT, color="#ef4444", ls="--", lw=1.0, alpha=0.6, label=f"Y_BELT={P.Y_BELT}")
        ax.axhline(Z_FRAME_TOP, color="#64748b", ls="-.", lw=1.0, alpha=0.7, label="Frame top (Z=-19.85)")
        ax.set_aspect("equal"); ax.set_xlim(-80, 20); ax.set_ylim(-50, 44); ax.grid(True, alpha=0.3)
        ax.set_xlabel("Y (mm, -Y = front)"); ax.set_ylabel("Z (mm, 0 = beam bottom)")
        ax.set_title(title, fontsize=10.5, fontweight="bold"); ax.legend(loc="lower left", fontsize=7.5, ncol=2)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_belt_clamp_section.png"), dpi=160)
    plt.close(fig)

    # 3. Print orientations
    fig = plt.figure(figsize=(16, 5.2), facecolor="white")
    plate_items = [("Carriage block\n(saddle top down)", printed["toolhead_carriage_block"], C_BLK),
                   ("Body\n(top plate down)", printed["toolhead_body"], C_BODY),
                   ("Fan shroud\n(faceplate down)", printed["toolhead_fan_shroud"], "#6b7280"),
                   ("Y bumper L/R\n(flat)", printed["y_homing_bumper_left"], "#ec4899")]
    for idx, (title, M, col) in enumerate(plate_items, 1):
        ax = fig.add_subplot(1, len(plate_items), idx, projection="3d")
        _add_mesh(ax, M, col, 0.88)
        b = M.bounding_box()
        span = max(b[3] - b[0], b[4] - b[1], b[5] - b[2], 20.0) * 0.65
        cx, cy = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2
        ax.set_xlim(cx - span, cx + span); ax.set_ylim(cy - span, cy + span); ax.set_zlim(0, max(2 * span, b[5] + 2))
        ax.set_box_aspect([1, 1, 1]); ax.view_init(elev=25, azim=-45); ax.set_title(title, fontsize=10, fontweight="bold")
    plt.suptitle("Print orientations (Bambu Lab X1C, PETG-HS)", fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_print_orientations.png"), dpi=150)
    plt.close(fig)

    # 4. Gantry overview + reach
    fig = plt.figure(figsize=(16.5, 7.8), facecolor="white")
    ax1 = fig.add_subplot(1, 2, 1, projection="3d")
    for k, m in frame_parts.items():
        col, alp = (("#ec4899", 0.9) if "bumper" in k else ("#f59e0b", 0.7) if "Front" in k
                    else ("#475569", 0.7) if "Stepper" in k else ("#94a3b8", 0.45))
        _add_mesh(ax1, m, col, alp, lw=0.05 if ("Stepper" in k or "Front" in k) else 0.2)
    _add_mesh(ax1, box(-220, 220, -10, 10, 0, 20), "#64748b", 0.55)
    _add_mesh(ax1, box(-200, 200, -6, 6, 20, 28), "#334155", 0.80)
    _add_mesh(ax1, box(-236, -224, -155.5, 194.5, -19.85, -11.85), "#334155", 0.80)
    _add_mesh(ax1, box(224, 236, -155.5, 194.5, -19.85, -11.85), "#334155", 0.80)
    _add_mesh(ax1, installed["toolhead_carriage_block"], C_BLK, 0.9)
    _add_mesh(ax1, installed["toolhead_body"], C_BODY, 0.9)
    _add_mesh(ax1, installed["toolhead_fan_shroud"], "#9ca3af", 0.9)
    ax1.set_xlim(-260, 260); ax1.set_ylim(-240, 270); ax1.set_zlim(-60, 100)
    ax1.set_box_aspect([520, 510, 160]); ax1.view_init(elev=28, azim=-50)
    ax1.set_title("HyperCube 300 V2 + ZeroG Mercury One.1 (real mounts & belts)", fontsize=12, fontweight="bold")
    ax2 = fig.add_subplot(1, 2, 2)
    ax2.plot([-240, 240, 240, -240, -240], [-220, -220, 220, 220, -220], "k-", lw=2, label="Outer frame (480x440)")
    ba = gantry_res["bed_and_probe_reach"]
    xr, yr = ba["nozzle_reach_X_mm"], ba["nozzle_reach_Y_mm"]
    pxr, pyr = ba["probe_reach_X_mm"], ba["probe_reach_Y_mm"]
    ax2.fill([xr[0], xr[1], xr[1], xr[0]], [yr[0], yr[0], yr[1], yr[1]], color="#10b981", alpha=0.18, edgecolor="#059669", lw=2,
             label=f"Nozzle reach ({gantry_res['x_travel_mm']:.1f} x {gantry_res['y_travel_mm']:.1f})")
    ax2.fill([pxr[0], pxr[1], pxr[1], pxr[0]], [pyr[0], pyr[0], pyr[1], pyr[1]], color="#06b6d4", alpha=0.12,
             edgecolor="#0891b2", lw=1.5, ls=":", label=f"M12 probe reach (X=[{pxr[0]:.0f},{pxr[1]:.0f}])")
    by = ba["optimal_front_shifted_300x300_bed"]["bed_Y_mm"]
    ax2.plot([-150, 150, 150, -150, -150], [by[0], by[0], by[1], by[1], by[0]], color="#2563eb", lw=2.2, ls="-.",
             label=f"300x300 bed at Y=[{by[0]:.1f},{by[1]:.1f}]")
    (sA, _, _), (sB, _, _) = route_both_belts(0.0, 15.0)
    for p1_, p2_ in sA:
        ax2.plot([p1_[0], p2_[0]], [p1_[1], p2_[1]], color="#ef4444", lw=1.6, alpha=0.7)
    for p1_, p2_ in sB:
        ax2.plot([p1_[0], p2_[0]], [p1_[1], p2_[1]], color="#f59e0b", lw=1.3, ls="--", alpha=0.7)
    ax2.set_aspect("equal"); ax2.set_xlim(-265, 265); ax2.set_ylim(-245, 275); ax2.grid(True, alpha=0.3)
    ax2.set_xlabel("X (mm)"); ax2.set_ylabel("Y (mm, -Y = front)")
    ax2.set_title("Nozzle reach, probe reach & bed placement", fontsize=12, fontweight="bold")
    ax2.legend(loc="lower center", fontsize=7.8, ncol=2)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_gantry_overview.png"), dpi=160)
    plt.close(fig)

    # 5. Verification sheet: duct path (top view), jet aim, +Y stop, +X stop
    fig, ((ax1, ax_aim), (ax2, ax3)) = plt.subplots(2, 2, figsize=(15, 11.5), facecolor="white")
    drop = P.HOTEND_VOLCANO_DROP
    z_block_bot, z_nozzle_tip = -30.5 - drop, -35.5 - drop
    t_body = to_trimesh(installed["toolhead_body"])
    top_items = [(to_trimesh(hw["Hotend"]), "#475569", "Volcano block"), (t_body, C_BODY, "Body / duct"),
                 (to_trimesh(hw["M12_probe"]), "#0891b2", "M12 probe"), (to_trimesh(hw["Blower_5015"]), "#6366f1", "5015")]
    _section_plot(ax1, top_items, [0, 0, -34.0], [0, 0, 1], (0, 1), label_suffix=" (Z=-34)")
    _section_plot(ax1, [(t_body, "#93c5fd", "Body / duct")], [0, 0, -28.0], [0, 0, 1], (0, 1), ls="--", lw=1.2, label_suffix=" (Z=-28)")
    ax1.set_aspect("equal"); ax1.set_xlim(-45, 45); ax1.set_ylim(-75, -15); ax1.grid(True, alpha=0.3)
    ax1.set_xlabel("X (mm)"); ax1.set_ylabel("Y (mm, -Y = front)")
    ax1.set_title("U duct round the heater block (XY sections)\nleft branch straight down, right branch round the front",
                  fontsize=10.5, fontweight="bold")
    ax1.legend(loc="upper left", fontsize=7)

    aims = duct_res["jet_aim"] if duct_res else {}
    _section_plot(ax_aim, [(to_trimesh(hw["Hotend"]), "#475569", f"Volcano (block bottom Z={z_block_bot:.1f}, tip Z={z_nozzle_tip:.1f})"),
                           (t_body, C_BODY, "Duct chutes (Y=-39)")], [0, P.NOZZLE_Y, 0], [0, 1, 0], (0, 2), lw=2.0)
    tan_p = math.tan(math.radians(P.DUCT_OUT_PITCH_DEG))
    half_z = (P.DUCT_OUT_H / 2.0) / math.cos(math.radians(P.DUCT_OUT_PITCH_DEG))
    for k, col, sgn in (("left", "#059669", -1.0), ("right", "#7c3aed", 1.0)):
        xr_ = sgn * np.linspace(20.0, 0.0, 40)
        zr = P.DUCT_AIM_Z + np.abs(xr_) * tan_p
        ax_aim.fill_between(xr_, zr - half_z, zr + half_z, color=col, alpha=0.15)
        a_ = aims.get(k)
        lbl = (f"{k} jet {a_['measured_exit_pitch_deg']:.1f}° (Z={a_['projected_Z_at_heater_block_face_mm']:.1f} at block, "
               f"{a_['projected_Z_at_nozzle_mm']:.1f} at nozzle)") if a_ else f"{k} jet"
        ax_aim.plot(xr_, zr, color=col, lw=2.0, ls="--", label=lbl)
    ax_aim.scatter([0.0], [z_nozzle_tip], c=["#dc2626"], s=55, zorder=6)
    ax_aim.set_aspect("equal"); ax_aim.set_xlim(-30, 30); ax_aim.set_ylim(-52, -14); ax_aim.grid(True, alpha=0.3)
    ax_aim.set_xlabel("X (mm)"); ax_aim.set_ylabel("Z (mm)")
    ax_aim.set_title("Jet aim (XZ at Y=-39): two jets under the block to the tip", fontsize=10.5, fontweight="bold")
    ax_aim.legend(loc="upper left", fontsize=7.5)

    y_stop = P.Y_BUMPER_STRIKE_Y - 14.00
    t_xjL = to_trimesh(xjoints["XJoint_L_Bottom"].translate([0.0, y_stop, 0.0]))
    t_ybL = to_trimesh(installed["y_homing_bumper_left"].translate([-X_YRAIL, 0.0, Z_FRAME_TOP]))
    for tm, z_sl, col, lbl, ls in [(t_xjL, Z_FRAME_TOP + 20.0, "#2563eb", "XJoint_L_Bottom (Z+20)", "-"),
                                   (t_ybL, Z_FRAME_TOP + 20.0, "#ec4899", "Y bumper pad (Z+20)", "-"),
                                   (t_ybL, Z_FRAME_TOP + 8.0, "#9d174d", "Y bumper riser (Z+8)", "--")]:
        s_ = tm.section(plane_origin=[0, 0, z_sl], plane_normal=[0, 0, 1])
        if s_:
            first = True
            for ent in s_.entities:
                pts = s_.vertices[ent.points]
                ax2.plot(pts[:, 0] + X_YRAIL, pts[:, 1], color=col, lw=2.2, ls=ls, label=lbl if first else None)
                first = False
    yc0, yc1 = y_stop - 4.05 - 22.7, y_stop - 4.05 + 22.7
    ax2.fill([-13.5, 13.5, 13.5, -13.5], [yc0, yc0, yc1, yc1], color="#64748b", alpha=0.35, edgecolor="#334155", lw=2, label="MGN12H Y-carriage")
    ax2.axhline(194.5, color="#dc2626", ls=":", lw=1.8, label="Y-rail end (+194.5)")
    ax2.set_aspect("equal"); ax2.set_xlim(-16, 28); ax2.set_ylim(160, 203); ax2.grid(True, alpha=0.3)
    ax2.set_xlabel("X inboard from left Y-2020 centre (mm)"); ax2.set_ylabel("World Y (mm)")
    ax2.set_title(f"+Y stop (Y_beam=+{y_stop:.2f}): X-joint hits the pad, carriage clear", fontsize=10.5, fontweight="bold")
    ax2.legend(loc="lower left", fontsize=7.5)

    x_stop_R = 205.50 - P.BUMPER_X_RIGHT
    for tm, z_sl, col, lbl in [
        (to_trimesh(xjoints["XJoint_R_Top"]), 23.0, "#475569", "XJoint_R_Top (Z=+23)"),
        (to_trimesh(xjoints["XJoint_R_Bottom"]), -5.0, "#94a3b8", "XJoint_R_Bottom (Z=-5)"),
        (to_trimesh(installed["toolhead_carriage_block"].translate([x_stop_R, 0.0, 0.0])), 23.0, C_BLK, f"+X bumper (X=+{P.BUMPER_X_RIGHT:.1f}, hits first)"),
        (to_trimesh(installed["toolhead_fan_shroud"].translate([x_stop_R, 0.0, 0.0])), 10.0, "#6b7280", "Fan shroud (Z=+10)"),
        (to_trimesh(installed["toolhead_body"].translate([x_stop_R, 0.0, 0.0])), 0.0, C_BODY, "Body + probe ring (Z=0)"),
    ]:
        sct = tm.section(plane_origin=[0, 0, z_sl], plane_normal=[0, 0, 1])
        if sct:
            first = True
            for ent in sct.entities:
                pts = sct.vertices[ent.points]
                ax3.plot(pts[:, 0], pts[:, 1], color=col, lw=2.0, label=lbl if first else None)
                first = False
    ax3.axvline(205.50, color="#111827", ls="--", lw=1.2, alpha=0.7, label="XJoint_R inboard plane (+205.50)")
    ax3.set_aspect("equal"); ax3.set_xlim(110, 225); ax3.set_ylim(-85, 40); ax3.grid(True, alpha=0.3)
    ax3.set_xlabel("World X (mm)"); ax3.set_ylabel("Y relative to X-beam (mm)")
    ax3.set_title(f"+X stop (X=+{x_stop_R:.1f}, symmetric with -X): bumper hits first", fontsize=10.5, fontweight="bold")
    ax3.legend(loc="lower left", fontsize=7)
    plt.suptitle("Rev 17.1 verification — U duct, jet aim, real-STL contact order", fontsize=13.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_verification.png"), dpi=160)
    plt.close(fig)


def main():
    os.makedirs(SIM_DIR, exist_ok=True)
    P, installed, printed, build_info = build_all()
    hw = build_toolhead_hardware(P)
    xjoints = load_real_stock_xjoints()

    pairs_checked, th_collisions, clearances = check_toolhead_collisions(P, installed, hw)
    fasteners_checked, blocked_fasteners = check_fastener_access(P, installed, hw)
    fastener_insertion = check_fastener_insertion_and_seating(P, installed, hw)
    screw_lengths = check_screw_lengths(P, installed)
    duct = check_duct_airtightness(P, installed)
    contact_order = check_sensorless_contact_order(P, installed, hw, xjoints)
    gantry_res, frame_parts, route_both_belts = simulate_gantry(P, installed, hw, xjoints)

    report = {
        "architecture": "ZeroG Mercury One.1 (3x MGN12H) on HyperCube 300 V2 frame — toolhead Rev 17.1: carriage block + one-piece body "
                        "(belt clamp, heatsink seat, M12 probe ring, upright 5015 seat, two-sided U duct) + 4010 fan shroud (no cover)",
        "step_verification": {"source": "ZeroGDesign/docs (gh-pages) docs/assets/stl/m1_1/mercury_235_assembly.step",
                              "Y_BELT_mm": P.Y_BELT, "Z_BELT_A_mm": P.Z_BELT_A, "Z_BELT_B_mm": P.Z_BELT_B, "belt_teeth_face": "-Y (front)"},
        "toolhead_check": {"pairs_checked": pairs_checked, "collisions_count": len(th_collisions), "collisions": th_collisions,
                           "clearances": clearances},
        "fastener_access_audit": {"fasteners_checked": fasteners_checked, "blocked_count": len(blocked_fasteners), "blocked": blocked_fasteners},
        "fastener_insertion_and_seating": fastener_insertion,
        "screw_length_audit": screw_lengths,
        "duct_airtightness": duct,
        "sensorless_contact_order": contact_order,
        "gantry_simulation": gantry_res,
    }
    report["all_clear"] = bool(len(th_collisions) == 0 and clearances["clearances_ok"] and len(blocked_fasteners) == 0
                               and fastener_insertion["insertion_ok"] and screw_lengths["lengths_ok"] and duct["airtight_ok"]
                               and contact_order["all_contact_orders_ok"] and gantry_res["poses_with_collisions"] == 0
                               and min(gantry_res["rear_toolhead_to_stepper_body_gap_at_corners"].values()) >= 1.0
                               and min(gantry_res["rear_corner_diagonal_margin_vs_real_frame_mm"].values()) >= 1.0
                               and gantry_res["belt_3d_clearance_vs_real_mounts"]["belt_3d_clear_ok"])
    with open(os.path.join(SIM_DIR, "report.json"), "w") as f:
        json.dump(report, f, indent=2)

    render_all(P, installed, printed, hw, xjoints, gantry_res, frame_parts, route_both_belts, duct)

    print("\n=== REV 17 FULL VERIFICATION SUMMARY ===")
    print(f"Toolhead collisions (screws, nuts, inserts): {len(th_collisions)} / {pairs_checked} pairs")
    for c in th_collisions: print("  COLLISION:", c)
    print("Toolhead clearances                      :", json.dumps(clearances))
    print(f"Fastener access                          : {len(blocked_fasteners)} / {fasteners_checked} blocked")
    for b in blocked_fasteners: print("  BLOCKED:", b)
    print(f"Insertion / slide-on sweeps              : {fastener_insertion['insertion_ok']} {fastener_insertion['sweeps']}")
    for iss in fastener_insertion["issues"]: print("  ISSUE:", iss)
    print(f"U duct plugged cavity + aim              : {duct['airtight_ok']} (voids={duct['sealed_voids_in_body']}, "
          f"vol={duct['duct_cavity_vol_cm3']} cm3, wall min/med={duct['wall_min_mm']}/{duct['wall_median_mm']} mm, "
          f"jets={json.dumps({k: [v['measured_exit_pitch_deg'], v['projected_Z_at_heater_block_face_mm'], v['projected_Z_at_nozzle_mm'], min(v['channel_height_vertical_mm'])] for k, v in duct['jet_aim'].items()})}, "
          f"{duct['path_sections_checked']} sections, {len(duct['path_leaks'])} leaks)")
    for lk in duct["path_leaks"]: print("  LEAK:", lk)
    sl = screw_lengths
    print(f"Screw lengths (shank + engagement)       : {sl['screws_checked'] - len(sl['failures'])} / {sl['screws_checked']} OK")
    for fl in sl["failures"]: print(f"  SCREW: {fl}")
    print("Sensorless contact order (real XJoints)  :", json.dumps(contact_order))
    print("Rear toolhead vs stepper bodies          :", gantry_res["rear_toolhead_to_stepper_body_gap_at_corners"])
    print("Rear corner margin vs real frame STLs    :", gantry_res["rear_corner_diagonal_margin_vs_real_frame_mm"])
    print("Bed & M12 probe reach                    :", json.dumps(gantry_res["bed_and_probe_reach"]))
    print(f"Gantry X / Y travel                      : {gantry_res['x_travel_mm']} x {gantry_res['y_travel_mm']} mm")
    print(f"Gantry collisions (real mounts/XJoints)  : {gantry_res['poses_with_collisions']} / {gantry_res['poses_tested']} poses")
    print(f"3D belts vs real mounts clearance        : {gantry_res['belt_3d_clearance_vs_real_mounts']}")
    print(f"Belt length variation                    : {gantry_res['belt_length_variation_mm']} mm")
    print(f"ALL CLEAR                                : {report['all_clear']}")


if __name__ == "__main__":
    main()
