"""ZeroG Mercury One.1 + HyperCube 300 V2 (3x MGN12H) — toolhead CAD (Rev 20.6: E34M1 toolhead + own mounts, remixed for hardware sold in Egypt).

Coordinate system (installed toolhead local frame, mm):
  X = 0    : nozzle & MGN12H carriage centerline (+X = right, -X = left)
  Y = 0    : 2020 X-gantry beam centerline (-Y = front, +Y = rear)
  Z = 0    : bottom face of the 2020 X-gantry beam (+Z = up)

Mercury One.1 belt datums (from ZeroG `mercury_235_assembly.step`):
  - 2020 X-Gantry Beam : Y = [-10.0, +10.0], Z = [0.0, +20.0]
  - MGN12H Rail        : Y = [-6.0, +6.0],   Z = [+20.0, +28.0]
  - MGN12H Carriage    : X = [-22.7, +22.7], Y = [-13.5, +13.5], Z = [+23.0, +33.0]
  - Belt Y-Plane       : Y = [-21.58, -20.20] (center Y_BELT = -20.890 mm, teeth face -Y)
  - Lower Belt A       : Z = [+2.0, +8.0]    (center Z_BELT_A = +5.000 mm)
  - Upper Belt B       : Z = [+12.0, +18.0]  (center Z_BELT_B = +15.000 mm)

Rev 19 toolhead:
  E34M1 (EVA 3 for Mercury One.1, Jonathan Harper, CC BY-NC-SA 4.0): Front (basic) with 2 belt grabbers,
  Top (sensorless, no endstop), Rear Inlet (single 5015), Dual Horns. Placed by cad/e34m1_import.py into
  stl/toolhead/e34m1/installed/; print files in stl/toolhead/e34m1/print/. Remix (19.1): the Front's and Horns'
  insert holes are re-bored for M3 x 4.25 OD x 4 inserts (Flux 25583); every screw is a length Flux stocks.
  Own parts (this file, also CC BY-NC-SA 4.0 since they are made for E34M1):
    1. toolhead_hotend_mount.stl — CR-10 heatsink (Volcano) mount for the Front's hotend bay, 4010 on its face
    2. toolhead_probe_mount.stl  — M12 inductive probe clamp on the Front's ABL side-mount holes
    3. toolhead_bowden_cap.stl   — PTFE clamp (M3x12 pinch, no coupler) on the Front's drive-mount inserts
Also: y_homing_bumper_left/right.stl, idler_bushing_5to3_30mm_x8.stl (frame parts).

Usage:
  python3 cad/mercury_toolhead.py
"""
from dataclasses import dataclass, asdict
import json
import math
import os
import numpy as np
import manifold3d as m3
import sys
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import variants as _variants

SEG = 96
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E34M1_DIR = os.path.join(ROOT, "stl", "toolhead", "e34m1")
E34M1_PARTS = ("e34m1_front", "e34m1_belt_grabbers", "e34m1_top", "e34m1_rear_inlet", "e34m1_dual_horns")


_V = _variants.active()
_DX, _DY = _V['dx'], _V['dy']   # 200 variant: frame 100 mm shorter in X and Y


