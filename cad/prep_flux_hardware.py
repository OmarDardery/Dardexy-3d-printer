"""Generate 1.0 mm M5 F695 idler shims + sleeve the 8 ZeroG M3 heat-set bores for Flux 4.25 mm OD inserts.

Outputs:
  1. stl/toolhead/m5_idler_shim_1mm.stl           — Single 5.2 mm ID x 8.0 mm OD x 1.00 mm M5 shim
  2. stl/toolhead/m5_idler_shims_x32.stl          — 8 x 4 spaced grid (32 shims: 28 used + 4 spares)
  3. stl/zerog_m1_1/XJoint_left_bottom_flux425.stl
  4. stl/zerog_m1_1/XJoint_right_bottom_flux425.stl
  5. stl/zerog_m1_1/a_front_tower_left_flux425.stl
  6. stl/zerog_m1_1/a_front_tower_right_flux425.stl
  7. docs/img/flux425_bores_and_shims_proof.png   — Section verification proof sheet
"""
import json
import os
import numpy as np
import manifold3d as m3
import trimesh
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLHEAD_DIR = os.path.join(ROOT, "stl", "toolhead")
ZEROG_DIR = os.path.join(ROOT, "stl", "zerog_m1_1")
IMG_DIR = os.path.join(ROOT, "docs", "img")
SEG = 96


def to_trimesh(M: m3.Manifold) -> trimesh.Trimesh:
    mm = M.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts), process=False)


def load_manifold(path: str) -> m3.Manifold:
    tm = trimesh.load(path)
    tm.merge_vertices()
    assert tm.is_watertight, f"Input STL not watertight: {path}"
    return m3.Manifold(m3.Mesh(
        vert_properties=np.asarray(tm.vertices, dtype=np.float32),
        tri_verts=np.asarray(tm.faces, dtype=np.uint32),
    ))


def build_m5_shims():
    """Build exact 5.2 mm ID x 8.0 mm OD x 1.00 mm H shim + 8x4 (32x) spaced grid."""
    r_id = 5.20 / 2.0
    r_od = 8.00 / 2.0
    h = 1.00
    single = m3.Manifold.cylinder(h, r_od, r_od, SEG) - m3.Manifold.cylinder(h + 1.0, r_id, r_id, SEG).translate([0, 0, -0.5])

    pitch = 12.0  # 4.0 mm clear gap between 8.0 mm OD shims
    nx, ny = 8, 4
    grid_parts = []
    for ix in range(nx):
        for iy in range(ny):
            grid_parts.append(single.translate([ix * pitch, iy * pitch, 0.0]))
    grid = m3.Manifold.batch_boolean(grid_parts, m3.OpType.Add)
    # Center grid XY at origin, Z=0 on bed
    tm_g = to_trimesh(grid)
    cx, cy = 0.5 * (tm_g.bounds[0][0] + tm_g.bounds[1][0]), 0.5 * (tm_g.bounds[0][1] + tm_g.bounds[1][1])
    grid = grid.translate([-cx, -cy, -tm_g.bounds[0][2]])

    p_single = os.path.join(TOOLHEAD_DIR, "m5_idler_shim_1mm.stl")
    p_grid = os.path.join(TOOLHEAD_DIR, "m5_idler_shims_x32.stl")
    ts = to_trimesh(single)
    tg = to_trimesh(grid)
    ts.export(p_single)
    tg.export(p_grid)

    # Verify both
    assert ts.is_watertight and tg.is_watertight
    assert np.allclose(ts.extents, [8.0, 8.0, 1.0], atol=0.02), f"Bad shim extents: {ts.extents}"
    shells = tg.split(only_watertight=True)
    assert len(shells) == 32, f"Expected 32 shim shells, got {len(shells)}"
    # Verify ID at Z=0.5
    sec = ts.section(plane_origin=[0, 0, 0.5], plane_normal=[0, 0, 1])
    p2, _ = sec.to_2D()
    poly = p2.polygons_full[0]
    inner_pts = np.asarray(poly.interiors[0].coords)
    outer_pts = np.asarray(poly.exterior.coords)
    id_meas = 2.0 * np.linalg.norm(inner_pts - inner_pts.mean(0), axis=1).mean()
    od_meas = 2.0 * np.linalg.norm(outer_pts - outer_pts.mean(0), axis=1).mean()
    assert abs(id_meas - 5.20) < 0.02 and abs(od_meas - 8.00) < 0.02
    print(f"Shims OK: ID={id_meas:.3f} mm, OD={od_meas:.3f} mm, H={ts.extents[2]:.3f} mm | "
          f"32x grid ext={tg.extents.round(2).tolist()} | vol_single={ts.volume:.2f} mm3 | 32 watertight shells")
    return {"id_mm": round(float(id_meas), 3), "od_mm": round(float(od_meas), 3),
            "height_mm": round(float(ts.extents[2]), 3), "grid_extents_mm": tg.extents.round(2).tolist(),
            "grid_shells": len(shells)}


