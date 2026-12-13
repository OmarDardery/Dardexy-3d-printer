"""Build the static CAD assets from the repository's installed models."""

import base64
import gzip
import json
import os
from pathlib import Path
import shutil
import sys

import numpy as np
import trimesh

VIEWER = Path(__file__).resolve().parent
REPO = VIEWER.parent
sys.path.insert(0, str(REPO / "cad"))

from mercury_simulate import build_toolhead_hardware, load_real_stock_xjoints
from toolhead_own import PP
import toolhead_hex as HEX
from mercury_toolhead import ToolheadParams, box, to_trimesh, union, ycyl, zcyl

X_OUT_HALF = ToolheadParams.FRAME_X_OUT / 2.0     # 230 (Rev 20.6: 460 mm outer X)
X_YRAIL = X_OUT_HALF - 10.0                       # 220: Y-rail / side 2020 centre line

CUSTOM = {
    "StopL": "y_homing_bumper_left",
    "StopR": "y_homing_bumper_right",
    "XStopL": "x_stop_block_left",      # installed in gantry coordinates already
    "XStopR": "x_stop_block_right",
}


def pack(mesh):
    """Store indexed triangles in hundredths of a millimeter, encoded for gzip."""
    mesh.merge_vertices(digits_vertex=5)
    positions = np.rint(mesh.vertices * 100)
    if len(positions) >= 65536 or np.abs(positions).max() > 32767:
        raise ValueError(f"Viewer mesh exceeds 16-bit format: verts={len(positions)}, max={np.abs(positions).max()}")
    blob = (
        np.asarray([len(positions)], dtype="<u4").tobytes()
        + positions.astype("<i2").tobytes()
        + mesh.faces.astype("<u2").tobytes()
    )
    return base64.b64encode(gzip.compress(blob, mtime=0)).decode("ascii")


STL = REPO / "stl"
PRINTED_SHIM = trimesh.load_mesh(STL / "toolhead" / "m5_idler_shim_1mm.stl")
IDLER_SPACER_SET = "a_Xjoint_9mm_Idler_Spacers.stl"  # matches the 9 mm toothed idler drawn below


def place(mesh, x, y, z0):
    """Copy a mesh and move it so its bounding-box bottom centre sits at (x, y, z0)."""
    m = mesh.copy()
    lo, hi = m.bounds
    m.apply_translation([x - (lo[0] + hi[0]) / 2, y - (lo[1] + hi[1]) / 2, z0 - lo[2]])
    return m


def shim(x, y, z0):
    """The actual printed 1.0 mm M5 shim (stl/toolhead/m5_idler_shim_1mm.stl)."""
    return place(PRINTED_SHIM, x, y, z0)


def stl_bodies(name):
    """Split a multi-part ZeroG print STL into its bodies, sorted tallest first."""
    bodies = trimesh.load_mesh(STL / "zerog_m1_1" / name).split(only_watertight=False)
    return sorted(bodies, key=lambda b: -b.extents[2])


def _f695_pair(x, y, z_base):
    """Build two back-to-back F695-2RS flanged bearings + three printed 1 mm shims (real STL)."""
    bearings = []
    for idx, z in enumerate((z_base, z_base + 5.0)):
        flange_z0 = z if idx else z + 3.2
        flange_z1 = z + 0.8 if idx else z + 4.0
        b = union([zcyl(x, y, z, z + 4.0, 13.0, 40), zcyl(x, y, flange_z0, flange_z1, 15.0, 40)])
        bearings.append(b - zcyl(x, y, z - 0.5, z + 4.5, 5.0, 24))
    shims = trimesh.util.concatenate([shim(x, y, z) for z in (z_base - 1.0, z_base + 4.0, z_base + 9.0)])
    return union(bearings), shims


