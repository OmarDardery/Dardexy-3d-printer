"""ZeroG Mercury One.1 + HyperCube 300 V2: full toolhead + gantry verification (toolhead Rev 19: E34M1).

Toolhead = E34M1 (EVA 3 for Mercury One.1, Jonathan Harper, CC BY-NC-SA 4.0) Front, Top, Rear Inlet, Dual
Horns, belt grabbers (stl/toolhead/e34m1/installed/) + this repo's CR-10 hotend mount, M12 probe mount and
Bowden cap. Checks, on the exported STLs and the real stock ZeroG STLs in `stl/zerog_m1_1/`:
  1. Toolhead interference matrix (own parts, E34M1 parts, hotend, fans, probe, carriage, beam, belts, every
     screw, nut and insert) plus key clearances (nozzle below the horns, heater block vs horns, probe height).
  2. Hex-key access corridor for every own-part fastener.
  3. Swept assembly moves: inserts, mount slide-in, hotend and probe up from below, screw drive-in.
  4. Screw lengths: shank vs printed parts and thread engagement.
  5. Sensorless contact order (-X, +X, +Y) against the real X-joints and Y bumpers.
  6. 25-pose CoreXY gantry sweep, 3D belts vs the real mounts, belt-length constancy, bed and probe reach.
  7. Toolhead mass and centre of mass.
  Ends with "ALL CLEAR: True" when every check passes.

Outputs: sim/report.json, docs/img/mercury_{toolhead_views,toolhead_sections,print_orientations,
gantry_overview,verification}.png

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
    ToolheadParams, E34M1_PARTS, box, zcyl, ycyl, xcyl, hex_prism_x, union, to_trimesh, build_all
)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIM_DIR = os.path.join(ROOT, "sim")
import variants as _variants
IMG_DIR = os.path.join(ROOT, "docs", "img") if _variants.name() == "300" else os.path.join(ROOT, "docs", "img", "variant_" + _variants.name())
ZEROG_DIR = os.path.join(ROOT, "stl", "zerog_m1_1")
CONTACT_TOL = 0.5   # mm^3 threshold for flush-mating bolted faces


def from_trimesh(t: trimesh.Trimesh) -> m3.Manifold:
    t = t.copy()
    t.merge_vertices()
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32),
                               tri_verts=np.asarray(t.faces, np.uint32)))


def load_real_stock_xjoints(X_YRAIL=ToolheadParams.FRAME_X_OUT / 2.0 - 10.0, Z_FRAME_TOP=-19.85, bottom_suffix=""):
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


MOTOR_ANGLE = 33.2   # deg: the stock ZeroG stepper-mount top caps hold the NEMA17 turned by this (left CCW, right CW)


def stepper_body(sign, x_motor, y_motor, d=0.0, z0=25.65, z1=73.65):
    """NEMA17 body (42.3 mm square, chamfered to 53.6 mm across corners) grown by d, turned MOTOR_ANGLE
    about its shaft at (sign * x_motor, y_motor)."""
    h = 21.15 + d
    body = box(-h, h, -h, h, z0 - d, z1 + d) ^ zcyl(0.0, 0.0, z0 - d, z1 + d, 53.6 + 2.0 * d, 72)
    return body.rotate([0.0, 0.0, -MOTOR_ANGLE * sign]).translate([sign * x_motor, y_motor, 0.0])


def load_real_stepper_mounts(X_OUT=ToolheadParams.FRAME_X_OUT, Y_OUT=480.0, Z_FRAME_TOP=-19.85):
    """Load the official stock ZeroG rear stepper mount STLs (bottom & top, left & right)
    placed at their exact STEP-verified positions on the HyperCube 300 V2 rear corners.

    Exact motor shaft & rear idler pin axes verified directly against STL bores & STEP:
      - Motor shafts (20T pulleys):  X = +-(X_OUT/2 - 30) = +-200.00 (Rev 20.6, 460 mm frame), Y = +248.00
      - Front single F695 idlers:    X = +-(X_OUT/2 - 10) = +-220.00, Y = +239.00
      - Rear double F695 idlers:     X = +-(X_OUT/2 - 10) = +-220.00, Y = +266.00
    """
    x_ext = X_OUT / 2.0      # 230.0 (Rev 20.6)
    y_front = Y_OUT / 2.0 - 25.0  # 215.0 (tower front face)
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


def load_real_front_towers(X_YRAIL=ToolheadParams.FRAME_X_OUT / 2.0 - 10.0, Y_OUT=480.0, Z_FRAME_TOP=-19.85):
    """Load the official stock ZeroG front tension towers & tension plates at their exact
    STEP-verified positions (front F695 idler pin axes at X = +-X_YRAIL = +-220.00 for Rev 20.6, Y = -202.00)."""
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


def build_toolhead_hardware(P: ToolheadParams):
    """Rev 19 hardware model (installed toolhead frame). Screws are head + Ø3.0 shank; nuts and inserts are
    hollow so a seated screw does not clash with its own nut / insert."""
    nx, ny, tip = P.NOZZLE_X, P.NOZZLE_Y, P.NOZZLE_TIP_Z
    hf, hb = P.hs_y
    hd_d, hd_h = P.M3_SHCS_HEAD_D, P.M3_SHCS_HEAD_H
    beam = box(-60.0, 60.0, -10.0, 10.0, 0.0, 20.0)
    x_rail = box(-60.0, 60.0, -6.0, 6.0, 20.0, 28.0)
    x_carriage = box(-P.CARRIAGE_X / 2.0, P.CARRIAGE_X / 2.0, -P.CARRIAGE_Y / 2.0, P.CARRIAGE_Y / 2.0,
                     P.CARRIAGE_Z0, P.CARRIAGE_Z1)
    yb0, yb1 = P.Y_BELT - P.BELT_T / 2.0, P.Y_BELT + P.BELT_T / 2.0

    def _belt(zc, xin):
        return union([box(-65.0, -xin, yb0, yb1, zc - 3.0, zc + 3.0), box(xin, 65.0, yb0, yb1, zc - 3.0, zc + 3.0)])
    belt_A_free, belt_B_free = _belt(P.Z_BELT_A, P.GRABBER_X + 0.1), _belt(P.Z_BELT_B, P.GRABBER_X + 0.1)

    # CR-10 heatsink (fins solid) + heatbreak + Volcano block + nozzle + coupler + PTFE
    heatsink = box(nx - P.HS_W / 2.0, nx + P.HS_W / 2.0, hf, hb, P.hs_z0, P.hs_z1)
    heatsink = heatsink - union([ycyl(nx + sx * P.HS_BOLT_X, P.hs_bolt_z, hf - 1.0, hb + 1.0, 3.2) for sx in (-1, 1)])
    heatbreak = zcyl(nx, ny, tip + 25.0, P.hs_z0, 3.0)
    heater_block = box(nx - 5.75, nx + 5.75, ny - 14.25, ny + 5.75, tip + 5.0, tip + 25.0)
    nozzle = m3.Manifold.cylinder(5.0, 0.6, 3.5, 48).translate([nx, ny, tip])
    coupler = zcyl(nx, ny, P.hs_z1, P.hs_z1 + 12.0, 12.7, 6)
    ptfe = zcyl(nx, ny, P.hs_z1 + 12.0, P.DECK_Z + P.CAP_T + P.CAP_BOSS_H + 25.0, 4.0)
    hotend = union([heatsink, heatbreak, heater_block, nozzle, coupler, ptfe])

    # 4010 on the mount face, 4 through holes
    fy0, fy1 = P.FRONT_Y0 - 10.0, P.FRONT_Y0
    fan_4010 = box(nx - 20.0, nx + 20.0, fy0, fy1, P.FAN_Z_CTR - 20.0, P.FAN_Z_CTR + 20.0) - \
        union([ycyl(x, z, fy0 - 1.0, fy1 + 1.0, 3.4) for x, z in P.fan_holes])
    blower = from_trimesh(trimesh.load(os.path.join(ROOT, "stl", "toolhead", "e34m1", "installed", "ref_5015_blower.stl")))
    m12_probe = zcyl(P.PROBE_X, P.PROBE_Y, P.probe_tip_z, P.probe_tip_z + P.PROBE_BODY_L, 12.0)

    # --- screws (heads, full = head + shank) ---
    def sx_screw(y, z, x_head_face, sgn, L):        # along X; sgn = direction of the shank (+1 = +X)
        h = xcyl(y, z, *sorted([x_head_face, x_head_face - sgn * hd_h]), hd_d)
        return h, union([h, xcyl(y, z, *sorted([x_head_face, x_head_face + sgn * L]), 3.0)])

    def sy_screw(x, z, y_head_face, L):              # along +Y
        h = ycyl(x, z, y_head_face - hd_h, y_head_face, hd_d)
        return h, union([h, ycyl(x, z, y_head_face, y_head_face + L, 3.0)])

    def sz_screw(x, y, z_head_face, L):              # down (-Z)
        h = zcyl(x, y, z_head_face, z_head_face + hd_h, hd_d)
        return h, union([h, zcyl(x, y, z_head_face - L, z_head_face, 3.0)])

    side = [sx_screw(P.SIDE_HOLE_Y, z, sx * 22.05, -sx, P.SIDE_SCREW_L + 0.05) for sx in (-1, 1) for z in P.SIDE_HOLE_Z]
    fan = [sy_screw(x, z, fy0, P.FAN_SCREW_L) for x, z in P.fan_holes]
    hs = [sy_screw(nx + sx * P.HS_BOLT_X, P.hs_bolt_z, hf, P.HS_SCREW_L) for sx in (-1, 1)]
    xo = P.FRONT_LEFT_X - 0.05 - P.PLATE_T
    abl = [sx_screw(P.ABL_HOLE_Y, z, xo, +1, 8.0) for z in P.ABL_HOLE_Z]
    sy_p, sz_p, ph, (pn0, pn1) = P.probe_screw
    pinch = sx_screw(sy_p, sz_p, ph, +1, P.PROBE_SCREW_L)
    cap = [sz_screw(x, y, P.DECK_Z + P.CAP_T, 8.0) for x, y in P.DECK_HOLES]
    cy_p, cz_p = P.cap_pinch
    cap_pinch = sx_screw(cy_p, cz_p, nx - 6.0, +1, 12.0)
    nut_cap = hex_prism_x(cy_p, cz_p, nx + 6.0 - P.M3_NUT_H, nx + 6.0 - 0.2, 5.5) - xcyl(cy_p, cz_p, nx, nx + 8.0, 3.05)
    nut_pinch = hex_prism_x(sy_p, sz_p, pn0 + 0.1, pn1 - 0.1, 5.5) - xcyl(sy_p, sz_p, pn0 - 1.0, pn1 + 1.0, 3.05)

    def ins(cyl_outer, cyl_bore):
        return cyl_outer - cyl_bore
    di = P.M3_INSERT_D   # a seated insert fills its melted-in hole
    ins_fan = union([ins(ycyl(x, z, fy1 + 0.05, fy1 + 4.0, di), ycyl(x, z, fy1 - 1, fy1 + 5, 3.05)) for x, z in P.fan_holes])
    ins_hs = union([ins(ycyl(nx + sx * P.HS_BOLT_X, P.hs_bolt_z, hb + 0.05, hb + 4.0, di),
                        ycyl(nx + sx * P.HS_BOLT_X, P.hs_bolt_z, hb - 1, hb + 5, 3.05)) for sx in (-1, 1)])
    ins_side = union([ins(xcyl(P.SIDE_HOLE_Y, z, *sorted([sx * 19.6, sx * 15.65]), di),
                          xcyl(P.SIDE_HOLE_Y, z, *sorted([sx * 23.0, sx * 14.0]), 3.05)) for sx in (-1, 1) for z in P.SIDE_HOLE_Z])
    heads = union([h for h, _ in side + fan + hs + abl + cap] + [pinch[0], cap_pinch[0]])
    return {
        "2020_X_beam": beam, "MGN12_X_rail": x_rail, "MGN12H_carriage": x_carriage,
        "Belt_A_free": belt_A_free, "Belt_B_free": belt_B_free,
        "Hotend": hotend, "Heater_block": heater_block, "Heatsink": heatsink, "Nozzle": nozzle,
        "Fan_4010": fan_4010, "Blower_5015": blower, "M12_probe": m12_probe,
        "SHCS_side": union([f for _, f in side]), "SHCS_fan": union([f for _, f in fan]),
        "SHCS_heatsink_M3x16": union([f for _, f in hs]), "SHCS_ABL_M3x8": union([f for _, f in abl]),
        "SHCS_probe_clamp_M3x8": pinch[1], "SHCS_cap_M3x8": union([f for _, f in cap]),
        "SHCS_cap_pinch_M3x12": cap_pinch[1], "Nut_cap_pinch": nut_cap,
        "SHCS_heads": heads, "Nut_pinch": nut_pinch,
        "Inserts_fan": ins_fan, "Inserts_heatsink": ins_hs, "Inserts_side": ins_side,
    }


def _min_gap(a, b, search=20.0):
    """Exact minimum distance between two Manifolds (capped at `search`; 0 if they touch or overlap)."""
    return float(a.min_gap(b, search))


OWN = ("toolhead_hotend_mount", "toolhead_probe_mount", "toolhead_bowden_cap")


def check_toolhead_collisions(P, parts, hw):
    """Every pair among the E34M1 parts, the 3 own parts and the hardware. E34M1-to-E34M1 contacts and the
    5015 in its Rear Inlet are E34M1's own design (listed, not counted)."""
    items = {k: parts[k] for k in E34M1_PARTS + OWN}
    for k in ("2020_X_beam", "MGN12_X_rail", "MGN12H_carriage", "Belt_A_free", "Belt_B_free", "Hotend",
              "Fan_4010", "Blower_5015", "M12_probe", "SHCS_side", "SHCS_fan", "SHCS_heatsink_M3x16",
              "SHCS_ABL_M3x8", "SHCS_probe_clamp_M3x8", "SHCS_cap_M3x8", "SHCS_cap_pinch_M3x12", "Nut_pinch", "Nut_cap_pinch", "Inserts_fan", "Inserts_heatsink",
              "Inserts_side"):
        items[k] = hw[k]
    vendor = set(E34M1_PARTS) | {"Blower_5015", "MGN12H_carriage", "MGN12_X_rail"}
    names = list(items)
    collisions, vendor_contacts, pairs_checked = [], [], 0
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            a, b = names[i], names[j]
            pairs_checked += 1
            vol = float((items[a] ^ items[b]).volume())
            tol = 0.05 if any(s in a + b for s in ("Nut", "SHCS_", "Insert")) else CONTACT_TOL
            if vol > tol:
                rec = {"a": a, "b": b, "overlap_mm3": round(vol, 3)}
                (vendor_contacts if (a in vendor and b in vendor) else collisions).append(rec)

    mount, horns = parts["toolhead_hotend_mount"], parts["e34m1_dual_horns"]
    t_horns = to_trimesh(horns)
    tip = P.NOZZLE_TIP_Z
    probe_tip = P.probe_tip_z
    clearances = {
        "nozzle_tip_below_dual_horns_mm": round(float(t_horns.bounds[0][2]) - tip, 2),
        "heater_block_to_dual_horns_min_gap_mm": round(_min_gap(horns, hw["Heater_block"]), 2),
        "heatsink_to_dual_horns_min_gap_mm": round(_min_gap(horns, hw["Heatsink"]), 2),
        "hotend_mount_to_dual_horns_min_gap_mm": round(_min_gap(horns, mount), 2),
        "hotend_mount_to_front_min_gap_mm": round(_min_gap(parts["e34m1_front"], mount), 2),
        "heatsink_to_mount_min_gap_mm": round(_min_gap(mount, hw["Heatsink"]), 2),
        "probe_tip_above_nozzle_mm": round(probe_tip - tip, 2),
        "probe_to_dual_horns_min_gap_mm": round(_min_gap(horns, hw["M12_probe"]), 2),
        "probe_to_4010_min_gap_mm": round(_min_gap(hw["Fan_4010"], hw["M12_probe"]), 2),
        "probe_mount_to_dual_horns_min_gap_mm": round(_min_gap(horns, parts["toolhead_probe_mount"]), 2),
        "probe_offset_xy_mm": [round(P.PROBE_X - P.NOZZLE_X, 2), round(P.PROBE_Y - P.NOZZLE_Y, 2)],
    }
    ok = (clearances["nozzle_tip_below_dual_horns_mm"] >= 0.5
          and clearances["heater_block_to_dual_horns_min_gap_mm"] >= 1.5
          and clearances["heatsink_to_dual_horns_min_gap_mm"] >= 1.0
          and clearances["hotend_mount_to_dual_horns_min_gap_mm"] >= 0.2
          and clearances["hotend_mount_to_front_min_gap_mm"] >= 0.15
          and clearances["heatsink_to_mount_min_gap_mm"] >= 0.2
          and 1.0 <= clearances["probe_tip_above_nozzle_mm"] <= 3.0
          and clearances["probe_to_dual_horns_min_gap_mm"] >= 0.8
          and clearances["probe_to_4010_min_gap_mm"] >= 1.0
          and clearances["probe_mount_to_dual_horns_min_gap_mm"] >= 0.8)
    clearances["clearances_ok"] = bool(ok)
    return pairs_checked, collisions, vendor_contacts, clearances


