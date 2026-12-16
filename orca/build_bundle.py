#!/usr/bin/env python3
"""Build the OrcaSlicer import files from the profile JSONs in this folder.

Writes to orca/bundle/:
  Dardexy 300.orca_printer, Dardexy 200.orca_printer
      Preset bundles for Orca > File > Import > Import Configs. Each holds one
      printer and every filament and process profile, byte for byte as they
      are in machine/, filament/ and process/.
  Dardexy 300 test cube.3mf, Dardexy 200 test cube.3mf
      Project with a 20 mm cube on the bed, set to that printer, the
      0.20mm Standard process and Patron PETG HS on the High Temp Plate.

The .orca_printer files are plain zips and need only Python. The .3mf files
are exported by the OrcaSlicer command line (so the project holds Orca's own
full settings), then the bed type and title are set. Run it inside
`nix-shell orca/shell.nix`, or pass --orca /path/to/orca-slicer.

  python3 orca/build_bundle.py            # build everything
  python3 orca/build_bundle.py --check    # build, then slice every combination
  python3 orca/build_bundle.py --no-3mf   # bundles only, no OrcaSlicer needed

Standard library only.
"""
from __future__ import annotations

import argparse
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "bundle"
KINDS = {"machine": "printer", "filament": "filament", "process": "process"}
SETTINGS_ID = {"machine": "printer_settings_id", "filament": "filament_settings_id", "process": "print_settings_id"}
# Fixed zip time so a rebuild from the same JSONs gives the same bytes.
ZIP_TIME = (2026, 12, 16, 0, 0, 0)
PROJECT_PROCESS = "Dardexy 0.20mm Standard"
PROJECT_FILAMENT = "Dardexy Patron PETG HS"
# Orca's PETG/PLA bed temperatures live under the plate types; the Flux PEI
# sheet is printed with the "High Temp Plate" values (hot_plate_temp).
BED_TYPE = "High Temp Plate"
CUBE_MM = 20.0


def load_profiles() -> dict[str, list[tuple[Path, dict]]]:
    profiles: dict[str, list[tuple[Path, dict]]] = {}
    for kind in KINDS:
        items = []
        for path in sorted((ROOT / kind).glob("*.json")):
            data = json.loads(path.read_text())
            name = data.get("name")
            if name != path.stem:
                sys.exit(f"{path}: name {name!r} does not match the file name")
            items.append((path, data))
        if not items:
            sys.exit(f"no profiles in {ROOT / kind}")
        profiles[kind] = items
    return profiles


def write_zip(path: Path, entries: list[tuple[str, bytes]]) -> None:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for arcname, data in entries:
            info = zipfile.ZipInfo(arcname, ZIP_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, data)
    path.write_bytes(buf.getvalue())


def short_name(machine: dict) -> str:
    # "Dardexy 300 0.4 nozzle" -> "Dardexy 300"
    return machine.get("printer_model") or machine["name"]


def build_printer_bundle(machine_path: Path, machine: dict, profiles) -> Path:
    """One printer with every filament and process, as Orca's own export lays
    it out (printer/, filament/, process/). No bundle_structure.json: with one,
    Orca 2.5 files the presets under "local/<bundle id>/<name>", which a
    project's preset names no longer match. Without it they import exactly
    like the loose JSONs, under their own names."""
    entries = [(f"printer/{machine_path.name}", machine_path.read_bytes())]
    for kind in ("filament", "process"):
        for path, data in profiles[kind]:
            compat = data.get("compatible_printers") or []
            if compat and machine["name"] not in compat:
                continue
            entries.append((f"{kind}/{path.name}", path.read_bytes()))
    out = OUT / f"{short_name(machine)}.orca_printer"
    write_zip(out, entries)
    return out


def find_orca(arg: str | None) -> list[str] | None:
    exe = arg or os.environ.get("ORCA_SLICER") or shutil.which("orca-slicer")
    return [exe] if exe else None


