"""Slice all HyperCube 300 V2 + ZeroG Mercury One.1 (Volcano) parts for Bambu Lab X1 Carbon.

Produces 7 ready-to-print Bambu Studio `.gcode.3mf` plates (one per build stage, see PLATES) tuned for:
  - Printer   : Bambu Lab X1 Carbon (0.4 mm nozzle, 256 x 256 mm)
  - BuildPlate: Bambu Textured PEI Plate (70 C, official -0.04 mm Z-offset start G-code)
  - Filament  : PETG-HS (based on Bambu PETG HF @BBL X1C: 245 C nozzle / 235 C 1st layer / 70 C bed / 18 mm3/s)
  - Process   : ZeroG Mercury One.1 Spec (0.20 mm layer, 0.40 mm line width, 4 walls, 5 top/bottom, 40% Cubic)

Run via cad/slice_extras_x1c.py (Flathub Bambu Studio) to slice every batch, or pass batch ids.
"""
import json
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAMBU_ROOT = "/tmp/bambu_cli/squashfs-root"
BAMBU_RUN = os.path.join(BAMBU_ROOT, "AppRun")
PROF_ROOT = os.path.join(BAMBU_ROOT, "resources", "profiles", "BBL")
CFG_DIR = "/tmp/x1c_cfg"
OUT_DIR = os.path.join(ROOT, "sliced", "x1c_petg_hs")
DIST_ZIP = os.path.join(ROOT, "dist", "hypercube_300v2_x1c_petg_hs_sliced.zip")
ARTIFACT_DIR = "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/2fd4ae12-42b6-4b10-a2ec-85ff565a317f"


def _find_profile(kind, name):
    base_dir = os.path.join(PROF_ROOT, kind)
    for r, _, files in os.walk(base_dir):
        for f in files:
            if f == f"{name}.json":
                return os.path.join(r, f)
    raise FileNotFoundError(f"Profile not found: {kind}/{name}")


def resolve_profile(kind, name, seen=None):
    """Recursively resolve both `inherits` and `include` chains in Bambu Studio JSON profiles."""
    seen = set() if seen is None else seen
    key = (kind, name)
    if key in seen:
        return {}
    seen.add(key)

    path = _find_profile(kind, name)
    with open(path, "r", encoding="utf-8") as fp:
        raw = json.load(fp)

    merged = {}
    if raw.get("inherits"):
        merged.update(resolve_profile(kind, raw["inherits"], seen))
    for inc in raw.get("include", []) or []:
        try:
            merged.update(resolve_profile(kind, inc, seen))
        except FileNotFoundError:
            pass
    merged.update(raw)
    merged.pop("include", None)
    return merged


