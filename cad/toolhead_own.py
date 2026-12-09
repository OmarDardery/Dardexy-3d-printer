"""Own 5-piece toolhead, rev 2 (replaces the E34M1 Front / Top / Rear Inlet / Bowden cap; Dual Horns copied).

Rev 2: 5015 blower lies flat UNDER the X beam and feeds the horns through a plenum (no tall Rear Inlet);
heater / thermistor / 4010 / probe leads run in closed tunnels in the shroud and leave at the top beside the PTFE;
plate has a rear heatsink vent.

Same installed frame as mercury_toolhead.py: X0 = nozzle & carriage centre, Y0 = beam centre (-Y front),
Z0 = bottom of the 2020 beam. Nozzle (0, -34.64) and the M12 probe (-28.5, -49.3) keep their stock positions,
so the Klipper offsets (probe -28.5 / -14.66) and the bed reach do not change.

Parts (all CC BY-NC-SA 4.0; the duct is derived from E34M1 / EVA 3 by Jonathan Harper, CC BY-NC-SA 4.0):
  1. own_plate.stl   carrier: MGN12H top deck + front plate (heatsink, shroud inserts, belt-grabber notches)
  2. own_shroud.stl  heatsink cradle + 4010 face + funnel, probe / cable ribs
  3. own_cover.stl   roof cover with the PTFE clamp boss and the wire channel
  4. toolhead_probe_mount.stl (unchanged, from mercury_toolhead.py; mounts on the shroud's left rib)
  5. own_duct.stl    E34M1 Dual Horns + Rear Inlet merged into one part, 5015 mounts straight on it
Belt grabbers: stock E34M1 grabbers reused unchanged (press into the plate notches).

Usage: python3 cad/toolhead_own.py  ->  stl/toolhead_own/
"""
import json
import os
import sys

import manifold3d as m3
import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mercury_toolhead as T
from mercury_toolhead import (box, xcyl, ycyl, zcyl, hex_prism_x, teardrop_y, prism_y, union, load_e34m1,
                              to_trimesh, drop_to_bed, _grow, _clean, ToolheadParams)

OUT = os.path.join(T.ROOT, "stl", "toolhead_own")
P = ToolheadParams()
NX, NY = P.NOZZLE_X, P.NOZZLE_Y
HS_FRONT, HS_BACK = P.hs_y                      # -40.64, -28.64
PLATE_Y0 = HS_BACK                              # plate front face (heatsink rear face)
FIT = 0.3
Z_BOT = -1.2                                    # lowest plate / shroud Z (0.3 over the Dual Horns, top -1.5)
CARR_HOLES = [(sx * 10.0, sy * 10.0) for sx in (-1, 1) for sy in (-1, 1)]   # MGN12H 20 x 20 (= the Top's holes)
ROOF_Z = (23.7, 29.0)
COVER_Z = (29.0, 33.0)
INS_D, INS_DEPTH, TIP_D = P.M3_INSERT_D, P.M3_INSERT_DEPTH, P.M3_TIP_D


def insert_y(x, z, y_face, direction, depth=INS_DEPTH, tip=2.5):
    """Insert bore + tip bore going from y_face in `direction` (+1 / -1)."""
    a, b = y_face, y_face + direction * depth
    t = b - direction * 0.1, b + direction * tip
    return [ycyl(x, z, min(a, b) - (0.5 if direction > 0 else 0), max(a, b) + (0.5 if direction < 0 else 0), INS_D),
            ycyl(x, z, min(t), max(t), TIP_D)]


def insert_z(x, y, z_face, direction, depth=INS_DEPTH, tip=2.5):
    a, b = z_face, z_face + direction * depth
    t = b - direction * 0.1, b + direction * tip
    return [zcyl(x, y, min(a, b) - (0.5 if direction > 0 else 0), max(a, b) + (0.5 if direction < 0 else 0), INS_D),
            zcyl(x, y, min(t), max(t), TIP_D)]


