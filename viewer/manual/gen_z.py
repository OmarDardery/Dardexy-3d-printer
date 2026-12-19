"""Generate data/z.json + _assets/z/*.stl: the Z axis part of the 3D scroll manual (300 mm, Rev 20.6).

Printed parts come from cad/z_axis.py (installed-local coordinates), screw positions from the bores found in those
meshes (bores.py), checked against the BUILD_KIT table. World frame as in gen_frame.py, frame LIFTED by 65 mm
(feet): bottom 2020 top face z = 85, top 2020 underside z = 465.
"""
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent.parent / "cad"))
import z_axis as Z                                  # noqa: E402
from gen_frame import axes_z, add, mul, cross, V    # noqa: E402,F401  (re-runs nothing: guarded below)

LIFT = 65.0
ZT = 400.0 + LIFT           # top-local z = 0
ZB = 20.0 + LIFT            # bottom-local z = 0
XI, YC = Z.X_INNER, Z.Y_BED_CENTER
ZC = 130.0 + ZB             # bed holder local z = 0 for the assembly shots
ASSETS = HERE / "_assets" / "z"
PL = Z.placement()           # where each part goes, from the frame's inner faces (no jigs)
HOLDER_POS = (f"Position (from the frame's inner faces): front edge <b>{PL['holder_front_edge']:.1f} mm</b> from the front face "
              f"(check: rear edge {PL['holder_rear_edge']:.1f} mm from the rear face). ")
R0, R1 = Z.z_rod()
S0, S1 = Z.lead_screw()
SCREW_L = round(S1 - S0)
objs, scenes, ORDER = [], [], []


def L2W(s, u, y, z, zoff):
    return [s * (XI - u), YC + y, z + zoff]


def D2W(s, d):
    return [-s * d[0], d[1], d[2]]


def scene(sid, title, text, cam, tgt, check=""):
    scenes.append(dict(id=sid, part="z", title=title, text=text, check=check, cam=dict(pos=cam, target=tgt), counts={}))
    return sid


def obj(oid, kind, pos, R, acts, **kw):
    objs.append(dict(id=oid, kind=kind, pos=[float(x) for x in pos], R=R, acts=acts, **kw))


def stl(oid, name, s, shift_local, zoff, acts, cls="print"):
    """Printed part: local STL (u,y,z) mirrored/translated like the CAD viewer does."""
    sx = -s
    M = [[sx, 0, 0, s * XI], [0, 1, 0, YC + shift_local[0]], [0, 0, 1, zoff + shift_local[1]], [0, 0, 0, 1]]
    obj(oid, "stl", [0, 0, 0], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], acts, file=f"z/{name}.stl", M=M, cls=cls)


def cyl(oid, pos, segs, hole, acts, cls="metal"):
    obj(oid, "cyl", pos, [[1, 0, 0], [0, 1, 0], [0, 0, 1]], acts, segs=segs, hole=hole, cls=cls)


def screw(oid, s, seat, dloc, zoff, spec, sc, order, spin=3, dist=28):
    p = L2W(s, *seat, zoff); d = D2W(s, dloc)
    obj(oid, "screw", p, axes_z(mul(d, -1), (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)),
        [dict(scene=sc, order=order, type="in", frm=mul(d, -dist), spin=spin)], spec=spec)


def tnut(oid, s, c, nloc, zoff, sc, order, size=(11, 6.2, 2.4)):
    p = L2W(s, *c, zoff); n = D2W(s, nloc)
    obj(oid, "tnut", p, axes_z(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)), [dict(scene=sc, order=order, type="in", frm=mul(n, 40))])


def nut(oid, s, c, nloc, zoff, sc, order):
    p = L2W(s, *c, zoff); n = D2W(s, nloc)
    obj(oid, "cyl", p, axes_z(n, (0, 0, 1) if abs(n[2]) < .9 else (1, 0, 0)), [dict(scene=sc, order=order, type="in", frm=mul(n, 30))],
        segs=[[5.6 / math.sqrt(3) * 2, 0, 2.4]], hole=3.0, cls="steel", hex=True)


