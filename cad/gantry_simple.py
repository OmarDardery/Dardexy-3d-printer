"""Simplified CoreXY gantry for the HyperCube 300 V2: motors inside the frame footprint, 8 idler stacks.

Replaces the ZeroG Mercury One.1 gantry parts (4 rear stepper mounts, 2 front towers + 4 tension plates, 4 X-joint
halves, idler spacers; 20 F695ZZ + 2 toothed idlers; motors 29 mm behind the frame) with:
  gantry_end_left/right   1 block per Y carriage: carries the beam end and 2 idler stacks (belt A and belt B)
  corner_front_left/right front-corner tower: NEMA17 (slotted for tension... see docs) + 1 idler stack, motor body inside
                          the frame outline
  rear_idler_left/right   rear-corner post: 1 idler stack (the 180 degree U-turn), slotted for belt tension
  idler_sleeve_10mm       spacer sleeve (x1) under the front-right idler stack

Belt paths (top view). Teeth are on the LEFT of the travel direction for belt A and on the RIGHT for belt B (the
toolhead's belt grabbers fix this), so a pulley that touches the teeth must turn A counter-clockwise and B clockwise:
  A (z 5, CCW at every toothed contact): clamp L -> gantry-L A stack -> motor A (front-left) -> along the front ->
      idler (front-right) -> up the right side -> idler (rear-right, 180 deg) -> down the right side ->
      gantry-R A stack (back contact) -> clamp R
  B (z 15): mirror image: motor B front-right, U-turn at the rear-left.
A belt must run to the FRONT on one side and to the REAR on the other, otherwise its clamp-to-clamp length changes
with Y; that forces the one double pass along a side and the 180 degree U-turn.

Datums as in cad/mercury_simulate.py: X = Y = 0 frame centre, Z = 0 bottom of the X beam, frame top Z = -19.85.
Usage:  python3 cad/gantry_simple.py   (DARDEXY_VARIANT=200 for the 200 mm printer)
Outputs: stl/gantry_simple/*.stl, sim/gantry_simple_report.json, docs/img/gantry_simple.png
"""
import json
import math
import os
import sys

import numpy as np
import manifold3d as m3
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import variants as _variants
from mercury_toolhead import ToolheadParams, box, zcyl, xcyl, union, to_trimesh, build_y_homing_bumper, build_x_stop_block
from mercury_simulate import route_belt, build_belt_solid

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "stl", "gantry_simple" + _variants.suffix())
IMG = os.path.join(ROOT, "docs", "img", "gantry_simple" + _variants.suffix() + ".png")
REPORT = os.path.join(ROOT, "sim", "gantry_simple_report" + _variants.suffix() + ".json")

P = ToolheadParams()
X_OUT, Y_OUT = P.FRAME_X_OUT, P.FRAME_Y_OUT
X_IN, Y_IN = X_OUT - 40.0, Y_OUT - 40.0
S_RAIL = X_OUT / 2.0 - 10.0
ZF, ZC = -19.85, -6.85                 # frame top, top of the Y carriages
R_M, R_I = 6.366, 7.19                 # effective belt radii: GT2 20T pulley, F695ZZ stack
Z_A, Z_B = P.Z_BELT_A, P.Z_BELT_B
Y_BELT = P.Y_BELT
LOW_TOOTHED = True                     # the two LOW gantry stacks (left A, right B) are the 2 toothed GT2 20T idlers already in the BOM
R_LOW = R_M if LOW_TOOTHED else R_I    # their effective radius (toothed 6.366, else a F695 stack 7.19)
Y_LOW = Y_BELT - R_LOW                 # gantry stack centre (belt passes over it: CCW for A on the left, CW for B on the right)
Y_HIGH = Y_BELT + R_I                  # -13.70 gantry stack centre (belt passes under it: back contact side)
STK = 9.8
ST_A, ST_B = (0.1, 0.1 + STK), (10.1, 10.1 + STK)          # Z ranges of an A and a B stack
PLATE_Z0, PLATE_Z1 = 21.65, 29.65                           # motor plate (flange face 29.65, shaft tip 5.65)
MOTOR_H = 48.0

