"""Slice repo parts on a stock Bambu Lab X1 Carbon (0.4) with OrcaSlicer's own BBL presets.

Flattens the stock presets (inherits + include templates, so the real X1C start G-code is used), applies the
repo's print settings (4 walls, 5 top / 5 bottom, 40 % gyroid, no supports, Textured PEI) and Patron PETG HS
temperatures (245 / 80 C, density 1.26) on the Generic PETG HF @BBL X1C base, then writes a .gcode.3mf.

Usage (inside `nix-shell -p orca-slicer`):
  python3 orca/slice_x1c.py OUT.gcode.3mf part.stl [part2.stl ...]
"""
import glob
import json
import os
import shutil
import subprocess
import sys
import tempfile

PROCESS = {"wall_loops": "4", "top_shell_layers": "5", "bottom_shell_layers": "5", "sparse_infill_density": "40%",
           "sparse_infill_pattern": "gyroid", "enable_support": "0"}
FILAMENT = {"name": "Patron PETG HS (Generic PETG HF @BBL X1C base)",
            "nozzle_temperature": ["245"], "nozzle_temperature_initial_layer": ["245"],
            "textured_plate_temp": ["80"], "textured_plate_temp_initial_layer": ["80"],
            "hot_plate_temp": ["80"], "hot_plate_temp_initial_layer": ["80"], "filament_density": ["1.26"]}
PRESETS = (("machine", "Bambu Lab X1 Carbon 0.4 nozzle", {}),
           ("process", "0.20mm Standard @BBL X1C", PROCESS),
           ("filament", "Generic PETG HF @BBL X1C", FILAMENT))


def bbl_dir(exe):
    root = os.path.dirname(os.path.dirname(os.path.realpath(exe)))
    hits = glob.glob(os.path.join(root, "share", "*", "profiles", "BBL"))
    if not hits:
        sys.exit(f"BBL profiles not found under {root}")
    return hits[0]


def flatten(bbl, kind, name, idx):
    d = idx[(kind, name)]
    base = flatten(bbl, kind, d["inherits"], idx) if d.get("inherits") else {}
    for inc in d.get("include") or []:
        base.update({k: v for k, v in idx[(kind, inc)].items() if k not in ("name", "type", "instantiation")})
    base.update({k: v for k, v in d.items() if k not in ("inherits", "include")})
    return base


def main():
    out, stls = os.path.abspath(sys.argv[1]), [os.path.abspath(p) for p in sys.argv[2:]]
    exe = shutil.which("orca-slicer") or sys.exit("orca-slicer not on PATH (nix-shell -p orca-slicer)")
    bbl = bbl_dir(exe)
    idx = {}
    for kind in ("machine", "process", "filament"):
        for f in glob.glob(f"{bbl}/{kind}/*.json"):
            try:
                d = json.load(open(f))
            except ValueError:
                continue
            if "name" in d:
                idx[(kind, d["name"])] = d
    with tempfile.TemporaryDirectory() as tmp:
        files = []
        for kind, name, over in PRESETS:
            d = flatten(bbl, kind, name, idx)
            d["from"] = "User"
            d.pop("instantiation", None)
            d.update(over)
            files.append(os.path.join(tmp, f"{kind}.json"))
            json.dump(d, open(files[-1], "w"), indent=1)
        xdg = os.path.join(tmp, "xdg")
        os.makedirs(xdg, mode=0o700)
        r = subprocess.run([exe, "--load-settings", f"{files[0]};{files[1]}", "--load-filaments", files[2],
                            "--curr-bed-type", "Textured PEI Plate", "--arrange", "1", "--slice", "0",
                            "--outputdir", tmp, "--export-3mf", "out.gcode.3mf"] + stls,
                           env=dict(os.environ, XDG_RUNTIME_DIR=xdg), capture_output=True, text=True)
        res = json.load(open(os.path.join(tmp, "result.json"))) if os.path.exists(os.path.join(tmp, "result.json")) else {}
        if r.returncode or res.get("return_code"):
            sys.exit(f"slice failed:\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
        shutil.copy(os.path.join(tmp, "out.gcode.3mf"), out)
        head = open(os.path.join(tmp, "plate_1.gcode")).read(200000).splitlines()
        for line in head:
            if line.startswith(("; model printing time", "; filament used [g]", "; total layer number")):
                print(line)
        print("warnings:", res.get("warnings"), "->", out)


if __name__ == "__main__":
    main()