def run_orca(orca: list[str], args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    if not env.get("XDG_RUNTIME_DIR"):
        # Orca's CLI refuses to start without it.
        rt = Path(tempfile.gettempdir()) / f"orca-xdg-{os.getuid()}"
        rt.mkdir(mode=0o700, exist_ok=True)
        env["XDG_RUNTIME_DIR"] = str(rt)
    return subprocess.run(orca + args, cwd=cwd, env=env, capture_output=True, text=True)


def cube_stl(size: float) -> str:
    s = size
    v = [(0, 0, 0), (s, 0, 0), (s, s, 0), (0, s, 0), (0, 0, s), (s, 0, s), (s, s, s), (0, s, s)]
    faces = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4),
             (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    lines = ["solid test_cube"]
    for a, b, c in faces:
        lines += ["facet normal 0 0 0", "outer loop"]
        lines += [f"vertex {v[i][0]} {v[i][1]} {v[i][2]}" for i in (a, b, c)]
        lines += ["endloop", "endfacet"]
    lines.append("endsolid test_cube")
    return "\n".join(lines) + "\n"


def build_project(orca: list[str], machine_path: Path, machine: dict, profiles) -> Path:
    by_name = {kind: {d["name"]: p for p, d in items} for kind, items in profiles.items()}
    process = by_name["process"][PROJECT_PROCESS]
    filament = by_name["filament"][PROJECT_FILAMENT]
    title = f"{short_name(machine)} test cube"
    out = OUT / f"{title}.3mf"
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "test_cube_20mm.stl").write_text(cube_stl(CUBE_MM))
        r = run_orca(orca, [
            "--load-settings", f"{machine_path};{process}",
            "--load-filaments", str(filament),
            "--arrange", "1",
            "--outputdir", str(tmp),
            "--export-3mf", "project.3mf",
            "test_cube_20mm.stl",
        ], tmp)
        src = tmp / "project.3mf"
        if r.returncode != 0 or not src.exists():
            sys.exit(f"OrcaSlicer export failed ({r.returncode}):\n{r.stdout[-2000:]}\n{r.stderr[-2000:]}")
        with zipfile.ZipFile(src) as zf:
            entries = [(i.filename, zf.read(i.filename)) for i in zf.infolist()]
    patched = []
    for name, data in entries:
        if name == "Metadata/project_settings.config":
            cfg = json.loads(data)
            for key, want in (("printer_settings_id", machine["name"]),
                              ("print_settings_id", PROJECT_PROCESS),
                              ("filament_settings_id", [PROJECT_FILAMENT])):
                if cfg.get(key) != want:
                    sys.exit(f"exported project has {key}={cfg.get(key)!r}, expected {want!r}")
            cfg["curr_bed_type"] = BED_TYPE
            data = (json.dumps(cfg, indent=4, ensure_ascii=False) + "\n").encode()
        elif name == "3D/3dmodel.model":
            text = data.decode()
            text, n = re.subn(r'<metadata name="Title">[^<]*</metadata>',
                              f'<metadata name="Title">{title}</metadata>', text)
            if n != 1:
                sys.exit("exported project has no Title metadata to set")
            data = text.encode()
        patched.append((name, data))
    write_zip(out, patched)
    return out


# ---------------------------------------------------------------- checks

def check_bundle(path: Path, profiles) -> list[str]:
    errors = []
    names = {kind: {d["name"] for _, d in items} for kind, items in profiles.items()}
    with zipfile.ZipFile(path) as zf:
        bad = zf.testzip()
        if bad:
            errors.append(f"{path.name}: corrupt entry {bad}")
        printers = 0
        for name in zf.namelist():
            folder, _, fname = name.partition("/")
            kind = {v: k for k, v in KINDS.items()}.get(folder)
            if kind is None or "/" in fname or not fname.endswith(".json"):
                errors.append(f"{path.name}: unexpected entry {name}")
                continue
            data = json.loads(zf.read(name))
            if not re.fullmatch(r"\d+\.\d+\.\d+(\.\d+)?", str(data.get("version", ""))):
                errors.append(f"{name}: version {data.get('version')!r} is not x.y.z[.w]")
            # Orca picks the preset type from which of these keys is present.
            present = [k for k in SETTINGS_ID.values() if k in data]
            if present != [SETTINGS_ID[kind]]:
                errors.append(f"{name}: type keys {present}, expected [{SETTINGS_ID[kind]}]")
            if data.get("inherits"):
                errors.append(f"{name}: inherits {data['inherits']!r}, which Orca may not have")
            if data["name"] not in names[kind] or fname != data["name"] + ".json":
                errors.append(f"{name}: name {data['name']!r} not in the repo profiles")
            printers += kind == "machine"
        if printers != 1:
            errors.append(f"{path.name}: {printers} printers, expected 1")
    return errors


def gcode_facts(gcode: str) -> dict:
    m = re.search(r"^START_PRINT BED_TEMP=(\d+) EXTRUDER_TEMP=(\d+)", gcode, re.M)
    pa = re.search(r"^SET_PRESSURE_ADVANCE ADVANCE=([\d.]+)", gcode, re.M)
    return {
        "bed": int(m.group(1)) if m else None,
        "nozzle": int(m.group(2)) if m else None,
        "pa": float(pa.group(1)) if pa else None,
        "labels": "EXCLUDE_OBJECT_DEFINE" in gcode,
        "arcs": len(re.findall(r"^G[23] ", gcode, re.M)),
    }


