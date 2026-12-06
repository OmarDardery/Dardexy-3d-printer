"""Import the E34M1 toolhead parts (EVA 3 for Mercury One.1, by Jonathan Harper, CC BY-NC-SA 4.0).

Copies E34M1's published print-ready STLs unchanged into stl/toolhead/e34m1/print/ and places them in this
repo's installed toolhead frame (stl/toolhead/e34m1/installed/) with the transforms in
stl/toolhead/e34m1/placement.json.

How the transforms were found (once): each E34M1 STEP file has its own origin, so every part was ICP-
registered against the E34M1 "Master V2 v33.step" assembly. Its MGN12H block sits at X 9.43, Y 46.13 with its
top at Z -42.38, which maps onto this repo's carriage (X 0, Y 0, top Z 33.0). The current Dual Horns are newer
than that assembly: they are placed by their top face and butted against the Rear Inlet's front face. The
print STLs were then registered onto the placed STEP meshes (median error 0.00-0.01 mm).

The 5015 blower model (from rear_inlet_single_5015.step, for the simulator only) needs cadquery-ocp.

Usage:
  git clone --depth 1 https://github.com/jon-harper/E34M1.git /path/E34M1
  python3 cad/e34m1_import.py /path/E34M1
"""
import json
import os
import shutil
import sys
import numpy as np
import trimesh

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "stl", "toolhead", "e34m1")

# installed name -> (print STL in the E34M1 repo, placement.json keys; one copy per key)
PARTS = {
    "e34m1_front": ("STL/front/front_basic.stl", ["front_basic"]),
    "e34m1_belt_grabbers": ("STL/front/belt_grabber.stl", ["belt_grabber_L", "belt_grabber_R"]),
    "e34m1_top": ("STL/top/top_no_endstop.stl", ["top_no_endstop"]),
    "e34m1_rear_inlet": ("STL/rear/rear_inlet_single_5015.stl", ["rear_inlet_single_5015"]),
    "e34m1_dual_horns": ("STL/bottom/stock_bottom.stl", ["stock_bottom"]),
}
# 5015 housing + impeller in rear_inlet_single_5015.step (solids of 2.4 .. 3.3 cm3), file -> installed frame
BLOWER_STEP = "CAD/rear/rear_inlet_single_5015.step"
BLOWER_TR = (9.4284 - 9.43, 62.7840 - 46.13, -98.8808 + 75.38)


def _blower(src):
    from OCP.STEPControl import STEPControl_Reader
    from OCP.TopExp import TopExp_Explorer
    from OCP.TopAbs import TopAbs_SOLID
    from OCP.BRepMesh import BRepMesh_IncrementalMesh
    from OCP.StlAPI import StlAPI_Writer
    import tempfile
    r = STEPControl_Reader()
    r.ReadFile(os.path.join(src, BLOWER_STEP))
    r.TransferRoots()
    e = TopExp_Explorer(r.OneShape(), TopAbs_SOLID)
    keep = []
    with tempfile.TemporaryDirectory() as td:
        while e.More():
            s = e.Current()
            e.Next()
            BRepMesh_IncrementalMesh(s, 0.05, False, 0.3, True)
            f = os.path.join(td, f"{len(keep)}_{id(s)}.stl")
            StlAPI_Writer().Write(s, f)
            m = trimesh.load(f)
            if 2.4 <= abs(m.volume) / 1000.0 <= 3.3:
                keep.append(m)
    m = trimesh.util.concatenate(keep)
    m.apply_translation(BLOWER_TR)
    return m


def main(src):
    place = json.load(open(os.path.join(OUT, "placement.json")))
    os.makedirs(os.path.join(OUT, "installed"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "print"), exist_ok=True)
    for name, (stl, keys) in PARTS.items():
        dst = os.path.join(OUT, "print", "e34m1_" + os.path.basename(stl))
        shutil.copy(os.path.join(src, stl), dst)
        copies = []
        for k in keys:
            m = trimesh.load(dst)
            m.apply_transform(np.array(place[k]))
            copies.append(m)
        mesh = trimesh.util.concatenate(copies)
        mesh.export(os.path.join(OUT, "installed", name + ".stl"))
        lo, hi = mesh.bounds
        print(f"{name:22s} x{len(keys)}  vol {mesh.volume / 1000:6.2f} cm3  watertight {mesh.is_watertight}  "
              f"X {lo[0]:7.2f}..{hi[0]:7.2f}  Y {lo[1]:7.2f}..{hi[1]:7.2f}  Z {lo[2]:7.2f}..{hi[2]:7.2f}")
    shutil.copy(os.path.join(src, "LICENSE"), os.path.join(OUT, "LICENSE"))
    try:
        b = _blower(src)
        b.export(os.path.join(OUT, "installed", "ref_5015_blower.stl"))
        print("ref_5015_blower       ", np.round(b.bounds, 2).tolist())
    except ImportError:
        print("cadquery-ocp not installed: kept the existing ref_5015_blower.stl")


if __name__ == "__main__":
    main(sys.argv[1])
