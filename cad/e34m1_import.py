"""Import the E34M1 toolhead parts (EVA 3 for Mercury One.1, by Jonathan Harper, CC BY-NC-SA 4.0).

Copies E34M1's published print-ready STLs unchanged into stl/toolhead/e34m1/print/ and places them in this
repo's installed toolhead frame (stl/toolhead/e34m1/installed/) with the transforms in
stl/toolhead/e34m1/placement.json.

How the transforms were found (once): each E34M1 STEP file has its own origin, so every part was ICP-
registered against the E34M1 "Master V2 v33.step" assembly. Its MGN12H block sits at X 9.43, Y 46.13 with its
top at Z -42.38, which maps onto this repo's carriage (X 0, Y 0, top Z 33.0). The current Dual Horns are newer
than that assembly: they are placed by their top face and butted against the Rear Inlet's front face. The
print STLs were then registered onto the placed STEP meshes (median error 0.00-0.01 mm).

Egypt remix (Rev 19.1): the 15 insert holes of the Front (14) and Dual Horns (1) are re-cut from Ø4.7
(Voron M3x5x4) to Ø3.95 for the locally sold M3 x 4.25 OD x 4 inserts (Flux 25583): each hole is filled and
re-bored, nothing else changes. The Dual Horns are placed 1.50 mm higher than in Rev 19, where their 4 core
screw holes and their M3x6 insert line up with the Front's inserts and the Rear Inlet's holes.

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
# insert holes in the print STLs' own frame: (axis, u, v, mouth, inner end); u, v = the other two axes in order
INSERT_D = 3.95          # for M3 x 4.25 OD x 4 inserts (Flux 25583)
INSERT_HOLES = {
    "front_basic.stl": [("x", 4.2, -102.2, -12.57, -8.47), ("x", 7.5, -109.8, -12.57, -8.47), ("x", 7.5, -109.8, 31.43, 27.33),
                        ("x", 24.2, -102.2, -12.57, -8.47), ("x", 30.7, -109.8, -12.57, -8.47),
                        ("x", 30.7, -109.8, 31.43, 27.33),
                        ("y", -4.6, -91.1, 52.18, 48.08), ("y", -0.6, -109.1, 52.18, 48.08), ("y", 19.4, -109.1, 52.18, 48.08),
                        ("y", 23.4, -91.1, 52.18, 48.08),
                        ("z", -8.6, 2.2, -116.58, -112.58), ("z", -8.6, 45.2, -116.58, -112.58),
                        ("z", 27.4, 2.2, -116.58, -112.58), ("z", 27.4, 45.2, -116.58, -112.58)],
    "stock_bottom.stl": [("z", 80.0, -29.1, -99.05, -94.95)],
}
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


def _cyl(ax, u, v, a, b, d):
    import manifold3d as m3
    a, b = sorted([a, b])
    c = m3.Manifold.cylinder(b - a, d / 2.0, d / 2.0, 64)
    if ax == "x":
        return c.rotate([0, 90, 0]).translate([a, u, v])
    if ax == "y":
        return c.rotate([-90, 0, 0]).translate([u, a, v])
    return c.translate([u, v, a])


def _centre(mesh, ax, u, v, z):
    """Exact hole centre from a section at depth z (the table holds 0.1 mm values)."""
    i = "xyz".index(ax)
    n = np.zeros(3); n[i] = 1.0
    o = [k for k in range(3) if k != i]
    for e in mesh.section(plane_origin=n * z, plane_normal=n).discrete:
        p = e[:, o]
        A = np.c_[2 * p, np.ones(len(p))]
        c, *_ = np.linalg.lstsq(A, (p ** 2).sum(1), rcond=None)
        r = np.sqrt(c[2] + c[0] ** 2 + c[1] ** 2)
        if 1.8 <= r <= 2.5 and abs(c[0] - u) < 0.3 and abs(c[1] - v) < 0.3:
            return float(c[0]), float(c[1])
    raise RuntimeError(f"insert hole not found: {ax} {u} {v}")


def remix_inserts(path, holes):
    """Fill each insert hole (Ø4.9 over its depth, from 0.05 under the mouth) and re-bore it at INSERT_D."""
    import manifold3d as m3
    mesh = trimesh.load(path)
    M = m3.Manifold(m3.Mesh(vert_properties=np.asarray(mesh.vertices, np.float32),
                            tri_verts=np.asarray(mesh.faces, np.uint32)))
    fill, cut = [], []
    for ax, u, v, mouth, inner in holes:
        s = 1.0 if inner > mouth else -1.0
        u, v = _centre(mesh, ax, u, v, (mouth + inner) / 2.0)
        fill.append(_cyl(ax, u, v, mouth + s * 0.05, inner, 4.9))
        cut.append(_cyl(ax, u, v, mouth - s * 1.0, inner, INSERT_D))
    M = (M + m3.Manifold.batch_boolean(fill, m3.OpType.Add)) - m3.Manifold.batch_boolean(cut, m3.OpType.Add)
    mm = M.to_mesh()
    out = trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))
    assert out.is_watertight and len(out.split()) == 1, path
    out.export(path)
    return len(holes)


def main(src):
    place = json.load(open(os.path.join(OUT, "placement.json")))
    os.makedirs(os.path.join(OUT, "installed"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "print"), exist_ok=True)
    for name, (stl, keys) in PARTS.items():
        keep = name == "e34m1_belt_grabbers"     # the only E34M1 part the build prints; the rest are superseded
        dst = os.path.join(OUT, "print", "e34m1_" + os.path.basename(stl)) if keep else \
            os.path.join(ROOT, "stl", "legacy", "e34m1_toolhead", "e34m1_" + os.path.basename(stl))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy(os.path.join(src, stl), dst)
        if os.path.basename(stl) in INSERT_HOLES:
            print(f"  remixed {remix_inserts(dst, INSERT_HOLES[os.path.basename(stl)])} insert holes -> Ø{INSERT_D}")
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