def check_fastener_access(P, parts, hw):
    """Ø5.8 hex-key corridor for every fastener of the own parts, in the assembly state it is driven in."""
    d_tool, hd_h = 5.8, P.M3_SHCS_HEAD_H
    nx = P.NOZZLE_X
    hf, _ = P.hs_y
    e34 = union([parts[k] for k in E34M1_PARTS] + [hw["Blower_5015"], hw["MGN12H_carriage"]])
    fan_off = union([e34, parts["toolhead_hotend_mount"], parts["toolhead_probe_mount"], parts["toolhead_bowden_cap"],
                     hw["Hotend"], hw["M12_probe"], hw["SHCS_probe_clamp_M3x8"], hw["SHCS_ABL_M3x8"], hw["SHCS_side"]])
    everything = union([fan_off, hw["Fan_4010"], hw["SHCS_fan"], hw["SHCS_heatsink_M3x16"], hw["SHCS_cap_M3x8"],
                        hw["SHCS_cap_pinch_M3x12"], hw["Nut_cap_pinch"]])
    xo = P.FRONT_LEFT_X - 0.05 - P.PLATE_T
    px, py = P.PROBE_X, P.PROBE_Y
    sy_p, sz_p, ph, (pn0, pn1) = P.probe_screw
    checks = []
    for sx in (-1, 1):
        for z in P.SIDE_HOLE_Z:
            a, b = sorted([sx * (22.0 + hd_h + 0.2), sx * 140.0])
            checks.append((f"Mount_side_M3x8_({sx:+d},Z{z})", xcyl(P.SIDE_HOLE_Y, z, a, b, d_tool), everything))
    for z in P.ABL_HOLE_Z:
        checks.append((f"Probe_plate_M3x8_(Z{z})", xcyl(P.ABL_HOLE_Y, z, -140.0, xo - hd_h - 0.2, d_tool), everything))
    checks.append(("Probe_clamp_M3x8", xcyl(sy_p, sz_p, -140.0, ph - hd_h - 0.2, d_tool), everything))
    for sx in (-1, 1):                       # fan off, through the 4010 bore, the funnel and the access holes
        checks.append((f"Heatsink_M3x16_({sx:+d})", ycyl(nx + sx * P.HS_BOLT_X, P.hs_bolt_z, -140.0, hf - hd_h - 0.2, d_tool), fan_off))
    for x, z in P.fan_holes:
        checks.append((f"Fan4010_M3x16_({x:+.0f},{z:+.0f})", ycyl(x, z, -140.0, P.FRONT_Y0 - 10.0 - hd_h - 0.2, d_tool), everything))
    for x, y in P.DECK_HOLES:
        checks.append((f"Cap_M3x8_({x:+.0f},{y:+.1f})", zcyl(x, y, P.DECK_Z + P.CAP_T + hd_h + 0.2, 140.0, d_tool), everything))
    cy_p, cz_p = P.cap_pinch
    checks.append(("Cap_pinch_M3x12", xcyl(cy_p, cz_p, -140.0, nx - 6.0 - hd_h - 0.2, d_tool), everything))
    blocked = []
    for name, cyl, obs in checks:
        vol = float((cyl ^ obs).volume())
        if vol > 0.2:
            blocked.append({"fastener": name, "obstruction_mm3": round(vol, 3)})
    return len(checks), blocked