X_D = X_OUT / 2.0 - 15.5               # the long double-pass run (|X| = 214.5)
X_GH = X_D - R_I                       # stack that closes it on the gantry (high stack, y -13.7): 207.31
X_UT = X_D + R_I                       # U-turn / front-corner idler of that belt: 221.69
X_RUN_LOW = X_D - 1.8                        # the single run (|X|) of each belt from its low gantry stack to its motor
X_GL = X_RUN_LOW - R_LOW               # low gantry stack centre |X|
X_MOT = X_RUN_LOW - R_M                # motor centre |X| (left motor A at -X_MOT)
Y1 = -Y_OUT / 2.0 + 22.0               # motor A centre Y (body 42 mm: front face at -Y_OUT/2 + 1)
Y_A = Y1 - R_M                         # belt A front run
Y_B = Y1 + 7.7                         # belt B front run: passes BEHIND motor A's hub (hub r 5.5 + 1.5 clear)
Y2 = Y_B + R_M                         # motor B centre Y
Y_FLB = Y_B + R_I                      # front-left idler (belt B)
Y_FRA = Y_A + R_I                      # front-right idler (belt A)
Y_R = Y_OUT / 2.0 - 8.5                # rear U-turn idler centres
Y_BEAM_MIN = P.Y_RAIL_Y0 + P.CARRIAGE_X / 2.0 + 4.05
Y_BEAM_MAX = P.Y_BUMPER_STRIKE_Y - 14.0 - 0.5
DXH = _variants.active()["dx"] / 2.0
X_MIN, X_MAX = -155.25 + DXH, 155.27 - DXH
BEAM_HALF = round(X_GH - 8.0 - 0.8, 1)  # X beam cut to 2 * 198.5 mm: its end clears the high stack's flange by 0.8
SEAT = 9.0                              # how far the saddle runs under the beam, from the beam end


def hexp(x, y, z0, z1, af):
    r = af / math.sqrt(3.0)
    return m3.Manifold.cylinder(z1 - z0, r, r, 6).translate([x, y, z0])


def slot_y(x, y, z0, z1, d, half):
    return union([zcyl(x, y - half, z0, z1, d), zcyl(x, y + half, z0, z1, d), box(x - d / 2, x + d / 2, y - half, y + half, z0, z1)])


def mir(M):
    return M.mirror([1, 0, 0])