def write_x1c_profiles():
    os.makedirs(CFG_DIR, exist_ok=True)

    # 1. Machine: Official Bambu Lab X1 Carbon 0.4 nozzle (with full official start/end G-code!)
    mach = resolve_profile("machine", "Bambu Lab X1 Carbon 0.4 nozzle")
    mach["curr_bed_type"] = "Textured PEI Plate"
    mach["printer_model"] = "Bambu Lab X1 Carbon"
    assert "Textured PEI Plate" in mach.get("machine_start_gcode", ""), "Missing official X1C start G-code!"
    mach_path = os.path.join(CFG_DIR, "machine_x1c.json")
    with open(mach_path, "w", encoding="utf-8") as f:
        json.dump(mach, f, indent=2)

    # 2. Filament: PETG-HS tuned from Bambu PETG HF @BBL X1C
    fila = resolve_profile("filament", "Bambu PETG HF @BBL X1C")
    fila["name"] = "PETG-HS @BBL X1C"
    fila["nozzle_temperature"] = ["245"]
    fila["nozzle_temperature_initial_layer"] = ["235"]
    fila["textured_plate_temp"] = ["70"]
    fila["textured_plate_temp_initial_layer"] = ["70"]
    fila["filament_max_volumetric_speed"] = ["18"]
    fila["filament_flow_ratio"] = ["0.95"]
    # Collapse dual-extruder arrays to single-extruder X1C arrays where needed
    for k, v in list(fila.items()):
        if isinstance(v, list) and len(v) == 2 and k not in ("compatible_printers", "default_filament_colour"):
            fila[k] = [v[0]]
    fila_path = os.path.join(CFG_DIR, "filament_petg_hs.json")
    with open(fila_path, "w", encoding="utf-8") as f:
        json.dump(fila, f, indent=2)

    # 3. Process base: ZeroG Mercury One.1 Structural Spec on 0.4 mm nozzle
    base_proc = resolve_profile("process", "0.20mm Strength @BBL X1C")
    base_proc.update({
        "name": "0.20mm ZeroG Mercury One.1 @BBL X1C",
        "layer_height": "0.2",
        "initial_layer_print_height": "0.2",
        "line_width": "0.4",
        "outer_wall_line_width": "0.4",
        "inner_wall_line_width": "0.4",
        "top_surface_line_width": "0.4",
        "sparse_infill_line_width": "0.4",
        "internal_solid_infill_line_width": "0.4",
        "initial_layer_line_width": "0.42",
        "wall_loops": "4",
        "top_shell_layers": "5",
        "bottom_shell_layers": "5",
        "sparse_infill_density": "40%",
        "sparse_infill_pattern": "gyroid",
        "curr_bed_type": "Textured PEI Plate",
        "elefant_foot_compensation": "0.15",
        "precise_outer_wall": "1",
    })

    # Variant A: No supports, no brim (Plate 1 — large flat towers + 32x M5 shims @ 100% solid walls, 0 brim!)
    p_nosup_nobrim = dict(base_proc)
    p_nosup_nobrim.update({
        "enable_support": "0",
        "brim_type": "no_brim",
    })

    # Variant B: No supports, 4 mm outer-only brim (Plate 2 small spacers & Volcano P3 duct)
    p_nosup_brim = dict(base_proc)
    p_nosup_brim.update({
        "enable_support": "0",
        "brim_type": "outer_only",
        "brim_width": "4",
        "brim_object_gap": "0.15",
    })

    # Variant C: Tree Slim build-plate-only supports (Plate 3 — P1 M12 probe ring & P2 shroud)
    p_tree = dict(base_proc)
    p_tree.update({
        "enable_support": "1",
        "support_type": "tree(auto)",
        "support_style": "tree_slim",
        "support_on_build_plate_only": "1",
        "support_threshold_angle": "30",
        "support_top_z_distance": "0.2",
        "support_bottom_z_distance": "0.2",
        "support_interface_top_layers": "2",
        "support_interface_spacing": "0.5",
        "brim_type": "no_brim",
    })

    # Variant D: Tree Slim supports allowed on the model (Plate 5 — the toolhead body prints upside down: the outside
    # of its duct and bosses hang over the top plate). A support-blocker part fills the duct's air path, so no support
    # is generated inside the sealed duct (its inner roofs print as short bridges / overhangs) — see _input_3mf.
    p_tree_model = dict(p_tree)
    p_tree_model.update({
        "support_on_build_plate_only": "0",
        "bridge_no_support": "1",
    })

    paths = {"machine": mach_path, "filament": fila_path}
    for tag, d in [("nosup_nobrim", p_nosup_nobrim), ("nosup_brim", p_nosup_brim), ("tree", p_tree),
                   ("tree_model", p_tree_model)]:
        p = os.path.join(CFG_DIR, f"process_{tag}.json")
        with open(p, "w", encoding="utf-8") as f:
            json.dump(d, f, indent=2)
        paths[tag] = p
    return paths


def _plate(i, slug, title, process, stls, blockers=None):
    return {"id": i, "name": f"batch{i}_{slug}_petg_hs.gcode.3mf", "title": f"Batch {i}: {title}",
            "process": process, "stls": stls, "blockers": blockers or {}}