def check_fastener_insertion_and_seating(P, parts, hw):
    """Swept assembly moves (max overlap along each path must stay <= 0.01 mm^3):
      1. Inserts pressed into the hotend mount (face, behind the heatsink, sides); pinch nut pushed into its pocket.
      2. Hotend mount pushed up into the Front's bay from below (before the Dual Horns go on).
      3. Hotend (heatsink first) pushed up into the mount from below, past the Dual Horns.
      4. M12 probe pushed up through the ring from below.
      5. Screws driven home; 4010 offered up from the front.
    """
    mount, pm, cap = parts["toolhead_hotend_mount"], parts["toolhead_probe_mount"], parts["toolhead_bowden_cap"]
    e34 = union([parts[k] for k in E34M1_PARTS])
    issues, sweeps = [], {}

    def sweep(name, moving, obstacle, vec, ts):
        mx = 0.0
        for t in ts:
            mx = max(mx, float((moving.translate([float(v * t) for v in vec]) ^ obstacle).volume()))
        sweeps[name] = round(mx, 4)
        if mx > 0.01:
            issues.append(f"{name}: {mx:.3f} mm3")

    sweep("fan_inserts_press_in", hw["Inserts_fan"], mount, (0, -1, 0), np.linspace(0.0, 10.0, 21))
    sweep("heatsink_inserts_press_in_from_pocket", hw["Inserts_heatsink"], mount, (0, -1, 0), np.linspace(0.0, 6.0, 13))
    left = hw["Inserts_side"] ^ box(-50, 0, -100, 0, -50, 50)
    right = hw["Inserts_side"] ^ box(0, 50, -100, 0, -50, 50)
    sweep("side_inserts_press_in_L", left, mount, (-1, 0, 0), np.linspace(0.0, 10.0, 21))
    sweep("side_inserts_press_in_R", right, mount, (1, 0, 0), np.linspace(0.0, 10.0, 21))
    sweep("pinch_nut_push_in", hw["Nut_pinch"], pm, (1, 0, 0), np.linspace(0.0, 6.0, 13))
    e34_no_horns = union([parts[k] for k in E34M1_PARTS if k != "e34m1_dual_horns"])
    sweep("hotend_mount_up_into_front_from_below", union([mount, hw["Inserts_side"], hw["Inserts_fan"], hw["Inserts_heatsink"]]),
          union([e34_no_horns, hw["SHCS_ABL_M3x8"], pm]), (0, 0, -1), np.linspace(0.0, 60.0, 241))
    static = union([e34, mount, pm, hw["Inserts_heatsink"], hw["SHCS_side"]])
    sweep("hotend_up_from_below", hw["Hotend"] - zcyl(P.NOZZLE_X, P.NOZZLE_Y, P.hs_z1 + 12.0, 999.0, 99.0), static,
          (0, 0, -1), np.linspace(0.0, 70.0, 141))
    sweep("m12_probe_up_through_ring", hw["M12_probe"], union([e34, mount, pm, hw["Fan_4010"]]), (0, 0, -1), np.linspace(0.0, 80.0, 161))
    sweep("heatsink_m3x16_drive_in", hw["SHCS_heatsink_M3x16"], union([mount, hw["Hotend"], hw["Inserts_heatsink"]]),
          (0, -1, 0), np.linspace(0.0, 40.0, 81))
    sweep("side_m3x8_drive_in_L", hw["SHCS_side"] ^ box(-60, 0, -100, 0, -50, 50), union([e34, mount, hw["Inserts_side"], pm]),
          (-1, 0, 0), np.linspace(0.0, 20.0, 41))
    sweep("side_m3x8_drive_in_R", hw["SHCS_side"] ^ box(0, 60, -100, 0, -50, 50), union([e34, mount, hw["Inserts_side"]]),
          (1, 0, 0), np.linspace(0.0, 20.0, 41))
    sweep("probe_plate_m3x8_drive_in", hw["SHCS_ABL_M3x8"], union([e34, pm]), (-1, 0, 0), np.linspace(0.0, 20.0, 41))
    sweep("probe_clamp_m3x8_drive_in", hw["SHCS_probe_clamp_M3x8"], union([pm, hw["Nut_pinch"], hw["M12_probe"]]), (-1, 0, 0),
          np.linspace(0.0, 20.0, 41))
    fan_static = union([e34, mount, pm, hw["Hotend"], hw["SHCS_heatsink_M3x16"], hw["M12_probe"], hw["Inserts_fan"],
                        hw["SHCS_probe_clamp_M3x8"]])
    sweep("4010_offer_up_from_front", hw["Fan_4010"], fan_static, (0, -1, 0), np.linspace(0.0, 40.0, 81))
    sweep("4010_m3x16_drive_in", hw["SHCS_fan"], union([mount, hw["Fan_4010"], hw["Inserts_fan"]]), (0, -1, 0),
          np.linspace(0.0, 20.0, 41))
    sweep("cap_lower_onto_deck", cap, union([e34, hw["Hotend"]]), (0, 0, 1), np.linspace(0.0, 30.0, 61))
    sweep("cap_m3x8_drive_in", hw["SHCS_cap_M3x8"], union([e34, cap]), (0, 0, 1), np.linspace(0.0, 20.0, 41))
    sweep("cap_pinch_nut_push_in", hw["Nut_cap_pinch"], cap, (1, 0, 0), np.linspace(0.0, 6.0, 13))
    sweep("cap_pinch_m3x12_drive_in", hw["SHCS_cap_pinch_M3x12"], union([cap, hw["Nut_cap_pinch"], hw["Hotend"]]), (-1, 0, 0),
          np.linspace(0.0, 20.0, 41))
    return {"sweeps": sweeps, "issues": issues, "insertion_ok": len(issues) == 0}


