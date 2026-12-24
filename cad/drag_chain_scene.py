"""Write an OpenSCAD scene of the installed drag chain: L start, Open Drag Chain 22.5 (downloaded separately), toolhead
mount on the hex toolhead, the rear top 2020 and the enclosure's centre standoff on it.

The top run leaves the start's female end piece (frame Y 187.9, hinge line Z 102.38) toward the front with S straight
links, the loop turns DOWN through 5 joints of 36 deg, and the bottom run comes back toward the rear to the toolhead's
male end piece (hinge line Z 53.6). The X beam lands where that end piece's socket pivot falls (minus YM = -55.2).

Usage: python3 cad/drag_chain_scene.py ODC_DIR [N] [S] > scene.scad
  ODC_DIR: folder with chain_link_225.stl, chain_link_225_end_female.stl, chain_link_225_end_male.stl
  (Printables 220142, CC BY-NC-SA 4.0, not in this repo). N links (default 28), S straight top links (default 14).
"""
import math
import os
import sys

import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
P, PIV_Y, Z_TAB, Z_SOCK = 15.85, 6.6, -19.35, -3.5
XC, YM, Y_F, ZT = 40.0, -55.2, 187.9, 47.0 + 6.6 + 48.78


def T(x, y, z):
    m = np.eye(4)
    m[:3, 3] = [x, y, z]
    return m


def Rx(deg):
    a = math.radians(deg)
    m = np.eye(4)
    m[1:3, 1:3] = [[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]
    return m


def joint(deg):
    """Next piece's frame from this piece's frame: this piece's tab pivot holds the next piece's socket."""
    return T(0, PIV_Y, Z_TAB) @ Rx(deg) @ T(0, -PIV_Y, -Z_SOCK)


def chain(n, s):
    w = np.eye(4)
    w[:3, :3] = [[1, 0, 0], [0, 0, 1], [0, -1, 0]]       # file x -> X, file y -> -Z (open side down), file z -> +Y
    w[:3, 3] = [XC, Y_F - Z_TAB, ZT + PIV_Y]
    angles = [0.0] * s + [36.0] * 5 + [0.0] * (n + 1 - s - 5)
    poses, m = [], w
    for a in angles:
        m = m @ joint(a)
        poses.append(m)
    return w, poses[:-1], poses[-1]                       # start end piece, links, toolhead end piece


def mat(m):
    return "[" + ", ".join("[" + ", ".join(f"{v:.5f}" for v in row) + "]" for row in m) + "]"


if __name__ == "__main__":
    odc = os.path.abspath(sys.argv[1])
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 28
    s = int(sys.argv[3]) if len(sys.argv) > 3 else 14
    wf, links, wm = chain(n, s)
    sock = wm @ np.array([0, PIV_Y, Z_SOCK, 1.0])
    beam = sock[1] - YM
    print(f"// N {n}, S {s}: toolhead socket pivot at Y {sock[1]:.2f}, Z {sock[2]:.2f} -> X beam at Y {beam:.2f}")
    print(f'include <{ROOT}/cad/drag_chain.scad>')
    print(f'PART = "none"; ODC = "{odc}";')
    print(f"BEAM_Y = {beam:.3f};")
    print(f'color("Orange") multmatrix({mat(wf)}) odc("_end_female");')
    for m in links:
        print(f'color("SteelBlue") multmatrix({mat(m)}) odc("");')
    print(f'color("Orange") multmatrix({mat(wm)}) odc("_end_male");')
    print('color("Tomato") start();')
    print('color("Tomato") translate([0, BEAM_Y, 0]) mount();')
    for part in ("hex_plate", "hex_clamp", "hex_cover", "hex_duct"):
        print(f'color("Gainsboro") translate([0, BEAM_Y, 0]) import("{ROOT}/stl/toolhead_hex/{part}_installed.stl");')
    print('color("DimGray") translate([-200, -10 + BEAM_Y, 0]) cube([400, 20, 20]);')   # X beam
    print('color("DimGray") translate([-230, 200, -39.85]) cube([460, 20, 20]);')       # rear top X 2020
    print('color("DimGray") translate([-18.8, 220, -39.85]) cube([37.6, 36, 20]);')     # enclosure centre standoff