def sb(x0, x1, *r):
    return box(min(x0, x1), max(x0, x1), *r)


def check_single(M, name):
    pieces = sorted(M.decompose(), key=lambda m: -m.volume())
    if len(pieces) > 1 and pieces[1].volume() > 1.0:
        raise RuntimeError(f"{name} splits: {[(round(p.volume(), 1), np.round(p.bounding_box(), 1).tolist()) for p in pieces[1:]]}")
    return pieces[0]


# ----------------------------------------------------------------------------------------------- helpers (rev 2)
BL_X, BL_Y, BL_Z = (-41.15, 9.85), (-6.0, 44.0), (-24.5, -9.5)     # 5015 lying flat under the beam, inlet up, outlet toward -Y
OUT_X, OUT_Z = (-8.5, 8.5), (-22.5, -10.5)                          # its 17 x 12 outlet window (on the -Y face)
PLENUM_Y = (-14.0, -6.0)
W_IN, W_WALL = 4.0, 1.4                                             # lead tunnels: 4 x 4 mm clear, 1.4 mm walls


def tube(points, open_start=False, open_end=True, w=W_IN, wall=W_WALL):
    """Axis-aligned square tunnel along a polyline: (outer solid, inner void). Open ends extend the void 2 mm."""
    ho, hi = w / 2.0 + wall, w / 2.0
    pts = [np.array(p, float) for p in points]
    outer, inner = [], []
    for i in range(len(pts) - 1):
        a, b = pts[i].copy(), pts[i + 1].copy()
        d = (b - a) / np.linalg.norm(b - a)
        ai, bi = a.copy(), b.copy()
        if i == 0 and open_start: ai = a - d * (wall + 2.0)
        if i == len(pts) - 2 and open_end: bi = b + d * (wall + 2.0)
        for lst, h, p, q in ((outer, ho, a, b), (inner, hi, ai, bi)):
            lo, up = np.minimum(p, q) - h, np.maximum(p, q) + h
            lst.append(box(lo[0], up[0], lo[1], up[1], lo[2], up[2]))
    return union(outer), union(inner)


# ----------------------------------------------------------------------------------------------- 1. plate
def build_plate():
    deck = box(-22.0, 22.0, -20.2, 13.5, 33.0, 43.0)                       # on the carriage; sides = X-stop contact
    front = box(-22.0, 22.0, PLATE_Y0, -13.5, Z_BOT, 43.0)                 # clear of the beam (Y -10) by 3.5 mm
    M = union([deck, front]) - _grow(load_e34m1("e34m1_belt_grabbers"), FIT)   # grabber notches
    cuts = []
    for x, y in CARR_HOLES:                                                # M3x8 down into the carriage, heads in 6 mm bores
        cuts += [zcyl(x, y, 30.0, 44.0, P.M3_CLEAR_D), zcyl(x, y, 37.0, 44.0, 6.4)]
    for sx in (-1, 1):
        cuts += insert_y(sx * P.HS_BOLT_X, P.hs_bolt_z, PLATE_Y0, +1)       # heatsink bolts (M3x16, from the fan side)
        for z in (2.0, 27.5):                                              # shroud tabs (M3x8 along +Y)
            cuts += insert_y(sx * 18.0, z, PLATE_Y0, +1)
        cuts += insert_z(sx * 15.5, -16.5, Z_BOT, +1, tip=3.0)             # duct: M3x12 up through the horns' posts
    for z in (3.0, 8.0, 13.0):                                             # rear heatsink vent: 3 slots 18 x 3.5 through the plate
        cuts.append(box(-9.0, 9.0, PLATE_Y0 - 0.5, -13.4, z, z + 3.5))
    return check_single(M - union(cuts), "plate")