def check_screw_lengths(P, parts):
    """Shank (Ø2.4 minor, 0.3 mm under the head to the tip) vs every printed part as installed (> 0.05 mm^3 =
    bottoms out / clips a wall) and thread engagement along the axis (>= 3.0 mm in inserts, full nut)."""
    solid = union([parts[k] for k in E34M1_PARTS + OWN])
    nx = P.NOZZLE_X
    hf, hb = P.hs_y
    fy0 = P.FRONT_Y0 - 10.0
    xo = P.FRONT_LEFT_X - 0.05 - P.PLATE_T
    px, py = P.PROBE_X, P.PROBE_Y
    sy_p, sz_p, ph, (pn0, pn1) = P.probe_screw
    S = []
    for sx in (-1, 1):
        for z in P.SIDE_HOLE_Z:     # insert in the mount: |X| 19.6 .. 15.0
            S.append((f"Mount_side_M3x8_({sx:+d},Z{z})", "x", (P.SIDE_HOLE_Y, z), sx * 22.0, -sx, P.SIDE_SCREW_L,
                      (sx * 19.6, sx * (19.6 - P.M3_INSERT_DEPTH)), 3.0))
    for x, z in P.fan_holes:
        S.append((f"Fan4010_M3x16_({x:+.0f},{z:+.0f})", "y", (x, z), fy0, +1, P.FAN_SCREW_L,
                  (P.FRONT_Y0, P.FRONT_Y0 + P.M3_INSERT_DEPTH), 3.0))
    for sx in (-1, 1):
        S.append((f"Heatsink_M3x16_({sx:+d})", "y", (nx + sx * P.HS_BOLT_X, P.hs_bolt_z), hf, +1, P.HS_SCREW_L,
                  (hb, hb + P.M3_INSERT_DEPTH), 3.0))
    for z in P.ABL_HOLE_Z:          # E34M1 Front insert: X -22.0 .. -18.0
        S.append((f"Probe_plate_M3x8_(Z{z})", "x", (P.ABL_HOLE_Y, z), xo, +1, 8.0, (-22.0, -18.0), 3.0))
    S.append(("Probe_clamp_M3x8", "x", (sy_p, sz_p), ph, +1, P.PROBE_SCREW_L, (pn0, pn1), 2.4))
    for x, y in P.DECK_HOLES:       # E34M1 deck insert: Z 43.0 .. 38.9
        S.append((f"Cap_M3x8_({x:+.0f},{y:+.1f})", "z", (x, y), P.DECK_Z + P.CAP_T, -1, 8.0, (P.DECK_Z, 38.9), 3.0))
    cy_p, cz_p = P.cap_pinch
    S.append(("Cap_pinch_M3x12", "x", (cy_p, cz_p), nx - 6.0, +1, 12.0, (nx + 6.0 - P.M3_NUT_H, nx + 6.0 - 0.2), 2.4))
    # E34M1's own joints with the lengths Flux stocks (remixed Front / Horns inserts: 4 mm, flush with the mouth)
    for sx in (-1, 1):              # belt grabbers: M3x8 (E34M1: M3x6) from the grabber face into the Front's side inserts
        for z in (-1.69, 21.51):
            S.append((f"E34M1_belt_grabber_M3x8_({sx:+d},Z{z})", "x", (-24.93, z), sx * 25.0, -sx, 8.0,
                      (sx * 22.0, sx * 18.0), 3.0))
    S.append(("E34M1_horns_M3x8", "y", (0.0, -20.67), 18.66, -1, 8.0, (16.67, 12.67), 3.0))   # E34M1: M3x6
    for x in (-18.0, 18.0):         # core: M3x40 (E34M1: M3x45) from the Rear Inlet's rear face into the Front's back inserts
        for z in (-6.98, 36.02):
            S.append((f"E34M1_core_M3x40_({x:+.0f},Z{z})", "y", (x, z), 18.66, -1, 40.0, (-18.15, -22.15), 3.0))
    mk = {"x": lambda uv, a, b, d: xcyl(uv[0], uv[1], a, b, d), "y": lambda uv, a, b, d: ycyl(uv[0], uv[1], a, b, d),
          "z": lambda uv, a, b, d: zcyl(uv[0], uv[1], a, b, d)}
    rows, bad = [], []
    for (name, ax, uv, seat, dr, L, (e0, e1), need) in S:
        a, b = sorted([seat + dr * 0.3, seat + dr * L])
        clash = float((mk[ax](uv, a, b, 2.4) ^ solid).volume())
        tip = seat + dr * L
        lo, hi = sorted([e0 * dr, e1 * dr])
        engage = max(0.0, min(tip * dr, hi) - lo)
        ok = clash <= 0.05 and engage >= need - 1e-6
        rows.append({"screw": name, "shank_clash_mm3": round(clash, 3), "engagement_mm": round(engage, 2), "ok": ok})
        if not ok:
            bad.append(rows[-1])
    return {"screws_checked": len(rows), "failures": bad, "screws": rows, "lengths_ok": len(bad) == 0}