@dataclass
class ToolheadParams:
    # --- Official Mercury One.1 datums (measured from mercury_235_assembly.step) ---
    CARRIAGE_X: float = 45.4
    CARRIAGE_Y: float = 27.0
    CARRIAGE_Z0: float = 23.0
    CARRIAGE_Z1: float = 33.0

    Y_BELT: float = -20.890       # Belt centerline (runs -21.580 .. -20.200; teeth face -Y)
    BELT_T: float = 1.380         # GT2 belt thickness
    BELT_W: float = 6.000         # GT2 belt width
    Z_BELT_A: float = 5.000       # Lower Belt A center (+2.0 .. +8.0)
    Z_BELT_B: float = 15.000      # Upper Belt B center (+12.0 .. +18.0)

    # --- Fasteners (Bambu Lab X1C, 0.4 mm nozzle). Inserts: M3 x 4.25 OD x 4 L (Flux 25583), sold in Egypt ---
    M3_CLEAR_D: float = 3.40
    M3_SHCS_HEAD_D: float = 5.50
    M3_SHCS_HEAD_H: float = 3.00
    M3_NUT_PRESS_AF: float = 5.55
    M3_NUT_H: float = 2.60
    M3_INSERT_D: float = 3.95     # hole for the 4.25 OD insert (same as the remixed E34M1 Front)
    M3_TIP_D: float = 3.30        # screw-tip clearance past an insert
    M3_INSERT_DEPTH: float = 4.60

    # --- E34M1 Front interfaces (measured on the placed Front, this frame) ---
    FRONT_Y0: float = -48.15      # Front's front face = hotend-mount face = 4010 rear face
    BAY_Z1: float = 37.60         # 0.2 mm under the Front's deck (deck Z 37.8 .. 43.0)
    DECK_Z: float = 43.0          # deck top; 4 inserts (Z 38.9 .. 43) for drive mounts
    DECK_HOLES: tuple = ((-14.0, -43.65), (14.0, -43.65), (-10.0, -25.65), (10.0, -25.65))
    SIDE_HOLE_Y: float = -40.15   # hotend-mount side screws: M3 through both side walls (X +-22 .. +-19.9)
    SIDE_HOLE_Z: tuple = (13.4, 21.4)  # (the Front also has Z 5.4: its hex-key path is under the probe arm)
    ABL_HOLE_Y: float = -32.49    # ABL side mount: 2x M3 into inserts in the Front's left wall (X -22)
    ABL_HOLE_Z: tuple = (-5.0, 15.0)
    FRONT_LEFT_X: float = -22.0
    GRABBER_X: float = 25.0       # belts leave the E34M1 belt grabbers at X +-25.0
    BAY_Y1: float = -21.30        # mount back face, 0.4 mm short of the Front's rear vent grid (Y -20.9 .. -18.3)
    FRONT_WALL_HOLES: tuple = ((-40.15, 5.4, (-1, 1)), (-40.15, 13.4, (-1, 1)), (-40.15, 21.4, (-1, 1)),
                               (-32.49, -5.0, (-1,)), (-32.49, 15.0, (-1,)),
                               (-24.92, -1.65, (-1, 1)), (-24.92, 21.55, (-1, 1)), (-25.6, 4.95, (-1, 1)),
                               (-25.6, 14.95, (-1, 1)), (-20.25, 4.95, (-1, 1)), (-20.25, 14.95, (-1, 1)))

    # --- Hotend: Creality CR-10 heatsink (20 x 12 x 27) + bimetal heatbreak + Volcano block ---
    NOZZLE_X: float = 0.0
    NOZZLE_Y: float = -34.64      # the Front's PTFE hole axis
    NOZZLE_TIP_Z: float = -30.5   # 0.96 mm below the Dual Horns (Z -29.54)
    HS_W: float = 20.0
    HS_D: float = 12.0
    HS_H: float = 27.0            # tip + 27 .. tip + 54
    HS_BOLT_X: float = 7.0        # 2x M3x16 along +Y through the top block (4 mm under its top)
    HS_SCREW_L: float = 16.0
    MOUNT_Z0: float = -1.2        # bottom of the hotend mount, 0.27 mm over the Dual Horns (top Z -1.47)
    SIDE_SCREW_L: float = 8.0     # Front side walls -> mount inserts (E34M1 uses M3x6; Flux stocks M3x8)

    # --- 4010 heatsink fan on the mount face (Y -58.15 .. -48.15) ---
    FAN_Z_CTR: float = 18.5        # moves with the hotend (Rev 19.1: +1.5)
    FAN_HOLE_DXY: float = 32.0
    FAN_SCREW_L: float = 16.0     # through the 10 mm fan into inserts in the mount face (tip bore past them)

    # --- M12 inductive probe (Rev 20.3: low C-clamp at the Front's front-left corner + radial M3x8) ---
    PROBE_X: float = -28.5        # 0.5 mm off the Front's left wall (X -22) and the hotend mount's side screw
    PROBE_Y: float = -49.3        # just in front of the side screws' hex-key path (Y -40.15 +- 2.9); 2.5 mm off the 4010
    PROBE_TIP_ABOVE_NOZZLE: float = 2.0
    PROBE_BORE_D: float = 12.3
    PROBE_OUTER_D: float = 21.0
    PROBE_RING_Z: tuple = (-18.0, 6.0)   # 24 mm clamp, 10.5 mm above the probe tip: between the Dual Horns (Z < -20) and the side screws' key paths (Z >= 10.5)
    PROBE_WEB_Z0: float = -13.0          # plate + web start here: lower, they would hit the Dual Horns
    PROBE_CLAMP_X_OUT: float = -41.0     # outer face of the screw boss
    PROBE_CLAMP_Z: float = -6.0          # radial M3x8 pushes the probe onto the C-clamp's lips
    PROBE_SCREW_L: float = 8.0
    PROBE_BODY_L: float = 72.0    # thread + body + cable gland (LJ12A3-4-Z/BX class)
    PLATE_T: float = 4.0
    PLATE_Y1: float = -28.9       # plate rear edge: 0.4 mm in front of the left belt grabber (Y -28.48)
    PLATE_Y0: float = -36.9       # plate front edge: the hex key for the mount's side screw (Y -40.15) passes in front

    # --- Bowden cap ---
    CAP_T: float = 4.0
    CAP_BOSS_D: float = 13.5
    CAP_BOSS_H: float = 11.0
    PTFE_D: float = 4.3           # PTFE bore through the plate
    PTFE_CLAMP_D: float = 4.1     # clamped section of the boss (4.0 OD tube)
    CAP_PINCH_DY: float = 5.0     # M3x12 pinch axis in front of the PTFE axis

    # --- Rear Y sensorless homing stops (frame parts) ---
    X_STOP_NOZZLE_X: float = 156.25 - _DX / 2.0   # sensorless X stops: nozzle X at contact (+-), the E34M1 Top's side hits
    X_STOP_Y: tuple = (-16.0, -10.0)  # stop block on the X beam's front face (beam Y -10), in front of the carriage
    X_STOP_BUMPER_Z: tuple = (34.0, 42.5)  # bumper above the carriage (top Z 33), on the Top's flat side (X +-22)
    X_STOP_X1: float = 192.0 - _DX / 2.0          # outer end (the X-joints start at |X| 195.5)
    # Rev 20.6: frame 460 x 440 outer (420 mm X / 400 mm Y between the corner uprights): front towers at
    # Y -220, rear stepper towers' front face at +195. 350 mm Y rails 4.5 mm forward of Rev 18 so the E34M1 Rear
    # Inlet clears the rear stepper mounts; the front towers allow 4.6 mm at the front.
    FRAME_X_OUT: float = 460.0 - _DX
    X_RAIL_LEN: float = 375.0 - _DX
    FRAME_Y_OUT: float = 440.0 - _DY
    Y_RAIL_Y0: float = -160.0 + _DY / 2.0
    Y_RAIL_Y1: float = 190.0 - _DY / 2.0
    Y_BUMPER_STRIKE_Y: float = 175.35 - _DY / 2.0 # +Y stop at Y_beam 161.35: at the X ends the Rear Inlet / 5015 stay 1 mm
                                      # off the rear stepper mounts (soft limit 160.85)
    Y_BUMPER_REAR_Y: float = 195.00 - _DY / 2.0   # braced against the rear stepper towers' front face (FRAME_Y_OUT / 2 - 25)
    Y_BUMPER_X_INB0: float = 14.5
    Y_BUMPER_X_INB1: float = 23.0
    Y_BUMPER_PAD_Z1: float = 26.5

    @property
    def hs_z0(self):
        return self.NOZZLE_TIP_Z + 27.0

    @property
    def hs_z1(self):
        return self.hs_z0 + self.HS_H

    @property
    def hs_bolt_z(self):
        return self.hs_z1 - 4.0

    @property
    def hs_y(self):
        """(front, back) faces of the heatsink."""
        return self.NOZZLE_Y - self.HS_D / 2.0, self.NOZZLE_Y + self.HS_D / 2.0

    @property
    def fan_holes(self):
        h = self.FAN_HOLE_DXY / 2.0
        return [(self.NOZZLE_X + sx * h, self.FAN_Z_CTR + sz * h) for sx in (-1, 1) for sz in (-1, 1)]

    @property
    def side_tip_x(self):
        """|X| the side-screw tip bores reach: 0.75 mm past the tip (head face at the Front's wall, |X| 22.05)."""
        return 22.05 - self.SIDE_SCREW_L - 0.75

    @property
    def fan_tip_y(self):
        return self.FRONT_Y0 - 10.0 + self.FAN_SCREW_L + 0.75

    @property
    def cap_pinch(self):
        """(y, z) of the Bowden cap's M3x12 pinch screw (runs along X, head at -X, nut at +X)."""
        return self.NOZZLE_Y - self.CAP_PINCH_DY, self.DECK_Z + self.CAP_T + 6.5   # key path clears the deck screw heads

    @property
    def probe_screw(self):
        """Radial clamp screw along +X: (y, z, head face X, (nut X0, X1)). The nut sits in a pocket that opens into
        the bore (pressed in from the bore before the probe goes in); installed, the tip is 0.1 mm off the probe."""
        bore = self.PROBE_X - self.PROBE_BORE_D / 2.0
        nut1 = bore - 0.15
        head = self.PROBE_X - 6.0 - 0.1 - self.PROBE_SCREW_L
        return self.PROBE_Y, self.PROBE_CLAMP_Z, head, (nut1 - self.M3_NUT_H, nut1)

    @property
    def probe_tip_z(self):
        return self.NOZZLE_TIP_Z + self.PROBE_TIP_ABOVE_NOZZLE