# ------------------------------------------------------------------------------------------------ printed parts
def gantry_end(side):
    """Gantry end in beam coordinates (beam centre Y 0). side 'L': A low stack outer-left (z 5), B high stack (z 15).
    side 'R' is the mirror with the A/B stack heights swapped (B low stack (z 15), A high stack (z 5))."""
    sgn = -1.0 if side == "L" else 1.0
    sl = sgn * S_RAIL
    xlo, xhi = sgn * X_GL, sgn * X_GH                 # low-stack / high-stack X
    zlo_col = 0.6 if side == "L" else ST_B[0]       # column height under the low stack (A: washer, B: up to z 10.1)
    zhi_col = ST_B[0] if side == "L" else 0.6
    if side == "L":
        x0, x1 = sl - 13.5, -BEAM_HALF + SEAT
    else:
        x0, x1 = BEAM_HALF - SEAT, sl + 13.5
    saddle = box(x0, x1, -26.75, 14.0, ZC, 0.0)
    tower = box(min(xlo, xhi) - 9.5 if side == "L" else xlo - 9.5, max(xlo, xhi) + 9.5 if side == "R" else xlo + 9.5, -38.5, -22.0, ZC, 0.0)
    cols = [zcyl(xlo, Y_LOW, 0.0, zlo_col, 9.4), zcyl(xhi, Y_HIGH, 0.0, zhi_col, 9.4)]
    if side == "L":
        rear = box(-BEAM_HALF - 2.0, -BEAM_HALF + 22.0, 10.1, 14.0, ZC, 10.0)
        endw = box(-BEAM_HALF - 8.0, -BEAM_HALF, -4.8, 4.8, 0.0, 16.0)       # M5 along X into the tapped beam end
        bot_x, e0, e1 = -BEAM_HALF + 5.5, -BEAM_HALF - 9.0, -BEAM_HALF + 1.0
        cb0, cb1 = -BEAM_HALF - 9.0, -BEAM_HALF - 4.0
    else:
        rear = box(BEAM_HALF - 22.0, BEAM_HALF + 2.0, 10.1, 14.0, ZC, 10.0)
        endw = box(BEAM_HALF, BEAM_HALF + 8.0, -4.8, 4.8, 0.0, 16.0)
        bot_x, e0, e1 = BEAM_HALF - 5.5, BEAM_HALF - 1.0, BEAM_HALF + 9.0
        cb0, cb1 = BEAM_HALF + 4.0, BEAM_HALF + 9.0
    front = endw
    body = union([saddle, tower] + cols + [rear, front])
    cuts = []
    for px, py in ((sl - sgn * 10, -4.05 - 10), (sl - sgn * 10, -4.05 + 10), (sl + sgn * 10, -4.05 + 10)):  # 3 of the 4 carriage M3 (the 4th is under the high-stack column)
        cuts += [zcyl(px, py, ZC - 1, 1, 3.4), zcyl(px, py, -3.0, 1, 6.4)]
    for px, py in ((xlo, Y_LOW), (xhi, Y_HIGH)):
        cuts += [zcyl(px, py, ZC - 1, 40, 4.3), hexp(px, py, ZC - 1, ZC + 4.2, 8.2)]
    cuts += [xcyl(0.0, 8.0, e0, e1, 5.4), xcyl(0.0, 8.0, cb0, cb1, 9.4)]       # M5x16 through the end wall into the beam end
    cuts += [zcyl(bot_x, 0.0, ZC - 1, 1, 5.4), zcyl(bot_x, 0.0, ZC - 1, ZC + 4.0, 9.4)]
    return body - union(cuts)


def corner_front(side):
    """Front corner tower (world coordinates). L: motor A + idler B; R: motor B + idler A (+ sleeve)."""
    H = X_OUT / 2.0
    yf = -Y_OUT / 2.0
    y_rail = P.Y_RAIL_Y0 - 3.0
    if side == "L":
        mx, my, ix, iy = -X_MOT, Y1, -X_UT, Y_FLB
        xo, xi = -H + 0.1, -(X_MOT - 21.0)
        plate = box(xo, xi, yf + 1.0, my + 21.0, PLATE_Z0, PLATE_Z1)
        col = box(xo, xo + 12.4, yf + 1.0, yf + 26.5, ZF, PLATE_Z0)
        rib = box(xo + 12.4, -(H - 35.5), yf + 1.0, yf + 9.5, ZF, PLATE_Z0)
        base = union([box(xo, -(H - 38.0), yf + 1.0, Y1 - 2.0, ZF, ZF + 4.0), box(xo, -(H - 18.0), Y1 - 2.0, y_rail, ZF, ZF + 4.0)])
    else:
        mx, my, ix, iy = X_MOT, Y2, X_UT, Y_FRA
        xo, xi = H - 0.1, X_MOT - 21.0
        plate = box(xi, xo, yf + 1.0, my + 21.0, PLATE_Z0, PLATE_Z1)
        col = box(xo - 16.9, xo, yf + 1.0, yf + 13.5, ZF, PLATE_Z0)
        rib = box(H - 40.0, xo - 16.9, yf + 1.0, yf + 9.5, ZF, PLATE_Z0)
        base = union([box(H - 40.0, xo, yf + 1.0, Y1 - 2.0, ZF, ZF + 4.0), box(H - 19.5, xo, Y1 - 2.0, y_rail, ZF, ZF + 4.0)])
    boss = zcyl(ix, iy, PLATE_Z0 - 1.7, PLATE_Z0, 9.4)
    body = union([plate, col, rib, base, boss])
    cuts = [slot_y(mx, my, PLATE_Z0 - 1, PLATE_Z1 + 1, 22.4, 2.0)]
    if side == "R":      # notch for the gantry end's pin head (top Z 24.9) at the front limit of the Y travel
        cuts.append(box(X_GL - 9.0, X_GL + 8.0, Y_BEAM_MIN + Y_LOW - 4.3 - 0.8, my + 22.0, PLATE_Z0 - 1, PLATE_Z1 + 1))
    for sx in (-1, 1):
        for sy in (-1, 1):
            hx, hy = mx + sx * 15.5, my + sy * 15.5
            if (side == "L" and sx < 0 and sy < 0) or (side == "R" and sx > 0 and sy < 0):
                continue                         # under the corner column: 3 motor screws per motor
            cuts.append(slot_y(hx, hy, PLATE_Z0 - 1, PLATE_Z1 + 1, 3.4, 2.0))
    cuts += [zcyl(ix, iy, PLATE_Z0 - 3, PLATE_Z1 + 1, 5.4), hexp(ix, iy, PLATE_Z1 - 4.2, PLATE_Z1 + 1, 8.2)]
    sg = -1.0 if side == "L" else 1.0
    for bx, by in ((sg * (H - 10.0), yf + 35.0), (sg * (H - 10.0), yf + 48.0), (sg * (H - 30.0), yf + 10.0), (sg * (H - 17.0), yf + 10.0)):
        cuts += [zcyl(bx, by, ZF - 1, ZF + 5, 5.4), zcyl(bx, by, ZF + 1.5, ZF + 5, 9.4)]   # base: M5 into the 2020 T-slots
    return body - union(cuts)


