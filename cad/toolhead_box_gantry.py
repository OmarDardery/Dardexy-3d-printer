"""Gantry checks for the box toolhead (toolhead_box.py), with the rev 3 toolhead as reference:
X-stop contact order, rear (+Y) reach against the rear stepper mounts / motors, front towers at the front limit,
and the Y carriages / Y rails / frame tops under the side parts. Run per build: DARDEXY_VARIANT=200 python3 ..."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import toolhead_box as S
import toolhead_own as O
from toolhead_box import T, P, box, union, to_trimesh
from toolhead_own_check import build_parts as own_parts, hardware as own_hw
from mercury_simulate import (load_real_stock_xjoints, load_real_stepper_mounts, load_real_front_towers, stepper_body)

X_YRAIL = P.FRAME_X_OUT / 2.0 - 10.0
ZF = -19.85
DY_CAR = 4.05
side_parts, side_hw = S.build_all(write=False), S.hardware_box()
keep = ("blower5015", "fan4010", "heatsink", "volcano_block", "probe_body", "carriage")
keep_box = keep + ("probe_nuts",)
side = union(list(side_parts.values()) + [side_hw[k] for k in keep_box])
op, oh = own_parts(), own_hw()
own = union(list(op.values()) + [oh[k] for k in keep])
xj = load_real_stock_xjoints()
sm = load_real_stepper_mounts(P.FRAME_X_OUT, P.FRAME_Y_OUT)
ft = union(list(load_real_front_towers(X_YRAIL, P.FRAME_Y_OUT).values()))
x_motor, y_motor = X_YRAIL - 20.0, P.FRAME_Y_OUT / 2.0 + 8.0
named = dict(side_parts); named.update({k: side_hw[k] for k in ("blower5015", "fan4010", "probe_body", "probe_nuts")})

def yframe(sgn, y_beam):
    """Y carriage (MGN12H on the Y rail), the Y rail and the 2020 frame top under it, near the beam end."""
    yc = y_beam - DY_CAR
    return union([box(sgn * X_YRAIL - 13.5, sgn * X_YRAIL + 13.5, yc - 22.7, yc + 22.7, ZF + 0.0, ZF + 13.0),
                  box(sgn * X_YRAIL - 6.0, sgn * X_YRAIL + 6.0, -400, 400, ZF, ZF + 8.0),
                  box(sgn * X_YRAIL - 10.0, sgn * X_YRAIL + 10.0, -400, 400, ZF - 20.0, ZF)])

print(f"build: frame X {P.FRAME_X_OUT}, X stop nozzle {P.X_STOP_NOZZLE_X}")
for name, solid in (("rev3", own), ("box", side)):
    for sgn in (-1, 1):
        s_ = "L" if sgn < 0 else "R"
        stop = T.build_x_stop_block(P, "left" if sgn < 0 else "right")
        obst = union([xj[f"XJoint_{s_}_Bottom"], xj[f"XJoint_{s_}_Top"], stop, yframe(sgn, 0.0)])
        x_hit = None
        for x in np.arange(P.X_STOP_NOZZLE_X - 10.0, P.X_STOP_NOZZLE_X + 40.0, 0.25):
            if float((solid.translate([float(sgn * x), 0, 0]) ^ obst).volume()) > 0.01:
                x_hit = float(x); break
        extra = ""
        if name == "box":
            hit = [k for k, M in named.items() if float((M.translate([sgn * x_hit, 0, 0]) ^ obst).volume()) > 0.001]
            after = [k for k, M in named.items() if k != "box_plate" and float((M.translate([sgn * (x_hit + 1.0), 0, 0]) ^ obst).volume()) > 0.001]
            extra = f" parts {hit}, others touching after 1 mm overtravel {after}"
        print(f"{name} X{sgn:+d}: first contact at nozzle X {sgn * x_hit:+.2f}{extra}")
    # rear: largest beam Y (at both X ends and mid X) before 1 mm of the stepper mounts / motor bodies
    rear = union(list(sm.values()) + [stepper_body(s, x_motor, y_motor, 1.0) for s in (-1, 1)])
    for xe in (-P.X_STOP_NOZZLE_X, 0.0, P.X_STOP_NOZZLE_X):
        yb = None
        for y in np.arange(140.0 - T._DY / 2.0, 200.0 - T._DY / 2.0, 0.25):
            if float((solid.translate([xe, float(y), 0]) ^ rear).volume()) > 0.01:
                yb = float(y - 0.25); break
        print(f"{name} rear: nozzle X {xe:+.1f}: beam Y clear of motors/mounts up to {yb} (stop today {P.Y_BUMPER_STRIKE_Y - 14.0:.2f}, Y rail end allows {P.Y_RAIL_Y1 - 22.7 + DY_CAR - 1.5:.2f})")
    yb_min = P.Y_RAIL_Y0 + 22.7 + DY_CAR
    v = sum(float((solid.translate([xe, yb_min, 0]) ^ ft).volume()) for xe in (-P.X_STOP_NOZZLE_X, P.X_STOP_NOZZLE_X))
    print(f"{name} front: overlap with front towers at beam Y {yb_min:.2f} (rail end), X ends: {v:.2f} mm3")
    b = to_trimesh(solid).bounds
    print(f"{name} envelope X {b[0][0]:.1f}..{b[1][0]:.1f} Y {b[0][1]:.1f}..{b[1][1]:.1f} Z {b[0][2]:.1f}..{b[1][2]:.1f}")