# --------------------------------------------------------------------------- primitives
def box(x0, x1, y0, y1, z0, z1):
    return m3.Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])


def zcyl(x, y, z0, z1, d, seg=SEG):
    return m3.Manifold.cylinder(z1 - z0, d / 2.0, d / 2.0, seg).translate([x, y, z0])


def ycyl(x, z, y0, y1, d, seg=SEG):
    return m3.Manifold.cylinder(y1 - y0, d / 2.0, d / 2.0, seg).rotate([-90, 0, 0]).translate([x, y0, z])


def xcyl(y, z, x0, x1, d, seg=SEG):
    return m3.Manifold.cylinder(x1 - x0, d / 2.0, d / 2.0, seg).rotate([0, 90, 0]).translate([x0, y, z])


def hex_prism_y(x, z, y0, y1, af, flat_top=True):
    r = af / math.sqrt(3.0)
    c = m3.Manifold.cylinder(y1 - y0, r, r, 6)
    # cylinder(6) already has flats at Y=+-af/2; rotate(-90 around X) maps Y -> -Z,
    # giving true horizontal flats at Z=+-af/2 when flat_top=True!
    if not flat_top:
        c = c.rotate([0, 0, 30])
    return c.rotate([-90, 0, 0]).translate([x, y0, z])


def hex_prism_x(y, z, x0, x1, af, flat_top=True):
    r = af / math.sqrt(3.0)
    c = m3.Manifold.cylinder(x1 - x0, r, r, 6)
    if flat_top:
        c = c.rotate([0, 0, 30])
    return c.rotate([0, 90, 0]).translate([x0, y, z])


def teardrop_y(x, z, y0, y1, d, up_z=-1.0, seg=SEG):
    r = d / 2.0
    tip = m3.Manifold.cylinder(y1 - y0, 0.02, 0.02, 8).rotate([-90, 0, 0]).translate(
        [x, y0, z + up_z * r * math.sqrt(2.0)])
    return m3.Manifold.batch_hull([ycyl(x, z, y0, y1, d, seg), tip])


def teardrop_x(y, z, x0, x1, d, up_z=-1.0, seg=SEG):
    r = d / 2.0
    tip = m3.Manifold.cylinder(x1 - x0, 0.02, 0.02, 8).rotate([0, 90, 0]).translate(
        [x0, y, z + up_z * r * math.sqrt(2.0)])
    return m3.Manifold.batch_hull([xcyl(y, z, x0, x1, d, seg), tip])


def prism_x(x0, x1, pts_yz):
    return m3.Manifold.hull_points([[x, y, z] for x in (x0, x1) for (y, z) in pts_yz])


def prism_y(y0, y1, pts_xz):
    return m3.Manifold.hull_points([[x, y, z] for y in (y0, y1) for (x, z) in pts_xz])


def union(parts):
    return m3.Manifold.batch_boolean(parts, m3.OpType.Add)


def to_trimesh(M):
    mesh = M.to_mesh()
    return trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3], np.asarray(mesh.tri_verts), process=False)


def drop_to_bed(M):
    b = M.bounding_box()
    return M.translate([-(b[0] + b[3]) / 2.0, -(b[1] + b[4]) / 2.0, -b[2]])





# --------------------------------------------------------------------------- E34M1 parts (placed, read-only)
def from_trimesh(t):
    return m3.Manifold(m3.Mesh(vert_properties=np.asarray(t.vertices, np.float32),
                               tri_verts=np.asarray(t.faces, np.uint32)))


def load_e34m1(name):
    """Placed E34M1 part (installed frame) as a Manifold."""
    M = from_trimesh(trimesh.load(os.path.join(E34M1_DIR, "installed", name + ".stl")))
    if M.status() != m3.Error.NoError:
        raise RuntimeError(f"{name}: not a closed manifold ({M.status()})")
    return M