def check_sensorless_contact_order(P, parts, hw, xjoints, toolhead_solid, X_YRAIL=ToolheadParams.FRAME_X_OUT / 2.0 - 10.0, Z_FRAME_TOP=-19.85,
                                   DY_BEAM_FROM_YCAR=4.050):
    """+Y: the real XJoint_Bottom must reach the Y bumper before the Y carriage does.
    -X / +X: see below (X stop blocks)."""
    yb_L_w = parts["y_homing_bumper_left"].translate([-X_YRAIL, 0.0, Z_FRAME_TOP])
    yb_R_w = parts["y_homing_bumper_right"].translate([+X_YRAIL, 0.0, Z_FRAME_TOP])
    y_rail_end = P.Y_RAIL_Y1
    ycar_L_0 = box(-X_YRAIL - 13.5, -X_YRAIL + 13.5, -DY_BEAM_FROM_YCAR - 22.7, -DY_BEAM_FROM_YCAR + 22.7,
                   Z_FRAME_TOP + 3.0, Z_FRAME_TOP + 13.0)
    ycar_R_0 = box(+X_YRAIL - 13.5, +X_YRAIL + 13.5, -DY_BEAM_FROM_YCAR - 22.7, -DY_BEAM_FROM_YCAR + 22.7,
                   Z_FRAME_TOP + 3.0, Z_FRAME_TOP + 13.0)
    first_xjoint_y, first_car_y = None, None
    for yb in np.arange(P.Y_BUMPER_STRIKE_Y - 17.0, P.Y_BUMPER_STRIKE_Y - 12.95, 0.25):
        v_xj = float((xjoints["XJoint_L_Bottom"].translate([0.0, float(yb), 0.0]) ^ yb_L_w).volume()) + \
            float((xjoints["XJoint_R_Bottom"].translate([0.0, float(yb), 0.0]) ^ yb_R_w).volume())
        v_car = float((ycar_L_0.translate([0.0, float(yb), 0.0]) ^ yb_L_w).volume()) + \
            float((ycar_R_0.translate([0.0, float(yb), 0.0]) ^ yb_R_w).volume())
        if v_xj > 0.05 and first_xjoint_y is None:
            first_xjoint_y = round(float(yb), 2)
        if v_car > 0.05 and first_car_y is None:
            first_car_y = round(float(yb), 2)
    y_stop = P.Y_BUMPER_STRIKE_Y - 14.00
    y_rail_remaining = y_rail_end - (y_stop - DY_BEAM_FROM_YCAR + 22.7)

    # -X / +X: the toolhead sweeps into the real X-joints + our X stop blocks. Pass: the first contact is the
    # E34M1 Top on a stop block, nothing else touches within 1 mm of further travel, the MGN12H stays on its rail.
    xj = {-1: union([xjoints["XJoint_L_Bottom"], xjoints["XJoint_L_Top"]]),
          1: union([xjoints["XJoint_R_Bottom"], xjoints["XJoint_R_Top"]])}
    xm = (P.X_STOP_NOZZLE_X + P.CARRIAGE_X / 2.0 + 1.5 + P.X_STOP_X1) / 2.0   # M5x8 SHCS: seat Y -13, head 8.5 x 5
    stop = {s: union([parts["x_stop_block_left" if s < 0 else "x_stop_block_right"],
                      ycyl(s * xm, 10.0, P.X_STOP_Y[0] + 3.0 - 5.0, P.X_STOP_Y[0] + 3.0, 8.5)]) for s in (-1, 1)}
    named = {k: parts[k] for k in E34M1_PARTS + OWN}
    for k in ("Hotend", "Fan_4010", "Blower_5015", "M12_probe", "SHCS_heads", "MGN12H_carriage"):
        named[k] = hw[k]
    hx_in, hx_rail = X_YRAIL - 10.0, P.X_RAIL_LEN / 2.0          # Rev 20.6: 420 mm beam, 375 mm rail
    beam_rail = union([box(-hx_in, hx_in, -10.0, 10.0, 0.0, 20.0) - box(-hx_in - 1.0, hx_in + 1.0, -10.1, -8.2, 6.9, 13.1),  # front slot
                       box(-hx_rail, hx_rail, -6.0, 6.0, 20.0, 28.0)])
    res = {}
    for sgn in (-1, 1):
        obst = union([xj[sgn], stop[sgn]])
        x_hit = None
        for x in np.arange(P.X_STOP_NOZZLE_X - 26.25, P.X_STOP_NOZZLE_X + 48.75, 0.25):   # 130..205 on the 300 mm build
            if float((toolhead_solid.translate([float(sgn * x), 0, 0]) ^ obst).volume()) > 0.01:
                x_hit = float(x)
                break
        if x_hit is None:
            res[sgn] = {"first_contact_X_mm": None, "first_parts": [], "ok": False}
            continue
        for x in np.arange(x_hit - 0.25, x_hit + 0.01, 0.02):
            hit = [k for k, M in named.items() if float((M.translate([float(sgn * x), 0, 0]) ^ obst).volume()) > 0.001]
            if hit:
                break
        on_stop = [k for k in hit if float((named[k].translate([float(sgn * x), 0, 0]) ^ stop[sgn]).volume()) > 0.001]
        x1 = x + 1.0       # 1 mm of overtravel (stall detection, Top compliance)
        others = []
        for k, M in named.items():
            if k == "e34m1_top":
                continue
            Mt = M.translate([float(sgn * x1), 0, 0])
            if float((Mt ^ obst).volume()) > 0.001:
                others.append(k)
        car = hw["MGN12H_carriage"].translate([float(sgn * x), 0, 0]).bounding_box()
        rail_left = round(hx_rail - (car[3] if sgn > 0 else -car[0]), 2)
        gaps = {"carriage_to_stop_block_mm": round(float(hw["MGN12H_carriage"].translate([float(sgn * x), 0, 0])
                                                         .min_gap(stop[sgn], 10.0)), 2),
                "stop_block_to_xjoint_mm": round(float(stop[sgn].min_gap(xj[sgn], 10.0)), 2),
                "stop_block_into_beam_rail_mm3": round(float((stop[sgn] ^ beam_rail).volume()), 3),
                "stop_block_to_belts_mm": round(float(stop[sgn].min_gap(
                    box(-X_YRAIL, X_YRAIL, P.Y_BELT - P.BELT_T / 2.0, P.Y_BELT + P.BELT_T / 2.0, 2.0, 18.0), 20.0)), 2)}
        ok = (hit == ["e34m1_top"] and on_stop == ["e34m1_top"] and not others and rail_left >= 3.0
              and gaps["carriage_to_stop_block_mm"] >= 1.0 and gaps["stop_block_to_xjoint_mm"] >= 1.0
              and gaps["stop_block_into_beam_rail_mm3"] <= 0.01 and gaps["stop_block_to_belts_mm"] >= 2.0)
        res[sgn] = {"first_contact_X_mm": round(float(sgn * x), 2), "first_parts": hit, "on_stop_block": on_stop,
                    "touching_after_1mm_overtravel": others, "carriage_rail_remaining_mm": rail_left, **gaps,
                    "ok": bool(ok)}
    ok_y = (first_xjoint_y is not None and first_car_y is None and y_rail_remaining >= 1.5)
    return {
        "y_plus_contact": {"xjoint_first_contact_Y_beam_mm": first_xjoint_y, "mgn12h_carriage_first_contact_Y_beam_mm": first_car_y,
                           "designed_stop_Y_beam_mm": round(y_stop, 2), "rail_remaining_mm": round(y_rail_remaining, 2),
                           "xjoint_hits_first_ok": ok_y},
        "x_minus_contact": res[-1],
        "x_plus_contact": res[1],
        "all_contact_orders_ok": bool(ok_y and res[-1]["ok"] and res[1]["ok"]),
    }


def toolhead_envelope(parts, hw):
    return union([parts[k] for k in E34M1_PARTS + OWN] + [hw[k] for k in (
        "Hotend", "Fan_4010", "Blower_5015", "M12_probe", "MGN12H_carriage", "SHCS_heads")])