# ----------------------------------------------------------------------------------------------- 2. shroud
TUBE_R = [(3.0, -54.5, -15.0), (3.0, -54.5, -5.0), (23.6, -54.5, -5.0), (23.6, -54.5, 42.5),
          (16.3, -54.5, 42.5), (16.3, -34.64, 42.5), (16.3, -34.64, 54.0)]       # heater, thermistor, 4010
TUBE_L = [(-28.5, -49.3, 47.0), (-19.5, -49.3, 47.0), (-19.5, -34.64, 47.0), (-19.5, -34.64, 58.0)]   # probe lead


def build_shroud():
    hw, wall = 10.25, 3.0
    fy0 = P.FRONT_Y0
    fplate = box(-20.0, 20.0, fy0, fy0 + 6.0, Z_BOT, P.FAN_Z_CTR + 20.0)
    walls = union([sb(s * hw, s * (hw + wall), fy0, PLATE_Y0, Z_BOT, ROOF_Z[1]) for s in (-1, 1)])
    roof = box(-(hw + wall), hw + wall, fy0, PLATE_Y0, ROOF_Z[0], ROOF_Z[1])
    floor_front = box(-(hw + wall), hw + wall, fy0, fy0 + 8.0, Z_BOT, Z_BOT + 2.4)
    tabs = union([sb(s * 13.25, s * 20.5, PLATE_Y0 - 4.0, PLATE_Y0, Z, Z + 3.0) for s in (-1, 1) for Z in (0.5, 26.0)])
    ribs = []                                   # left: probe mount rib; right: mirror
    for s in (-1, 1):
        ribs += [sb(s * 16.5, s * 22.0, -36.9, -28.9, -8.0 if s < 0 else Z_BOT, 29.0),
                 sb(s * 13.0, s * 17.1, -36.9, -28.9, 23.7, 29.0), sb(s * 13.0, s * 17.1, -36.9, -28.9, Z_BOT, 2.0)]
    to_r, ti_r = tube(TUBE_R)
    to_l, ti_l = tube(TUBE_L, open_start=True)
    web_r = union([box(20.4, 26.8, -58.6, fy0 + 6.0, -8.2, 39.4), box(19.9, 20.5, fy0 + 0.2, fy0 + 6.0, -8.2, 39.4)])                  # ties the right tunnel to the 4010 plate's edge
    pillar_r = box(12.2, 20.4, fy0, fy0 + 6.0, 38.4, 39.5)                 # props the top run on the plate's top edge
    tower_r = box(12.2, 20.4, -38.74, -30.54, 28.9, 46.0)                  # right tower on the roof
    tower_l = box(-23.6, -15.4, -38.74, -30.54, 28.9, 51.0)                # left tower on the probe rib
    pillar_l = box(-22.6, -16.4, fy0, fy0 + 6.0, 38.4, 44.0)
    M = union([fplate, walls, roof, floor_front, tabs] + ribs + [to_r, to_l, web_r, pillar_r, tower_r, tower_l, pillar_l])
    cuts = [
        box(-hw, hw, HS_FRONT - 0.25, PLATE_Y0 + 0.25, Z_BOT - 1.0, ROOF_Z[0] + 0.01),               # heatsink pocket
        zcyl(NX, NY, ROOF_Z[0] - 1.0, ROOF_Z[1] + 1.0, 14.0),                                          # coupler bore
        m3.Manifold.batch_hull([ycyl(NX, P.FAN_Z_CTR, fy0 - 1.0, fy0 + 0.5, 37.0),
                                box(-hw, hw, HS_FRONT - 0.3, HS_FRONT - 0.2, 3.4, 23.0)]),              # funnel
        # side exhaust windows (full fin height); the left one stops short of the probe rib
        box(hw - 0.5, hw + wall + 0.5, -36.0, PLATE_Y0 - 0.5, 3.0, 22.0),          # exhaust only at the REAR half of the fins,
        box(-(hw + wall + 0.5), -(hw - 0.5), -36.0, PLATE_Y0 - 0.5, 3.0, 22.0),     # so the 4010's air crosses the whole fin stack
    ]
    for x, z in P.fan_holes:                                                                           # 4010 inserts
        cuts += [ycyl(x, z, fy0 - 1.0, fy0 + INS_DEPTH, INS_D), ycyl(x, z, fy0 + INS_DEPTH - 0.1, fy0 + 6.01, TIP_D)]
    for sx in (-1, 1):
        cuts.append(teardrop_y(sx * P.HS_BOLT_X, P.hs_bolt_z, fy0 - 1.0, HS_FRONT, 6.5, up_z=+1.0))
        for z in (0.5, 26.0):
            cuts.append(ycyl(sx * 18.0, z + 1.5, PLATE_Y0 - 5.0, PLATE_Y0 + 0.5, P.M3_CLEAR_D))
        for y in (-37.5, -31.0):                                                                       # cover inserts
            cuts += insert_z(sx * 9.7, y, ROOF_Z[1], -1)
    for z in P.ABL_HOLE_Z:                                                                             # probe-mount inserts
        cuts.append(xcyl(P.ABL_HOLE_Y, z, -22.05, -22.05 + INS_DEPTH, INS_D))
    cuts += [ti_r, ti_l, box(1.0, 5.0, -54.5 + 1.0, -49.0, -17.0, -11.0)]                              # tunnels + the block-exit window
    return check_single(M - union(cuts), "shroud")