def _grow(M, r):
    """Approximate outward offset: union of 18 translated copies (enough for a fit clearance of a few 0.1 mm)."""
    dirs = [(sx * r, 0, 0) for sx in (-1, 1)] + [(0, sy * r, 0) for sy in (-1, 1)] + [(0, 0, sz * r) for sz in (-1, 1)]
    q = r / math.sqrt(2.0)
    dirs += [(a, b, 0) for a in (-q, q) for b in (-q, q)] + [(a, 0, c) for a in (-q, q) for c in (-q, q)] + \
            [(0, b, c) for b in (-q, q) for c in (-q, q)]
    return union([M] + [M.translate(list(d)) for d in dirs])


def hotend_bay(P: ToolheadParams, front=None, fit=0.3):
    """Free space inside the Front's hotend bay that the mount can be pushed up into from below (fit clearance to
    every Front and belt-grabber face, nothing under a Front feature), Z MOUNT_Z0 .. BAY_Z1,
    ending in front of the Front's rear vent grid. The plugs it would put into the Front's side holes are cut
    off at the wall (each hole: from the wall's inner face outward)."""
    front = front or load_e34m1("e34m1_front")
    region = box(-21.9, 21.9, P.FRONT_Y0, P.BAY_Y1, P.MOUNT_Z0, P.BAY_Z1)
    obst = (_grow(front, fit) + _grow(load_e34m1("e34m1_belt_grabbers"), fit)) ^ \
        box(-23.0, 23.0, P.FRONT_Y0 - 1.0, P.BAY_Y1 + 1.0, P.MOUNT_Z0 - 1.0, P.BAY_Z1 + 0.5)
    # the mount is pushed up into the Front from below: mount material above a Front / grabber feature would
    # pass through it, so each feature's footprint is cut from the bay upward (0.5 mm Z bands; the deck above
    # BAY_Z1 is the stop)
    shadow = []
    zt = P.BAY_Z1 + 1.0
    for z in np.arange(P.MOUNT_Z0 - 0.5, P.BAY_Z1 - 0.5, 0.5):    # (the deck, Z >= BAY_Z1 - fit, is the stop)
        band = obst ^ box(-23.0, 23.0, P.FRONT_Y0 - 1.0, P.BAY_Y1 + 1.0, float(z), float(z) + 0.5)
        if band.volume() > 1e-6:
            shadow.append(m3.Manifold.extrude(band.project(), zt - float(z)).translate([0.0, 0.0, float(z)]))
    free = region - obst - union(shadow)
    ft = to_trimesh(front)
    plugs = []
    for y, z, sides in P.FRONT_WALL_HOLES:
        for sx in sides:
            o = np.array([[P.NOZZLE_X, y, z + 3.0], [P.NOZZLE_X, y, z - 3.0]])   # beside the hole: wall inner face
            loc, ri, _ = ft.ray.intersects_location(o, np.array([[sx, 0.0, 0.0]] * 2))
            if len(loc) == 0:
                continue
            xin = min(abs(l[0]) for l in loc)
            plugs.append(xcyl(y, z, min(sx * (xin - fit - 0.05), sx * 23.0), max(sx * (xin - fit - 0.05), sx * 23.0), 5.6))
    free = free - union(plugs)
    pieces = sorted(free.decompose(), key=lambda m: -m.volume())
    return pieces[0]