def rear_idler(side):
    """Rear U-turn post on the top of the Y member (world). L holds belt B (stack z 10.1..19.9), R belt A (0.1..9.9)."""
    sg = -1.0 if side == "L" else 1.0
    x, y = sg * X_UT, Y_R
    top = ST_B[0] if side == "L" else ST_A[0]
    base = box(sg * X_OUT / 2.0 - (0 if sg < 0 else 20.0), sg * X_OUT / 2.0 + (20.0 if sg < 0 else 0), y - 20.0, Y_OUT / 2.0, ZF, ZF + 4.0)
    post = zcyl(x, y, ZF + 3.9, top, 14.0)
    web = box(x - 7.0, x + 7.0, y - 20.0, y, ZF + 3.9, ZF + 14.0)
    B = union([base, post, web])
    cuts = [zcyl(x, y, ZF - 1, top + 1, 4.3)]
    for by in (y - 16.0, y - 7.0):
        cuts.append(slot_y(sg * (X_OUT / 2.0 - 10.0), by - 4.0, ZF - 1, ZF + 5, 5.4, 4.0))
    return B - union(cuts)


def idler_sleeve(h=PLATE_Z0 - ST_A[1] - 1.7):
    return zcyl(0, 0, 0, h, 8.4) - zcyl(0, 0, -1, h + 1, 5.4)


# ------------------------------------------------------------------------------------------------ hardware proxies
def stack(x, y, zr):
    return zcyl(x, y, zr[0], zr[1], 16.0)


def head(x, y, z0):
    return zcyl(x, y, z0, z0 + 5.0, 8.6)


def gantry_hw(side):
    if side == "L":
        return union([stack(-X_GL, Y_LOW, ST_A), stack(-X_GH, Y_HIGH, ST_B), head(-X_GL, Y_LOW, ST_A[1]), head(-X_GH, Y_HIGH, ST_B[1])])
    return union([stack(X_GL, Y_LOW, ST_B), stack(X_GH, Y_HIGH, ST_A), head(X_GL, Y_LOW, ST_B[1]), head(X_GH, Y_HIGH, ST_A[1])])


