"""Slice one plate with the OrcaSlicer 2.3.1 CLI (X1C 0.4, Generic PETG HF @BBL X1C at 240 C nozzle, on Textured PEI 70 C).
usage: slice_plate.py OUT.gcode.3mf INFILL SUPPORT(none|snug|tree) STL[@rotZ][@flip] ...
Env: BRIM=width in mm for an outer-only brim (unset = auto brim, 0 = no brim). Print fixes (2026-12-15), sliced for speed: inner walls and infill at 10000 mm/s2,
supports at 80 mm/s, travel avoids crossing walls, tree (organic) supports for the bed holder.
Prints plate time and filament grams read back from the sliced 3mf."""
import json, os, subprocess, sys, tempfile, zipfile, re, shutil
ORCA = os.environ.get("ORCA", "orca-slicer")  # OrcaSlicer 2.3.1 binary or extracted AppImage (AppRun)
SL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "profiles")  # stock X1C presets, flattened
out, infill, sup, *stls = sys.argv[1:]
proc = json.load(open(f"{SL}/process_base.json"))
proc.update({
    "name": f"Dardexy parts {infill} {sup}", "print_settings_id": f"Dardexy parts {infill} {sup}",
    # sliced for speed: 0.28 mm layers, 3 walls, 4 top/bottom, crosshatch infill (density from the command line)
    "layer_height": "0.28", "initial_layer_print_height": "0.2",
    "wall_loops": "3", "top_shell_layers": "4", "bottom_shell_layers": "4",
    "sparse_infill_density": infill, "sparse_infill_pattern": "crosshatch",
    "brim_type": {None: "auto_brim", "0": "no_brim"}.get(os.environ.get("BRIM"), "outer_only"), "brim_width": os.environ.get("BRIM", "5"),
    # stock 10000 for inner walls and infill; outer walls 5000. With supports on, everything else (supports, travel)
    # stays at 5000 and supports at 80 mm/s, so the tree supports are not knocked over.
    "outer_wall_acceleration": "5000", "inner_wall_acceleration": "10000", "sparse_infill_acceleration": "10000",
    "internal_solid_infill_acceleration": "100%",
    "default_acceleration": "5000" if sup != "none" else "10000", "travel_acceleration": "5000" if sup != "none" else "10000",
    "support_speed": "80", "support_interface_speed": "60", "reduce_crossing_wall": "1",
    "line_width": "0.4", "outer_wall_line_width": "0.4", "inner_wall_line_width": "0.4",
    "sparse_infill_line_width": "0.4", "internal_solid_infill_line_width": "0.4",
    "top_surface_line_width": "0.4", "initial_layer_line_width": "0.5", "support_line_width": "0.4",
    # Orca-only keys default to "100%"; Bambu Studio reads that as 100 mm and refuses the 3mf, so give them in mm
    "skeleton_infill_line_width": "0.4", "skin_infill_line_width": "0.4",
    "enable_support": "1" if sup != "none" else "0",
    "support_type": "tree(auto)" if sup == "tree" else "normal(auto)",
    "support_style": "organic" if sup == "tree" else "snug",
    "support_threshold_angle": os.environ.get("SUPANG", "25"),
    # sturdier organic trees: thicker branches that widen toward the plate, a 5 mm brim under each trunk, 1 wall
    "tree_support_branch_diameter_organic": "5", "tree_support_branch_diameter_angle": "5",
    "tree_support_auto_brim": "0", "tree_support_brim_width": "5", "tree_support_wall_count": "1",
})
mach = json.load(open(f"{SL}/machine.json")); mach["curr_bed_type"] = "Textured PEI Plate"
mach["name"] = mach["printer_settings_id"] = "Bambu Lab X1 Carbon 0.4 nozzle"
fil = json.load(open(f"{SL}/" + os.environ.get("FIL", "filament.json"))); fil["name"] = "Generic PETG HF @BBL X1C"; fil["filament_settings_id"] = ["Generic PETG HF @BBL X1C"]
tmp = tempfile.mkdtemp()
for n, d in (("p", proc), ("m", mach), ("f", fil)):
    json.dump(d, open(f"{tmp}/{n}.json", "w"))
args, models = [], []
for s in stls:
    path, *mods = s.split("@")
    rot = next((float(m) for m in mods if m != "flip"), 0.0)
    models.append((path, rot, "flip" in mods))
# rotate copies when asked (CLI --rotate applies to all objects)
import trimesh, numpy as np
files = []
for i, (path, rot, flip) in enumerate(models):
    m = trimesh.load(path)
    if flip:  # upside down: rotate 180 deg about X, back onto the plate
        m.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))
        m.apply_translation([0, 0, -m.bounds[0][2]])
    if rot:
        m.apply_transform(trimesh.transformations.rotation_matrix(np.deg2rad(rot), [0, 0, 1]))
    if os.environ.get("ARR") == "0":  # place the single model at the plate centre ourselves
        c = (m.bounds[0] + m.bounds[1]) / 2
        m.apply_translation([128 + float(os.environ.get("DX", 0)) - c[0], 128 + float(os.environ.get("DY", 0)) - c[1], -m.bounds[0][2]])
    f = f"{tmp}/{i:02d}_{os.path.basename(path)}"
    m.export(f); files.append(f)
cmd = ["xvfb-run", "-a", ORCA, "--datadir", f"{tmp}/dd", "--load-settings", f"{tmp}/m.json;{tmp}/p.json",
       "--load-filaments", f"{tmp}/f.json", "--arrange", os.environ.get("ARR", "1"), "--orient", "0", "--slice", "0",
       "--export-3mf", os.path.abspath(out)] + files
r = subprocess.run(cmd, capture_output=True, text=True, timeout=3000)
log = r.stdout + r.stderr
open(out + ".log", "w").write(log)
if not os.path.exists(out):
    print("FAILED", r.returncode); print("\n".join(l for l in log.splitlines() if "error" in l.lower())[-3000:]); sys.exit(1)
z = zipfile.ZipFile(out)
names = z.namelist()
for n in names:
    if re.match(r"Metadata/plate_\d+\.gcode$", n):
        head = z.read(n)[:20000].decode(errors="ignore")
        t = re.search(r"total estimated time: ([^;\n]+)", head) or re.search(r"model printing time: ([^;\n]+)", head)
        g = re.search(r"total filament weight \[g\] : ([\d.]+)", head)
        print(n, "time:", t.group(1).strip() if t else "?", "| g:", g.group(1) if g else "?")
sinfo = [n for n in names if n.endswith("slice_info.config")]
if sinfo:
    s = z.read(sinfo[0]).decode()
    for k in ("prediction", "weight"):
        print(k, re.findall(rf'key="{k}" value="([^"]+)"', s))
    print("warnings:", re.findall(r'<warning[^>]*msg="([^"]+)"', s))
shutil.rmtree(tmp, ignore_errors=True)
