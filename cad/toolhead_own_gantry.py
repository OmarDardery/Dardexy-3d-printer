"""Gantry checks for the own toolhead (rev 2): sensorless X-stop contact order and rear reach at the +Y soft limit."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toolhead_own as O
from toolhead_own import *
from toolhead_own_check import build_parts, hardware
from mercury_simulate import load_real_stock_xjoints, load_real_stepper_mounts

X_YRAIL = T.ToolheadParams.FRAME_X_OUT / 2.0 - 10.0
parts, hw = build_parts(), hardware()
solid = union(list(parts.values()) + [hw[k] for k in ("blower5015", "fan4010", "heatsink", "volcano_block", "probe_body", "carriage")])
named = dict(parts); named.update({k: hw[k] for k in ("blower5015", "fan4010", "probe_body", "carriage")})
xj = load_real_stock_xjoints()
for sgn in (-1, 1):
    side = "L" if sgn < 0 else "R"
    obst_j = union([xj[f"XJoint_{side}_Bottom"], xj[f"XJoint_{side}_Top"]])
    stop = T.build_x_stop_block(P, "left" if sgn < 0 else "right")
    obst = union([obst_j, stop])
    x_hit = None
    for x in np.arange(P.X_STOP_NOZZLE_X - 26.25, P.X_STOP_NOZZLE_X + 48.75, 0.25):
        if float((solid.translate([float(sgn * x), 0, 0]) ^ obst).volume()) > 0.01:
            x_hit = float(x); break
    hit = [k for k, M in named.items() if x_hit is not None and float((M.translate([float(sgn * x_hit), 0, 0]) ^ obst).volume()) > 0.001]
    on_stop = [k for k in hit if float((named[k].translate([float(sgn * x_hit), 0, 0]) ^ stop).volume()) > 0.001]
    after = [k for k, M in named.items() if x_hit is not None and k != "plate" and float((M.translate([float(sgn * (x_hit + 1.0)), 0, 0]) ^ obst).volume()) > 0.001]
    print(f"X{sgn:+d}: first contact at nozzle X {sgn * x_hit if x_hit else None}, parts {hit}, on stop block {on_stop}, other parts touching after 1 mm overtravel {after}")
# rear reach: toolhead vs NEMA17 bodies at the +Y soft limit, both X ends (same box model as mercury_simulate.py)
y_beam_max = P.Y_BUMPER_STRIKE_Y - 14.0 - 0.5
x_motor, Y_OUT = 200.0, 480.0
for sgn, x_end in ((1, 155.27), (-1, -155.25)):
    th = solid.translate([float(x_end), float(y_beam_max), 0.0])
    x0, x1 = (x_motor - 21.0, x_motor + 21.0) if sgn > 0 else (-x_motor - 21.0, -x_motor + 21.0)
    gap = -1.0
    for d in np.arange(0.0, 5.01, 0.25):
        grown = box(x0 - d, x1 + d, Y_OUT / 2 - 13.0 - d, Y_OUT / 2 + 29.0 + d, 25.65 - d, 73.65 + d)
        if float((th ^ grown).volume()) > 0.01: break
        gap = float(d)
    print(f"rear motor gap at X {x_end:+.2f}: {gap} mm")
b = to_trimesh(solid).bounds
print("toolhead envelope X %.1f..%.1f Y %.1f..%.1f Z %.1f..%.1f" % (b[0][0], b[1][0], b[0][1], b[1][1], b[0][2], b[1][2]))