# ---------------------------------------------------------------- export printed parts (installed-local frame)
ASSETS.mkdir(parents=True, exist_ok=True)
for n in ("bottom_holder", "top_holder", "bed_holder", "bed_carriage", "frame_foot"):
    Z.tm(getattr(Z, n)()).export(ASSETS / f"{n}.stl")

SIDES = {-1: "left", 1: "right"}
S = {}
S["Z1"] = scene("Z1", "Measure the bed first", f"The bearings are spaced {2 * Z.ROD_DY:g} mm apart to line up with the steel carriage plate's bolts (the narrow ends of its outer slots); "
                f"the bed's {Z.BED_HOLE:g} × {Z.BED_HOLE:g} screws go through the plate's corner holes. Both figures come from seller drawings: check yours with calipers "
                "(<code>CAR_BOLT</code>, <code>BED_HOLE</code> in <code>cad/z_axis.py</code>).",
                V(0, -700, 700), V(0, 0, 250), f"Plate bolts {2 * Z.ROD_DY:g} mm apart, bed holes {Z.BED_HOLE:g} × {Z.BED_HOLE:g} mm ({Z.BED_SCREW}).")
S["Z2"] = scene("Z2", "Cut the rods and lead screws", f"From the two 1 m chrome rods cut <b>4 × {Z.ROD_L:.0f} mm</b>. From the 1.5 m TR8x8 screw cut <b>2 × ≈ {SCREW_L} mm</b>. "
                "Deburr the ends.", V(500, -1300, 400), V(0, -750, 40), f"Rods {Z.ROD_L:.0f}, screws {SCREW_L}.")