def _add_support_blockers(path, blockers):
    """Add each blocker STL (same print frame as its part's STL) as a support_blocker part of that object, in a project
    3MF that Bambu Studio exported from the plate's STLs. The CLI has no option for this, so it is injected here."""
    with zipfile.ZipFile(path) as z:
        data = {n: z.read(n) for n in z.namelist()}
    top = data["3D/3dmodel.model"].decode()
    cfg = data["Metadata/model_settings.config"].decode()
    for k, (stl, blk) in enumerate(blockers.items()):
        name = os.path.basename(stl)
        oid = re.search(r'<object id="(\d+)">\s*<metadata key="name" value="%s"/>' % re.escape(name), cfg).group(1)
        comp = re.search(r'<object id="%s"[^>]*>\s*<components>\s*(<component p:path="([^"]+)" objectid="(\d+)"[^>]*'
                         r'transform="([^"]+)"/>)' % oid, top)
        sub_path, sub_id, tf = comp.group(2).lstrip("/"), comp.group(3), comp.group(4)
        sub = data[sub_path].decode()
        ms = re.search(r'<object id="%s".*?</object>' % sub_id, sub, re.S).group(0)
        stored = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', ms), float)
        part = trimesh.load(os.path.join(ROOT, stl))
        off = part.bounds[0] - stored.min(0)
        assert np.allclose(off, part.bounds[1] - stored.max(0), atol=1e-3), "blocker frame mismatch"
        b = trimesh.load(os.path.join(ROOT, blk))
        nid = str(900 + k)
        v = "".join(f'<vertex x="{x:.5f}" y="{y:.5f}" z="{zz:.5f}"/>' for x, y, zz in b.vertices - off)
        t = "".join(f'<triangle v1="{a}" v2="{c}" v3="{d}"/>' for a, c, d in b.faces)
        sub = sub.replace("</resources>", f'<object id="{nid}" p:UUID="0009{k:04d}-81cb-4c03-9d28-80fed5dfa1dc" type="model">'
                          f'<mesh><vertices>{v}</vertices><triangles>{t}</triangles></mesh></object>\n </resources>')
        data[sub_path] = sub.encode()
        top = top.replace(comp.group(1), comp.group(1) + f'<component p:path="/{sub_path}" objectid="{nid}" '
                          f'p:UUID="0009{k:04d}-b206-40ff-9872-83e8017abed1" transform="{tf}"/>')
        mat = re.search(r'<object id="%s">.*?<metadata key="matrix" value="([^"]+)"/>' % oid, cfg, re.S).group(1)
        pe = re.search(r'(<object id="%s">.*?</part>)' % oid, cfg, re.S)
        cfg = cfg.replace(pe.group(1), pe.group(1) + f'\n    <part id="{nid}" subtype="support_blocker">'
                          f'<metadata key="name" value="{os.path.basename(blk)}"/><metadata key="matrix" value="{mat}"/></part>')
    data["3D/3dmodel.model"], data["Metadata/model_settings.config"] = top.encode(), cfg.encode()
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, d in data.items():
            z.writestr(n, d)
    return path