# ----------------------------------------------------------------------------------------------- 3. cover
def build_cover():
    z0, z1 = COVER_Z
    ztop = z1 + P.CAP_BOSS_H
    plate = box(-11.4, 11.4, -41.9, -29.1, z0, z1)
    boss = zcyl(NX, NY, z0, ztop, P.CAP_BOSS_D) ^ box(-10, 10, -50, -29.1, z0 - 1, ztop + 1)
    sy, sz = -38.2, z1 + 6.5
    ears = box(NX - 6.0, NX + 6.0, -41.9, NY, z0, ztop)
    M = union([plate, boss, ears])
    cuts = [zcyl(NX, NY, z0 - 1.0, z1 + 0.01, P.PTFE_D), zcyl(NX, NY, z1, ztop + 1.0, P.PTFE_CLAMP_D),
            box(NX - 0.75, NX + 0.75, -42.5, NY, z1 + 0.4, ztop + 1.0), box(NX - 0.6, NX + 0.6, NY, NY + 4.2, z1 + 0.4, ztop + 1.0),
            xcyl(sy, sz, NX - 7.0, NX + 7.0, P.M3_CLEAR_D), hex_prism_x(sy, sz, NX + 6.0 - P.M3_NUT_H, NX + 7.0, P.M3_NUT_PRESS_AF)]
    cuts += [box(*sorted([NX + s * 6.0, NX + s * 11.5]), sy - 3.4, NY + 0.5, z1 + 0.5, ztop + 1.0) for s in (-1, 1)]
    for s in (-1, 1):
        for y in (-37.5, -31.0):
            cuts.append(zcyl(s * 9.7, y, z0 - 1.0, z1 + 1.0, P.M3_CLEAR_D))
    return check_single(M - union(cuts), "cover")


