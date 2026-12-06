"""Builder's check drawing (Rev 17): front view (XZ section at the nozzle line, Y = -39) of the hotend and
duct, with the 2 dimensions to measure on the assembled toolhead. Writes docs/img/toolhead_check_dims.png."""
import os, json, trimesh, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rep = json.load(open(os.path.join(ROOT, "sim", "report.json")))
c = rep["toolhead_check"]["clearances"]
lip, gap_block = c["duct_lowest_point_above_nozzle_tip_mm"], c["duct_to_heater_block_min_gap_mm"]
SOCK = 1.5                                         # typical Volcano silicone sock wall
duct = trimesh.load(os.path.join(ROOT, "stl", "toolhead", "toolhead_body_installed.stl"))   # the U duct is in the body
Y0, Z_TIP, Z_BB, X_B = -39.0, -44.0, -39.0, 11.5   # nozzle line, Volcano tip, block bottom, block half-width

fig, ax = plt.subplots(figsize=(8.5, 6.2), facecolor="white")
sec = duct.section(plane_origin=[0, Y0, 0], plane_normal=[0, 1, 0])
for e in sec.entities:
    p = sec.vertices[e.points]
    if p[:, 2].max() < -20.0:
        ax.plot(p[:, 0], p[:, 2], color="#d97706", lw=2.2)
ax.add_patch(plt.Rectangle((-X_B, Z_BB), 2 * X_B, 20, fc="#94a3b8", ec="#334155", lw=1.5))
ax.add_patch(plt.Rectangle((-X_B - SOCK, Z_BB - SOCK), 2 * (X_B + SOCK), 20 + SOCK, fc="none", ec="#dc2626", ls="--", lw=1.3))
ax.plot([-2.5, 2.5, 0, -2.5], [Z_BB, Z_BB, Z_TIP, Z_BB], color="#334155", lw=1.5)
ax.axhline(Z_TIP, color="#64748b", ls=":", lw=1)
pts = np.vstack([sec.vertices[e.points] for e in sec.entities])[:, [0, 2]]          # (X, Z)
pts = pts[pts[:, 1] < -25.0]                                   # duct only (body above is not drawn in this view)
lowp = pts[np.argmin(pts[:, 1])]                               # duct lip (lowest point)
blk_pt = np.c_[np.sign(pts[:, 0]) * np.minimum(np.abs(pts[:, 0]), X_B), np.clip(pts[:, 1], Z_BB, Z_BB + 20)]
d_blk = np.linalg.norm(pts - blk_pt, axis=1)                   # duct point -> nearest point of the block
near, bx = pts[np.argmin(d_blk)], blk_pt[np.argmin(d_blk)]     # duct point nearest the block
ax.annotate("", xy=(lowp[0], Z_TIP), xytext=(lowp[0], lowp[1]), arrowprops=dict(arrowstyle="<->", color="#1d4ed8", lw=1.6))
ax.text(lowp[0] + 1.5, Z_TIP - 3.2, f"A  nozzle tip → duct lip: {lip:.2f} mm (≥ 1.5 OK)", color="#1d4ed8", fontsize=9.5)
v = near - bx; v = v / np.linalg.norm(v); sock_pt = bx + SOCK * v
ax.annotate("", xy=tuple(sock_pt), xytext=(near[0], near[1]), arrowprops=dict(arrowstyle="<->", color="#047857", lw=1.6))
ax.text(-29.0, -14.6, f"B  fitted sock → duct wall ≈ {gap_block - SOCK:.1f} mm\n    with a {SOCK} mm sock (block → duct {gap_block:.2f} mm)\n    ≥ 0.8 mm OK",
        color="#047857", fontsize=9.5, va="top", bbox=dict(fc="white", ec="none", alpha=0.85))
ax.set_aspect("equal"); ax.set_xlim(-30, 30); ax.set_ylim(-50, -14); ax.grid(True, alpha=0.25)
ax.set_xlabel("X (mm)"); ax.set_ylabel("Z (mm)")
ax.set_title("Toolhead check: front view at the nozzle line (Y = −39)\nMeasure A and B cold and again after a 15 min hot soak",
             fontsize=11, fontweight="bold")
ax.text(-29, -49, "grey: Volcano block · red dashed: silicone sock · orange: duct section · dotted: nozzle tip",
        fontsize=8, color="#475569")
out = os.path.join(ROOT, "docs", "img", "toolhead_check_dims.png")
fig.savefig(out, dpi=140, bbox_inches="tight"); print(out)
