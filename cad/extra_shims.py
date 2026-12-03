"""Generate 4 extra 1.0 mm M5 F695 idler shims (5.2 ID x 8.0 OD) -> 36 total with the 32-shim plate."""
import os
import manifold3d as m3
import numpy as np
import trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "stl", "toolhead", "m5_idler_shims_x4_extra.stl")

shim = m3.Manifold.cylinder(1.0, 4.0, 4.0, 96) - m3.Manifold.cylinder(2.0, 2.6, 2.6, 96).translate([0, 0, -0.5])
grid = m3.Manifold.batch_boolean([shim.translate([x, y, 0]) for x in (-6, 6) for y in (-6, 6)], m3.OpType.Add)
mm = grid.to_mesh()
tm = trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))
assert tm.is_watertight and len(tm.split()) == 4 and np.allclose(tm.extents, [20, 20, 1], atol=0.02)
tm.export(OUT)
print(OUT, tm.extents)