# --------------------------------------------------------------------------- own part 1: CR-10 hotend mount
def build_hotend_mount(P: ToolheadParams, front=None):
    """Fills the Front's hotend bay. CR-10 heatsink goes up into its pocket from below and is held by 2x M3x16
    along +Y through the top block into inserts behind it (tip bores clear both 10 mm and 12 mm CR-10 heatsinks);
    the 4010 blows through a funnel onto the fins and exhausts out the Front's rear honeycomb vent. A 45-deg
    bottom-front relief arch gives 7.3 mm vertical headroom above the front-facing Volcano cartridge/thermistor
    under a 1.6 mm solid heat shield, and a front-right cable rib with 2 zip-tie loops routes leads upward beside
    the 4010. 4 side inserts take the Front's side screws (M3x8, tip bores past the inserts). Prints upright
    (bottom on the bed): pocket and coupler bore vertical, funnel roof ~20 deg off vertical."""
    nx, ny = P.NOZZLE_X, P.NOZZLE_Y
    hf, hb = P.hs_y
    z0, z1 = P.MOUNT_Z0, P.BAY_Z1
    body = hotend_bay(P, front)
    rib = box(21.2, 26.0, P.FRONT_Y0, -45.40, z0, 36.5)           # front-right cable rib (ahead of Front side wall)
    body = union([body, rib])
    fin_top = P.hs_z1 - 8.0                                       # top block = upper 8 mm of the heatsink
    arch_top = 1.8                                                # 7.3 mm headroom above Volcano top (Z -5.5) for vertical leads
    fin_bot = arch_top + 1.6                                      # 1.6 mm solid PETG heat shield above wire arch
    wire_arch_xz = [[-8.5, z0 - 1.0], [12.0, z0 - 1.0], [12.0, z0], [9.0, arch_top], [-5.5, arch_top], [-8.5, z0]]
    plenum_xz = [[-9.0, z0 - 1.0], [9.0, z0 - 1.0], [9.0, 9.5], [3.0, 15.5], [-3.0, 15.5], [-9.0, 9.5]]
    exhaust_xz = [[-9.0, z0 + 2.0], [9.0, z0 + 2.0], [9.0, 9.5], [3.0, 15.5], [-3.0, 15.5], [-9.0, 9.5]]
    cuts = [
        box(nx - 10.25, nx + 10.25, hf - 0.25, hb + 0.25, z0 - 1.0, P.hs_z1 + 0.2),        # heatsink pocket
        # funnel: fan bore (37 mm) at the face -> fin window at the heatsink front
        m3.Manifold.batch_hull([ycyl(nx, P.FAN_Z_CTR, P.FRONT_Y0 - 1.0, P.FRONT_Y0 + 0.5, 37.0),
                                box(nx - 10.0, nx + 10.0, hf - 0.3, hf - 0.2, fin_bot, fin_top)])
        ^ box(-30, 30, P.FRONT_Y0 - 2.0, hf, fin_bot, fin_top + 18.0),
        prism_y(P.FRONT_Y0 - 1.0, hf + 0.1, wire_arch_xz),                                 # Volcano wire-exit headroom arch (7.3 mm above block)
        prism_y(hb, hb + 2.3, plenum_xz),                                                  # rear fin plenum (clears Volcano)
        prism_y(hb + 2.0, P.BAY_Y1 + 1.0, exhaust_xz),                                     # arched exhaust to Front vent
        zcyl(nx, ny, P.hs_z1, z1 + 1.0, 14.0),                                             # coupler bore
        box(22.1, 24.3, P.FRONT_Y0 - 1.0, -44.5, 8.0, 12.5),                               # lower right zip-tie loop (heater + thermistor)
        box(22.1, 24.3, P.FRONT_Y0 - 1.0, -44.5, 27.5, 32.0),                              # upper right zip-tie loop (heater + thermistor + 4010)
    ]
    for sx in (-1, 1):
        x = nx + sx * P.HS_BOLT_X
        cuts += [teardrop_y(x, P.hs_bolt_z, P.FRONT_Y0 - 1.0, hf, 6.5, up_z=+1.0),        # self-supporting driver bore
                 ycyl(x, P.hs_bolt_z, hb, hb + P.M3_INSERT_DEPTH, P.M3_INSERT_D),          # insert behind the heatsink
                 ycyl(x, P.hs_bolt_z, hb + P.M3_INSERT_DEPTH - 0.1, P.BAY_Y1 + 1.0, P.M3_TIP_D)]  # tip bore (10/12 mm heatsink)
        for z in P.SIDE_HOLE_Z:                                                            # side inserts (horizontal)
            xf = sx * 19.65
            cuts.append(xcyl(P.SIDE_HOLE_Y, z, min(xf, xf - sx * P.M3_INSERT_DEPTH) - (0.5 if sx < 0 else 0.0),
                             max(xf, xf - sx * P.M3_INSERT_DEPTH) + (0.5 if sx > 0 else 0.0), P.M3_INSERT_D))
            cuts.append(xcyl(P.SIDE_HOLE_Y, z, *sorted([xf - sx * (P.M3_INSERT_DEPTH - 0.1), sx * P.side_tip_x]), P.M3_TIP_D))
    for x, z in P.fan_holes:                                                               # 4010 inserts in the face
        cuts.append(ycyl(x, z, P.FRONT_Y0 - 1.0, P.FRONT_Y0 + P.M3_INSERT_DEPTH, P.M3_INSERT_D))
        cuts.append(ycyl(x, z, P.FRONT_Y0 + P.M3_INSERT_DEPTH - 0.1, P.fan_tip_y, P.M3_TIP_D))
    M = body - union(cuts)
    pieces = sorted(M.decompose(), key=lambda m: -m.volume())
    if len(pieces) > 1 and pieces[1].volume() > 1.0:
        raise RuntimeError(f"hotend mount splits: {[round(p.volume(), 1) for p in pieces]}")
    return pieces[0]


# --------------------------------------------------------------------------- own part 2: M12 probe mount
def build_probe_mount(P: ToolheadParams):
    """Rev 20.3: plate on the Front's left face (2x M3x8 into the Front's ABL inserts) carrying a 24 mm
    C-clamp low down (10.5 mm above the probe tip), tight against the Front's front-left corner. The bore opens toward the Front (+X); one radial M3x8
    from the outside (nut pressed into a pocket at the bore) pushes the probe onto the clamp's lips.
    Prints on its inner face (X -22.05: plate and clamp coplanar): bore horizontal with a teardrop roof."""
    px, py = P.PROBE_X, P.PROBE_Y
    rz0, rz1 = P.PROBE_RING_Z
    xi = P.FRONT_LEFT_X - 0.05                     # plate inner face = clamp face toward the Front
    xo = xi - P.PLATE_T
    hy = P.ABL_HOLE_Y
    r = P.PROBE_OUTER_D / 2.0
    wz0, wz1 = P.PROBE_WEB_Z0, max(rz1, P.ABL_HOLE_Z[1] + 4.0)
    plate = box(xo, xi, P.PLATE_Y0, P.PLATE_Y1, wz0, wz1)
    clamp = m3.Manifold.batch_hull([zcyl(px, py, rz0, rz1, 2.0 * r),
                                    box(P.PROBE_CLAMP_X_OUT, px, py - 5.0, py + 5.0, rz0, rz1)])
    web = m3.Manifold.batch_hull([box(px - 2.0, xi, py, py + 1.0, wz0, rz1),
                                  box(xo, xi, P.PLATE_Y0, P.PLATE_Y0 + 6.0, wz0, rz1)])
    M = union([plate, clamp, web]) ^ box(-80.0, xi, -80.0, 0.0, -40.0, 60.0)
    y, z, head, (n0, n1) = P.probe_screw
    rb = P.PROBE_BORE_D / 2.0
    tear = m3.Manifold.batch_hull([zcyl(px, py, rz0 - 1.0, rz1 + 1.0, P.PROBE_BORE_D),            # roof toward -X (up in print)
                                   box(px - rb * 1.414 - 0.01, px - rb * 1.414, py - 0.01, py + 0.01, rz0 - 1.0, rz1 + 1.0)])
    cuts = [tear,
            box(px, xi + 1.0, py - 4.0, py + 4.0, rz0 - 1.0, rz1 + 1.0),                           # open +X C-clamp slot
            xcyl(y, z, P.PROBE_CLAMP_X_OUT - 1.0, px, P.M3_CLEAR_D),
            hex_prism_x(y, z, n0, px, P.M3_NUT_PRESS_AF)]                                        # nut, from the bore
    for zz in P.ABL_HOLE_Z:
        cuts.append(xcyl(hy, zz, xo - 1.0, xi + 1.0, P.M3_CLEAR_D))
        cuts.append(xcyl(hy, zz, -80.0, xo, P.M3_SHCS_HEAD_D + 1.0))   # head + hex-key pocket through the web
    M = M - union(cuts)
    pieces = sorted(M.decompose(), key=lambda m: -m.volume())
    if len(pieces) > 1 and pieces[1].volume() > 1.0:
        raise RuntimeError(f"probe mount splits: {[round(q.volume(), 1) for q in pieces]}")
    return pieces[0]


