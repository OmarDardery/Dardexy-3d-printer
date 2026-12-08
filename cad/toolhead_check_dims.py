"""Builder's check drawing (Rev 20.5): front view (XZ section at the nozzle line) of the hotend, the E34M1 Dual
Horns and the M12 probe, with the 2 dimensions to measure on the assembled toolhead.
Writes docs/img/toolhead_check_dims.png."""
import os, sys, json, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "cad"))
from mercury_toolhead import ToolheadParams

P = ToolheadParams()
c = json.load(open(os.path.join(ROOT, "sim", "report.json")))["toolhead_check"]["clearances"]
horns = trimesh.load(os.path.join(ROOT, "stl", "toolhead", "e34m1", "installed", "e34m1_dual_horns.stl"))
tip, ny = P.NOZZLE_TIP_Z, P.NOZZLE_Y
z_bb, x_b = tip + 5.0, 5.75                                   # Volcano block bottom, half-width (11.5 mm front view)
p_tip = P.probe_tip_z

fig, ax = plt.subplots(figsize=(9, 6.4), facecolor="white")
for y, col, lab in ((ny, "#64748b", f"Dual Horns (section Y = {ny})"),):
    sec = horns.section(plane_origin=[0, y, 0], plane_normal=[0, 1, 0])
    for k, e in enumerate(sec.entities):
        p = sec.vertices[e.points]
        ax.plot(p[:, 0], p[:, 2], color=col, lw=2.0, label=lab if k == 0 else None)
ax.add_patch(plt.Rectangle((-x_b, z_bb), 2 * x_b, 20, fc="#94a3b8", ec="#334155", lw=1.5, label="Volcano block (front-facing, 11.5 mm wide)"))
ax.plot([-2.5, 2.5, 0, -2.5], [z_bb, z_bb, tip, z_bb], color="#334155", lw=1.5)
ax.add_patch(plt.Rectangle((P.PROBE_X - 6, p_tip), 12, 30, fc="#cffafe", ec="#0891b2", lw=1.5,
                           label=f"M12 probe (in front, Y = {P.PROBE_Y})"))
ax.axhline(tip, color="#dc2626", ls=":", lw=1)
hz = tip + c["nozzle_tip_below_dual_horns_mm"]
ax.annotate("", xy=(14, tip), xytext=(14, hz), arrowprops=dict(arrowstyle="<->", color="#1d4ed8", lw=1.6))
ax.text(15.5, tip - 3.5, f"A  nozzle tip below the horns: {c['nozzle_tip_below_dual_horns_mm']:.2f} mm\n"
        "    (≥ 0.5; if less, the heatsink is not fully up in its pocket)", color="#1d4ed8", fontsize=9)
ax.annotate("", xy=(P.PROBE_X + 8, tip), xytext=(P.PROBE_X + 8, p_tip), arrowprops=dict(arrowstyle="<->", color="#047857", lw=1.6))
ax.text(P.PROBE_X - 12, tip - 6.5, f"B  probe tip above the nozzle tip: {c['probe_tip_above_nozzle_mm']:.1f} mm\n"
        "    (set 1.5-2.0 with a feeler gauge, then tighten the radial clamp screw)", color="#047857", fontsize=9)
ax.set_aspect("equal"); ax.set_xlim(-50, 45); ax.set_ylim(-42, 2); ax.grid(True, alpha=0.25)
ax.set_xlabel("X (mm)"); ax.set_ylabel("Z (mm, toolhead frame)")
ax.set_title("Toolhead check (Rev 20.5): front view at the nozzle line\nMeasure A and B on the assembled toolhead, cold",
             fontsize=11, fontweight="bold")
ax.legend(loc="upper left", fontsize=8)
out = os.path.join(ROOT, "docs", "img", "toolhead_check_dims.png")
fig.savefig(out, dpi=140, bbox_inches="tight"); print(out)