Z, T = "stl/zerog_m1_1/", "stl/toolhead/"
# Build-stage batches, in assembly order. Each plate holds one stage's parts, one process per plate.
PLATES = [
    _plate(1, "tools", "Rail & Pulley Alignment Tools (0 Sup, 0 Brim)", "nosup_nobrim",
           [Z + "rail_alignment_tool.stl", Z + "rail_alignment_tool.stl", Z + "left_pulley_alignment_tool.stl",
            Z + "right_pulley_alignment_tool.stl", Z + "front_tower_tool.stl"]),
    # Idler shims are bought (Uge-One 0.9 mm M5 washers), not printed; m5_idler_shims_*.stl kept as a fallback.
    _plate(2, "rear_corners", "Rear Stepper Mounts (0 Sup, 0 Brim)", "nosup_nobrim",
           [Z + "a_stepper_mount_bottom_left.stl", Z + "a_stepper_mount_bottom_right.stl",
            Z + "a_stepper_mount_top_left.stl", Z + "a_stepper_mount_top_right.stl"]),
    _plate(3, "front_corners", "Front Towers (Flux 4.25 inserts) + Tension Plates (0 Sup, 4mm Brim)", "nosup_brim",
           [Z + "a_front_tower_left_flux425.stl", Z + "a_front_tower_right_flux425.stl",
            Z + "front_tension_plate_t-nut_1.stl", Z + "front_tension_plate_t-nut_2.stl"]),
    _plate(4, "xjoints", "X-Joints (Flux 4.25 inserts) + Idler & Flange Spacers (0 Sup, 4mm Brim)", "nosup_brim",
           [Z + "XJoint_left_bottom_flux425.stl", Z + "XJoint_right_bottom_flux425.stl",
            Z + "XJoint_left_top.stl", Z + "XJoint_right_top.stl",
            Z + "a_Xjoint_8mm_Idler_Spacers.stl", Z + "a_Xjoint_9mm_Idler_Spacers.stl",
            Z + "a_Xjoint_10mm_Idler_Spacers.stl", Z + "a_FlangeSpacer_pair.stl"]),
    _plate(5, "toolhead_body", "Toolhead: Carriage Block, Body (with duct), 4010 Fan Shroud (Tree Slim Supports)", "tree_model",
           [T + "toolhead_carriage_block.stl", T + "toolhead_body.stl", T + "toolhead_fan_shroud.stl"],
           blockers={T + "toolhead_body.stl": T + "slicer/toolhead_body_duct_support_blocker.stl"}),
    _plate(6, "toolhead_small", "Y Homing Bumpers (0 Sup, 4mm Brim)", "nosup_brim",
           [T + "y_homing_bumper_left.stl", T + "y_homing_bumper_right.stl"]),
    _plate(7, "extras", "Rear Split-Loom Arm + Nozzle Brush Base & Holder (0 Sup, 0 Brim)", "nosup_nobrim",
           [Z + "RearSplitloomArm_V1-1-0.stl", T + "nozzle_brush_base.stl", T + "nozzle_brush_holder.stl"]),
    # Z axis (cad/z_axis.py): both sides
    _plate(8, "z_bed_holder", "Z Bed Holder - PRINT THIS PLATE TWICE (0 Sup, 4mm Brim)", "nosup_brim",
           ["stl/z_axis/z_bed_holder.stl"]),
    _plate(9, "z_bottom", "Z Bottom: 4 Rod Holders + 2 Motor Mounts (0 Sup, 0 Brim)", "nosup_nobrim",
           ["stl/z_axis/z_rod_holder.stl"] * 4 + ["stl/z_axis/z_motor_mount.stl"] * 2),
    _plate(10, "z_top", "Z Top: 4 Rod Holders + 2 Lead-Screw Top Holders (0 Sup, 0 Brim)", "nosup_nobrim",
           ["stl/z_axis/z_rod_holder.stl"] * 4 + ["stl/z_axis/z_screw_top_holder.stl"] * 2),
    _plate(11, "feet_bed_arms", "Frame Feet x4 + Bed Arms x4 (0 Sup, 0 Brim)", "nosup_nobrim",
           ["stl/z_axis/frame_foot.stl"] * 4 + ["stl/z_axis/z_bed_arm.stl"] * 4),
    # Enclosure (cad/enclosure.py); acrylic panels are laser-cut from dxf/enclosure/
    _plate(12, "enclosure_a", "Enclosure A: 8 Side + 2 Front Frame Gussets (0 Sup, 0 Brim)", "nosup_nobrim",
           ["stl/enclosure/enc_gusset_side.stl"] * 8 + ["stl/enclosure/enc_gusset_front.stl"] * 2),
    _plate(13, "enclosure_b", "Enclosure B: 4 Rear Gussets + 4 Rear Standoffs + 3 Hinges + 2 Handles (0 Sup, 4mm Brim)", "nosup_brim",
           ["stl/enclosure/enc_gusset_rear.stl"] * 4 + ["stl/enclosure/enc_standoff_rear.stl"] * 4
           + ["stl/enclosure/enc_hinge_side.stl"] * 3 + ["stl/enclosure/enc_hinge_door.stl"] * 3
           + ["stl/enclosure/enc_handle.stl"] * 2),
    _plate(14, "enclosure_c", "Enclosure C: 8 Side Standoffs + Corners + Catches + Grommets (0 Sup, 0 Brim)", "nosup_nobrim",
           ["stl/enclosure/enc_standoff_side.stl"] * 8 + ["stl/enclosure/enc_corner_bracket.stl"] * 4
           + ["stl/enclosure/enc_lid_corner.stl"] * 4 + ["stl/enclosure/enc_magnet_catch.stl"] * 2
           + ["stl/enclosure/enc_pc4_grommet.stl", "stl/enclosure/enc_cable_grommet.stl"]),
]



