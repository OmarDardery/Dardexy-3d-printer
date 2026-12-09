"""Own 5-piece toolhead (replaces the E34M1 Front / Top / Rear Inlet / Bowden cap; Dual Horns copied).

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


# ----------------------------------------------------------------------------------------------- 1. plate
def build_plate():
    deck = box(-22.0, 22.0, -20.2, 16.6, 33.0, 43.0)                       # on the carriage; sides = X-stop contact
    front = box(-22.0, 22.0, PLATE_Y0, -13.5, Z_BOT, 43.0)                 # clear of the beam (Y -10) by 3.5 mm
    M = union([deck, front])
    # belt-grabber notches (stock grabbers, fit 0.3): keep the plate wall behind them
    grab = _grow(load_e34m1("e34m1_belt_grabbers"), FIT)
    M = M - grab
    cuts = []
    for x, y in CARR_HOLES:                                                # M3x8 down into the carriage, heads in 6 mm bores
        cuts += [zcyl(x, y, 30.0, 44.0, P.M3_CLEAR_D), zcyl(x, y, 37.0, 44.0, 6.4)]
    for sx in (-1, 1):
        x = sx * P.HS_BOLT_X                                               # heatsink bolts (M3x16, from the fan side)
        cuts += insert_y(x, P.hs_bolt_z, PLATE_Y0, +1)
        x = sx * 18.0                                                      # shroud tabs (M3x8 along +Y)
        for z in (2.0, 27.5):
            cuts += insert_y(x, z, PLATE_Y0, +1)
        cuts += insert_y(sx * 18.0, 36.0, 16.6, -1, depth=INS_DEPTH, tip=22.0)   # duct screws (M3x30 from the Rear Inlet)
    for y0, y1 in ((-27.8, -26.0), (-22.6, -20.8)):      # vertical zip-tie slots: harness anchor on the right (X 18..21)
        cuts.append(box(18.0, 21.0, y0, y1, 33.0, 43.01))
    return check_single(M - union(cuts), "plate")


# ----------------------------------------------------------------------------------------------- 2. shroud
def build_shroud():
    hw = 10.25                                  # heatsink pocket half width (20 + 0.5)
    wall = 3.0
    fy0 = P.FRONT_Y0                            # fan face  -48.15
    fplate = box(-20.0, 20.0, fy0, fy0 + 6.0, Z_BOT, P.FAN_Z_CTR + 20.0)
    walls = union([sb(s * hw, s * (hw + wall), fy0, PLATE_Y0, Z_BOT, ROOF_Z[1]) for s in (-1, 1)])
    roof = box(-(hw + wall), hw + wall, fy0, PLATE_Y0, ROOF_Z[0], ROOF_Z[1])
    floor_front = box(-(hw + wall), hw + wall, fy0, fy0 + 8.0, Z_BOT, Z_BOT + 2.4)
    tabs = union([sb(s * 13.25, s * 20.5, PLATE_Y0 - 4.0, PLATE_Y0, Z, Z + 3.0)
                  for s in (-1, 1) for Z in (0.5, 26.0)])
    # probe rib (left) / cable rib (right): outside the walls, full height, joined at the floor and the roof
    ribs = []
    for s in (-1, 1):
        ribs += [box(*sorted([s * 16.5, s * 22.0]), -36.9, -28.9, -8.0 if s < 0 else Z_BOT, 29.0),
                 box(*sorted([s * 13.0, s * 17.1]), -36.9, -28.9, 23.7, 29.0),
                 box(*sorted([s * 13.0, s * 17.1]), -36.9, -28.9, Z_BOT, 2.0)]
    M = union([fplate, walls, roof, floor_front, tabs] + ribs)
    fin_bot, fin_top = 1.8 + 1.6, P.hs_z1 - 8.0 + 8.0
    cuts = [
        box(-hw, hw, HS_FRONT - 0.25, PLATE_Y0 + 0.25, Z_BOT - 1.0, ROOF_Z[0] + 0.01),               # heatsink pocket
        zcyl(NX, NY, ROOF_Z[0] - 1.0, ROOF_Z[1] + 1.0, 14.0),                                          # coupler bore
        m3.Manifold.batch_hull([ycyl(NX, P.FAN_Z_CTR, fy0 - 1.0, fy0 + 0.5, 37.0),
                                box(-hw, hw, HS_FRONT - 0.3, HS_FRONT - 0.2, fin_bot, 23.0)]),          # funnel
    ]
    # side exhaust windows (fin height) in the walls
    for s in (-1, 1):
        cuts.append(box(*sorted([s * (hw - 0.5), s * (hw + wall + 0.5)]), -39.0, PLATE_Y0 - 0.5, 4.0, 21.5)
                    if s > 0 else box(-(hw + wall + 0.5), -(hw - 0.5), -39.0, -36.9 - 0.2, 4.0, 21.5))
    # 4010: 4 inserts in the face (+ tip bores), driver bores for the heatsink bolts
    for x, z in P.fan_holes:
        cuts += [ycyl(x, z, fy0 - 1.0, fy0 + INS_DEPTH, INS_D), ycyl(x, z, fy0 + INS_DEPTH - 0.1, fy0 + 6.0 + 0.01, TIP_D)]
    for sx in (-1, 1):
        cuts.append(teardrop_y(sx * P.HS_BOLT_X, P.hs_bolt_z, fy0 - 1.0, HS_FRONT, 6.5, up_z=+1.0))
        # shroud-to-plate tabs: M3x8 clearance
        for z in (0.5, 26.0):
            cuts.append(ycyl(sx * 18.0, z + 1.5, PLATE_Y0 - 5.0, PLATE_Y0 + 0.5, P.M3_CLEAR_D))
        # cover inserts in the roof
        for y in (-37.5, -31.0):
            cuts += insert_z(sx * 10.8, y, ROOF_Z[1], -1)
    # probe inserts in the left rib (M3x8 along X from the probe plate at X -22.05)
    for z in P.ABL_HOLE_Z:
        cuts.append(xcyl(P.ABL_HOLE_Y, z, -22.05, -22.05 + INS_DEPTH, INS_D))        # M3x8: 4 mm plate + 4 mm in the insert
    # cable-tie slots in the right rib (heater + thermistor + 4010 leads up the right side)
    for z in (6.0, 18.0):
        cuts.append(box(19.0, 20.8, -36.9 - 1, -28.9 + 1, z, z + 4.0))
    return check_single(M - union(cuts), "shroud")


# ----------------------------------------------------------------------------------------------- 3. cover
def build_cover():
    z0, z1 = COVER_Z
    ztop = z1 + P.CAP_BOSS_H
    plate = box(-14.0, 14.0, -41.9, -29.1, z0, z1)
    boss = zcyl(NX, NY, z0, ztop, P.CAP_BOSS_D) ^ box(-10, 10, -50, -29.1, z0 - 1, ztop + 1)
    sy, sz = -38.2, z1 + 6.5      # pinch screw 3.6 mm ahead of the PTFE (the 4010's plate sits at Y -42.15)
    ears = box(NX - 6.0, NX + 6.0, -41.9, NY, z0, ztop)
    # wire channel to the right: open top, 4 mm floor, 6 x 5 clear, runs rearward along X +14..+22 then up the plate
    chan = [box(14.0, 22.0, -41.9, -29.1, z0, z0 + 2.4),
            box(14.0, 15.2, -41.9, -29.1, z0, z1 + 5.0), box(20.8, 22.0, -41.9, -29.1, z0, z1 + 5.0)]
    M = union([plate, boss, ears] + chan)
    cuts = [zcyl(NX, NY, z0 - 1.0, z1 + 0.01, P.PTFE_D), zcyl(NX, NY, z1, ztop + 1.0, P.PTFE_CLAMP_D),
            box(NX - 0.75, NX + 0.75, -42.5, NY, z1 + 0.4, ztop + 1.0), box(NX - 0.6, NX + 0.6, NY, NY + 4.2, z1 + 0.4, ztop + 1.0),
            xcyl(sy, sz, NX - 7.0, NX + 7.0, P.M3_CLEAR_D), hex_prism_x(sy, sz, NX + 6.0 - P.M3_NUT_H, NX + 7.0, P.M3_NUT_PRESS_AF)]
    cuts += [box(*sorted([NX + s * 6.0, NX + s * 13.9]), sy - 3.4, NY + 0.5, z1 + 0.5, ztop + 1.0) for s in (-1, 1)]
    for s in (-1, 1):
        for y in (-37.5, -31.0):
            cuts.append(zcyl(s * 10.8, y, z0 - 1.0, z1 + 1.0, P.M3_CLEAR_D))
    return check_single(M - union(cuts), "cover")


# ----------------------------------------------------------------------------------------------- 5. duct
def build_duct():
    horns = load_e34m1("e34m1_dual_horns")
    inlet = load_e34m1("e34m1_rear_inlet")
    return union([horns, inlet])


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