def corner_hw(side):
    if side == "L":
        mx, my, ix, iy = -X_MOT, Y1, -X_UT, Y_FLB
        body = box(mx - 21, mx + 21, my - 21, my + 21, PLATE_Z1, PLATE_Z1 + MOTOR_H)
        pul = union([zcyl(mx, my, 0.5, 9.5, 16.0), zcyl(mx, my, 9.5, 16.5, 11.0)])          # hub up
        idl = [stack(ix, iy, ST_B), head(ix, iy, ST_B[0] - 5.0), zcyl(ix, iy, ST_B[1], PLATE_Z0, 9.4)]
    else:
        mx, my, ix, iy = X_MOT, Y2, X_UT, Y_FRA
        body = box(mx - 21, mx + 21, my - 21, my + 21, PLATE_Z1, PLATE_Z1 + MOTOR_H)
        pul = union([zcyl(mx, my, 3.5, 10.5, 11.0), zcyl(mx, my, 10.5, 19.5, 16.0)])        # hub down
        idl = [stack(ix, iy, ST_A), head(ix, iy, ST_A[0] - 5.0), zcyl(ix, iy, ST_A[1], PLATE_Z0, 8.4)]
    return union([body, pul] + idl)


def rear_hw(side):
    sg = -1.0 if side == "L" else 1.0
    zr = ST_B if side == "L" else ST_A
    return union([stack(sg * X_UT, Y_R, zr), head(sg * X_UT, Y_R, zr[1])])


# ------------------------------------------------------------------------------------------------ belts
def route(X, Yb):
    yc = Yb + Y_BELT
    xl, xr = X - P.GRABBER_X, X + P.GRABBER_X
    A = [((xl, yc), 0.0, 1), ((-X_GL, Yb + Y_LOW), R_LOW, 1), ((-X_MOT, Y1), R_M, 1), ((X_UT, Y_FRA), R_I, 1),
         ((X_UT, Y_R), R_I, 1), ((X_GH, Yb + Y_HIGH), R_I, -1), ((xr, yc), 0.0, 1)]
    B = [((xr, yc), 0.0, 1), ((X_GL, Yb + Y_LOW), R_LOW, -1), ((X_MOT, Y2), R_M, -1), ((-X_UT, Y_FLB), R_I, -1),
         ((-X_UT, Y_R), R_I, -1), ((-X_GH, Yb + Y_HIGH), R_I, 1), ((xl, yc), 0.0, 1)]
    return route_belt(A), route_belt(B)


def run_dev(segs):
    out = []
    for p1, p2 in segs:
        d = np.asarray(p2) - np.asarray(p1)
        a = abs(math.degrees(math.atan2(d[1], d[0]))) % 90.0
        out.append(min(a, 90.0 - a))
    return max(out)