def slice_plate(plate, cfg_paths):
    os.makedirs(OUT_DIR, exist_ok=True)
    cmd = [
        "xvfb-run", "-a", BAMBU_RUN,
        "--load-settings", f"{cfg_paths['machine']};{cfg_paths[plate['process']]}",
        "--load-filaments", cfg_paths["filament"],
        "--arrange", "1",
        "--avoid-extrusion-cali-region",
        "--ensure-on-bed",
        "--slice", "0",
        "--export-3mf", plate["name"],
        "--outputdir", OUT_DIR,
    ] + [os.path.join(ROOT, s) for s in plate["stls"]]

    env = os.environ.copy()
    env["XDG_RUNTIME_DIR"] = "/tmp"
    if plate["blockers"]:          # pass 1: export the project 3MF, add the blocker parts; pass 2 slices that project
        pre = os.path.join(CFG_DIR, f"input_batch{plate['id']}.3mf")
        if os.path.exists(pre):
            os.remove(pre)
        c1 = [a for a in cmd if a not in ("--slice", "0", "--avoid-extrusion-cali-region")]
        c1[c1.index("--export-3mf") + 1], c1[c1.index("--outputdir") + 1] = os.path.basename(pre), CFG_DIR
        r1 = subprocess.run(c1, env=env, capture_output=True, text=True)
        if r1.returncode != 0 or not os.path.exists(pre):
            raise RuntimeError(f"Project export failed for {plate['name']} (rc={r1.returncode}):\n{r1.stdout[-1200:]}")
        _add_support_blockers(pre, plate["blockers"])
        cmd = cmd[:cmd.index("--outputdir") + 2] + [pre]
    res = subprocess.run(cmd, env=env, capture_output=True, text=True)
    out_3mf = os.path.join(OUT_DIR, plate["name"])
    if res.returncode != 0 or not os.path.exists(out_3mf):
        raise RuntimeError(f"Slicing failed for {plate['name']} (rc={res.returncode}):\n{res.stdout[-1200:]}\n{res.stderr[-1200:]}")

    # Inject official X1C model_id BL-P001 into slice_info.config if blank so X1C/Bambu Handy recognizes natively
    with zipfile.ZipFile(out_3mf, "r") as zin:
        names = zin.namelist()
        data = {n: zin.read(n) for n in names}

    slice_xml = data["Metadata/slice_info.config"].decode("utf-8")
    if 'key="printer_model_id" value=""' in slice_xml:
        slice_xml = slice_xml.replace('key="printer_model_id" value=""', 'key="printer_model_id" value="BL-P001"')
        data["Metadata/slice_info.config"] = slice_xml.encode("utf-8")
        with zipfile.ZipFile(out_3mf, "w", zipfile.ZIP_DEFLATED) as zout:
            for n in names:
                zout.writestr(n, data[n])

    return summarize_plate(plate)


