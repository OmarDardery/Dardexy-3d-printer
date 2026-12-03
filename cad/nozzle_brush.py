"""Bed-mounted nozzle brush for the HyperCube 300 V2 + Mercury One.1 (left of the bed, wipes along Y).

Why the left side: nozzle X reach is bed X -16 .. +310.5 and Y has only 2.1 mm spare, so the only
free strip is bed X -15 .. -1. The brush sits there; Klipper's CLEAN_NOZZLE scrubs along Y.

Two parts, 3-axis adjustable:
  nozzle_brush_base   : 4 mm plate bolted to the outer face of a bed-frame 2020 (2x M3x8 + T-nut,
                        25 mm vertical slots) with a 5 mm shelf on top carrying 4 slots (2 per side).
  nozzle_brush_holder : channel for the cut-off head of a mini brass brush (<= 12 mm wide), clamped by
                        2x M3x12 + captive nuts. Cross-shaped foot (4 holes) lets the channel run
                        parallel OR perpendicular to the plate, so the base fits a side or front/rear
                        bed-frame extrusion. Foot -> shelf: 2x M3x16 + washer + nut.

Range: shelf top sits 8 .. 31 mm above the extrusion top; brush tips ~20 mm above shelf top
(4 foot + ~6 head + ~10 bristles) -> tips ~28 .. 51 mm above the bed-frame extrusion top.
"""
import os
import manifold3d as m3
import numpy as np
import trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "stl", "toolhead")
SEG = 64
HOLE = 3.4


def box(x0, x1, y0, y1, z0, z1):
    return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def zcyl(x, y, z0, z1, d):
    return m3.Manifold.cylinder(z1 - z0, d / 2, d / 2, SEG).translate([x, y, z0])


def xcyl(x0, x1, y, z, d):
    return m3.Manifold.cylinder(x1 - x0, d / 2, d / 2, SEG).rotate([0, 90, 0]).translate([x0, y, z])


def zslot(xa, xb, y, z0, z1, w=HOLE):
    """Vertical-through stadium slot along X between centres xa..xb."""
    return zcyl(xa, y, z0, z1, w) + zcyl(xb, y, z0, z1, w) + box(xa, xb, y - w / 2, y + w / 2, z0, z1)


def xslot(x0, x1, y, za, zb, w=HOLE):
    """X-through stadium slot along Z between centres za..zb."""
    return xcyl(x0, x1, y, za, w) + xcyl(x0, x1, y, zb, w) + box(x0, x1, y - w / 2, y + w / 2, za, zb)


def wedge(x0, x1, y0, y1, z0, z1):
    """Right-triangle prism: full height at x0, zero at x1, top face at z1."""
    pts = [[x0, z0], [x1, z1], [x0, z1]]                # counter-clockwise
    cs = m3.CrossSection([pts])
    w = m3.Manifold.extrude(cs, y1 - y0)            # XY polygon (x,z) extruded along +Z
    return w.rotate([90, 0, 0]).translate([0, y1, 0])  # (x, z_poly) -> (x, z), extrude -> -Y


def base():
    plate = box(-2, 2, -30, 30, 0, 46)
    shelf = box(-28, 28, -30, 30, 41, 46)
    gus = wedge(2, 10, -19, 19, 33, 41)
    m = plate + shelf + gus
    for y in (-20, 20):                               # extrusion slots, M3 at extrusion centre line
        m -= xslot(-3, 3, y, 5, 28)
    for y in (-25, 25):                               # holder slots, both sides of the plate
        for xa, xb in ((7, 24), (-24, -7)):
            m -= zslot(xa, xb, y, 40, 47)
    return m


def holder():
    foot = box(-8.4, 11, -22, 22, 0, 4)
    foot += box(-5, 5, -29.5, 29.5, 0, 4) + zcyl(0, -29.5, 0, 4, 10) + zcyl(0, 29.5, 0, 4, 10)
    foot += box(-29.5, 29.5, -5, 5, 0, 4) + zcyl(-29.5, 0, 0, 4, 10) + zcyl(29.5, 0, 0, 4, 10)
    walls = box(-8.4, -6, -22, 22, 4, 12) + box(6, 11, -22, 22, 4, 12)
    m = foot + walls
    for x, y in ((0, -25), (0, 25), (-25, 0), (25, 0)):
        m -= zcyl(x, y, -1, 5, HOLE)
    for y in (-10, 10):
        m -= xcyl(5, 12, y, 8, HOLE)                  # clamp screw
        m -= box(7.15, 9.85, y - 2.9, y + 2.9, 5.1, 13)  # M3 nut drop-in slot (5.5 AF)
    return m


def tm(m):
    mm = m.to_mesh()
    return trimesh.Trimesh(np.asarray(mm.vert_properties)[:, :3], np.asarray(mm.tri_verts))


def drop(t):
    t.apply_translation([-t.bounds[:, 0].mean(), -t.bounds[:, 1].mean(), -t.bounds[0, 2]])
    return t


if __name__ == "__main__":
    b_inst, h_inst = tm(base()), tm(holder())
    b = tm(base().rotate([180, 0, 0]))                # print shelf-top down, plate up
    h = tm(holder())
    for name, t in (("nozzle_brush_base", drop(b)), ("nozzle_brush_holder", drop(h))):
        assert t.is_watertight and t.is_volume and len(t.split()) == 1, name
        t.export(os.path.join(OUT, name + ".stl"))
        print(f"{name}: {t.extents.round(2)} mm, {t.volume / 1000:.2f} cm3")
    b_inst.export(os.path.join(OUT, "nozzle_brush_base_installed.stl"))
    h_inst.apply_translation([0, 0, 46])              # holder on shelf top (centred, for the viewer)
    h_inst.export(os.path.join(OUT, "nozzle_brush_holder_installed.stl"))