# ------------------------------------------------------------------------------------------------ main
def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(os.path.dirname(REPORT), exist_ok=True)
    parts = {"gantry_end_left": gantry_end("L"), "gantry_end_right": gantry_end("R"),
             "corner_front_left": corner_front("L"), "corner_front_right": corner_front("R"),
             "rear_idler_left": rear_idler("L"), "rear_idler_right": rear_idler("R"), "idler_sleeve_10mm": idler_sleeve()}
    for k, M in parts.items():
        t = to_trimesh(M)
        if k.startswith("corner_front"):      # print on the front face (Y min) so plate and base stand as ribs
            t.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, [1, 0, 0]))
        elif k.startswith("rear_idler"):
            pass
        t.apply_translation(-t.bounds[0])
        t.export(os.path.join(OUT, k + ".stl"))
    vols = {k: round(float(M.volume()) / 1000.0, 1) for k, M in parts.items()}
    gl, gr = parts["gantry_end_left"], parts["gantry_end_right"]
    cl, cr = parts["corner_front_left"], parts["corner_front_right"]
    rl, rr = parts["rear_idler_left"], parts["rear_idler_right"]

    rep = {"variant": _variants.name(), "frame_outer_mm": [X_OUT, Y_OUT],
           "layout_mm": {"long_run_abs_x": round(X_D, 3), "motor_x": round(X_MOT, 3), "motor_A_y": round(Y1, 3), "motor_B_y": round(Y2, 3),
                         "front_idler_x": round(X_UT, 3), "front_idler_B_y": round(Y_FLB, 3), "front_idler_A_y": round(Y_FRA, 3),
                         "rear_idler_y": round(Y_R, 3), "gantry_low_stack_x": X_GL, "gantry_high_stack_x": round(X_GH, 3),
                         "x_beam_cut_length": round(2 * BEAM_HALF, 1)}}
    # ---- belts: parallelism + constant length over a 5 x 5 grid of poses
    xs, ys = np.linspace(X_MIN, X_MAX, 5), np.linspace(Y_BEAM_MIN, Y_BEAM_MAX, 5)
    LA, LB, dev = [], [], 0.0
    for X in xs:
        for Y in ys:
            (sA, _, la), (sB, _, lb) = route(float(X), float(Y))
            LA.append(la); LB.append(lb); dev = max(dev, run_dev(sA), run_dev(sB))
    rep["belt_length_A_mm"] = [round(min(LA), 2), round(max(LA), 2)]
    rep["belt_length_B_mm"] = [round(min(LB), 2), round(max(LB), 2)]
    rep["belt_length_variation_mm"] = {"A": round(max(LA) - min(LA), 4), "B": round(max(LB) - min(LB), 4)}
    rep["max_run_deviation_from_axis_deg"] = round(dev, 4)
    rep["poses"] = len(LA)

    # ---- collisions
    frame = {"front_X": box(-X_IN / 2, X_IN / 2, -Y_OUT / 2, -Y_IN / 2, ZF - 20, ZF), "rear_X": box(-X_IN / 2, X_IN / 2, Y_IN / 2, Y_OUT / 2, ZF - 20, ZF),
             "left_Y": box(-X_OUT / 2, -X_IN / 2, -Y_OUT / 2, Y_OUT / 2, ZF - 20, ZF), "right_Y": box(X_IN / 2, X_OUT / 2, -Y_OUT / 2, Y_OUT / 2, ZF - 20, ZF)}
    st_parts = union([cl, cr, rl, rr])
    st_hw = union([corner_hw("L"), corner_hw("R"), rear_hw("L"), rear_hw("R")])
    static = union([st_parts, st_hw] + list(frame.values()))
    mv = {"L": union([gl, gantry_hw("L")]), "R": union([gr, gantry_hw("R")])}
    hits = []
    for Y in np.linspace(Y_BEAM_MIN, Y_BEAM_MAX, 9):
        for s, M in mv.items():
            v = float((M.translate([0, float(Y), 0]) ^ static).volume())
            if v > 0.01:
                hits.append({"end": s, "Y_beam": round(float(Y), 2), "mm3": round(v, 3)})
    rep["gantry_end_overlaps"] = hits
    rep["gantry_end_min_gap_at_front_limit_mm"] = round(min(float(M.translate([0, float(Y_BEAM_MIN), 0]).min_gap(static ^ union(list(frame.values())) if False else union([st_parts, st_hw]), 30.0)) for M in mv.values()), 2)
    stops = {"L": build_x_stop_block(P, "left"), "R": build_x_stop_block(P, "right")}
    rep["x_stop_block_vs_gantry_end_mm3"] = {s_: round(float((stops[s_] ^ (gl if s_ == "L" else gr)).volume()), 3) for s_ in stops}
    # bumper strike
    bum = build_y_homing_bumper(P, "left").translate([-S_RAIL, 0, ZF])
    first = None
    for Y in np.arange(150.0, 175.0, 0.05):
        if float((gl.translate([0, float(Y), 0]) ^ bum).volume()) > 0.01:
            first = round(float(Y), 2); break
    rep["y_bumper_first_contact_beam_Y_mm"] = first
    rep["y_bumper_expected_beam_Y_mm"] = round(P.Y_BUMPER_STRIKE_Y - 14.0, 2)

    # ---- toolhead (own rev 2b) travel limits against the corner towers, motors, front belt runs, frame
    try:
        import toolhead_own_check as C
        tp, th = C.build_parts(), C.hardware()
        tool = union(list(tp.values()) + [th[k] for k in ("blower5015", "fan4010", "heatsink", "volcano_block", "probe_body", "carriage")])
        ends = union([gl, gantry_hw("L"), gr, gantry_hw("R")])
        runs = union([box(-X_UT, X_MOT + 1, Y_A - 0.7, Y_A + 0.7, Z_A - 3, Z_A + 3), box(-X_UT, X_MOT + 1, Y_B - 0.7, Y_B + 0.7, Z_B - 3, Z_B + 3)])
        env = union([st_parts, st_hw, runs] + list(frame.values()))
        CLR = 0.5

        def ok(X, Y):
            T = tool.translate([float(X), float(Y), 0.0])
            if float((T ^ env).volume()) > 0.001 or float((T.translate([0, 0, 0]) ^ ends.translate([0, float(Y), 0])).volume()) > 0.001:
                return False
            return float(T.min_gap(env, 5.0)) >= CLR
        y_lo = Y_BEAM_MIN
        while not ok(0.0, y_lo) and y_lo < 0:
            y_lo += 0.25
        x_lo = X_MIN
        while not ok(x_lo, y_lo) and x_lo < 0:
            x_lo += 0.25
        x_hi = X_MAX
        while not ok(x_hi, y_lo) and x_hi > 0:
            x_hi -= 0.25
        y_hi = Y_BEAM_MAX
        rep["toolhead_clearance_mm"] = CLR
        rep["travel_limits"] = {"X_nozzle": [round(x_lo, 2), round(x_hi, 2)], "Y_beam": [round(y_lo, 2), round(y_hi, 2)],
                                "x_travel_mm": round(x_hi - x_lo, 2), "y_travel_mm": round(y_hi - y_lo, 2),
                                "mercury_x_travel_mm": round(X_MAX - X_MIN, 2), "mercury_y_travel_mm": round(Y_BEAM_MAX - Y_BEAM_MIN, 2),
                                "nozzle_Y_reach_mm": [round(y_lo + P.NOZZLE_Y, 2), round(y_hi + P.NOZZLE_Y, 2)]}
        rep["all_four_corners_ok_at_limits"] = all(ok(x, y) for x in (x_lo, x_hi) for y in (y_lo, y_hi))
        rep["rear_gap_to_frame_and_posts_mm"] = round(float(tool.translate([float(x_hi), float(y_hi), 0.0]).min_gap(env, 15.0)), 2)
    except Exception as e:
        rep["travel_limits"] = f"skipped: {e}"

    # ---- 3D belts vs printed parts + motors + frame (stacks and pulleys excluded: the belt wraps them)
    env_b = union([st_parts, frame["front_X"], frame["left_Y"], frame["right_Y"], frame["rear_X"],
                   box(-X_MOT - 21, -X_MOT + 21, Y1 - 21, Y1 + 21, PLATE_Z1, PLATE_Z1 + MOTOR_H),
                   box(X_MOT - 21, X_MOT + 21, Y2 - 21, Y2 + 21, PLATE_Z1, PLATE_Z1 + MOTOR_H)])
    belt_hits = []
    for (bx, by) in [(0.0, 0.0), (X_MIN, Y_BEAM_MIN), (X_MAX, Y_BEAM_MIN), (X_MIN, Y_BEAM_MAX), (X_MAX, Y_BEAM_MAX)]:
        (sA, aA, _), (sB, aB, _) = route(float(bx), float(by))
        bA = build_belt_solid(sA, aA, Z_A, P.BELT_W, P.BELT_T)
        bB = build_belt_solid(sB, aB, Z_B, P.BELT_W, P.BELT_T)
        dyn = union([gl.translate([0, float(by), 0]), gr.translate([0, float(by), 0])])
        for lbl, E in (("corner_parts_motors_frame", env_b), ("gantry_ends", dyn)):
            for nm, Bm in (("A", bA), ("B", bB)):
                v = float((Bm ^ E).volume())
                if v > 1.0:
                    belt_hits.append({"pose": [round(float(bx), 1), round(float(by), 1)], "belt": nm, "with": lbl, "mm3": round(v, 1)})
    rep["belt_3d_overlaps"] = belt_hits

    rep["bearings_F695ZZ"] = 12 if LOW_TOOTHED else 16
    rep["stacks"] = {"gantry_high_F695": 2, "gantry_low": 2, "gantry_low_is_toothed_20T": LOW_TOOTHED, "front_corner_F695": 2, "rear_F695": 2}
    rep["printed_volume_cm3"] = vols
    json.dump(rep, open(REPORT, "w"), indent=1)
    render()
    print(json.dumps(rep, indent=1))