# --------------------------------------------------------------------------- own part 3: Bowden cap
def build_bowden_cap(P: ToolheadParams):
    """Plate on the Front's deck (4x M3x8 into the drive-mount inserts) with a split boss that clamps the 4 mm
    PTFE tube (M3x12 + nut across the slot, as the probe ring): takes the tube's side load off the heatsink
    coupler, no PC4 fitting needed. Side deck-edge ears (X +-18..+-22) add bridged zip-tie loops for the
    hotend/4010 (+X) and probe (-X) harnesses into e34m1_top's cable slots. Prints plate down (slot vertical,
    screw hole, nut pocket, and 4 mm zip-tie bridges horizontal)."""
    xs = [h[0] for h in P.DECK_HOLES]
    ys = [h[1] for h in P.DECK_HOLES]
    nx, ny = P.NOZZLE_X, P.NOZZLE_Y
    z0, z1 = P.DECK_Z, P.DECK_Z + P.CAP_T
    ztop = z1 + P.CAP_BOSS_H
    sy, sz = P.cap_pinch
    plate = box(min(xs) - 4.0, max(xs) + 4.0, min(ys) - 4.0, max(ys) + 4.0, z0, z1)
    plate = plate - union([box(-30, 30, -30.5, -10, z0 - 1, z1 + 1) - box(-14.0, 14.0, -30.5, -10, z0 - 2, z1 + 2)])
    ears_cable = union([box(17.9, 22.0, -39.5, -32.5, z0, z1),
                        box(-22.0, -17.9, -39.5, -32.5, z0, z1)])
    boss = zcyl(nx, ny, z0, ztop, P.CAP_BOSS_D)
    ears = box(nx - 6.0, nx + 6.0, sy - 3.5, ny, z0, ztop)
    web = box(-3.0, 3.0, ny + 4.2, max(ys) + 4.0, z1 - 0.01, z1 + 3.0)
    # Rev 20.6: open-top wire channels replace the bare ears (heater + thermistor + 4010 leads on +X, probe on -X):
    # 4 mm floor on the deck, 6.1 x 5 mm clear (X 14.7..20.8, Z 47..52), Y -39.5 .. -18.4 (walls from -35 so the pinch screw driver stays clear; just short of the Top), so the
    # harness leaves the deck straight onto the Top's flush face toward the rear loom arm.
    chan_y0, chan_y1 = -39.5, -18.4
    chans = []
    for s in (-1, 1):
        chans += [box(*sorted([s * 17.9, s * 22.0]), chan_y0, chan_y1, z0, z1),                 # floor
                  box(*sorted([s * 20.8, s * 22.0]), chan_y0 + 4.5, chan_y1, z1 - 0.01, z1 + 5.0),   # outer wall
                  box(*sorted([s * 13.5, s * 14.7]), chan_y0 + 5.5, chan_y1, z1 - 0.01, z1 + 5.0),  # inner wall
                  box(*sorted([s * 13.5, s * 17.9]), chan_y0 + 3.0, chan_y1, z0, z1)]          # floor widening (clear of the deck screws)
    M = union([plate, ears_cable, boss, ears, web] + chans)
    cuts = [zcyl(nx, ny, z0 - 1.0, z1 + 0.01, P.PTFE_D),
            zcyl(nx, ny, z1, ztop + 1.0, P.PTFE_CLAMP_D),
            box(nx - 0.75, nx + 0.75, sy - 5.0, ny, z1 + 0.4, ztop + 1.0),                 # pinch slot
            box(nx - 0.6, nx + 0.6, ny, ny + 4.2, z1 + 0.4, ztop + 1.0),                   # rear living-hinge relief
            xcyl(sy, sz, nx - 7.0, nx + 7.0, P.M3_CLEAR_D),                                   # M3x12 across the slot
            hex_prism_x(sy, sz, nx + 6.0 - P.M3_NUT_H, nx + 7.0, P.M3_NUT_PRESS_AF)]          # nut, pressed in from +X
    cuts += [box(*sorted([nx + s * 6.0, nx + s * 20.0]), sy - 4.0, ny + 0.5, z1 + 0.5, ztop + 1.0) for s in (-1, 1)]  # boss flat at ears
    cuts += [zcyl(x, y, z0 - 1.0, z1 + 4.0, P.M3_CLEAR_D) for x, y in P.DECK_HOLES]
    for s in (-1, 1):
        cuts.append(box(*sorted([s * 18.2, s * 22.5]), -38.0, -34.0, z0 - 0.5, z0 + 1.8))   # side-entry zip-tie tunnel (4 mm bridge)
        cuts.append(box(*sorted([s * 18.2, s * 20.2]), -38.0, -34.0, z0 - 0.5, z1 + 1.0))   # inner zip-tie rise slot
        cuts.append(box(*sorted([s * 18.2, s * 22.5]), -25.0, -21.0, z0 - 0.5, z0 + 1.8))   # 2nd tie tunnel (rear of the channel)
        cuts.append(box(*sorted([s * 18.2, s * 20.2]), -25.0, -21.0, z0 - 0.5, z1 + 1.0))   # 2nd tie rise slot
    return M - union(cuts)