def _pulley_20t(x, y, z0, hub_top=True, bore=5.0, with_notch=False):
    """Nominal 20T GT2 pulley (16 mm total height, Ø12.73 belt waist, Ø16 flanges)."""
    parts = [
        zcyl(x, y, z0, z0 + 16.0, 12.73, 40),
        zcyl(x, y, z0 + (8.5 if hub_top else 0.0), z0 + (16.0 if hub_top else 7.5), 16.0, 40),
        zcyl(x, y, z0 + (0.0 if hub_top else 7.5), z0 + (1.0 if hub_top else 8.5), 16.0, 40),
        zcyl(x, y, z0 + (7.5 if hub_top else 15.0), z0 + (8.5 if hub_top else 16.0), 16.0, 40),
    ]
    solid = union(parts) - zcyl(x, y, z0 - 1.0, z0 + 17.0, bore, 24)
    if with_notch:
        # Small radial set-screw flat/mark on hub so CoreXY pulley rotation is visible in 3D!
        hz = z0 + (12.2 if hub_top else 3.8)
        solid = solid - ycyl(x, hz, y + 4.5, y + 10.0, 3.0, 16)
    return solid


def _toothed_idler_20t(x, y, z0, h=9.0):
    """Nominal GT2 20T 5mm-bore toothed idler (Ø18 flanges, Ø12.73 toothed waist, 9 mm tall)."""
    parts = [
        zcyl(x, y, z0, z0 + h, 12.73, 40),
        zcyl(x, y, z0, z0 + 1.1, 18.0, 40),
        zcyl(x, y, z0 + h - 1.1, z0 + h, 18.0, 40),
    ]
    return union(parts) - zcyl(x, y, z0 - 1.0, z0 + h + 1.0, 5.0, 24)


def front_tensioner(side, meshes):
    """Position stock front tensioner meshes from the upstream Mercury 235 STEP datums.

    Local origin is the center of the side extrusion at its front top edge:
    (±X_YRAIL, -FRAME_Y_OUT/2, -19.85) mm = (±220, -220, -19.85) for the Rev 20.6 460 x 440 frame.
    Front F695 idler pin sits at local (0, 38) -> world (±220, -182).
    """
    sign = -1 if side == "Left" else 1
    stock = REPO / "stl" / "zerog_m1_1"
    parts = []

    def add(name, mesh, kind, material, explode):
        key = side + name
        meshes[key] = pack(mesh)
        parts.append({"mesh": key, "part": kind, "material": material, "explode": explode})

    tower = trimesh.load_mesh(stock / f"a_front_tower_{side.lower()}_flux425.stl")
    tower.apply_transform([
        [0, 0, -sign, -10 * sign],
        [0, 1, 0, 25.5],
        [sign, 0, 0, 1],
        [0, 0, 0, 1],
    ])
    add("Tower", tower, "tower", "duct", [0, 0, 0])
    plate_index = 1 if side == "Left" else 2
    plate = trimesh.load_mesh(stock / f"front_tension_plate_t-nut_{plate_index}.stl")
    plate.apply_transform([
        [-1, 0, 0, 122.5],
        [0, 0, -1, 0],
        [0, -1, 0, 100.225],
        [0, 0, 0, 1],
    ])
    add("Plate", plate, "plate", "shroud", [0, -31, 0])

    # Left stack serves Lower Belt A (Z=+5); Right stack serves Upper Belt B (Z=+15).
    y_idler = 38
    shift = 0 if side == "Left" else 10
    for index, z in enumerate([20.4 + shift, 25.4 + shift]):
        bearing = union([
            zcyl(0, y_idler, z, z + 4, 13, 40),
            zcyl(0, y_idler, z if index else z + 3.2, z + .8 if index else z + 4, 15, 40),
        ]) - zcyl(0, y_idler, z - 1, z + 5, 5, 24)
        add(f"Bearing{index}", to_trimesh(bearing), "idler", "metal", [30 * sign, 7, 9 + 9 * index])
    for index, z in enumerate([19.4 + shift, 24.4 + shift, 29.4 + shift]):
        add(f"Shim{index}", shim(0, y_idler, z), "idler", "bright", [30 * sign, 7, 5 + 9 * index])
    pin = zcyl(0, y_idler, 16.6, 46.6, 5, 28)
    add("Pin", to_trimesh(pin), "idler", "bright", [30 * sign, 7, 43])

    adjuster = ycyl(0, 5, -7, -4, 5.5, 28) + ycyl(0, 5, -4, 12, 3, 24)
    add("Adjuster", to_trimesh(adjuster), "screw", "bright", [0, -48, 0])
    insert = ycyl(0, 5, 6.5, 10.5, 5, 28) - ycyl(0, 5, 5.5, 11.5, 3, 20)
    add("Insert", to_trimesh(insert), "screw", "probe", [0, -11, 0])
    plate_screws = union([
        ycyl(0, z, -9, -4, 8.5, 28) + ycyl(0, z, -4, 4, 5, 20)
        for z in (-44.8, -29.8)
    ])
    add("PlateScrews", to_trimesh(plate_screws), "screw", "metal", [0, -44, 0])
    return {"origin": [X_YRAIL * sign, -ToolheadParams.FRAME_Y_OUT / 2, -19.85], "parts": parts}


