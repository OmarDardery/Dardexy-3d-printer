"""Quick headless 4-view render of the hex-clamp toolhead (cad/toolhead_hex.py) -> docs/img/toolhead_hex.png."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import numpy as np
import trimesh
import toolhead_hex as H

ROOT = H.T.ROOT
OUT = os.path.join(ROOT, "docs", "img", "toolhead_hex.png")

parts = {k: H._tm(M) for k, M in H.build_all(write=False).items()}
hw = {k: H._tm(M) for k, M in H.hardware_hex().items()}
items = [
    (parts["hex_plate"], "#2c5e8a", 0.95, [0, 0, 0]),
    (parts["hex_clamp"], "#d95f02", 0.95, [0, -18, 0]),
    (parts["hex_cover"], "#1b9e77", 0.88, [0, -42, 0]),
    (parts["hex_duct"], "#7570b3", 0.92, [0, 0, -24]),
    (hw["heatsink"], "#9aa5b4", 0.85, [0, -28, 0]),
    (hw["volcano_block"], "#c9a227", 0.85, [0, -28, 0]),
    (hw["nozzle"], "#d9a441", 0.95, [0, -28, 0]),
    (hw["fan4010"], "#2b303a", 0.80, [0, -75, 0]),
    (hw["blower5015"], "#343b46", 0.85, [32, 0, 0]),
    (hw["probe_body"], "#6f7d8c", 0.85, [-24, -42, -22]),
]


def draw(ax, elev, azim, explode=False, title=""):
    all_pts = []
    for t, color, alpha, exp in items:
        m = t.copy()
        if explode:
            m.apply_translation(exp)
        if len(m.faces) > 6000:
            step = max(1, len(m.faces) // 6000)
            tris = m.vertices[m.faces[::step]]
        else:
            tris = m.vertices[m.faces]
        all_pts.append(tris.reshape(-1, 3))
        poly = Poly3DCollection(tris, facecolor=color, edgecolor="#111111", linewidths=0.08, alpha=alpha)
        ax.add_collection3d(poly)
    pts = np.vstack(all_pts)
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    ctr = (lo + hi) / 2.0
    r = (hi - lo).max() * 0.54
    ax.set_xlim(ctr[0] - r, ctr[0] + r)
    ax.set_ylim(ctr[1] - r, ctr[1] + r)
    ax.set_zlim(ctr[2] - r, ctr[2] + r)
    ax.set_box_aspect([1, 1, 1])
    ax.view_init(elev=elev, azim=azim)
    ax.set_axis_off()
    ax.set_title(title, fontsize=11, pad=6)


fig = plt.figure(figsize=(12, 10), facecolor="white")
specs = [
    (221, 20, -130, False, "Front-left: 4010 + flush M12 probe (-27/-1)"),
    (222, 22, -45, False, "Front-right: 5015 + Bambu-style U-duct"),
    (223, 18, -125, True, "Exploded: plate -> clamp -> cover/duct"),
    (224, -58, -90, False, "Underside: U-duct around Volcano + nozzle"),
]
for pos, el, az, exp, ttl in specs:
    ax = fig.add_subplot(pos, projection="3d")
    draw(ax, el, az, exp, ttl)
plt.tight_layout()
fig.savefig(OUT, dpi=150)
print("wrote", OUT)