def mass_and_com(parts, hw):
    """PETG-HS 1.27 g/cm3 at the slicer's ~70 % effective fill, plus catalogue hardware masses."""
    printed = {k: (parts[k], 1.27 * 0.70) for k in E34M1_PARTS + OWN}
    hard = {"CR-10 hotend (Volcano)": (hw["Hotend"], None, 38.0), "4010 fan": (hw["Fan_4010"], None, 9.0),
            "5015 blower": (hw["Blower_5015"], None, 18.0), "M12 probe": (hw["M12_probe"], None, 34.0)}
    tot, mom = 0.0, np.zeros(3)
    rows = {}
    for k, (M, rho) in printed.items():
        g = M.volume() / 1000.0 * rho
        c = np.asarray(to_trimesh(M).center_mass)
        rows[k] = round(g, 1); tot += g; mom += g * c
    for k, (M, _, g) in hard.items():
        c = np.asarray(to_trimesh(M).bounds.mean(0))
        rows[k] = g; tot += g; mom += g * c
    return {"total_g": round(tot, 1), "com_xyz_mm": [round(float(v), 2) for v in mom / tot], "parts_g": rows}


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
def simulate_gantry(P: ToolheadParams, toolhead_parts, hw, xjoints, toolhead_solid, x_home):
    X_OUT, Y_OUT = P.FRAME_X_OUT, P.FRAME_Y_OUT       # Rev 20.6: 460 x 440
    X_IN, Y_IN = X_OUT - 40.0, Y_OUT - 40.0
    X_YRAIL = X_OUT / 2.0 - 10.0
    Z_FRAME_TOP, Z_FRAME_BOT = -19.85, -39.85

    X_BEAM_LEN = X_IN                                  # 420
    X_RAIL_LEN = P.X_RAIL_LEN                          # 375
    Y_RAIL_LEN = 350.0 - _variants.active()["dy"]
    Y_RAIL_Y0, Y_RAIL_Y1 = P.Y_RAIL_Y0, P.Y_RAIL_Y1

    DY_BEAM_FROM_YCAR = 4.050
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
        # 2026-12-12: turned MOTOR_ANGLE about the shaft to match the stock top caps' hole pattern
        "Stepper_body_L": stepper_body(-1, x_motor, y_rear_motor),
        "Stepper_body_R": stepper_body(1, x_motor, y_rear_motor),
    }

    th_below_frame = toolhead_solid ^ box(-100, 100, -100, 100, -100, Z_FRAME_TOP + 0.5)
    th_below_bounds = to_trimesh(th_below_frame).bounds

    # Soft travel limits (1.0 mm inside the sensorless X stops found by the contact sweep, 0.5 mm inside +Y)
    x_home_min, x_home_max = x_home
    x_min = max(-X_RAIL_LEN / 2.0 + P.CARRIAGE_X / 2.0, x_home_min + 1.0)    # Rev 20.6: -155.25 mm
    x_max = min(X_RAIL_LEN / 2.0 - P.CARRIAGE_X / 2.0, x_home_max - 1.0)     # Rev 20.6: +155.27 mm

    y_beam_home_max = P.Y_BUMPER_STRIKE_Y - 14.00        # real XJoint_Bottom rear contact on the Y bumpers
    y_beam_max = y_beam_home_max - 0.5                   # soft limit
    y_beam_min = max(Y_RAIL_Y0 + P.CARRIAGE_X / 2.0 + DY_BEAM_FROM_YCAR,
                     -Y_IN / 2.0 - th_below_bounds[0][1] + 1.5)
    # front: the real X-joints vs the real front towers at the -Y limit (Y carriages at the rail's front end)
    xjoint_front_gap = round(min(float(xjoints[k].translate([0.0, float(y_beam_min), 0.0]).min_gap(real_fronts[f], 10.0))
                                 for k in xjoints for f in ("FrontTower_L", "FrontTower_R")), 2)

    x_travel = x_max - x_min

    # Rev 10: rear toolhead (blower + heads) vs rear stepper bodies at the +Y soft limit, both X ends
    def _gap_to_motor(sign):
        """Largest uniform clearance d (0.25 mm steps) between the toolhead at the +Y soft limit / X end
        and the NEMA17 body box grown by d on every side."""
        x_end = x_max if sign > 0 else x_min
        th = toolhead_solid.translate([float(x_end), float(y_beam_max), 0.0])
        gap = -1.0
        for d in np.arange(0.0, 5.01, 0.25):
            grown = stepper_body(sign, x_motor, y_rear_motor, d)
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
    bed_y0 = (float(nozzle_y_min) + float(nozzle_y_max)) / 2.0 - 150.0 if y_travel >= 300.0 \
        else math.ceil(float(nozzle_y_min) * 10.0) / 10.0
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
            # Y travel >= 300: bed centred on the nozzle's Y reach; shorter: bed front edge on the nozzle's front
            # reach, so the unreachable strip is at the rear
            "recommended_bed_center_Y_mm": round(bed_y0 + 150.0, 2),
            "bed_X_mm": [-150.0, 150.0],
            "bed_Y_mm": [round(bed_y0, 2), round(bed_y0 + 300.0, 2)],
            "y_margin_spare_mm": round(float(y_travel) - 300.0, 2),
            "printable_Y_mm": round(min(300.0, float(nozzle_y_max) - bed_y0), 2),
            "nozzle_coverage_pct": round(100.0 * min(1.0, x_travel / 300.0) * min(1.0, (float(nozzle_y_max) - bed_y0) / 300.0), 1),
            "probe_mesh_X_mm": [round(max(-150.0, float(probe_x_min)), 2), round(min(150.0, float(probe_x_max)), 2)],
            "probe_mesh_Y_mm": [round(max(bed_y0, float(probe_y_min)), 2), round(min(bed_y0 + 300.0, float(probe_y_max)), 2)],
        },
    }

    # Belt routing anchored directly to real STL motor-mount, front-tower & XJoint pulley axes!
    def route_both_belts(X, Yb):
        yc = Yb + P.Y_BELT
        xL_clamp, xR_clamp = X - P.GRABBER_X, X + P.GRABBER_X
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
        "xjoint_to_front_tower_gap_at_y_min_mm": xjoint_front_gap,
        "x_range_mm": [round(float(x_min), 2), round(float(x_max), 2)],
        "y_beam_range_mm": [round(float(y_beam_min), 2), round(float(y_beam_max), 2)],
        "nozzle_y_range_mm": [round(float(nozzle_y_min), 2), round(float(nozzle_y_max), 2)],
        "x_travel_mm": round(float(x_travel), 2),
        "rear_toolhead_to_stepper_body_gap_at_corners": rear_motor_gap,
        "rear_corner_diagonal_margin_vs_real_frame_mm": rear_corner_margin,
        "y_travel_mm": round(float(y_travel), 2),
        "nozzle_z_below_frame_top_mm": round(float(Z_FRAME_TOP - P.NOZZLE_TIP_Z), 2),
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


C_E34 = "#94a3b8"
COLORS = {"toolhead_hotend_mount": "#2563eb", "toolhead_probe_mount": "#dc2626", "toolhead_bowden_cap": "#16a34a",
          "e34m1_front": C_E34, "e34m1_top": "#64748b", "e34m1_rear_inlet": "#a8a29e", "e34m1_dual_horns": "#cbd5e1",
          "e34m1_belt_grabbers": "#475569"}