MOTOR_ANGLE = 33.2   # deg, stock ZeroG stepper-mount hole pattern vs the frame


def stepper_mount(side, meshes):
    """Position the actual stock ZeroG rear stepper mounts (bottom + top STLs), NEMA17 motor,
    20T motor pulley, and front/rear F695 idler stacks from exact Mercury 235 STEP datums.

    Local origin is the outer rear corner at front tower face & frame top: (±FRAME_X_OUT/2, FRAME_Y_OUT/2 - 25, -19.85)
    = (±230, +195, -19.85) for the Rev 20.6 460 x 440 frame.
      - Motor shaft:        local (∓30, 33) -> world (±200, +228)
      - Front single idler: local (∓10, 24) -> world (±220, +219)
      - Rear double idler:  local (∓10, 51) -> world (±220, +246)
    """
    sign = -1 if side == "Left" else 1
    stock = REPO / "stl" / "zerog_m1_1"
    parts = []

    def add(name, mesh, kind, material, explode, pivot=None):
        key = f"Motor{side}{name}"
        meshes[key] = pack(mesh)
        entry = {"mesh": key, "part": kind, "material": material, "explode": explode}
        if pivot is not None:
            entry["pivot"] = pivot
        parts.append(entry)

    bot = trimesh.load_mesh(stock / f"a_stepper_mount_bottom_{side.lower()}.stl")
    add("Bottom", bot, "mount", "main", [0, 0, 0])

    top = trimesh.load_mesh(stock / f"a_stepper_mount_top_{side.lower()}.stl")
    if sign < 0:
        top.apply_transform([[0, 1, 0, -91.0], [1, 0, 0, -94.0], [0, 0, -1, 45.50], [0, 0, 0, 1]])
    else:
        top.apply_transform([[0, -1, 0, 91.0], [-1, 0, 0, 151.0], [0, 0, -1, 45.50], [0, 0, 0, 1]])
    add("Top", top, "mount", "clamp", [0, 0, 28])

    # NEMA17 48 mm stepper motor (body Z_loc = 45.5..93.5, shaft extends down to Z_loc = 21.5).
    # The stock top caps hold the motor at an angle: their 4 M3 holes (31 mm square) are turned
    # MOTOR_ANGLE (measured from the STLs) - left counter-clockwise, right clockwise seen from above.
    # Body: 42.3 mm square with chamfered corners (53.6 mm across corners).
    mx, my = -30.0 * sign, 33.0
    nema_body = union([
        box(-21.15, 21.15, -21.15, 21.15, 45.5, 93.5) ^ zcyl(0, 0, 45.5, 93.5, 53.6, 72),
        zcyl(0, 0, 43.5, 45.5, 22.0, 36),
        zcyl(0, 0, 21.5, 45.5, 5.0, 24),
    ]).rotate([0, 0, -MOTOR_ANGLE * sign]).translate([mx, my, 0])
    add("Nema17", to_trimesh(nema_body), "motor", "plastic", [0, 0, 62])

    # 20T GT2 motor pulley centered at (0, 0, z) with explicit pivot so JS rotates it live!
    pulley_z0 = 20.15 if sign < 0 else 23.55
    pulley = _pulley_20t(0.0, 0.0, pulley_z0, hub_top=(sign < 0), bore=5.0, with_notch=True)
    add("Pulley", to_trimesh(pulley), "pulley", "bright", [0, 0, 16], pivot=[mx, my, 0.0])

    # Front Single F695 Idler Stack at local (∓10, 24) -> Left serves Belt A, Right serves Belt B
    ix, iy_s, iy_d = -10.0 * sign, 24.0, 51.0
    shift = 0.0 if sign < 0 else 10.0
    b_s, sh_s = _f695_pair(ix, iy_s, 20.35 + shift)
    add("SingleBearings", to_trimesh(b_s), "idler", "metal", [24 * sign, -14, 14])
    add("SingleShims", sh_s, "idler", "bright", [24 * sign, -14, 10])
    add("SinglePin", to_trimesh(zcyl(ix, iy_s, 15.05, 45.05, 5.0, 24)), "idler", "bright", [24 * sign, -14, 42])

    # Back Double F695 Idler Stack at local (∓10, 51) -> serves BOTH Belt A & Belt B
    b_d1, sh_d1 = _f695_pair(ix, iy_d, 20.35)
    b_d2, sh_d2 = _f695_pair(ix, iy_d, 30.35)
    add("DoubleBearings", to_trimesh(union([b_d1, b_d2])), "idler", "metal", [24 * sign, 18, 16])
    add("DoubleShims", trimesh.util.concatenate([sh_d1, sh_d2]), "idler", "bright", [24 * sign, 18, 12])
    add("DoublePin", to_trimesh(zcyl(ix, iy_d, 15.05, 45.05, 5.0, 24)), "idler", "bright", [24 * sign, 18, 44])

    return {"origin": [X_OUT_HALF * sign, ToolheadParams.FRAME_Y_OUT / 2 - 25.0, -19.85], "parts": parts}