def first(v):
    return v[0] if isinstance(v, list) else v


def slice_and_check(orca, args, tmp: Path, label: str, filament: dict, bed_key: str) -> list[str]:
    out = tmp / re.sub(r"[^A-Za-z0-9.]+", "_", label)
    out.mkdir()
    r = run_orca(orca, args + ["--outputdir", str(out)], tmp)
    gcodes = list(out.glob("*.gcode"))
    result = out / "result.json"
    warn = []
    if result.exists():
        res = json.loads(result.read_text())
        warn = [str(w) for w in res.get("warnings") or []]
        for plate in res.get("sliced_plates", []):
            msg = plate.get("warning_message") or []
            warn += [msg] if isinstance(msg, str) else [str(w) for w in msg]
    if r.returncode != 0 or len(gcodes) != 1:
        return [f"{label}: slice failed ({r.returncode}) {r.stdout[-500:]}"]
    f = gcode_facts(gcodes[0].read_text())
    errs = [f"{label}: warning {w}" for w in warn]
    want = {"bed": int(first(filament[bed_key])),
            "nozzle": int(first(filament["nozzle_temperature_initial_layer"])),
            "pa": float(first(filament["pressure_advance"]))}
    for k, v in want.items():
        if f[k] != v:
            errs.append(f"{label}: {k} {f[k]} in G-code, profile says {v}")
    if not f["labels"]:
        errs.append(f"{label}: no EXCLUDE_OBJECT_DEFINE (object labels off)")
    if f["arcs"]:
        errs.append(f"{label}: {f['arcs']} G2/G3 arcs (arc fitting should be off)")
    print(f"  {'ok ' if not errs else 'BAD'} {label}: bed {f['bed']}, nozzle {f['nozzle']}, PA {f['pa']}")
    return errs


def run_checks(orca, profiles, bundles, projects) -> list[str]:
    errors = []
    for b in bundles:
        errors += check_bundle(b, profiles)
    print(f"bundles: {len(bundles)} checked, {len(errors)} problems")
    if orca is None:
        return errors
    fil = {d["name"]: d for _, d in profiles["filament"]}
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / "cube.stl").write_text(cube_stl(CUBE_MM))
        print("slicing every printer x process x filament from the bundles:")
        for b in bundles:
            ex = tmp / b.stem.replace(" ", "_")
            with zipfile.ZipFile(b) as zf:
                zf.extractall(ex)
            machine = next((ex / "printer").glob("*.json"))
            for proc in sorted((ex / "process").glob("*.json")):
                for fpath in sorted((ex / "filament").glob("*.json")):
                    label = f"{machine.stem} + {proc.stem} + {fpath.stem}"
                    # The CLI does not apply default_bed_type (Orca 2.5.3), so it
                    # slices on its default plate; the bed check is in the .3mf run.
                    args = ["--load-settings", f"{machine};{proc}", "--load-filaments", str(fpath),
                            "--arrange", "1", "--slice", "0", str(tmp / "cube.stl")]
                    errs = slice_and_check(orca, args, tmp, label, fil[fpath.stem], "cool_plate_temp_initial_layer")
                    errors += errs
        print("slicing the .3mf projects as saved (High Temp Plate):")
        for p in projects:
            errors += slice_and_check(orca, ["--slice", "0", str(p)], tmp, p.name, fil[PROJECT_FILAMENT],
                                      "hot_plate_temp_initial_layer")
    return errors


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--orca", help="orca-slicer executable (default: $ORCA_SLICER or orca-slicer on PATH)")
    ap.add_argument("--no-3mf", action="store_true", help="build the .orca_printer bundles only")
    ap.add_argument("--check", action="store_true", help="after building, check the files and slice every combination")
    a = ap.parse_args()

    profiles = load_profiles()
    OUT.mkdir(exist_ok=True)
    orca = find_orca(a.orca)
    if orca is None and not a.no_3mf:
        sys.exit("orca-slicer not found: run inside `nix-shell orca/shell.nix`, pass --orca, or use --no-3mf")

    bundles, projects = [], []
    for path, machine in profiles["machine"]:
        bundles.append(build_printer_bundle(path, machine, profiles))
        print(f"wrote {bundles[-1].relative_to(ROOT.parent)}")
        if not a.no_3mf:
            projects.append(build_project(orca, path, machine, profiles))
            print(f"wrote {projects[-1].relative_to(ROOT.parent)}")

    if a.check:
        errors = run_checks(orca, profiles, bundles, projects)
        if errors:
            print("\n".join(["", "PROBLEMS:"] + errors))
            sys.exit(1)
        print("all checks passed")


if __name__ == "__main__":
    main()
