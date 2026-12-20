"""Write an OpenSCAD scene of the installed drag chain (start bracket, N links, end holder) on the hex toolhead.

The bottom run leaves the start bracket (frame Y 212, pin Z 13) toward the back, the loop turns UP through joint angles
30/60/60/30 deg (pin lines 44 mm apart) and the top run comes forward to the end holder (pin Z 57). With K_BOTTOM
straight links behind the start and the rest on top, the holder pin lands at Y 212 + (2 K_BOTTOM - N + 3) * 22,
and the X beam sits at that minus 24. Usage: python3 cad/drag_chain_scene.py N K_BOTTOM > scene.scad
"""
import math
import os
import sys

P, Y_F, ZB, YH = 22.0, 212.0, 13.0, 24.0
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
n = int(sys.argv[1]) if len(sys.argv) > 1 else 18
k1 = int(sys.argv[2]) if len(sys.argv) > 2 else 3
turns = [0.0] * (k1 - 1) + [30.0, 60.0, 60.0, 30.0] + [0.0] * n     # turn after link i (up, toward the loop)
pos, alpha, poses = [Y_F, ZB], 0.0, []
for i in range(n):
    poses.append((pos[:], alpha))
    a = math.radians(alpha)
    pos = [pos[0] + P * math.cos(a), pos[1] + P * math.sin(a)]
    alpha += turns[i]
beam = pos[0] - YH
print(f"// N {n}, K_BOTTOM {k1}: holder pin at Y {pos[0]:.2f}, Z {pos[1]:.2f} -> X beam at Y {beam:.2f}; "
      f"loop back edge at Y {max(p[0][0] for p in poses) + P * 0.5 + 7:.1f}")
print(f'include <{ROOT}/cad/drag_chain.scad>')
print('PART = "none";')
print(f"BEAM_Y = {beam:.3f};")
for (y, z), al in poses:
    a = math.radians(al)
    c, s = math.cos(a), math.sin(a)
    print(f'color("SteelBlue") multmatrix({[[1, 0, 0, 0], [0, c, -s, y], [0, s, c, z], [0, 0, 0, 1]]}) link();')
print('color("Orange") translate([0, BEAM_Y, 0]) holder();')
print('color("Orange") start();')
for part in ("hex_plate", "hex_clamp", "hex_cover", "hex_duct"):
    print(f'color("Gainsboro") translate([0, BEAM_Y, 0]) import("{ROOT}/stl/toolhead_hex/{part}_installed.stl");')
print('color("DimGray") translate([-200, -10 + BEAM_Y, 0]) cube([400, 20, 20]);')
print('color("DimGray") translate([-230, 200, -39.85]) cube([460, 20, 20]);')