def xjoint_idlers(meshes):
    """Build the four moving X-Joint idler stacks (2x 20T toothed + 2x F695 smooth) in X-beam coords.

    Spacers are the actual printed ZeroG STLs: the 9 mm toothed-idler spacer set (2 tall + 2 short)
    and a_FlangeSpacer_pair.stl; shims are the printed 1 mm M5 shim STL.
    """
    bearings, pins, shims, spacers = [], [], [], []
    tall, tall2, short, short2 = stl_bodies(IDLER_SPACER_SET)
    flange = stl_bodies("a_FlangeSpacer_pair.stl")
    # Left X-Joint: toothed @ (-X_YRAIL + 13.24, -26.94) Belt A; F695 @ (-X_YRAIL, -13.70) Belt B
    # Right X-Joint: toothed @ (+X_YRAIL - 13.24, -26.94) Belt B; F695 @ (+X_YRAIL, -13.70) Belt A  (X_YRAIL = 220)
    for sign in (-1, 1):
        xt, yt = (X_YRAIL - 13.24) * sign, -26.94
        xf, yf = X_YRAIL * sign, -13.70
        pins.append(zcyl(xt, yt, -5.00, 25.00, 5.0, 24))
        pins.append(zcyl(xf, yf, -5.00, 25.00, 5.0, 24))
        zt = 0.60 if sign < 0 else 10.25
        bearings.append(_toothed_idler_20t(xt, yt, zt, 9.0))
        if sign < 0:  # short spacer under the idler, tall spacer above
            spacers += [place(short, xt, yt, zt - short.extents[2]), place(tall, xt, yt, zt + 9.0)]
        else:  # tall spacer under the idler, short spacer above
            spacers += [place(tall2, xt, yt, zt - tall2.extents[2]), place(short2, xt, yt, zt + 9.0)]

        zf = 10.52 if sign < 0 else 0.52
        bf, shf = _f695_pair(xf, yf, zf)
        bearings.append(bf)
        shims.append(shf)
        spacers.append(place(flange[0 if sign < 0 else 1], xf, yf, -0.6 if sign < 0 else 10.55))

    meshes["XJointIdlers"] = pack(to_trimesh(union(bearings)))
    meshes["XJointPins"] = pack(trimesh.util.concatenate([to_trimesh(union(pins))] + shims))
    meshes["XJointSpacers"] = pack(trimesh.util.concatenate(spacers))


