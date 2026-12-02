"""Build the static CAD assets from the repository's installed models."""

import base64
import gzip
import json
import os
from pathlib import Path
import shutil
import sys

import numpy as np
import trimesh

VIEWER = Path(__file__).resolve().parent
REPO = VIEWER.parent
sys.path.insert(0, str(REPO / "cad"))

from mercury_simulate import build_toolhead_hardware, load_real_stock_xjoints
from mercury_toolhead import ToolheadParams, box, to_trimesh, union, xcyl, ycyl, zcyl

CUSTOM = {
    "P1": "p1_unified_top_front_body",
    "P1b": "p1b_2screw_belt_clamp",
    "P2": "p2_merged_v6_4010_shroud",
    "P3": "p3_uniflow_5015_hollow_duct",
    "StopL": "y_homing_bumper_left",
    "StopR": "y_homing_bumper_right",
}


def pack(mesh):
    """Store indexed triangles in hundredths of a millimeter, encoded for gzip."""
    mesh.merge_vertices(digits_vertex=5)
    positions = np.rint(mesh.vertices * 100)
    if len(positions) >= 65536 or np.abs(positions).max() > 32767:
        raise ValueError("Viewer mesh exceeds the 16-bit geometry format")
    blob = (
        np.asarray([len(positions)], dtype="<u4").tobytes()
        + positions.astype("<i2").tobytes()
        + mesh.faces.astype("<u2").tobytes()
    )
    return base64.b64encode(gzip.compress(blob, mtime=0)).decode("ascii")


def front_tensioner(side, meshes):
    """Position stock meshes from the upstream Mercury 235 STEP datums.

    Local origin is the center of the side extrusion at its front top edge.
    STEP reference origins are (±195, -205, 440) mm. The HyperCube frame uses
    (±230, -220, -19.85) mm for the corresponding corners.
    """
    sign = -1 if side == "Left" else 1
    stock = REPO / "stl" / "zerog_m1_1"
    parts = []

    def add(name, mesh, kind, material, explode):
        key = side + name
        meshes[key] = pack(mesh)
        parts.append({"mesh": key, "part": kind, "material": material, "explode": explode})

    tower = trimesh.load_mesh(stock / f"a_front_tower_{side.lower()}.stl")
    tower.apply_transform([
        [0, 0, -sign, -10 * sign],
        [0, 1, 0, 25.5],
        [sign, 0, 0, 1],
        [0, 0, 0, 1],
    ])
    add("Tower", tower, "tower", "duct", [0, 0, 0])
    plate_index = 1 if side == "Left" else 2
    plate = trimesh.load_mesh(stock / f"front_tension_plate_t-nut_{plate_index}.stl")
    plate.apply_transform([
        [-1, 0, 0, 122.5],
        [0, 0, -1, 0],
        [0, -1, 0, 100.225],
        [0, 0, 0, 1],
    ])
    add("Plate", plate, "plate", "shroud", [0, -31, 0])

    # The left bearing stack serves the lower belt, the right the upper belt.
    # Purchased hardware is drawn from nominal profiles at the STEP locations.
    y_idler = 38
    shift = 0 if side == "Left" else 10
    for index, z in enumerate([20.4 + shift, 25.4 + shift]):
        bearing = union([
            zcyl(0, y_idler, z, z + 4, 13, 48),
            zcyl(0, y_idler, z if index else z + 3.2, z + .8 if index else z + 4, 15, 48),
        ]) - zcyl(0, y_idler, z - 1, z + 5, 5, 32)
        add(f"Bearing{index}", to_trimesh(bearing), "idler", "metal", [30 * sign, 7, 9 + 9 * index])
    for index, z in enumerate([19.4 + shift, 24.4 + shift, 29.4 + shift]):
        shim = zcyl(0, y_idler, z, z + 1, 10, 32) - zcyl(0, y_idler, z - 1, z + 2, 5, 24)
        add(f"Shim{index}", to_trimesh(shim), "idler", "bright", [30 * sign, 7, 5 + 9 * index])
    pin = zcyl(0, y_idler, 16.6, 46.6, 5, 32)
    add("Pin", to_trimesh(pin), "idler", "bright", [30 * sign, 7, 43])

    adjuster = ycyl(0, 5, -7, -4, 5.5, 32) + ycyl(0, 5, -4, 12, 3, 32)
    add("Adjuster", to_trimesh(adjuster), "screw", "bright", [0, -48, 0])
    insert = ycyl(0, 5, 6.5, 10.5, 5, 32) - ycyl(0, 5, 5.5, 11.5, 3, 24)
    add("Insert", to_trimesh(insert), "screw", "probe", [0, -11, 0])
    plate_screws = union([
        ycyl(0, z, -9, -4, 8.5, 32) + ycyl(0, z, -4, 4, 5, 24)
        for z in (-44.8, -29.8)
    ])
    add("PlateScrews", to_trimesh(plate_screws), "screw", "metal", [0, -44, 0])
    return {"origin": [230 * sign, -220, -19.85], "parts": parts}


def build(destination):
    params = ToolheadParams()
    hardware = build_toolhead_hardware(params)
    meshes = {}

    for name, stem in CUSTOM.items():
        mesh = trimesh.load_mesh(REPO / "stl" / "toolhead" / f"{stem}_installed.stl")
        if name.startswith("Stop"):
            mesh.apply_translation([-230 if name == "StopL" else 230, 0, -19.85])
        meshes[name] = pack(mesh)

    fan_y = params.FAN4010_Y_FRONT
    fan_z = params.FAN4010_Z_CTR
    fan_bore = ycyl(0, fan_z, fan_y - 11, fan_y + 1, 36, 64)
    hardware["Fan_4010"] -= fan_bore
    hardware["FanRotor"] = ycyl(0, fan_z, fan_y - 9, fan_y - 1, 14, 48) + box(
        -19, 19, fan_y - 2, fan_y - 1, fan_z - 1.3, fan_z + 1.3
    )
    outer = params.FLANGE_X1 + 15
    hardware["Blower_5015"] -= xcyl(params.BLOWER_Y_CTR, params.BLOWER_Z_CTR, outer - 2, outer + 1, 34, 64)
    for name in (
        "E3D_V6_hotend", "Fan_4010", "FanRotor", "Blower_5015", "M12_probe",
        "MGN12H_carriage", "SHCS_all_external", "SHCS_V6_recessed", "Nuts_P2_4010",
        "SHCS_BeltClamp_recessed", "Nuts_P1_V6",
    ):
        meshes[name] = pack(to_trimesh(hardware[name]))
    for name, solid in load_real_stock_xjoints().items():
        meshes[name] = pack(to_trimesh(solid))

    tensioners = {side: front_tensioner(side, meshes) for side in ("Left", "Right")}
    report = json.loads((REPO / "sim" / "report.json").read_text())["gantry_simulation"]
    travel = {key: report[key] for key in ("x_range_mm", "bed_and_probe_reach")}
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "assembly.json").write_text(
        json.dumps({
            "meshes": meshes,
            "tensioners": tensioners,
            "travel": travel,
            "revision": os.getenv("GITHUB_SHA", ""),
        }, separators=(",", ":")),
        encoding="utf-8",
    )
    for filename in ("index.html", "viewer.css"):
        shutil.copyfile(VIEWER / filename, destination / filename)
    shutil.copyfile(VIEWER / "node_modules" / "three" / "LICENSE", destination / "three-LICENSE.txt")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