def summarize_plate(plate):
    """Read a sliced plate's .gcode.3mf: slice info, G-code checks and part footprints."""
    with zipfile.ZipFile(os.path.join(OUT_DIR, plate["name"])) as z:
        data = {n: z.read(n) for n in z.namelist()}
    slice_xml = data["Metadata/slice_info.config"].decode("utf-8")
    # Parse slice_info.config + verify G-code & bounds
    root_el = ET.fromstring(slice_xml)
    plate_el = root_el.find("plate")
    meta = {m.attrib["key"]: m.attrib["value"] for m in plate_el.findall("metadata")}
    objs = [o.attrib["name"] for o in plate_el.findall("object")]
    fil = plate_el.find("filament")
    gcode = data["Metadata/plate_1.gcode"].decode("utf-8", errors="ignore")

    # Verify official X1C start G-code + Textured PEI -0.04 mm offset + PETG-HS temps
    has_pei_offset = "G29.1 Z{-0.04}" in gcode or "G29.1 Z-0.04" in gcode
    has_bed_70 = "M140 S70" in gcode or "M190 S70" in gcode
    has_noz_245 = "M104 S245" in gcode or "M109 S245" in gcode
    m_time = re.search(r"total estimated time:\s*([^\n]+)", gcode)
    est_time_str = m_time.group(1).strip() if m_time else f"{int(meta.get('prediction', 0))//60}m"
    m_layers = re.search(r"total layer number:\s*(\d+)", gcode)
    layers = int(m_layers.group(1)) if m_layers else 0

    # Extract 2D footprint positions from 3D/3dmodel.model for visual verification
    model_xml = data["3D/3dmodel.model"].decode("utf-8")
    placements = []
    mroot = ET.fromstring(model_xml)
    ns = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
    # Also read Metadata/model_settings.config for object names
    obj_names = {}
    if "Metadata/model_settings.config" in data:
        ms_root = ET.fromstring(data["Metadata/model_settings.config"].decode("utf-8"))
        for oel in ms_root.findall("object"):
            oid = oel.attrib.get("id")
            for mel in oel.findall("metadata"):
                if mel.attrib.get("key") == "name":
                    obj_names[oid] = mel.attrib.get("value")

    def _parse_tf(tf_str):
        tf = [float(x) for x in tf_str.split()]
        return np.array([
            [tf[0], tf[3], tf[6], tf[9]],
            [tf[1], tf[4], tf[7], tf[10]],
            [tf[2], tf[5], tf[8], tf[11]],
            [0, 0, 0, 1],
        ])

    for item in mroot.findall(".//m:build/m:item", ns):
        oid = item.attrib["objectid"]
        M = _parse_tf(item.attrib.get("transform", "1 0 0 0 1 0 0 0 1 0 0 0"))
        pts = []
        obj_el = mroot.find(f".//m:resources/m:object[@id='{oid}']", ns)
        comp_el = obj_el.find(".//m:components/m:component", ns) if obj_el is not None else None
        if comp_el is not None:
            M_comp = _parse_tf(comp_el.attrib.get("transform", "1 0 0 0 1 0 0 0 1 0 0 0"))
            M = M @ M_comp
            cpath = comp_el.attrib.get("{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path", "").lstrip("/")
            if cpath in data:
                croot = ET.fromstring(data[cpath].decode("utf-8"))
                cobj = croot.find(".//m:object[@id='%s']" % comp_el.attrib["objectid"], ns)
                for v in cobj.findall(".//m:vertex", ns):
                    pts.append([float(v.attrib["x"]), float(v.attrib["y"]), float(v.attrib["z"])])
        if pts:
            P_arr = np.asarray(pts)
            P_h = np.hstack([P_arr, np.ones((len(P_arr), 1))])
            P_w = (M @ P_h.T).T[:, :3]
            placements.append({
                "name": obj_names.get(oid, f"obj_{oid}"),
                "x0": float(P_w[:, 0].min()), "x1": float(P_w[:, 0].max()),
                "y0": float(P_w[:, 1].min()), "y1": float(P_w[:, 1].max()),
                "z0": float(P_w[:, 2].min()), "z1": float(P_w[:, 2].max()),
            })

    summary = {
        "plate_id": plate["id"],
        "file": plate["name"],
        "title": plate["title"],
        "parts_count": len(objs),
        "parts": objs,
        "layers": layers,
        "estimated_time": est_time_str,
        "prediction_sec": int(meta.get("prediction", 0)),
        "filament_g": float(meta.get("weight", 0.0)),
        "filament_m": float(fil.attrib.get("used_m", 0.0)) if fil is not None else 0.0,
        "support_used": meta.get("support_used") == "true",
        "outside_bed": meta.get("outside") == "true",
        "printer_model_id": meta.get("printer_model_id", ""),
        "checks": {
            "official_pei_z_offset": has_pei_offset,
            "bed_70c": has_bed_70,
            "nozzle_245c": has_noz_245,
            "all_inside_bed": meta.get("outside") == "false",
        },
        "placements": placements,
    }
    assert not summary["outside_bed"], f"Parts outside bed on {plate['name']}!"
    assert has_bed_70 and has_noz_245 and has_pei_offset, f"G-code check failed on {plate['name']}: {summary['checks']}"
    return summary