def printer_parts(meshes):
    """Rev 20 full printer below the gantry: Z axis (both sides, real printed STLs from cad/z_axis.py), purchased
    Z hardware (schematic), 65 mm frame feet and the 310 mm bed. Meshes are stored centred (16-bit format),
    with their world position; 'moving' parts ride with the bed (drawn with the bed top at the nozzle tip)."""
    import z_axis as Z
    zt = Z.Z_TOP_UNDERSIDE                      # top-local z = 0
    zb = Z.Z_TOP_UNDERSIDE - Z.H_FRAME          # bottom-local z = 0 (top of the bottom 2020)
    zc = Z.NOZZLE_Z - Z.BED_ABOVE_ARM - Z.ARM_RISE   # bed-holder z = 0 with the bed top at the nozzle
    yc = Z.Y_BED_CENTER

    def tm(man):
        return Z.tm(man)

    def side(t, s):
        """Part local (u, y, z) -> world X = s * (X_INNER - u), Y = Y_BED_CENTER + y."""
        t = t.copy()
        t.apply_transform(np.diag([-s, 1.0, 1.0, 1.0]))
        t.apply_translation([s * Z.X_INNER, yc, 0.0])
        if s > 0:                               # the right side is mirrored: restore the winding
            t.invert()
        return t

    groups = {"PZPrinted": [], "PZCarriage": [], "PZMetal": [], "PZMotors": [], "PZCarHw": [], "PZCarMetal": [], "PZFeet": [], "PZBed": []}
    for s in (-1.0, 1.0):
        for dy in (-Z.ROD_DY, Z.ROD_DY):
            r0, r1 = Z.z_rod()
            groups["PZMetal"].append(side(tm(Z.zcyl(Z.AXIS_U, dy, zb + r0, zb + r1, Z.ROD_D, 24)), s))
            u_hole, hy = Z.BED_HOLE_U, Z.BED_HOLE_Y * (1 if dy > 0 else -1)   # bed corner screw (v8: not on the rod line)
            pad = zc + Z.PLATE_TOP
            fl = zc + Z.PLATE_Z[0]                      # steel carriage underside (thumb nut bears on it)
            bu, by = Z.bolt_pt(-1 if dy < 0 else 1)
            zp0 = fl - Z.HB_PAD_T
            hw = (Z.zcyl(u_hole, hy, pad, pad + 10.0, 9.0, 16)                                                # spring on carriage plate
                  + Z.zcyl(u_hole, hy, pad + Z.BED_ABOVE_ARM - Z.BED_SCREW_L, pad + Z.BED_ABOVE_ARM, 4.0, 12) # M4x35 FHCS
                  + Z.zcyl(u_hole, hy, fl - Z.KNOB_H, fl, Z.KNOB_D, 24)                                       # thumb nut under steel plate
                  + Z.zcyl(bu, by, pad + 1.2, pad + 6.2, 8.5, 16)                                             # M5x16 carriage bolt head
                  + Z.zcyl(bu, by, pad, pad + 1.2, 15.0, 20)                                                  # M5 fender washer
                  + Z.zcyl(bu, by, pad - 16.0, pad + 1.2, 5.0, 12)                                            # M5x16 shank
                  + Z.zcyl(bu, by, zp0 - 5.2, zp0, 10.0, 12))                                                 # M5 washer + nut under pad
            groups["PZCarHw"].append(side(tm(hw.translate([0, 0, 0])), s))
        groups["PZPrinted"].append(side(tm(Z.top_holder().translate([0, 0, zt])), s))       # v6: one block under the top 2020
        groups["PZPrinted"].append(side(tm(Z.bottom_holder().translate([0, 0, zb])), s))    # v6: one block on the bottom 2020
        groups["PZCarriage"].append(side(tm(Z.bed_holder().translate([0, 0, zc])), s))
        if s > 0:                               # the steel Y-axis carriage plate spans both sides: add it once; it rides with the bed
            groups["PZCarMetal"].append(side(tm(Z.bed_carriage().translate([0, 0, zc])), s))
        s0, s1 = Z.lead_screw()
        groups["PZMetal"].append(side(tm(Z.zcyl(Z.AXIS_U, 0, zb + s0, zb + s1, 8.0, 24)
                                         + Z.zcyl(Z.AXIS_U, 0, zb + Z.COUPLER_BOT, zb + Z.COUPLER_TOP, 19.0, 32)), s))
        nema = Z.box(Z.AXIS_U - 21.15, Z.AXIS_U + 21.15, -21.15, 21.15, zb + Z.MOTOR_FACE - Z.NEMA_L, zb + Z.MOTOR_FACE - 0.05)
        groups["PZMotors"].append(side(tm(nema), s))
        zn = zc + Z.HB_NUT_Z                    # brass-nut flange face under the holder's plate
        nut = Z.zcyl(Z.AXIS_U, 0, zn - Z.NUT_FLANGE, zn, 22.0, 32) + Z.zcyl(Z.AXIS_U, 0, zn, zn + 11.5, 10.2, 24)
        groups["PZCarHw"].append(side(tm(nut), s))
    foot = tm(Z.frame_foot())
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            f = foot.copy()
            f.apply_transform(np.diag([-sx, -sy, 1.0, 1.0]))
            f.apply_translation([sx * X_OUT_HALF, sy * (ToolheadParams.FRAME_Y_OUT / 2.0), zb - 20.0 - Z.FOOT_H])
            if sx * sy < 0:
                f.invert()
            groups["PZFeet"].append(f)
    bed_top = zc + Z.ARM_RISE + Z.BED_ABOVE_ARM
    groups["PZBed"].append(tm(Z.box(-155.0, 155.0, yc - 155.0, yc + 155.0, bed_top - 3.0, bed_top)))
    material = {"PZPrinted": "main", "PZCarriage": "clamp", "PZMetal": "bright", "PZMotors": "plastic",
                "PZCarHw": "metal", "PZCarMetal": "bright", "PZFeet": "shroud", "PZBed": "plastic"}
    out = []
    for key, parts in groups.items():
        mesh = trimesh.util.concatenate(parts)
        centre = mesh.bounds.mean(axis=0).round(2)
        mesh.apply_translation(-centre)
        meshes[key] = pack(mesh)
        out.append({"mesh": key, "material": material[key], "pos": centre.tolist(),
                    "moving": key in ("PZCarriage", "PZCarHw", "PZCarMetal", "PZBed")})
    info = {"parts": out, "z_max": 294.0, "frame_h": Z.H_FRAME + 40.0, "foot_h": Z.FOOT_H,
            "z_top_underside": zt, "bed_center_y": yc}
    return info