# --------------------------------------------------------------------------- Rear Y Sensorless Homing Stops (Rev 3)
def build_y_homing_bumper(P: ToolheadParams, side: str = "left"):
    """Rev 3 Inboard-Side Sensorless +Y Hard-Stop Bumper (`left` or `right`).

    Built in Y-rail local coordinates:
      x_local = 0 at Y-2020 extrusion center (+X = right; inboard is +X for left, -X for right)
      y_local = world Y (strike face at Y_BUMPER_STRIKE_Y = +175.35, rear brace at +195.00)
      z_local = Z above Y-2020 top face (Z = 0 is top of Y-2020, Z = -20 is bottom of Y-2020)

    Clearance guarantees (verified with real stock ZeroG XJoint + MGN12H carriage STLs):
      - Lower mounting foot (x_inboard = [10.0, 14.5], Z = [-16.0, +1.5]): bolts into inboard
        Y-2020 side T-slot (M5x10 + M5 T-nut at Z = -10.0) strictly BELOW the MGN12H carriage
        underside (+3.0 mm -> +1.5 mm vertical gap!).
      - Riser & elevated strike pad (x_inboard = [14.5, 23.0], Z = [-16.0, +26.5], Y = [175.35, 195.00]):
        sits +1.0 mm LATERALLY OUTSIDE the +-13.5 mm MGN12H carriage AND rises to Z = +14.5..+26.5
        (+1.5 mm ABOVE carriage top) where it meets the solid rear wall of stock XJoint_Bottom
        (x_inboard = [-6.36, +24.06], Z = [+13.0, +29.85], Y_rel = +14.00) dead-flat!
      - Braced solidly against the Rear Stepper Tower front face at Y = +195.00!
      - +21.0 mm clear of both Y-belts (which run on the outboard side at x_inboard = -7.88..-6.50)!
      - Print orientation: Flat on its inboard face (x_inboard = 23.0 on bed -> 0.0 mm^2 support!).
    """
    y0 = P.Y_BUMPER_STRIKE_Y     # 175.35
    y1 = P.Y_BUMPER_REAR_Y       # 195.00 (19.65 mm solid strike block)
    y_foot1 = y1 + 4.85          # side-slot foot under Rear Stepper Tower (clears the rear X-2020 at FRAME_Y_OUT/2 - 20)
    x0 = P.Y_BUMPER_X_INB0       # 14.5 (+1.0 mm clear of MGN12H carriage at +13.5!)
    x1 = P.Y_BUMPER_X_INB1       # 23.0

    # Build in LEFT local coords (inboard = +X)
    # 1. Lower inboard Y-2020 T-slot mounting foot (strictly Z <= +1.5 -> +1.5 mm under MGN12H carriage!)
    foot = box(10.0, x1, y0, y_foot1, -16.0, 1.5)
    # 2. Vertical riser & strike column completely BESIDE MGN12H carriage (x_inboard = [14.5, 23.0])
    #    Braced flat against Rear Stepper Tower at Y = +195.00; full height Z = -16.0 .. +26.5!
    strike_col = box(x0, x1, y0, y1, -16.0, P.Y_BUMPER_PAD_Z1)
    # 3. 45-deg rear stiffening gusset on the outboard-free zone below Z=+1.5 (already solid in foot!)
    body = union([foot, strike_col])
    # M5 side-slot bolt hole (Ø5.4 mm) + M5 SHCS counterbore (Ø9.2 mm from x=16.5..24 -> leaves 6.5 mm solid under head!)
    # Centered at Y = (y0 + y_foot1)/2 = 187.6, Z = -10.0 (centre of the Y-2020 inboard T-slot)
    yc_bolt = (y0 + y_foot1) / 2.0
    cuts = [
        xcyl(yc_bolt, -10.0, 9.0, x1 + 1.0, 5.4),
        xcyl(yc_bolt, -10.0, 16.5, x1 + 1.0, 9.2),
    ]
    B = body - union(cuts)
    if side == "right":
        B = B.mirror([1, 0, 0])
    return B


# --------------------------------------------------------------------------- X sensorless stop blocks
def build_x_stop_block(P: ToolheadParams, side: str = "right"):
    """Sensorless X stop (installed in world X, gantry frame: beam Y -10..10, Z 0..20). Bolts to the X beam's
    front face (M5x8 button head (seat 3 mm deep in its counterbore, 5 mm into the slot) + drop-in T-nut, 6 mm key in the slot). Its bumper (Z 34..42.5) meets the
    E34M1 Top's flat side when the nozzle is at X +-X_STOP_NOZZLE_X; below Z 34 it stays 1.5 mm outboard of
    the MGN12H, which would otherwise run off the rail (rail end X +-200) before anything touched the X-joints.
    Prints on its outer face (no overhangs)."""
    y0, y1 = P.X_STOP_Y
    xc = P.X_STOP_NOZZLE_X + 22.0                       # contact face (Top side at X +22)
    xb = P.X_STOP_NOZZLE_X + P.CARRIAGE_X / 2.0 + 1.5    # body inner face, clear of the carriage
    x1 = P.X_STOP_X1
    bz0, bz1 = P.X_STOP_BUMPER_Z
    body = union([box(xb, x1, y0, y1, 0.0, bz1), box(xc, x1, y0, y1, bz0, bz1),
                  box(xb, x1, y1 - 0.01, y1 + 1.5, 7.0, 13.0)])          # key: 6 mm wide, 1.5 deep in the slot
    xm = (xb + x1) / 2.0
    B = body - union([ycyl(xm, 10.0, y0 - 1.0, y1 + 2.0, 5.5), ycyl(xm, 10.0, y0 - 1.0, y0 + 3.0, 10.4)])
    if side == "left":
        B = B.mirror([1, 0, 0])
    return B