# bed ghost for Z1
obj("bed_ghost", "box", V(0, YC, ZB + 300), [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
    [dict(scene="Z1", order=0, type="in", frm=V(0, 0, 80)), dict(scene="Z2", order=0, type="out", to=V(0, 0, 80))], dims=[310, 310, 3], cls="dim")
# cut demo (rack in front of the frame)
RY = -760.0
def cutbar(oid, y, l0, l1, d, cls, order, second=True):
    R = axes_z(V(0, 0, 1), (1, 0, 0))
    z0 = 20.0
    obj(oid, "cyl", V(-300 + (0 if second else 0), y, z0 + l0 / 2), R,
        [dict(scene="Z2", order=0, type="in", frm=V(0, 0, -40)), dict(scene="Z2", order=order, type="len", l0=l0, l1=l1),
         dict(scene="Z3", order=0, type="out", to=V(0, 0, -60))], segs=[[d, -l0 / 2, l0 / 2]], hole=0, cls=cls, length=l0)
for i, y in enumerate((RY, RY + 40)):
    cutbar(f"rod_cut{i}", y, 1000, Z.ROD_L, 8, "metal", 1 + i)
    obj(f"rod_cut{i}_pc2", "cyl", V(-300 + 100, y, 20 + Z.ROD_L / 2), axes_z(V(0, 0, 1), (1, 0, 0)),
        [dict(scene="Z2", order=1 + i, type="in", frm=V(0, 0, 0)), dict(scene="Z3", order=0, type="out", to=V(0, 0, -60))],
        segs=[[8, -Z.ROD_L / 2, Z.ROD_L / 2]], hole=0, cls="metal")
cutbar("screw_cut", RY + 80, 1500, SCREW_L, 8, "steel", 3)
obj("screw_cut_pc2", "cyl", V(-300 + 100, RY + 80, 20 + SCREW_L / 2), axes_z(V(0, 0, 1), (1, 0, 0)),
    [dict(scene="Z2", order=3, type="in", frm=V(0, 0, 0)), dict(scene="Z3", order=0, type="out", to=V(0, 0, -60))], segs=[[8, -SCREW_L / 2, SCREW_L / 2]], hole=0, cls="steel")

# ---------------------------------------------------------------- Z3 feet
scene("Z3", "Lift the frame and fit the four feet", "Each 65 mm foot sits under a bottom corner of the frame and clamps to both bottom 2020s. "
      "The Z motors hang 25 mm below the frame, so everything stands 65 mm off the floor.", V(900, -900, 250), V(0, 0, 100))
j = 0
for sy in (-1, 1):
    for sx in (-1, 1):
        j += 1
        cn = ("front" if sy < 0 else "rear") + "-" + ("left" if sx < 0 else "right")
        sc = scene(f"Z3.{j}", f"Foot {cn}", "Poke out the 0.2 mm sacrificial bridge layers over the two bores first. Bolt the foot to the Y member and the X member of "
                   "the bottom corner with 2 × M5×12 + T-nut each, driven from below through the 58 mm bore (a ≥ 65 mm long 4 mm hex key).",
                   V(sx * 360, sy * 360, -60 + 20), V(sx * 215, sy * 200, 20), "Both screws tight, foot flush under the corner.")
        # foot STL: local (0..48, 0..48, 0..65), world = (sx*230 - sx*x, sy*220 - sy*y, 20 + z - 65 - 20 + ...)
        M = [[-sx, 0, 0, sx * 230.0], [0, -sy, 0, sy * 220.0], [0, 0, 1, ZB - 20.0 - Z.FOOT_H], [0, 0, 0, 1]]
        obj(f"foot{j}", "stl", [0, 0, 0], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [dict(scene=sc, order=0, type="in", frm=V(0, 0, -50))],
            file="z/frame_foot.stl", M=M, cls="print")
        for k, (hx, hy) in enumerate(((10, 34), (34, 10))):
            wx, wy = sx * 230 - sx * hx, sy * 220 - sy * hy
            zb = ZB - 20.0 - Z.FOOT_H + 58.2            # head seat (bottom of the 6.8 mm plate)
            obj(f"foot{j}_sc{k}", "screw", V(wx, wy, zb), axes_z(V(0, 0, -1), (1, 0, 0)),
                [dict(scene=sc, order=1 + k, type="in", frm=V(0, 0, -40), spin=3)], spec="M5×12")
            obj(f"foot{j}_tn{k}", "tnut", V(wx, wy, zb + 6.8 + 3 - 0.0 + (ZB - 20 - (ZB - 20)) ), axes_z(V(0, 0, -1), (1, 0, 0)),
                [dict(scene=sc, order=0, type="in", frm=V(0, 0, 40))])

# ---------------------------------------------------------------- per-side scenes
def side_block(s):
    nm = SIDES[s]; P = nm[0].upper()
    ang = V(-s * 120, 0, 0)

    def camp(u, y, z, off):            # camera relative to a local point
        c = L2W(s, u, y, z, 0); return [c[0] + off[0], c[1] + off[1], c[2] + off[2]]

    # --- bottom holder (v6: one block on top of the bottom 2020) + motor
    ys = Z._holder_screw_y()
    sc = scene(f"Z4.{P}", f"Bottom holder, {nm}", HOLDER_POS + "Poke out the 0.2 mm sacrificial print bridges over the three M5 bores first. Slide 3 T-nuts into the bottom side 2020's <b>top</b> slot, set the block on the 2020 with its 45° chamfered lip and key "
               "hooked over the inner face, then 3 × M5×12 down from the top.", camp(0, 0, 0, [-s * 260, -330, 200]), L2W(s, 15, 0, 0, ZB),
               "Lip flat against the inner face, block flat on the 2020.")
    stl(f"{P}_bot", "bottom_holder", s, (0, 0), ZB, [dict(scene=sc, order=1, type="in", frm=V(0, 0, 60))])
    for q, yy in enumerate(ys):
        tnut(f"{P}_bot_tn{q}", s, (-10, yy, -3), (0, 0, 1), ZB, sc, 0)
        screw(f"{P}_bot_m5{q}", s, (-10, yy, 6), (0, 0, -1), ZB, "M5×12", sc, 2 + q)
    sc = scene(f"Z5.{P}", f"Z motor, {nm}", "Poke out the 0.2 mm bridges in the four Ø7.4 washer counterbores. Push the NEMA17 up into the 3 mm recess under the bottom holder (shaft up, inside the frame) and fit 4 × M3×10 "
               "(+ optional M3 washers; 4 mm thread engagement) down from the top of the block.", camp(0, 0, 0, [-s * 220, -260, -140]), L2W(s, 30, 0, -20, ZB), "Motor bottom 25 mm below the frame.")
    cyl(f"{P}_motor", L2W(s, Z.AXIS_U, 0, 0, 0)[:2] + [ZB + Z.MOTOR_FACE - 24.0], [[42.3, -24, 24]], 0,
        [dict(scene=sc, order=0, type="in", frm=V(0, 0, -80))], cls="dim")
    for q, (uu, yy) in enumerate(((14.5, -15.5), (14.5, 15.5), (45.5, -15.5), (45.5, 15.5))):
        screw(f"{P}_mot_m3{q}", s, (uu, yy, Z.MOTOR_FACE + 6.0), (0, 0, -1), ZB, "M3×10", sc, 1 + q, dist=30)
    # --- coupler, lead screw, rods
    sc = scene(f"Z6.{P}", f"Coupler, lead screw and rods, {nm}", "Drop a <b>5–6 mm steel ball</b> inside the 5×8 flexible coupler so axial thrust does not compress the spring, fit it on the motor shaft, "
               f"and seat the ≈ {SCREW_L} mm TR8x8 screw 12 mm into the coupler (top 608 pocket is through-bored so the screw never jams). The two {Z.ROD_L:.0f} mm rods stand in the bottom holder's 8 mm pockets.",
               camp(0, 0, 0, [-s * 260, -330, 120]), L2W(s, 30, 0, 150, ZB), "Ball inside coupler, screw 12 mm in.")
    ux, uy, _ = L2W(s, Z.AXIS_U, 0, 0, 0)
    cyl(f"{P}_ball", V(ux, uy, ZB + Z.COUPLER_TOP - 13.5), [[5.5, -2.5, 2.5]], 0, [dict(scene=sc, order=0, type="in", frm=V(0, 0, -40))], cls="gold")
    cyl(f"{P}_coupler", V(ux, uy, ZB + (Z.COUPLER_BOT + Z.COUPLER_TOP) / 2.0), [[19, -12.5, 12.5]], 5, [dict(scene=sc, order=0, type="in", frm=V(0, 0, -60))], cls="steel")
    cyl(f"{P}_leadscrew", V(ux, uy, ZB + (S0 + S1) / 2.0), [[8, -(S1 - S0) / 2, (S1 - S0) / 2]], 0,
        [dict(scene=sc, order=1, type="in", frm=V(0, 0, 120))], cls="steel")
    for k, dy in enumerate((-Z.ROD_DY, Z.ROD_DY)):
        rx, ry, _ = L2W(s, Z.AXIS_U, dy, 0, 0)
        z0, z1 = ZB + R0, ZB + R1
        cyl(f"{P}_rod{k}", V(rx, ry, (z0 + z1) / 2), [[8, -(z1 - z0) / 2, (z1 - z0) / 2]], 0, [dict(scene=sc, order=2 + k, type="in", frm=V(0, 0, 140))], cls="metal")
    # --- bed holder
    sc = scene(f"Z7.{P}", f"Bed holder, {nm}", "Assemble before fitting the carriage plate/bed. The holder is one flat 12 mm plate: push an LM8LUU up from below into each bore until it sits against the 1.5 mm lip (only its top 10.5 mm is held, the rest hangs below) and pinch gently with 1 × M3×16 + nut through the ear. Drop 4 × M3 nuts into the deep spine traps from above, "
               "and bolt the TR8x8 brass nut <b>under</b> the plate with <b>4 × M3×12 upward from below</b>.",
               camp(0, 0, 0, [-s * 240, -280, 40]), L2W(s, 30, 0, -40, ZC), "Holder slides freely on both rods.")
    stl(f"{P}_bh", "bed_holder", s, (0, 0), ZC, [dict(scene=sc, order=0, type="in", frm=V(-s * 0, 0, 0))])
    zm = (Z.HB_ZB + Z.HB_ZH) / 2
    for k, dy in enumerate((-Z.ROD_DY, Z.ROD_DY)):
        bx, by, _ = L2W(s, Z.AXIS_U, dy, 0, 0)
        cyl(f"{P}_lm8_{k}", V(bx, by, ZC + zm), [[15, -22.5, 22.5]], 8, [dict(scene=sc, order=1 + k, type="in", frm=V(-s * 60, 0, 0))], cls="steel")
        screw(f"{P}_bh_m5p_{k}", s, (Z.HB_PINCH_U, dy + 5.0, Z.HB_PINCH_Z), (0, -1, 0), ZC, "M3×16", sc, 3 + 2 * k)
        nut(f"{P}_bh_m5pn_{k}", s, (Z.HB_PINCH_U, dy - 7.0, Z.HB_PINCH_Z), (0, 1, 0), ZC, sc, 3 + 2 * k)
    nx_, ny_, _ = L2W(s, Z.AXIS_U, 0, 0, 0)
    zn = Z.HB_NUT_Z
    cyl(f"{P}_brass", V(nx_, ny_, ZC + zn - 1.75 + 5.75), [[22, -1.75, 1.75], [10.2, 1.75, 13.25]], 8, [dict(scene=sc, order=8, type="in", frm=V(0, 0, -50))], cls="gold")
    for q, (uu, yy) in enumerate(((24.3, -5.7), (24.3, 5.7), (35.7, -5.7), (35.7, 5.7))):
        screw(f"{P}_bh_m316{q}", s, (uu, yy, zn - Z.NUT_FLANGE), (0, 0, 1), ZC, "M3×12", sc, 9 + q, dist=30)
        nut(f"{P}_bh_m316n{q}", s, (uu, yy, Z.HB_NUTTRAP_Z + 1.2), (0, 0, -1), ZC, sc, 9 + q)
    # --- steel carriage plate bolts (the plate itself goes in the common scene Z8, after both holders)
    pt = Z.PLATE_TOP
    zp0 = Z.PLATE_Z[0] - Z.HB_PAD_T
    for q, s_y in enumerate((-1, 1)):
        bu, by = Z.bolt_pt(s_y)
        screw(f"{P}_bh_cm5{q}", s, (bu, by, pt + 1.2), (0, 0, -1), ZC, Z.CAR_SCREW_SPEC.replace("x", "×"), "Z8", 2 + q)
        p_w = L2W(s, bu, by, pt + 0.6, ZC)
        cyl(f"{P}_bh_cfw{q}", p_w, [[15.0, -0.6, 0.6]], 5.3, [dict(scene="Z8", order=1, type="in", frm=V(0, 0, 40))], cls="steel")
        p_n = L2W(s, bu, by, zp0 - 2.0, ZC)
        obj(f"{P}_bh_cm5n{q}", "cyl", p_n, [[1, 0, 0], [0, 1, 0], [0, 0, 1]],
            [dict(scene="Z8", order=2 + q, type="in", frm=V(0, 0, -30))],
            segs=[[8.0 / math.sqrt(3) * 2, -2.0, 2.0]], hole=5.0, cls="steel", hex=True)
    # --- top holder (v6: one block under the top 2020) + 608
    sc = scene(f"Z9.{P}", f"Top holder and 608, {nm}", "Poke out the 0.2 mm bridges over the M5 bores and press the 608ZZ into the holder's 45° pocket (it opens downward). Drop an M3 nut into each rod's slot from the top. Slide 3 T-nuts into the top side 2020's "
               "<b>bottom</b> slot, lift the holder over the rod ends and the lead screw, hook its 45° chamfered lip over the inner face and fit 3 × M5×12 from below. "
               f"The rod holes are open: a rod from {Z.ROD_L_MIN:.0f} to {Z.ROD_L_MAX:.0f} mm fits (top from 8 mm below to 8 mm above the holder; push it down from above). Pinch each rod with 1 × M3×{10 if Z.BIG else 8} from the holder's end. " + HOLDER_POS, camp(0, 0, 0, [-s * 260, -330, -60]), L2W(s, 15, 0, -10, ZT),
               "Screw spins freely in the 608; both rods sit on their bottom floors and are pinched.")
    stl(f"{P}_top", "top_holder", s, (0, 0), ZT, [dict(scene=sc, order=1, type="in", frm=V(0, 0, -60))])
    cyl(f"{P}_608", V(ux, uy, ZT - Z.HB_TT + 3.5), [[22, -3.5, 3.5]], 8, [dict(scene=sc, order=0, type="in", frm=V(0, 0, -50))], cls="steel")
    for q, yy in enumerate(ys):
        tnut(f"{P}_top_tn{q}", s, (-10, yy, 3), (0, 0, -1), ZT, sc, 2)
        screw(f"{P}_top_m5{q}", s, (-10, yy, -6), (0, 0, 1), ZT, "M5×12", sc, 3 + q)
    # --- bed on the carriage plate: common scene below


for s in (-1, 1):
    side_block(s)

# ordered scene list
def key(sc):
    return sc["id"]
base = ["Z1", "Z2", "Z3"] + [f"Z3.{i}" for i in range(1, 5)]
seq = []
for stage in ("Z4", "Z5", "Z6"):
    pass
by = {s["id"]: s for s in scenes}
order = list(base)
order += ["Z4.L", "Z5.L", "Z6.L", "Z7.L", "Z9.L"]
order += ["Z4.R", "Z5.R", "Z6.R", "Z7.R", "Z9.R"]

# the steel Y-axis carriage plate spans both holders
CS, CM = Z.CAR_SCREW_SPEC.replace("x", "×"), Z.CAR_SCREW
scene("Z8", "Steel Y-axis carriage plate", f"Set the Flux steel Y-axis carriage plate (SKU {Z.PLATE[Z.BIG]['sku']}) directly onto the four flat pads of both bed holders — zero drilling required. "
      f"Drop 4 × {CS} SHCS with large {CM} fender washers down through the narrow ends of the plate's four outer slots and the printed pads, and fit an {CM} washer + {CM} hex nut underneath each pad. "
      "Leave finger-tight until the bed is aligned.",
      V(650, -650, ZC + 260), V(0, YC, ZC), "Plate sits flat on all four pads.")
M = [[-1, 0, 0, XI], [0, 1, 0, YC], [0, 0, 1, ZC], [0, 0, 0, 1]]
obj("bedcarriage", "stl", [0, 0, 0], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [dict(scene="Z8", order=0, type="in", frm=V(0, 0, 80))],
    file="z/bed_carriage.stl", M=M, cls="dark")
order += ["Z8"]

# bed on carriage plate, level, travel
scene("Z10", "Align and tighten", "Line everything up with the rods, then tighten the holder M5s and the bearing pinch screws. Both bed holders must slide the full length without binding.", V(900, -900, 450), V(0, 0, 300), "Smooth travel, no binding.")
sc = "Z11"
scene("Z11", "Bed on the carriage plate", f"Drop 4 × {Z.BED_SCREW}×35 FHCS countersunk down through the bed corner holes, springs and the steel carriage plate's corner holes, "
      f"and fit a thumb nut (Ø{Z.KNOB_D:.0f} mm max) directly under the steel plate to set the level. Tighten the four {CS} carriage bolts once the bed is centred. "
      f"The bed top sits {Z.BED_ABOVE_ARM:.1f} mm above the steel plate (springs; at least 20.9 mm for the bed to reach the nozzle).", V(700, -700, ZC + 220), V(0, YC, ZC + 20), f"Bed top {Z.BED_ABOVE_ARM:.1f} mm above the carriage plate.")
bz = ZC + Z.PLATE_TOP + Z.BED_ABOVE_ARM
obj("bed", "box", V(0, YC, bz - 1.5), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [dict(scene="Z11", order=0, type="in", frm=V(0, 0, 120))], dims=[310, 310, 3], cls="dim")
q = 0
for s in (-1, 1):
    for dy in (-Z.BED_HOLE_Y, Z.BED_HOLE_Y):
        q += 1
        p = L2W(s, Z.BED_HOLE_U, dy, 0, ZC)
        pad = ZC + Z.PLATE_TOP
        obj(f"spring{q}", "cyl", V(p[0], p[1], pad + 5), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [dict(scene="Z11", order=1, type="in", frm=V(0, 0, 60))], segs=[[9, -5, 5]], hole=4.5, cls="steel")
        fl = ZC + Z.PLATE_Z[0]                          # steel carriage underside
        obj(f"knob{q}", "cyl", V(p[0], p[1], fl - Z.KNOB_H / 2), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [dict(scene="Z11", order=2, type="in", frm=V(0, 0, -60))], segs=[[Z.KNOB_D, -Z.KNOB_H / 2, Z.KNOB_H / 2]], hole=4.0, cls="dark")
        obj(f"m4_{q}", "screw", V(p[0], p[1], bz), axes_z(V(0, 0, -1), (1, 0, 0)), [dict(scene="Z11", order=3, type="in", frm=V(0, 0, 40), spin=4)], spec=("M4×40" if Z.BIG else "M3×40"))
scene("Z12", "Level the two sides", "Both Z motors share one driver. With them unpowered, turn each lead screw by hand until the bed is level side to side, then power on. Note: TR8×8 lead screws can back-drive slowly when motors are unpowered.",
      V(0, -800, ZC + 120), V(0, YC, ZC + 20), "Bed level side to side.")
scene("Z13", "Z travel", "Bed travel is about 304 mm on the 300 build, 223 mm on the 200 build (Klipper <code>position_max: 294</code> / <code>214</code>). At the top the flat bed holder clears the top holder by 6.2 mm (200: 6.7 mm) and the steel carriage plate by 34.5 mm (200: 6.6 mm); the carriage plate and knobs ride with the bed. At the bottom the bed holder stops above the bottom holder.",
      V(900, -900, 450), V(0, 0, 300), "6.2 mm top clearance, 4.9 mm bottom margin.")
for o in objs:                       # the whole bed assembly rides up 0..320 mm in Z13
    if o["id"].startswith(("bed", "L_bh", "R_bh", "L_lm8", "R_lm8", "L_brass", "R_brass", "spring", "knob", "m4_")) and not o["id"].startswith("bed_ghost"):
        o["acts"].append(dict(scene="Z13", order=0, type="shift", to=V(0, 0, 250)))
        o["acts"].append(dict(scene="Z13", order=1, type="shift", to=V(0, 0, -250)))
order += ["Z10", "Z11", "Z12", "Z13"]

scenes[:] = [by.get(i) or next(s for s in scenes if s["id"] == i) for i in order]
for o in objs:
    if o["kind"] == "screw":
        sid = o["acts"][0]["scene"]
        c = next(s for s in scenes if s["id"] == sid)["counts"]
        c[o["spec"]] = c.get(o["spec"], 0) + 1
(HERE / "data").mkdir(exist_ok=True)
(HERE / "data" / "z.json").write_text(json.dumps(dict(part=dict(id="z", title="Z axis", summary="Rod, lead screw, rod per side"),
                                                      lifts=[dict(part="frame", scene="Z3", order=0, dz=LIFT)], scenes=scenes, objects=objs), separators=(",", ":")))
tot = {}
for o in objs:
    if o["kind"] == "screw":
        tot[o["spec"]] = tot.get(o["spec"], 0) + 1
print(len(scenes), "scenes", len(objs), "objects", tot)