def build(destination):
    params = PP   # rev 3 params; the hex-clamp toolhead overrides its own hardware below (fan, blower, probe)
    hardware = build_toolhead_hardware(params)
    meshes = {}

    for name, stem in CUSTOM.items():
        mesh = trimesh.load_mesh(REPO / "stl" / "toolhead" / f"{stem}_installed.stl")
        if name.startswith("Stop"):
            mesh.apply_translation([-X_YRAIL if name == "StopL" else X_YRAIL, 0, -19.85])
        meshes[name] = pack(mesh)

    for name, stem in (("OwnPlate", "hex_plate"), ("OwnClamp", "hex_clamp"), ("OwnShroud", "hex_cover"), ("OwnDuct", "hex_duct")):
        # hex-clamp 4-part toolhead (docs/toolhead_hex.md): zero E34M1 parts printed
        meshes[name] = pack(trimesh.load_mesh(REPO / "stl" / "toolhead_hex" / f"{stem}_installed.stl"))

    # fans and probe where the hex-clamp toolhead holds them (the hotend and carriage are unchanged)
    fy, fz = HEX.Y_F, HEX.FAN_ZC
    hardware["Fan_4010"] = box(-20, 20, fy - 10, fy, fz - 20, fz + 20) - ycyl(0, fz, fy - 11, fy + 1, 36, 64)
    hardware["FanRotor"] = ycyl(0, fz, fy - 9, fy - 1, 14, 48) + box(-19, 19, fy - 9, fy - 8, fz - 1.3, fz + 1.3)
    hardware["Blower_5015"] = HEX.blower()
    tip = params.NOZZLE_TIP_Z + params.PROBE_TIP_ABOVE_NOZZLE
    hardware["M12_probe"] = zcyl(HEX.PRB_X, HEX.PRB_Y, tip, tip + params.PROBE_BODY_L, 12.0, 48)
    for name in ("Hotend", "Fan_4010", "FanRotor", "Blower_5015", "M12_probe", "MGN12H_carriage"):
        meshes[name] = pack(to_trimesh(hardware[name]))
    for name, solid in load_real_stock_xjoints(bottom_suffix="_flux425").items():
        meshes[name] = pack(to_trimesh(solid))
    xjoint_idlers(meshes)

    tensioners = {side: front_tensioner(side, meshes) for side in ("Left", "Right")}
    motors = {side: stepper_mount(side, meshes) for side in ("Left", "Right")}

    report = json.loads((REPO / "sim" / "report.json").read_text())["gantry_simulation"]
    travel = {key: report[key] for key in ("x_range_mm", "bed_and_probe_reach")}
    travel["nozzle_y"] = params.NOZZLE_Y          # nozzle Y relative to the X beam centre
    travel["nozzle_z"] = params.NOZZLE_TIP_Z      # bed top sits at the nozzle tip
    travel["frame_y_out"] = params.FRAME_Y_OUT
    travel["frame_x_out"] = params.FRAME_X_OUT    # Rev 20.6: 460 mm
    travel["x_rail"] = params.X_RAIL_LEN          # Rev 20.6: 375 mm MGN12H on the 420 mm X beam
    travel["y_rail"] = [params.Y_RAIL_Y0, params.Y_RAIL_Y1]
    printer = printer_parts(meshes)
    belt_routing = {
        "y_belt": params.Y_BELT,
        "z_belt_A": params.Z_BELT_A,
        "z_belt_B": params.Z_BELT_B,
        "belt_width": params.BELT_W,
        "belt_thick": params.BELT_T,
        "clamp_half_x": 22.0,
        "r_toothed": 6.366,
        "r_f695": 7.190,
        "axes": report["belt_pulley_axes_mm"],
    }

    destination.mkdir(parents=True, exist_ok=True)
    (destination / "assembly.json").write_text(
        json.dumps({
            "meshes": meshes,
            "tensioners": tensioners,
            "motors": motors,
            "travel": travel,
            "printer": printer,
            "beltRouting": belt_routing,
            "revision": os.getenv("GITHUB_SHA", ""),
        }, separators=(",", ":")),
        encoding="utf-8",
    )
    for filename in ("index.html", "viewer.css"):
        shutil.copyfile(VIEWER / filename, destination / filename)
    shutil.copyfile(VIEWER / "node_modules" / "three" / "LICENSE", destination / "three-LICENSE.txt")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