# ----------------------------------------------------------------------------------------------- 5. duct
def build_duct():
    """Dual Horns (cut at Y -14) + plenum + blower seat. The 5015 lies flat under the beam (Z -24.5 .. -9.5), inlet up,
    its outlet window butts the plenum's rear end; the plenum widens to all four horn channels."""
    horns = load_e34m1("e34m1_dual_horns") ^ box(-40, 40, -50, PLENUM_Y[0], -40, 5)
    y0, y1 = PLENUM_Y
    # manifold: the blower's jet hits the horns' solid centre wall (X +-8.4) and splits left / right to the four channels
    outer = box(-32.5, 32.5, y0 - 0.1, y1, -25.9, -8.3)
    inner = union([box(-30.9, 30.9, y0 - 0.2, y1 - 1.6, -24.3, -9.9),
                   box(OUT_X[0], OUT_X[1], y1 - 2.0, y1 + 1.0, OUT_Z[0], OUT_Z[1])])
    x0, x1 = BL_X; by0, by1 = BL_Y; bz0 = BL_Z[0]
    rim = box(x0, x1, by0, by1, bz0 - 1.6, bz0) - box(x0 + 4.0, x1 - 4.0, by0 + 4.0, by1 - 4.0, bz0 - 2.0, bz0 + 0.5)
    lips = union([box(x0 - 1.6, x0, by0, by1 + 1.6, bz0 - 1.6, bz0 + 7.0), box(x1, x1 + 1.6, by0, by1 + 1.6, bz0 - 1.6, bz0 + 7.0),
                  box(x0 - 1.6, x1 + 1.6, by1, by1 + 1.6, bz0 - 1.6, bz0 + 7.0)])
    link = box(-10.1, 10.1, y1 - 3.0, by0, bz0 - 1.6, -24.0)
    plug = box(-9.4, 9.4, y0 - 1.6, y0 + 0.1, -25.9, -8.3)     # closes the horns' open centre so ALL the air goes into the channels
    # baffles: the inner channels (X 9.5 .. 24.5) take too much of the flow and leave the horns early; closing their inboard
    # 9.5 mm pushes more air into the outer channels that feed the front hooks (CFD, flux per Y plane)
    baffles = [sb(sx * 9.4, sx * 19.0, y0 - 0.1, y0 + 1.5, -24.6, -12.9) for sx in (-1, 1)]
    M = union([horns, outer, rim, lips, link, plug] + baffles)
    cuts = [inner - union(baffles), box(-6.0, 6.0, by1, by1 + 2.0, bz0, bz0 + 6.0)]                                  # rear notch for the blower lead
    for x in (x0 + 8.0, x1 - 8.0):                                                                  # zip-tie slots through the rim
        for y in (by0 + 12.0, by1 - 12.0):
            cuts.append(box(x - 1.5, x + 1.5, y - 0.8, y + 0.8, bz0 - 2.0, bz0 + 0.5))
    for sx in (-1, 1):                                                                              # M3x12 from below through the posts
        cuts += [zcyl(sx * 15.5, -16.5, -12.0, -1.0, P.M3_CLEAR_D), zcyl(sx * 15.5, -16.5, -12.0, -7.8, 6.4)]
    return check_single(M - union(cuts), "duct")


def build_all():
    os.makedirs(OUT, exist_ok=True)
    parts = {"own_plate": build_plate(), "own_shroud": build_shroud(), "own_cover": build_cover(),
             "own_probe_mount": T.build_probe_mount(P), "own_duct": build_duct()}
    rot = {"own_plate": [0, 90, 0], "own_shroud": [90, 0, 0], "own_cover": [0, 0, 0],
           "own_probe_mount": [0, 90, 0], "own_duct": [0, 0, 0]}
    info = {}
    for n, M in parts.items():
        M = M.simplify(1e-3)
        parts[n] = M
        ti = _clean(to_trimesh(M)); ti.export(os.path.join(OUT, f"{n}_installed.stl"))
        tp = _clean(to_trimesh(drop_to_bed(M.rotate(rot[n])))); tp.export(os.path.join(OUT, f"{n}.stl"))
        info[n] = {"vol_cm3": round(M.volume() / 1000, 2), "watertight": bool(tp.is_watertight),
                   "installed_bounds": ti.bounds.round(2).tolist(), "print_extents": tp.extents.round(1).tolist()}
        print(n, info[n])
    json.dump(info, open(os.path.join(OUT, "build_info.json"), "w"), indent=1)
    return parts


if __name__ == "__main__":
    build_all()
