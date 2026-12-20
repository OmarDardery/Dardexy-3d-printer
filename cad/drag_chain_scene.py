"""Write an OpenSCAD scene of the installed drag chain (holder, 11 links, start) on the hex toolhead.

The loop uses joint angles 30/60/60/30 deg (pin lines 44 mm apart). With K_UPPER straight links behind the start tip
and the rest forward to the holder, the holder pin lands at Y_F + (K_UPPER - K_LOWER) * P, so the X beam sits at
that minus YH. Usage: python3 cad/drag_chain_scene.py K_UPPER > scene.scad  (K_UPPER 2..7 stays inside the X beam travel)
"""
import math
import sys

P, N, Y_F, ZU, ZL, YH = 22.0, 11, 15.0, 101.0, 57.0, 24.0
ROOT = __file__.rsplit("/cad/", 1)[0]
k1 = int(sys.argv[1]) if len(sys.argv) > 1 else 4
turns = [0.0] * (k1 - 1) + [30.0, 60.0, 60.0, 30.0] + [0.0] * N     # turn after link i (toward the loop)
pos, alpha, poses = [Y_F, ZU], 0.0, []
for i in range(N):
    poses.append((pos[:], alpha))
    a = math.radians(alpha)
    pos = [pos[0] + P * math.cos(a), pos[1] - P * math.sin(a)]
    alpha += turns[i]
y_h, z_h = pos
beam = y_h - YH
print(f"// K_UPPER {k1}: holder pin at Y {y_h:.2f}, Z {z_h:.2f} -> X beam at Y {beam:.2f}; final direction {alpha:.1f} deg")
print(f'include <{ROOT}/cad/drag_chain.scad>')
print('PART = "none";')
print(f"BEAM_Y = {beam:.3f};")
for (y, z), al in poses:
    a = math.radians(al)
    cy, sy = math.cos(a), math.sin(a)
    m = [[-1, 0, 0, 0], [0, cy, -sy, y], [0, -sy, -cy, z], [0, 0, 0, 1]]
    print(f"color(\"SteelBlue\") multmatrix({m}) link();")
print('color("Orange") translate([0, BEAM_Y, 0]) holder();')
print('color("Orange") start();')
for part in ("hex_plate", "hex_clamp", "hex_cover", "hex_duct"):
    print(f'color("Gainsboro") translate([0, BEAM_Y, 0]) import("{ROOT}/stl/toolhead_hex/{part}_installed.stl");')
print('color("DimGray") translate([-200, -10 + BEAM_Y, 0]) cube([400, 20, 20]);            // X beam (2020)')
print('color("DimGray") translate([-230, 200, -39.85]) cube([460, 20, 20]);              // rear top X 2020')