def render_all(P, installed, printed, hw, xjoints, gantry_res, frame_parts, route_both_belts, contact):
    os.makedirs(IMG_DIR, exist_ok=True)
    X_YRAIL, Z_FRAME_TOP = P.FRAME_X_OUT / 2.0 - 10.0, -19.85
    hx_in, hx_rail, hx_out = X_YRAIL - 10.0, P.X_RAIL_LEN / 2.0, P.FRAME_X_OUT / 2.0

    # 1. Toolhead views
    fig = plt.figure(figsize=(18, 12), facecolor="white")
    views = [("Front-left", 20, -125, "on"), ("Front-right", 20, -55, "on"), ("Rear-right (5015)", 20, 40, "on"),
             ("Front (4010 off)", 0, -90, "off"), ("Left side (4010 off)", 0, 180, "off"),
             ("Exploded: own parts (blue/red/green) out of the E34M1 parts (grey)", 20, -55, "exploded")]
    for idx, (title, elev, azim, mode) in enumerate(views, 1):
        ax = fig.add_subplot(2, 3, idx, projection="3d")
        ex = mode == "exploded"
        off = {"toolhead_hotend_mount": (0, -45, 0), "toolhead_probe_mount": (-30, -20, 0), "toolhead_bowden_cap": (0, 0, 35)}
        for k in E34M1_PARTS + ("toolhead_hotend_mount", "toolhead_probe_mount", "toolhead_bowden_cap"):
            M = installed[k].translate(list(off.get(k, (0, 0, 0)))) if ex else installed[k]
            _add_mesh(ax, M, COLORS[k], 0.9 if k.startswith("toolhead") else 0.55, lw=0.05)
        if mode != "off":
            _add_mesh(ax, hw["Fan_4010"].translate([0, -80.0 if ex else 0.0, 0]), "#1f2937", 0.35, lw=0.1)
        _add_mesh(ax, hw["Hotend"].translate([0, -45.0, -45.0] if ex else [0, 0, 0]), "#d97706", 0.5, lw=0.05)
        _add_mesh(ax, hw["M12_probe"].translate([-30, -20, -40] if ex else [0, 0, 0]), "#0891b2", 0.5, lw=0.05)
        _add_mesh(ax, hw["Blower_5015"], "#6366f1", 0.35, lw=0.05)
        if not ex:
            _add_mesh(ax, hw["2020_X_beam"], "#9ca3af", 0.2, lw=0.2)
            _add_mesh(ax, hw["MGN12H_carriage"], "#4b5563", 0.35, lw=0.2)
        ax.set_xlim(-70, 50); ax.set_ylim(-130 if ex else -75, 45); ax.set_zlim(-80 if ex else -40, 70)
        ax.set_box_aspect([120, 175 if ex else 120, 150 if ex else 110])
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title, fontsize=10.5, fontweight="bold")
        ax.set_xlabel("X"); ax.set_ylabel("Y"); ax.set_zlabel("Z")
    plt.suptitle("Toolhead Rev 20.6 — E34M1 (grey) + own CR-10 hotend mount (blue), M12 probe mount (red), Bowden cap (green)",
                 fontsize=13, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_toolhead_views.png"), dpi=150)
    plt.close(fig)

    # 2. Sections
    fig, axs = plt.subplots(1, 3, figsize=(20, 7.5), facecolor="white")
    items = [(to_trimesh(installed[k]), COLORS[k], k.replace("toolhead_", "").replace("e34m1_", "E34M1 "))
             for k in E34M1_PARTS + ("toolhead_hotend_mount", "toolhead_probe_mount", "toolhead_bowden_cap")]
    items += [(to_trimesh(hw["Hotend"]), "#b45309", "CR-10 + Volcano"), (to_trimesh(hw["Fan_4010"]), "#1f2937", "4010"),
              (to_trimesh(hw["M12_probe"]), "#0891b2", "M12 probe"), (to_trimesh(hw["Blower_5015"]), "#6366f1", "5015"),
              (to_trimesh(hw["2020_X_beam"]), "#9ca3af", "2020 X beam"), (to_trimesh(hw["MGN12H_carriage"]), "#374151", "MGN12H")]
    _section_plot(axs[0], items, [P.NOZZLE_X, 0, 0], [1, 0, 0], (1, 2), lw=1.4)
    axs[0].set_title("YZ at X = 0 (nozzle axis)"); axs[0].set_xlabel("Y (-Y = front)"); axs[0].set_ylabel("Z")
    _section_plot(axs[1], items, [0, P.NOZZLE_Y, 0], [0, 1, 0], (0, 2), lw=1.4)
    axs[1].set_title(f"XZ at Y = {P.NOZZLE_Y} (nozzle axis)"); axs[1].set_xlabel("X"); axs[1].set_ylabel("Z")
    _section_plot(axs[2], items, [0, 0, P.hs_z0 + 8.0], [0, 0, 1], (0, 1), lw=1.4)
    axs[2].set_title(f"XY at Z = {P.hs_z0 + 8.0:.1f} (fins, probe ring level shown dashed)")
    _section_plot(axs[2], [(to_trimesh(installed["toolhead_probe_mount"]), COLORS["toolhead_probe_mount"], "probe ring")],
                  [0, 0, -3.0], [0, 0, 1], (0, 1), ls="--", lw=1.2, label_suffix=" (Z=-3)")
    axs[2].set_xlabel("X"); axs[2].set_ylabel("Y")
    for ax in axs:
        ax.set_aspect("equal"); ax.grid(True, alpha=0.3); ax.legend(fontsize=6.5, loc="lower left", ncol=2)
    axs[0].axhline(Z_FRAME_TOP, color="#64748b", ls="-.", lw=1.0)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_toolhead_sections.png"), dpi=150)
    plt.close(fig)

    # 3. Print orientations (own parts + frame bumper)
    fig = plt.figure(figsize=(16, 5.2), facecolor="white")
    plate_items = [("Hotend mount\n(upright, bottom down)", printed["toolhead_hotend_mount"], COLORS["toolhead_hotend_mount"]),
                   ("M12 probe mount\n(inner face down)", printed["toolhead_probe_mount"], COLORS["toolhead_probe_mount"]),
                   ("Bowden cap\n(plate down)", printed["toolhead_bowden_cap"], COLORS["toolhead_bowden_cap"]),
                   ("Y bumper L/R\n(flat)", printed["y_homing_bumper_left"], "#ec4899")]
    for idx, (title, M, col) in enumerate(plate_items, 1):
        ax = fig.add_subplot(1, len(plate_items), idx, projection="3d")
        _add_mesh(ax, M, col, 0.88)
        b = M.bounding_box()
        span = max(b[3] - b[0], b[4] - b[1], b[5] - b[2], 20.0) * 0.65
        cx, cy = (b[0] + b[3]) / 2, (b[1] + b[4]) / 2
        ax.set_xlim(cx - span, cx + span); ax.set_ylim(cy - span, cy + span); ax.set_zlim(0, max(2 * span, b[5] + 2))
        ax.set_box_aspect([1, 1, 1]); ax.view_init(elev=25, azim=-60); ax.set_title(title, fontsize=10, fontweight="bold")
    plt.suptitle("Own parts: print orientations (Bambu Lab X1C, PETG-HS). E34M1 parts print as published.",
                 fontsize=12, fontweight="bold")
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
    _add_mesh(ax1, box(-hx_in, hx_in, -10, 10, 0, 20), "#64748b", 0.55)
    _add_mesh(ax1, box(-hx_rail, hx_rail, -6, 6, 20, 28), "#334155", 0.80)
    _add_mesh(ax1, box(-X_YRAIL - 6, -X_YRAIL + 6, P.Y_RAIL_Y0, P.Y_RAIL_Y1, -19.85, -11.85), "#334155", 0.80)
    _add_mesh(ax1, box(X_YRAIL - 6, X_YRAIL + 6, P.Y_RAIL_Y0, P.Y_RAIL_Y1, -19.85, -11.85), "#334155", 0.80)
    for k in ("x_stop_block_left", "x_stop_block_right"):
        _add_mesh(ax1, installed[k], "#ec4899", 0.9, lw=0.05)
    for k in E34M1_PARTS + ("toolhead_hotend_mount", "toolhead_probe_mount", "toolhead_bowden_cap"):
        _add_mesh(ax1, installed[k], COLORS[k], 0.9, lw=0.02)
    ax1.set_xlim(-260, 260); ax1.set_ylim(-260, 290); ax1.set_zlim(-60, 100)
    ax1.set_box_aspect([520, 510, 160]); ax1.view_init(elev=28, azim=-50)
    ax1.set_title("HyperCube 300 V2 + ZeroG Mercury One.1 + E34M1 (real mounts & belts)", fontsize=12, fontweight="bold")
    ax2 = fig.add_subplot(1, 2, 2)
    hy = P.FRAME_Y_OUT / 2.0
    ax2.plot([-hx_out, hx_out, hx_out, -hx_out, -hx_out], [-hy, -hy, hy, hy, -hy], "k-", lw=2,
             label=f"Outer frame ({P.FRAME_X_OUT:.0f}x{P.FRAME_Y_OUT:.0f})")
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
    ax2.set_aspect("equal"); ax2.set_xlim(-265, 265); ax2.set_ylim(-265, 295); ax2.grid(True, alpha=0.3)
    ax2.set_xlabel("X (mm)"); ax2.set_ylabel("Y (mm, -Y = front)")
    ax2.set_title("Nozzle reach, probe reach & bed placement", fontsize=12, fontweight="bold")
    ax2.legend(loc="lower center", fontsize=7.8, ncol=2)
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_gantry_overview.png"), dpi=160)
    plt.close(fig)

    # 5. Verification: nozzle / horns / probe (XZ), +Y stop, -X and +X first contact
    fig, ((ax0, ax1), (ax2, ax3)) = plt.subplots(2, 2, figsize=(15, 11.5), facecolor="white")
    near = [(to_trimesh(installed["e34m1_dual_horns"]), COLORS["e34m1_dual_horns"], "Dual Horns"),
            (to_trimesh(hw["Hotend"]), "#b45309", "CR-10 + Volcano"), (to_trimesh(installed["toolhead_hotend_mount"]), COLORS["toolhead_hotend_mount"], "Hotend mount"),
            (to_trimesh(installed["e34m1_front"]), "#475569", "Front")]
    _section_plot(ax0, near, [0, P.NOZZLE_Y, 0], [0, 1, 0], (0, 2), lw=1.8)
    _section_plot(ax0, [(to_trimesh(hw["M12_probe"]), "#0891b2", "M12 probe"), (to_trimesh(installed["toolhead_probe_mount"]), COLORS["toolhead_probe_mount"], "Probe mount")],
                  [0, P.PROBE_Y, 0], [0, 1, 0], (0, 2), ls="--", lw=1.5, label_suffix=f" (Y={P.PROBE_Y})")
    ax0.axhline(P.NOZZLE_TIP_Z, color="#dc2626", lw=1.0, ls=":", label=f"nozzle tip Z={P.NOZZLE_TIP_Z}")
    ax0.set_aspect("equal"); ax0.set_xlim(-55, 40); ax0.set_ylim(-40, 45); ax0.grid(True, alpha=0.3)
    ax0.set_title("Nozzle below the Dual Horns, M12 probe 2 mm above the tip", fontsize=10.5, fontweight="bold")
    ax0.legend(fontsize=7, loc="upper right")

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
                ax1.plot(pts[:, 0] + X_YRAIL, pts[:, 1], color=col, lw=2.2, ls=ls, label=lbl if first else None)
                first = False
    yc0, yc1 = y_stop - 4.05 - 22.7, y_stop - 4.05 + 22.7
    ax1.fill([-13.5, 13.5, 13.5, -13.5], [yc0, yc0, yc1, yc1], color="#64748b", alpha=0.35, edgecolor="#334155", lw=2, label="MGN12H Y-carriage")
    ax1.axhline(P.Y_RAIL_Y1, color="#dc2626", ls=":", lw=1.8, label=f"Y-rail end (+{P.Y_RAIL_Y1})")
    ax1.set_aspect("equal"); ax1.set_xlim(-16, 28); ax1.set_ylim(150, 203); ax1.grid(True, alpha=0.3)
    ax1.set_xlabel("X inboard from left Y-2020 centre (mm)"); ax1.set_ylabel("World Y (mm)")
    ax1.set_title(f"+Y stop (Y_beam=+{y_stop:.2f}): X-joint hits the pad, carriage clear", fontsize=10.5, fontweight="bold")
    ax1.legend(loc="lower left", fontsize=7.5)

    for ax, sgn, key in ((ax2, -1, "x_minus_contact"), (ax3, 1, "x_plus_contact")):
        c = contact[key]
        xs = c["first_contact_X_mm"] or 0.0
        side = "L" if sgn < 0 else "R"
        its = [(to_trimesh(xjoints[f"XJoint_{side}_Top"]), "#475569", f"XJoint_{side}_Top"),
               (to_trimesh(installed["x_stop_block_left" if sgn < 0 else "x_stop_block_right"]), "#ec4899", "X stop block"),
               (to_trimesh(hw["MGN12H_carriage"].translate([xs, 0, 0])), "#374151", "MGN12H")]
        its += [(to_trimesh(installed[k].translate([xs, 0, 0])), COLORS[k], k.replace("toolhead_", "").replace("e34m1_", "E34M1 "))
                for k in ("e34m1_top", "e34m1_front", "e34m1_rear_inlet", "toolhead_hotend_mount", "toolhead_probe_mount")]
        its += [(to_trimesh(hw["Blower_5015"].translate([xs, 0, 0])), "#6366f1", "5015")]
        for zc, ls in ((38.0, "-"), (28.0, "--")):
            _section_plot(ax, its, [0, 0, zc], [0, 0, 1], (0, 1), ls=ls, lw=1.6, label_suffix="" if ls == "-" else " (Z=28)")
        ax.set_aspect("equal"); ax.grid(True, alpha=0.3)
        ax.set_xlim(*sorted([sgn * 110.0, sgn * (hx_out + 5.0)]))
        ax.set_ylim(-75, 45)
        ax.set_title(f"{'+' if sgn > 0 else '-'}X stop at X={xs}: {', '.join(c['first_parts'])} on the stop block "
                     f"(Z=38 bumper solid, Z=28 carriage dashed)", fontsize=9.5, fontweight="bold")
        ax.legend(fontsize=6.5, loc="lower left", ncol=2)
    plt.suptitle("Rev 20.6 verification — hotend / horns / probe, real-STL contact order", fontsize=13.5, fontweight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(IMG_DIR, "mercury_verification.png"), dpi=150)
    plt.close(fig)


def main():
    os.makedirs(SIM_DIR, exist_ok=True)
    import tempfile
    # non-default variants must not overwrite the committed 300 mm toolhead STLs
    P, installed, printed, build_info = build_all(None if _variants.name() == "300" else tempfile.mkdtemp(prefix="toolhead_"))
    hw = build_toolhead_hardware(P)
    xjoints = load_real_stock_xjoints()
    envelope = toolhead_envelope(installed, hw)

    pairs_checked, th_collisions, vendor_contacts, clearances = check_toolhead_collisions(P, installed, hw)
    fasteners_checked, blocked_fasteners = check_fastener_access(P, installed, hw)
    fastener_insertion = check_fastener_insertion_and_seating(P, installed, hw)
    screw_lengths = check_screw_lengths(P, installed)
    contact_order = check_sensorless_contact_order(P, installed, hw, xjoints, envelope)
    x_home = (contact_order["x_minus_contact"]["first_contact_X_mm"], contact_order["x_plus_contact"]["first_contact_X_mm"])
    gantry_res, frame_parts, route_both_belts = simulate_gantry(P, installed, hw, xjoints, envelope, x_home)
    mass = mass_and_com(installed, hw)

    report = {
        "architecture": "ZeroG Mercury One.1 (3x MGN12H) on HyperCube 300 V2 frame — toolhead Rev 20.5 (frame Rev 20.6): E34M1 (EVA 3 for "
                        "Mercury One.1, CC BY-NC-SA 4.0) Front/Top/Rear Inlet/Dual Horns + own CR-10 hotend mount, "
                        "M12 probe mount and Bowden cap",
        "step_verification": {"source": "ZeroGDesign/docs (gh-pages) docs/assets/stl/m1_1/mercury_235_assembly.step",
                              "Y_BELT_mm": P.Y_BELT, "Z_BELT_A_mm": P.Z_BELT_A, "Z_BELT_B_mm": P.Z_BELT_B, "belt_teeth_face": "-Y (front)"},
        "toolhead_check": {"pairs_checked": pairs_checked, "collisions_count": len(th_collisions), "collisions": th_collisions,
                           "e34m1_internal_contacts": vendor_contacts, "clearances": clearances},
        "fastener_access_audit": {"fasteners_checked": fasteners_checked, "blocked_count": len(blocked_fasteners), "blocked": blocked_fasteners},
        "fastener_insertion_and_seating": fastener_insertion,
        "screw_length_audit": screw_lengths,
        "sensorless_contact_order": contact_order,
        "mass_and_com": mass,
        "gantry_simulation": gantry_res,
    }
    report["all_clear"] = bool(len(th_collisions) == 0 and clearances["clearances_ok"] and len(blocked_fasteners) == 0
                               and fastener_insertion["insertion_ok"] and screw_lengths["lengths_ok"]
                               and contact_order["all_contact_orders_ok"] and gantry_res["poses_with_collisions"] == 0
                               and min(gantry_res["rear_toolhead_to_stepper_body_gap_at_corners"].values()) >= 1.0
                               and min(gantry_res["rear_corner_diagonal_margin_vs_real_frame_mm"].values()) >= 1.0
                               and gantry_res["belt_3d_clearance_vs_real_mounts"]["belt_3d_clear_ok"]
                               and gantry_res["xjoint_to_front_tower_gap_at_y_min_mm"] >= 1.0)
    with open(os.path.join(SIM_DIR, "report%s.json" % _variants.suffix()), "w") as f:
        json.dump(report, f, indent=2)

    render_all(P, installed, printed, hw, xjoints, gantry_res, frame_parts, route_both_belts, contact_order)

    print("\n=== REV 20.6 FULL VERIFICATION SUMMARY ===")
    print(f"Toolhead collisions (screws, nuts, inserts): {len(th_collisions)} / {pairs_checked} pairs")
    for c in th_collisions: print("  COLLISION:", c)
    print(f"E34M1 internal contacts (not counted)    : {len(vendor_contacts)}")
    for c in vendor_contacts: print("  E34M1:", c)
    print("Toolhead clearances                      :", json.dumps(clearances))
    print(f"Fastener access                          : {len(blocked_fasteners)} / {fasteners_checked} blocked")
    for b in blocked_fasteners: print("  BLOCKED:", b)
    print(f"Insertion / slide-on sweeps              : {fastener_insertion['insertion_ok']} {fastener_insertion['sweeps']}")
    for iss in fastener_insertion["issues"]: print("  ISSUE:", iss)
    sl = screw_lengths
    print(f"Screw lengths (shank + engagement)       : {sl['screws_checked'] - len(sl['failures'])} / {sl['screws_checked']} OK")
    for fl in sl["failures"]: print(f"  SCREW: {fl}")
    print("Sensorless contact order (real XJoints)  :", json.dumps(contact_order))
    print("Mass / CoM                               :", json.dumps(mass))
    print("Rear toolhead vs stepper bodies          :", gantry_res["rear_toolhead_to_stepper_body_gap_at_corners"])
    print("Rear corner margin vs real frame STLs    :", gantry_res["rear_corner_diagonal_margin_vs_real_frame_mm"])
    print("X-joints vs front towers at -Y limit     :", gantry_res["xjoint_to_front_tower_gap_at_y_min_mm"], "mm")
    print("Bed & M12 probe reach                    :", json.dumps(gantry_res["bed_and_probe_reach"]))
    print(f"Gantry X / Y travel                      : {gantry_res['x_travel_mm']} x {gantry_res['y_travel_mm']} mm")
    print(f"Gantry collisions (real mounts/XJoints)  : {gantry_res['poses_with_collisions']} / {gantry_res['poses_tested']} poses")
    for p in gantry_res["poses"]:
        if p["collisions"]: print("  POSE:", p)
    print(f"3D belts vs real mounts clearance        : {gantry_res['belt_3d_clearance_vs_real_mounts']}")
    print(f"Belt length variation                    : {gantry_res['belt_length_variation_mm']} mm")
    print(f"ALL CLEAR                                : {report['all_clear']}")


if __name__ == "__main__":
    main()