# --------------------------------------------------------------------------- Optional 5mm -> 3mm Idler Bushings
def build_idler_bushing(height=30.0, od=4.95, id_=3.25):
    return zcyl(0.0, 0.0, 0.0, height, od) - zcyl(0.0, 0.0, -0.5, height + 0.5, id_)




def tip_bore_walls(P: ToolheadParams, mount):
    """Thinnest wall check for the mount's screw-tip bores: material missing from a 1.2 mm shell round each bore
    (mm^3; 0 = at least 1.2 mm of wall all round)."""
    out = {}
    for sx in (-1, 1):
        for z in P.SIDE_HOLE_Z:
            a, b = sorted([sx * (19.65 - P.M3_INSERT_DEPTH), sx * P.side_tip_x])
            bore = xcyl(P.SIDE_HOLE_Y, z, a, b, P.M3_TIP_D)
            shell = xcyl(P.SIDE_HOLE_Y, z, a, b, P.M3_TIP_D + 2.4)
            out[f"side_{sx:+d}_Z{z}"] = round(float((shell - bore - mount).volume()), 3)
    for x, z in P.fan_holes:
        a, b = P.FRONT_Y0 + P.M3_INSERT_DEPTH, P.fan_tip_y
        bore = ycyl(x, z, a, b, P.M3_TIP_D)
        out[f"fan_{x:+.0f}_{z:+.0f}"] = round(float((ycyl(x, z, a, b, P.M3_TIP_D + 2.4) - bore - mount).volume()), 3)
    return out


def _clean(t):
    """Drop the zero-area sliver shells the CSG leaves (in an STL they would show up as extra, empty bodies)."""
    t = trimesh.Trimesh(t.vertices.astype(np.float32).astype(np.float64), t.faces)   # as an STL stores it
    keep = [p for p in t.split(only_watertight=False) if p.area > 0.01]
    return trimesh.util.concatenate(keep) if len(keep) > 1 else keep[0]


# --------------------------------------------------------------------------- Build All
LEGACY = ("toolhead_hotend_mount", "toolhead_probe_mount", "toolhead_bowden_cap")   # replaced by stl/toolhead_box/ (rev 3 own toolhead: stl/legacy/rev3_toolhead/)


def build_all(out_dir=None, P=None):
    P = P or ToolheadParams()
    out_dir = out_dir or os.path.join(ROOT, "stl", "toolhead")
    legacy_dir = os.path.join(ROOT, "stl", "legacy", "e34m1_toolhead")
    os.makedirs(out_dir, exist_ok=True)

    front = load_e34m1("e34m1_front")
    installed = {
        "toolhead_hotend_mount": build_hotend_mount(P, front),
        "toolhead_probe_mount": build_probe_mount(P),
        "toolhead_bowden_cap": build_bowden_cap(P),
        "y_homing_bumper_left": build_y_homing_bumper(P, "left"),
        "y_homing_bumper_right": build_y_homing_bumper(P, "right"),
        "x_stop_block_left": build_x_stop_block(P, "left"),
        "x_stop_block_right": build_x_stop_block(P, "right"),
        "idler_bushing_5to3_30mm_x8": build_idler_bushing(height=30.0),
    }
    rot = {
        "toolhead_hotend_mount": [0, 0, 0],           # upright, bottom on the bed
        "toolhead_probe_mount": [0, 90, 0],           # inner face (X -22.05) on the bed
        "toolhead_bowden_cap": [0, 0, 0],             # plate on the bed
        "y_homing_bumper_left": [0, 90, 0],
        "y_homing_bumper_right": [0, -90, 0],
        "x_stop_block_left": [90, 0, 0],              # outer face on the bed, slot key up
        "x_stop_block_right": [90, 0, 0],
        "idler_bushing_5to3_30mm_x8": [0, 0, 0],
    }
    installed = {k: M.simplify(1e-3) for k, M in installed.items()}   # drops zero-area CSG slivers (exact to 1 um)
    printed = {k: drop_to_bed(M.rotate(rot[k])) for k, M in installed.items()}

    info = {"params": asdict(P), "parts": {}, "tip_bore_wall_deficit_mm3": tip_bore_walls(P, installed["toolhead_hotend_mount"])}
    for name, M in installed.items():
        ti = _clean(to_trimesh(M))
        tp = _clean(to_trimesh(printed[name]))
        d = legacy_dir if name in LEGACY else out_dir      # superseded E34M1-era parts: stl/legacy/ (do not print)
        os.makedirs(d, exist_ok=True)
        ti.export(os.path.join(d, f"{name}_installed.stl"))
        tp.export(os.path.join(d, f"{name}.stl"))
        info["parts"][name] = {
            "volume_cm3": round(M.volume() / 1000.0, 2),
            "watertight": bool(tp.is_watertight),
            "genus": int(M.genus()),
            "bounds_installed_min": [round(float(v), 2) for v in ti.bounds[0]],
            "bounds_installed_max": [round(float(v), 2) for v in ti.bounds[1]],
            "extents_print": [round(float(v), 2) for v in tp.extents],
        }
        print(f"Built {name:30s} | vol={info['parts'][name]['volume_cm3']:5.2f} cm3 "
              f"| wt={info['parts'][name]['watertight']} | print_ext={info['parts'][name]['extents_print']}")
    for name in E34M1_PARTS:
        M = load_e34m1(name)
        installed[name] = M
        info["parts"][name] = {"volume_cm3": round(M.volume() / 1000.0, 2), "source": "E34M1 (CC BY-NC-SA 4.0)"}

    with open(os.path.join(out_dir, "build_info.json"), "w") as f:
        json.dump(info, f, indent=2)
    return P, installed, printed, info


if __name__ == "__main__":
    build_all()