def _measure_hole_3d(hole, to3d):
    from shapely.geometry import Polygon
    poly = Polygon(hole)
    c2 = np.array([poly.centroid.x, poly.centroid.y, 0.0, 1.0])
    c3 = (to3d @ c2)[:3]
    d_eq = 2.0 * np.sqrt(poly.area / np.pi)
    return c3, float(d_eq)


def sleeve_xjoint_bottom(in_name: str, out_name: str, bore_centers_xy, z0: float):
    """Sleeve 3 vertical Z-axis M3 heat-set bores from 4.70 mm down to 3.80 mm ID."""
    in_path = os.path.join(ZEROG_DIR, in_name)
    out_path = os.path.join(ZEROG_DIR, out_name)
    orig_tm = trimesh.load(in_path)
    base = load_manifold(in_path)

    r_outer = 5.60 / 2.0   # Strictly inside >=5.55 mm surrounding wall
    r_id = 3.80 / 2.0      # Target 3.80 mm ID for Flux 4.25 mm OD inserts (SKU 25583)
    r_lead = 4.30 / 2.0    # 0.30 mm entry lead-in chamfer so 4.25 mm insert self-centers
    r_m3 = 3.40 / 2.0      # Matches existing 3.40 mm M3 clearance throat

    sleeves = []
    cuts = []
    for cx, cy in bore_centers_xy:
        # Solid sleeve strictly flush with bottom face (z0) up to top of 45-deg cone (z0 + 5.20)
        sleeves.append(m3.Manifold.cylinder(5.20, r_outer, r_outer, SEG).translate([cx, cy, z0]))
        # Inner bore: entry lead-in chamfer (z0-0.2 .. z0+0.30), 3.80 mm bore (z0+0.30 .. z0+4.95),
        # 45-deg taper to 3.40 mm throat (z0+4.95 .. z0+5.20), plus clean M3 throat pass-through
        c_lead = m3.Manifold.cylinder(0.50, r_lead + 0.20, r_id, SEG).translate([cx, cy, z0 - 0.20])
        c_main = m3.Manifold.cylinder(4.70, r_id, r_id, SEG).translate([cx, cy, z0 + 0.28])
        c_taper = m3.Manifold.cylinder(0.28, r_id, r_m3, SEG).translate([cx, cy, z0 + 4.94])
        c_throat = m3.Manifold.cylinder(5.70, r_m3, r_m3, SEG).translate([cx, cy, z0 - 0.40])
        cuts.extend([c_lead, c_main, c_taper, c_throat])

    res = (base + m3.Manifold.batch_boolean(sleeves, m3.OpType.Add)) - m3.Manifold.batch_boolean(cuts, m3.OpType.Add)
    tm = to_trimesh(res)
    tm.export(out_path)

    # Independent geometric & manifold audit
    chk = trimesh.load(out_path)
    chk.merge_vertices()
    assert chk.is_watertight and chk.is_volume, f"Non-watertight output: {out_name}"
    assert np.allclose(chk.bounds, orig_tm.bounds, atol=0.01), f"Bounds shifted on {out_name}: {chk.bounds} vs {orig_tm.bounds}"
    non_manifold_edges = int(np.sum(np.bincount(chk.edges_unique_inverse) != 2))
    assert non_manifold_edges == 0, f"Non-manifold edges on {out_name}: {non_manifold_edges}"

    # Verify exact 3.80 mm ID across all 3 bores at multiple Z depths + untouched 3.40 mm throat
    bore_checks = []
    for cx, cy in bore_centers_xy:
        ds_hs = []
        for dz in [0.6, 1.5, 2.5, 3.5, 4.5]:
            sec = chk.section(plane_origin=[0, 0, z0 + dz], plane_normal=[0, 0, 1])
            p2, to3d = sec.to_2D()
            for poly in p2.polygons_full:
                for hole in poly.interiors:
                    c3, d_eq = _measure_hole_3d(hole, to3d)
                    if np.hypot(c3[0] - cx, c3[1] - cy) < 0.4:
                        ds_hs.append(d_eq)
        assert len(ds_hs) == 5 and all(abs(d - 3.80) < 0.03 for d in ds_hs), f"Bad bore ID on {out_name} ({cx},{cy}): {ds_hs}"
        # Check untouched M3 clearance throat above heat-set bore (z0 + 5.6)
        sec_t = chk.section(plane_origin=[0, 0, z0 + 5.6], plane_normal=[0, 0, 1])
        p2t, to3dt = sec_t.to_2D()
        d_throat = None
        for poly in p2t.polygons_full:
            for hole in poly.interiors:
                c3, d_eq = _measure_hole_3d(hole, to3dt)
                if np.hypot(c3[0] - cx, c3[1] - cy) < 0.4:
                    d_throat = d_eq
        assert d_throat is not None and 3.35 <= d_throat <= 3.45, f"Bad throat on {out_name}: {d_throat}"
        bore_checks.append({"xy": [round(cx, 2), round(cy, 2)],
                            "heatset_id_mm": round(float(np.mean(ds_hs)), 3),
                            "throat_id_mm": round(float(d_throat), 3)})

    print(f"OK {out_name:36s} | wt={chk.is_watertight} | non_manif=0 | vol={chk.volume/1000:.2f} cm3 | bores={bore_checks}")
    return {"file": out_name, "watertight": True, "non_manifold_edges": 0,
            "volume_cm3": round(float(chk.volume / 1000.0), 2), "bores": bore_checks}