def render_preview(summaries):
    ncol = min(4, len(summaries)); nrow = -(-len(summaries) // ncol)
    fig, axes = plt.subplots(nrow, ncol, figsize=(6.2 * ncol, 6.5 * nrow), facecolor="white")
    axes = list(np.atleast_1d(axes).ravel())
    for ax in axes[len(summaries):]:
        ax.axis("off")
    palette = ["#2563eb", "#059669", "#d97706", "#7c3aed", "#dc2626", "#0891b2", "#db2777", "#4f46e5"]
    for ax, s in zip(axes, summaries):
        ax.set_xlim(0, 256); ax.set_ylim(0, 256); ax.set_aspect("equal")
        ax.set_facecolor("#f8fafc")
        # X1C cutter exclusion (0..18, 0..28) & front lidar calibration band (Y=0..22)
        ax.add_patch(Rectangle((0, 0), 18, 28, fc="#fecaca", ec="#ef4444", lw=1, alpha=0.65, label="Cutter Exclude"))
        ax.add_patch(Rectangle((18, 0), 238, 18, fc="#fef3c7", ec="#f59e0b", lw=0.8, alpha=0.45, label="Lidar Calib"))
        for idx, pl in enumerate(s["placements"]):
            col = palette[idx % len(palette)]
            w, h = pl["x1"] - pl["x0"], pl["y1"] - pl["y0"]
            ax.add_patch(Rectangle((pl["x0"], pl["y0"]), w, h, fc=col, ec="#0f172a", lw=1.2, alpha=0.35))
            short = pl["name"].replace(".stl", "").replace("a_stepper_mount_", "stp_").replace("a_front_tower_", "ft_").replace("front_tension_plate_", "ftp_").replace("y_homing_bumper_", "yb_").replace("toolhead_carriage_block", "Carriage Block").replace("toolhead_body", "Body").replace("toolhead_fan_shroud", "Fan Shroud").replace("m5_idler_shims_x32", "32x M5 Shims").replace("_flux425", " [F425]")
            ax.text(pl["x0"] + w / 2, pl["y0"] + h / 2, short, ha="center", va="center", fontsize=6.5, fontweight="bold", color="#0f172a")
        ax.grid(True, alpha=0.25)
        ax.set_xlabel("X (mm)"); ax.set_ylabel("Y (mm)")
        sup_lbl = ("Tree Slim" if "tree" in s.get("process", "tree") else "Supports") if s["support_used"] else "No Supports"
        ax.set_title(f"{s['title']}\n{s['parts_count']} parts · {s['estimated_time']} · {s['filament_g']:.1f} g PETG-HS · {sup_lbl}", fontsize=8.4, fontweight="bold")
    fig.suptitle("Bambu Lab X1 Carbon — Build-Stage Batches (0.4 mm · Textured PEI · PETG-HS @ 245°C/70°C · 4 Walls · 40% Gyroid · Flux425)", fontsize=11.5, fontweight="bold")
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    out_png = os.path.join(ROOT, "docs", "img", "x1c_sliced_plates_preview.png")
    plt.savefig(out_png, dpi=150)
    plt.close(fig)
    return out_png


def main(ids=None):
    """Slice every plate (ids None) or only the given plate ids; then rebuild the summary, preview and zip from all
    the sliced .gcode.3mf files."""
    os.makedirs(OUT_DIR, exist_ok=True)
    if not ids:
        for old in os.listdir(OUT_DIR):
            if old.endswith(".gcode.3mf"):
                os.remove(os.path.join(OUT_DIR, old))
    cfg_paths = write_x1c_profiles()
    summaries = []
    for pl in PLATES:
        if ids and pl["id"] not in ids:
            summaries.append(summarize_plate(pl))
            continue
        print(f"Slicing {pl['name']} ({len(pl['stls'])} parts)...")
        s = slice_plate(pl, cfg_paths)
        summaries.append(s)
        print(f"  OK: {s['parts_count']} parts | {s['layers']} layers | {s['estimated_time']} | {s['filament_g']:.1f} g | sup={s['support_used']} | checks={s['checks']}")
    for pf in os.listdir(OUT_DIR):                   # sliced CLI leftovers
        if pf.startswith("plate_") and ".gcode" in pf or pf == "result.json":
            os.remove(os.path.join(OUT_DIR, pf))

    tot_g = round(sum(s["filament_g"] for s in summaries), 1)
    tot_sec = sum(s["prediction_sec"] for s in summaries)
    tot_h, tot_m = divmod(tot_sec // 60, 60)

    png = render_preview(summaries)
    print(f"Rendered plate layout preview: {png}")

    # Save summary JSON
    report = {
        "printer": "Bambu Lab X1 Carbon (0.4 mm nozzle, BL-P001)",
        "build_plate": "Bambu Textured PEI Plate (70 C)",
        "filament": "PETG-HS (245 C / 235 C 1st layer, 18 mm3/s max volumetric flow)",
        "process": "0.20 mm layer, 0.40 mm line width, 4 walls, 5 top/bottom layers, 40% Gyroid infill, 0.15 mm elephant-foot comp",
        "total_parts": sum(s["parts_count"] for s in summaries),
        "total_filament_g": tot_g,
        "total_time_str": f"{tot_h}h {tot_m:02d}m",
        "plates": [{k: v for k, v in s.items() if k != "placements"} for s in summaries],
    }
    rep_path = os.path.join(OUT_DIR, "slice_summary.json")
    with open(rep_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # Package downloadable zip in dist/ + artifact directory
    os.makedirs(os.path.dirname(DIST_ZIP), exist_ok=True)
    with zipfile.ZipFile(DIST_ZIP, "w", zipfile.ZIP_DEFLATED) as zf:
        for s in summaries:
            p = os.path.join(OUT_DIR, s["file"])
            zf.write(p, s["file"])
        zf.write(rep_path, "slice_summary.json")
        zf.write(png, "x1c_sliced_plates_preview.png")
        for extra in ("BUILD_KIT.md", "PARTS_LIST.md", "klipper/clean_nozzle.cfg"):
            zf.write(os.path.join(ROOT, extra), os.path.basename(extra))
        dxf_dir = os.path.join(ROOT, "dxf", "enclosure")
        if os.path.isdir(dxf_dir):
            for f in sorted(os.listdir(dxf_dir)):
                zf.write(os.path.join(dxf_dir, f), "acrylic_panels_dxf/" + f)

    if os.path.isdir(ARTIFACT_DIR):
        shutil.copy2(DIST_ZIP, os.path.join(ARTIFACT_DIR, os.path.basename(DIST_ZIP)))

    print(f"\n=== {len(summaries)} X1C PLATES OK ({'all re-sliced' if not ids else f're-sliced: {sorted(set(ids) - {0}) or None}'}) ===")
    print(f"Total: {report['total_parts']} parts | {tot_g} g PETG-HS | {report['total_time_str']}")
    print(f"Zip  : {DIST_ZIP} ({os.path.getsize(DIST_ZIP)/1e6:.2f} MB)")


if __name__ == "__main__":
    main()
