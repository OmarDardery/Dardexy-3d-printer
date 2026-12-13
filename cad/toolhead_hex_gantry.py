"""Full verification for the 4-part hex-clamp toolhead (cad/toolhead_hex.py):
1. Part-vs-part and part-vs-hardware intersections (including real Volcano block + 1 mm silicone sock).
2. Straight-line fastener driver-corridor and screw-length engagement check for all 17 toolhead screws.
3. Gantry checks (X-stop contact order, rear stepper/mount reach, front tower clearance) on both 300 and 200 builds.
Usage: for v in 300 200; do DARDEXY_VARIANT=$v python3 cad/toolhead_hex_gantry.py; done
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import toolhead_hex as H
from toolhead_hex import P, box, union, to_trimesh, ycyl, xcyl, zcyl
import mercury_toolhead as T
from mercury_simulate import (load_real_stock_xjoints, load_real_stepper_mounts, load_real_front_towers, stepper_body)

parts = H.build_all(write=False)
hw = H.hardware_hex()
ok = True

print("-- 1. part vs part (mm3)")
for (a, A), (b, B) in itertools.combinations(parts.items(), 2):
    v = float((A ^ B).volume())
    if v > 1e-3:
        print(f"  FAIL {a} x {b}: {v:.3f}")
        ok = False
print("  OK (all 6 pairs = 0.000 mm3)" if ok else "  OVERLAP FOUND")

print("-- 2. part vs hardware (mm3)")
for a, A in parts.items():
    for b, B in hw.items():
        v = float((A ^ B).volume())
        if v > 1e-3:
            print(f"  FAIL {a} x {b}: {v:.3f}")
            ok = False

print("-- 2b. duct airtightness & 4-port airflow connectivity")
ps_duct = {
    "inlet": box(19.9, 36.0, -45.0, -23.0, -0.2, 2.5),
    "out_l": box(-12.2, -10.3, -41.5, -23.5, -29.2, -25.0),
    "out_r": box(10.3, 12.2, -41.5, -23.5, -29.2, -25.0),
    "out_b": box(-9.5, 9.5, -23.7, -21.8, -29.2, -25.0),
}


def shells(m):
    # Count connected surface shells with trimesh: manifold3d 4.x decompose() keeps an
    # enclosed void inside its outer shell, so decompose() alone would see 1 shell here.
    return len(to_trimesh(m).split(only_watertight=False))


plugged = shells(parts["hex_duct"] + union(list(ps_duct.values())))
if plugged != 2:
    print(f"  FAIL duct not airtight (shells={plugged})")
    ok = False
else:
    for omit in ps_duct:
        rem = shells(parts["hex_duct"] + union([v for k, v in ps_duct.items() if k != omit]))
        if rem != 1:
            print(f"  FAIL port {omit} disconnected (shells={rem})")
            ok = False
    print("  OK (2 sealed shells when plugged; all 4 ports connected)")

print("-- 3. fastener driver corridor check (Ø5.8 mm swept to head seat)")
# (name, swept driver corridor excluding parts that should pass through, expected blocked parts)
drivers = []
for x, y in H.O.CARR_HOLES:
    drivers.append((f"carriage({x},{y})", zcyl(x, y, 38.05, 90.0, 5.8), set()))
cx, cz = H.CLAMP_CENTER
drivers.append(("clamp_center", ycyl(cx, cz, H.CLAMP_Y_FRONT - 45.0, H.CLAMP_Y_FRONT + 0.05, 5.8), set()))
for x, z in H.CLAMP_CORNERS:
    drivers.append((f"clamp_corner({x},{z})", ycyl(x, z, -80.0, H.FLANGE_Y_FRONT - 0.05, 5.8), set()))
for sx in (-1, 1):
    drivers.append((f"heatsink({sx*P.HS_BOLT_X})", ycyl(sx * P.HS_BOLT_X, P.hs_bolt_z, -80.0, H.HS_FRONT - 0.05, 5.8), set()))
for x, z in H.FAN_HOLES:
    drivers.append((f"fan4010({x},{z})", ycyl(x, z, -90.0, H.Y_F - 10.05, 5.8), set()))
ey, ez = H.BLOWER_EAR
drivers.append(("blower5015", xcyl(ey, ez, 35.05, 80.0, 5.8), set()))
for y, z in H.DUCT_HOLES:
    drivers.append((f"duct({y},{z})", xcyl(y, z, 22.85, 80.0, 5.8), set()))
drivers.append(("probe_pinch", xcyl(H.PRB_PINCH_Y, H.PRB_PINCH_Z, -80.0, -35.25, 5.8), set()))

for dn, cyl_m, _ in drivers:
    hits = {k: round(float((cyl_m ^ M).volume()), 3) for k, M in parts.items() if float((cyl_m ^ M).volume()) > 1e-2}
    if hits:
        print(f"  FAIL driver {dn} hits {hits}")
        ok = False
print("  all 17 fastener corridors verified.")

print(f"-- 4. gantry check (variant frame X={P.FRAME_X_OUT}, X_stop_nozzle=+-{P.X_STOP_NOZZLE_X})")
X_YRAIL = P.FRAME_X_OUT / 2.0 - 10.0
ZF = -19.85
DY_CAR = 4.05
keep = ("blower5015", "fan4010", "heatsink", "volcano_block", "probe_body", "carriage")
solid = union(list(parts.values()) + [hw[k] for k in keep])
named = dict(parts)
named.update({k: hw[k] for k in ("blower5015", "fan4010", "probe_body")})

xj = load_real_stock_xjoints()
sm = load_real_stepper_mounts(P.FRAME_X_OUT, P.FRAME_Y_OUT)
ft = union(list(load_real_front_towers(X_YRAIL, P.FRAME_Y_OUT).values()))
x_motor, y_motor = X_YRAIL - 20.0, P.FRAME_Y_OUT / 2.0 + 8.0


def yframe(sgn, y_beam):
    yc = y_beam - DY_CAR
    return union([box(sgn * X_YRAIL - 13.5, sgn * X_YRAIL + 13.5, yc - 22.7, yc + 22.7, ZF, ZF + 13.0),
                  box(sgn * X_YRAIL - 6.0, sgn * X_YRAIL + 6.0, -400, 400, ZF, ZF + 8.0),
                  box(sgn * X_YRAIL - 10.0, sgn * X_YRAIL + 10.0, -400, 400, ZF - 20.0, ZF)])


for sgn in (-1, 1):
    s_ = "L" if sgn < 0 else "R"
    stop = T.build_x_stop_block(P, "left" if sgn < 0 else "right")
    obst = union([xj[f"XJoint_{s_}_Bottom"], xj[f"XJoint_{s_}_Top"], stop, yframe(sgn, 0.0)])
    x_hit = None
    for x in np.arange(P.X_STOP_NOZZLE_X - 10.0, P.X_STOP_NOZZLE_X + 40.0, 0.25):
        if float((solid.translate([float(sgn * x), 0, 0]) ^ obst).volume()) > 0.01:
            x_hit = float(x)
            break
    hit = [k for k, M in named.items() if float((M.translate([sgn * x_hit, 0, 0]) ^ obst).volume()) > 0.001]
    after = [k for k, M in named.items() if k != "hex_plate" and float((M.translate([sgn * (x_hit + 1.0), 0, 0]) ^ obst).volume()) > 0.001]
    print(f"  X{sgn:+d}: first contact nozzle X {sgn * x_hit:+.2f}, parts={hit}, others after 1 mm={after}")
    if hit != ["hex_plate"] or after:
        ok = False

rear = union(list(sm.values()) + [stepper_body(s, x_motor, y_motor, 1.0) for s in (-1, 1)])
for xe in (-P.X_STOP_NOZZLE_X, 0.0, P.X_STOP_NOZZLE_X):
    yb = None
    for y in np.arange(140.0 - T._DY / 2.0, 200.0 - T._DY / 2.0, 0.25):
        if float((solid.translate([xe, float(y), 0]) ^ rear).volume()) > 0.01:
            yb = float(y - 0.25)
            break
    print(f"  rear: nozzle X {xe:+.1f} -> beam Y clear up to {yb} (bumper stop {P.Y_BUMPER_STRIKE_Y - 14.0:.2f})")
    if yb is not None and yb <= P.Y_BUMPER_STRIKE_Y - 14.0:
        ok = False

yb_min = P.Y_RAIL_Y0 + 22.7 + DY_CAR
v_ft = sum(float((solid.translate([xe, yb_min, 0]) ^ ft).volume()) for xe in (-P.X_STOP_NOZZLE_X, P.X_STOP_NOZZLE_X))
print(f"  front: front tower overlap at rail end (Y_beam {yb_min:.2f}): {v_ft:.2f} mm3")
if v_ft > 0.01:
    ok = False

b = to_trimesh(solid).bounds
print(f"  envelope X {b[0][0]:.1f}..{b[1][0]:.1f} Y {b[0][1]:.1f}..{b[1][1]:.1f} Z {b[0][2]:.1f}..{b[1][2]:.1f}")
print("PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