def sleeve_front_tower(in_name: str, out_name: str, cx: float, cz: float, y0: float = -19.50):
    """Sleeve 1 horizontal Y-axis M3 heat-set bore from 4.70 mm down to 3.80 mm ID."""
    in_path = os.path.join(ZEROG_DIR, in_name)
    out_path = os.path.join(ZEROG_DIR, out_name)
    orig_tm = trimesh.load(in_path)
    base = load_manifold(in_path)

    r_outer = 5.80 / 2.0   # Covers 5.50 mm entry chamfer while staying strictly inside 20 mm wall
    r_id = 3.80 / 2.0      # Target 3.80 mm ID for Flux 4.25 mm OD inserts
    r_lead = 4.30 / 2.0    # 0.35 mm entry lead-in chamfer
    r_m3 = 3.30 / 2.0      # Matches existing 3.30 mm M3 tensioner screw throat

    def y_cyl(y_start, length, r1, r2):
        # cylinder along +Z rotated -90 around X maps +Z -> +Y!
        return m3.Manifold.cylinder(length, r1, r2, SEG).rotate([-90, 0, 0]).translate([cx, y_start, cz])

    sleeve = y_cyl(y0, 5.20, r_outer, r_outer)  # Y = -19.50 .. -14.30
    c_lead = y_cyl(y0 - 0.20, 0.55, r_lead + 0.20, r_id)
    c_main = y_cyl(y0 + 0.32, 4.95, r_id, r_id)
    c_throat = y_cyl(y0 - 0.40, 5.70, r_m3, r_m3)

    res = (base + sleeve) - m3.Manifold.batch_boolean([c_lead, c_main, c_throat], m3.OpType.Add)
    tm = to_trimesh(res)
    tm.export(out_path)

    chk = trimesh.load(out_path)
    chk.merge_vertices()
    assert chk.is_watertight and chk.is_volume, f"Non-watertight output: {out_name}"
    assert np.allclose(chk.bounds, orig_tm.bounds, atol=0.01), f"Bounds shifted on {out_name}"
    non_manifold_edges = int(np.sum(np.bincount(chk.edges_unique_inverse) != 2))
    assert non_manifold_edges == 0, f"Non-manifold edges on {out_name}: {non_manifold_edges}"

    ds_hs = []
    for dy in [0.6, 1.5, 2.5, 3.5, 4.5]:
        sec = chk.section(plane_origin=[0, y0 + dy, 0], plane_normal=[0, 1, 0])
        p2, to3d = sec.to_2D()
        for poly in p2.polygons_full:
            for hole in poly.interiors:
                c3, d_eq = _measure_hole_3d(hole, to3d)
                if np.hypot(c3[0] - cx, c3[2] - cz) < 0.4:
                    ds_hs.append(d_eq)
    assert len(ds_hs) == 5 and all(abs(d - 3.80) < 0.03 for d in ds_hs), f"Bad front tower ID on {out_name}: {ds_hs}"

    # Verify untouched M3 clearance throat at Y = -13.5
    sec_t = chk.section(plane_origin=[0, -13.5, 0], plane_normal=[0, 1, 0])
    p2t, to3dt = sec_t.to_2D()
    d_throat = None
    for poly in p2t.polygons_full:
        for hole in poly.interiors:
            c3, d_eq = _measure_hole_3d(hole, to3dt)
            if np.hypot(c3[0] - cx, c3[2] - cz) < 0.4:
                d_throat = d_eq
    assert d_throat is not None and 3.25 <= d_throat <= 3.35, f"Bad front tower throat: {d_throat}"

    bore_info = {"xz": [round(cx, 2), round(cz, 2)],
                 "heatset_id_mm": round(float(np.mean(ds_hs)), 3),
                 "throat_id_mm": round(float(d_throat), 3)}
    print(f"OK {out_name:36s} | wt={chk.is_watertight} | non_manif=0 | vol={chk.volume/1000:.2f} cm3 | bore={bore_info}")
    return {"file": out_name, "watertight": True, "non_manifold_edges": 0,
            "volume_cm3": round(float(chk.volume / 1000.0), 2), "bores": [bore_info]}