def render():
    fig, ax = plt.subplots(1, 2, figsize=(17, 8.5))
    views = [(-X_OUT / 2 - 15, X_OUT / 2 + 15, -Y_OUT / 2 - 15, Y_OUT / 2 + 15), (-X_OUT / 2 - 5, -X_OUT / 2 + 90, -Y_OUT / 2 - 5, -Y_OUT / 2 + 80)]
    for a, (xl, xr, yl, yr) in zip(ax, views):
        a.add_patch(plt.Rectangle((-X_OUT / 2, -Y_OUT / 2), X_OUT, Y_OUT, fill=False, lw=2, color="k"))
        a.add_patch(plt.Rectangle((-X_IN / 2, -Y_IN / 2), X_IN, Y_IN, fill=False, lw=0.8, color="gray", ls="--"))
        a.add_patch(plt.Rectangle((-X_MOT - 21, Y1 - 21), 42, 42, alpha=0.18, color="tab:blue"))
        a.add_patch(plt.Rectangle((X_MOT - 21, Y2 - 21), 42, 42, alpha=0.18, color="tab:blue"))
        for X, Y, al in ((0.0, 0.0, 1.0), (X_MIN, Y_BEAM_MIN, 0.3), (X_MAX, Y_BEAM_MAX, 0.3)):
            (sA, aA, _), (sB, aB, _) = route(X, Y)
            for segs, arcs, col in ((sA, aA, "tab:orange"), (sB, aB, "tab:green")):
                for p1, p2 in segs:
                    a.plot([p1[0], p2[0]], [p1[1], p2[1]], color=col, lw=1.6, alpha=al)
                for c, r, a0, da in arcs:
                    t = np.linspace(a0, a0 + da, 30)
                    a.plot(c[0] + r * np.cos(t), c[1] + r * np.sin(t), color=col, lw=1.6, alpha=al)
        for (px, py, c) in ((-X_MOT, Y1, "tab:orange"), (X_MOT, Y2, "tab:green"), (-X_UT, Y_FLB, "tab:green"), (X_UT, Y_FRA, "tab:orange"),
                            (-X_UT, Y_R, "tab:green"), (X_UT, Y_R, "tab:orange")):
            a.add_patch(plt.Circle((px, py), 7.2, fill=False, color=c, lw=1.2))
        for Yb in (0.0, Y_BEAM_MIN):
            for (px, py, c) in ((-X_GL, Y_LOW, "tab:orange"), (-X_GH, Y_HIGH, "tab:green"), (X_GL, Y_LOW, "tab:green"), (X_GH, Y_HIGH, "tab:orange")):
                a.add_patch(plt.Circle((px, py + Yb), 7.2, fill=False, color=c, lw=0.9, alpha=0.6))
        a.set_xlim(xl, xr); a.set_ylim(yl, yr); a.set_aspect("equal"); a.grid(alpha=0.3)
    ax[0].set_title("Top view: belt A orange (z 5), belt B green (z 15), motors blue; faint = travel corners")
    ax[1].set_title("Front-left corner")
    plt.tight_layout()
    plt.savefig(IMG, dpi=90)


if __name__ == "__main__":
    main()