def render_proof_sheet():
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15.5, 5.2), facecolor="white")

    # Panel 1: XJoint_left_bottom section at Z = 15.0 (before vs after)
    t_old = trimesh.load(os.path.join(ZEROG_DIR, "XJoint_left_bottom.stl"))
    t_new = trimesh.load(os.path.join(ZEROG_DIR, "XJoint_left_bottom_flux425.stl"))
    for tm, col, ls, lbl in [(t_old, "#dc2626", "--", "Stock ZeroG (4.70 mm Voron bore)"),
                             (t_new, "#059669", "-", "Flux 425 Sleeved (3.80 mm ID)")]:
        s = tm.section(plane_origin=[0, 0, 15.0], plane_normal=[0, 0, 1])
        first = True
        for ent in s.entities:
            pts = s.vertices[ent.points]
            ax1.plot(pts[:, 0], pts[:, 1], color=col, ls=ls, lw=1.8, label=lbl if first else None)
            first = False
    ax1.set_aspect("equal"); ax1.grid(True, alpha=0.3); ax1.legend(loc="lower left", fontsize=8)
    ax1.set_title("XJoint_left_bottom (Z=15.0 mm)\n3 Bores Sleeved: 4.70 mm → 3.80 mm ID", fontsize=10, fontweight="bold")
    ax1.set_xlabel("X (mm)"); ax1.set_ylabel("Y (mm)")

    # Panel 2: a_front_tower_left XZ section through Y = -17.0 (before vs after)
    f_old = trimesh.load(os.path.join(ZEROG_DIR, "a_front_tower_left.stl"))
    f_new = trimesh.load(os.path.join(ZEROG_DIR, "a_front_tower_left_flux425.stl"))
    for tm, col, ls, lbl in [(f_old, "#dc2626", "--", "Stock ZeroG (4.70 mm bore)"),
                             (f_new, "#059669", "-", "Flux 425 Sleeved (3.80 mm ID)")]:
        s = tm.section(plane_origin=[0, -17.0, 0], plane_normal=[0, 1, 0])
        first = True
        for ent in s.entities:
            pts = s.vertices[ent.points]
            ax2.plot(pts[:, 0], pts[:, 2], color=col, ls=ls, lw=1.8, label=lbl if first else None)
            first = False
    ax2.set_aspect("equal"); ax2.set_xlim(-14, 4); ax2.set_ylim(-21, 1); ax2.grid(True, alpha=0.3)
    ax2.legend(loc="lower left", fontsize=8)
    ax2.set_title("a_front_tower_left (Y=-17.0 mm)\nTension Bore Sleeved: 4.70 mm → 3.80 mm ID", fontsize=10, fontweight="bold")
    ax2.set_xlabel("X (mm)"); ax2.set_ylabel("Z (mm)")

    # Panel 3: M5 1.00 mm shim cross-section + F695ZZ inner race comparison
    ts = trimesh.load(os.path.join(TOOLHEAD_DIR, "m5_idler_shim_1mm.stl"))
    s = ts.section(plane_origin=[0, 0, 0.5], plane_normal=[0, 0, 1])
    for ent in s.entities:
        pts = s.vertices[ent.points]
        ax3.plot(pts[:, 0], pts[:, 1], color="#2563eb", lw=2.2)
    ang = np.linspace(0, 2 * np.pi, 128)
    ax3.plot(2.5 * np.cos(ang), 2.5 * np.sin(ang), color="#64748b", ls=":", lw=1.5, label="5.0 mm Dowel Pin")
    ax3.plot(4.1 * np.cos(ang), 4.1 * np.sin(ang), color="#059669", ls="--", lw=1.5, label="F695ZZ Inner Race (Ø8.2)")
    ax3.plot(6.5 * np.cos(ang), 6.5 * np.sin(ang), color="#dc2626", ls="-.", lw=1.3, label="F695ZZ Outer Race (Ø13.0)")
    ax3.set_aspect("equal"); ax3.set_xlim(-7.5, 7.5); ax3.set_ylim(-7.5, 7.5); ax3.grid(True, alpha=0.3)
    ax3.legend(loc="lower right", fontsize=7.8)
    ax3.set_title("M5 1.00 mm Printed Shim (5.2 ID × 8.0 OD)\nContacts Inner Race Only; Clears Shield", fontsize=10, fontweight="bold")
    ax3.set_xlabel("X (mm)"); ax3.set_ylabel("Y (mm)")

    plt.tight_layout()
    out_png = os.path.join(IMG_DIR, "flux425_bores_and_shims_proof.png")
    plt.savefig(out_png, dpi=150)
    plt.close(fig)
    print(f"Rendered proof sheet: {out_png}")


def main():
    os.makedirs(IMG_DIR, exist_ok=True)
    shim_info = build_m5_shims()
    results = [
        sleeve_xjoint_bottom("XJoint_left_bottom.stl", "XJoint_left_bottom_flux425.stl",
                             [(0.004, -30.541), (0.004, 5.349), (17.998, -9.546)], z0=13.0),
        sleeve_xjoint_bottom("XJoint_right_bottom.stl", "XJoint_right_bottom_flux425.stl",
                             [(35.017, 39.778), (53.021, 18.796), (53.021, 54.679)], z0=0.0),
        sleeve_front_tower("a_front_tower_left.stl", "a_front_tower_left_flux425.stl",
                           cx=-3.996, cz=-10.000, y0=-19.50),
        sleeve_front_tower("a_front_tower_right.stl", "a_front_tower_right_flux425.stl",
                           cx=4.000, cz=-10.000, y0=-19.50),
    ]
    render_proof_sheet()
    report = {"m5_idler_shims": shim_info, "flux425_sleeved_parts": results}
    with open(os.path.join(ROOT, "sim", "flux425_prep_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print("\nALL FLUX 4.25 mm SLEEVED PARTS + M5 SHIMS VERIFIED OK!")


if __name__ == "__main__":
    main()
