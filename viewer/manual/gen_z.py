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
ROD_POS = (f"Position (from the frame's inner faces): front holders' front edge <b>{PL['front_rod_holder_edge']:.1f} mm</b> from the front face, "
           f"rear holders' rear edge <b>{PL['rear_rod_holder_edge']:.1f} mm</b> from the rear face. ")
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
for n in ("rod_holder", "motor_mount", "screw_top_holder", "bed_holder", "bed_rail", "bed_cap", "frame_foot"):
    Z.tm(getattr(Z, n)()).export(ASSETS / f"{n}.stl")

SIDES = {-1: "left", 1: "right"}
S = {}
S["Z1"] = scene("Z1", "Measure the bed first", "The bearings are spaced 240 mm apart to match the 310 mm bed's 240 × 240 mounting holes. That figure "
                "comes from seller listings: check yours with calipers. <code>BED_HOLE</code> in <code>cad/z_axis.py</code> changes the spacing.",
                V(0, -700, 700), V(0, 0, 250), "Holes 240 × 240 mm, M4.")
S["Z2"] = scene("Z2", "Cut the rods and lead screws", "From the two 1 m chrome rods cut <b>4 × 426 mm</b>. From the 1.5 m TR8x8 screw cut <b>2 × ≈ 372 mm</b>. "
                "Deburr the ends.", V(500, -1300, 400), V(0, -750, 40), "Rods 426, screws 372.")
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
    cutbar(f"rod_cut{i}", y, 1000, 426, 8, "metal", 1 + i)
    obj(f"rod_cut{i}_pc2", "cyl", V(-300 + 100, y, 20 + 426 / 2), axes_z(V(0, 0, 1), (1, 0, 0)),
        [dict(scene="Z2", order=1 + i, type="in", frm=V(0, 0, 0)), dict(scene="Z3", order=0, type="out", to=V(0, 0, -60))],
        segs=[[8, -213, 213]], hole=0, cls="metal")
cutbar("screw_cut", RY + 80, 1500, 372, 8, "steel", 3)
obj("screw_cut_pc2", "cyl", V(-300 + 100, RY + 80, 20 + 186), axes_z(V(0, 0, 1), (1, 0, 0)),
    [dict(scene="Z2", order=3, type="in", frm=V(0, 0, 0)), dict(scene="Z3", order=0, type="out", to=V(0, 0, -60))], segs=[[8, -186, 186]], hole=0, cls="steel")

# ---------------------------------------------------------------- Z3 feet
scene("Z3", "Lift the frame and fit the four feet", "Each 65 mm foot sits under a bottom corner of the frame and clamps to both bottom 2020s. "
      "The Z motors and bottom rod clamps hang below the frame, so everything stands 65 mm off the floor.", V(900, -900, 250), V(0, 0, 100))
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

    # --- bottom rod holders + motor mounts
    for k, dy in enumerate((-Z.ROD_DY, Z.ROD_DY)):
        sc = scene(f"Z4.{P}{k+1}", f"Bottom rod holder, {nm}, {'front' if dy < 0 else 'rear'}",
                   ROD_POS + "The clamp block hangs <b>below</b> the bottom 2020. 2 × M5×10 + T-nut into the 2020, then the rod pinch: 2 × M3×20 with a nut in the hex pocket.",
                   camp(0, dy, 0, [-s * 160, -170 if dy < 0 else 170, -120]), L2W(s, 20, dy, -10, ZB), "Block hangs below the frame, rod bore in line.")
        stl(f"{P}_rhb{k}", "rod_holder", s, (dy, 0), ZB - 20.0, [dict(scene=sc, order=1, type="in", frm=V(0, 0, -60))])
        for q, yy in enumerate((-11, 11)):
            tnut(f"{P}_rhb{k}_tn{q}", s, (-3, dy + yy, -10 + ZB - ZB), (1, 0, 0), ZB, sc, 0)
            screw(f"{P}_rhb{k}_m5{q}", s, (6, dy + yy, 10 - 20), (-1, 0, 0), ZB, "M5×10", sc, 2 + q)
        for q, zz in enumerate((-25.0, -13.5)):
            nut(f"{P}_rhb{k}_n{q}", s, (38.5, dy - 9.8, zz + 0 - 20), (0, 1, 0), ZB, sc, 4)
            screw(f"{P}_rhb{k}_m3{q}", s, (38.5, dy + 6.5, zz - 20), (0, -1, 0), ZB, "M3×20", sc, 5 + q)
    sc = scene(f"Z5.{P}", f"Z motor and mount, {nm}", f"Front edge <b>{PL['motor_mount_front_edge']:.1f} mm</b> from the front inner face. "
               "The motor mount's shelf is flush with the underside of the bottom 2020. 2 × M5×10 + T-nut into the 2020, then the NEMA17 hangs <b>below</b> "
               "the shelf with 4 × M3×12 down through it (shaft up; add M3 washers if the motor taps are shallow).",
               camp(0, 0, 0, [-s * 220, -260, -140]), L2W(s, 40, 0, -45, ZB), "Motor bottom 55 mm below the frame.")
    stl(f"{P}_mm", "motor_mount", s, (0, 0), ZB - 20.0, [dict(scene=sc, order=1, type="in", frm=V(0, 0, -70))])
    for q, yy in enumerate((-31, 31)):
        tnut(f"{P}_mm_tn{q}", s, (-3, yy, -10), (1, 0, 0), ZB, sc, 0)
        screw(f"{P}_mm_m5{q}", s, (6, yy, -10), (-1, 0, 0), ZB, "M5×10", sc, 2 + q)
    cyl(f"{P}_motor", L2W(s, XI - 180 - 0, 0, 0, 0)[:0] + L2W(s, Z.AXIS_U, 0, 0, 0)[:2] + [ZB - 20.0 - 27.0 - 24.0], [[42.3, -24, 24]], 0,
        [dict(scene=sc, order=4, type="in", frm=V(0, 0, -80))], cls="dim")
    for q, (uu, yy) in enumerate(((14.5, -15.5), (14.5, 15.5), (45.5, -15.5), (45.5, 15.5))):
        screw(f"{P}_mm_m3{q}", s, (uu, yy, -20 - 20), (0, 0, -1), ZB, "M3×12", sc, 5 + q, dist=30)
    # --- coupler, lead screw, rods
    sc = scene(f"Z6.{P}", f"Coupler, lead screw and rods, {nm}", "5×8 flexible coupler on the motor shaft, TR8x8 screw 12 mm into the coupler (and 6 mm into the 608 at the top). "
               "The two 426 mm rods drop into the bottom holders.", camp(0, 0, 0, [-s * 260, -330, 120]), L2W(s, 30, 0, 150, ZB), "Screw 12 mm into the coupler.")
    ux, uy, _ = L2W(s, Z.AXIS_U, 0, 0, 0)
    cyl(f"{P}_coupler", V(ux, uy, ZB - 20.0 - 27.0 + 6.0 - 12.5 + 18), [[19, -12.5, 12.5]], 5, [dict(scene=sc, order=0, type="in", frm=V(0, 0, -60))], cls="steel")
    cyl(f"{P}_leadscrew", V(ux, uy, (ZB + 6.0 - 12.0 + ZT - 14.0) / 2.0), [[8, -(ZT - 14.0 - ZB - 6.0 + 12.0) / 2, (ZT - 14.0 - ZB - 6.0 + 12.0) / 2]], 0,
        [dict(scene=sc, order=1, type="in", frm=V(0, 0, 120))], cls="steel")
    for k, dy in enumerate((-Z.ROD_DY, Z.ROD_DY)):
        rx, ry, _ = L2W(s, Z.AXIS_U, dy, 0, 0)
        z0, z1 = ZB - 52.0, ZT - 6.5
        cyl(f"{P}_rod{k}", V(rx, ry, (z0 + z1) / 2), [[8, -(z1 - z0) / 2, (z1 - z0) / 2]], 0, [dict(scene=sc, order=2 + k, type="in", frm=V(0, 0, 140))], cls="metal")
    # --- bed holder
    sc = scene(f"Z7.{P}", f"Bed holder, {nm}", "Slide the holder onto the two rods with an LM8LUU in each tower and pinch each one with 1 × M5×12 + nut from the side. From each tower a 45° web rises to a cradle "
               "that will hold an X beam. The TR8x8 brass nut goes <b>under</b> the spine with 4 × M3×20 inserted <b>upward from below</b> and nuts on top.",
               camp(0, 0, 0, [-s * 240, -280, 40]), L2W(s, 30, 0, -40, ZC), "Holder slides freely on both rods.")
    stl(f"{P}_bh", "bed_holder", s, (0, 0), ZC, [dict(scene=sc, order=0, type="in", frm=V(-s * 0, 0, 0))])
    zm = (Z.HB_ZB + Z.HB_ZH) / 2
    for k, dy in enumerate((-Z.ROD_DY, Z.ROD_DY)):
        bx, by, _ = L2W(s, Z.AXIS_U, dy, 0, 0)
        cyl(f"{P}_lm8_{k}", V(bx, by, ZC + zm), [[15, -22.5, 22.5]], 8, [dict(scene=sc, order=1 + k, type="in", frm=V(-s * 60, 0, 0))], cls="steel")
        screw(f"{P}_bh_m5p_{k}", s, (Z.HB_PINCH_U, dy + 4.0, zm), (0, -1, 0), ZC, "M5×12", sc, 3 + 2 * k)
        nut(f"{P}_bh_m5pn_{k}", s, (Z.HB_PINCH_U, dy - 7.0, zm), (0, 1, 0), ZC, sc, 3 + 2 * k)
    nx_, ny_, _ = L2W(s, Z.AXIS_U, 0, 0, 0)
    zn = Z.HB_NUT_Z
    cyl(f"{P}_brass", V(nx_, ny_, ZC + zn - 1.75 + 5.75), [[22, -1.75, 1.75], [10.2, 1.75, 13.25]], 8, [dict(scene=sc, order=8, type="in", frm=V(0, 0, -50))], cls="gold")
    for q, (uu, yy) in enumerate(((24.3, -5.7), (24.3, 5.7), (35.7, -5.7), (35.7, 5.7))):
        screw(f"{P}_bh_m316{q}", s, (uu, yy, zn - Z.NUT_FLANGE), (0, 0, 1), ZC, "M3×20", sc, 9 + q, dist=30)
        nut(f"{P}_bh_m316n{q}", s, (uu, yy, Z.HB_ZH - 2.4), (0, 0, -1), ZC, sc, 9 + q)
    # --- beam cradle screws (the beams themselves go in the common scene Z8, after both holders)
    uc = (Z.HB_C0 + Z.HB_C1) / 2
    hw = Z.RAIL_W / 2 + Z.HB_GAP + Z.HB_CHEEK_T
    q = 0
    for dy in (-Z.ROD_DY, Z.ROD_DY):
        for sy in (-1, 1):
            tnut(f"{P}_bh_crtn{q}", s, (uc, dy + sy * (Z.RAIL_W / 2 - 3.0), Z.HB_BEAM_BOLT_Z), (0, sy, 0), ZC, "Z8", 1)
            screw(f"{P}_bh_crm5{q}", s, (uc, dy + sy * hw, Z.HB_BEAM_BOLT_Z), (0, -sy, 0), ZC, "M5×12", "Z8", 2 + q)
            q += 1
    # --- top holders
    for k, dy in enumerate((-Z.ROD_DY, Z.ROD_DY)):
        sc = scene(f"Z9.{P}{k+1}", f"Top rod holder, {nm}, {'front' if dy < 0 else 'rear'}", ROD_POS + "Straight above the bottom one. Fit the top rod holder with its clamp block hanging below the top 2020: 2 × M5×10 + T-nut, then the rod pinch (2 × M3×20 + nut). "
                   "Do not tighten the pinch yet.", camp(0, dy, 0, [-s * 160, -170 if dy < 0 else 170, 20]), L2W(s, 20, dy, -10, ZT),
                   "Rod bore in line with the bottom holder.")
        stl(f"{P}_rht{k}", "rod_holder", s, (dy, 0), ZT, [dict(scene=sc, order=1, type="in", frm=V(0, 0, 60))])
        for q, yy in enumerate((-11, 11)):
            tnut(f"{P}_rht{k}_tn{q}", s, (-3, dy + yy, 10), (1, 0, 0), ZT, sc, 0)
            screw(f"{P}_rht{k}_m5{q}", s, (6, dy + yy, 10), (-1, 0, 0), ZT, "M5×10", sc, 2 + q)
        for q, zz in enumerate((-25.0, -13.5)):
            nut(f"{P}_rht{k}_n{q}", s, (38.5, dy - 9.8, zz), (0, 1, 0), ZT, sc, 4)
            screw(f"{P}_rht{k}_m3{q}", s, (38.5, dy + 6.5, zz), (0, -1, 0), ZT, "M3×20", sc, 5 + q)
    sc = scene(f"Z9.{P}3", f"Lead-screw top holder and 608, {nm}", "The 608ZZ presses into the holder's pocket (it opens downward) and the screw's top end enters it. Poke out the 0.2 mm bridge over the screw holes first, "
               f"then 2 × M5×10 + T-nut, front edge <b>{PL['top_holder_front_edge']:.1f} mm</b> from the front inner face.", camp(0, 0, 0, [-s * 200, -200, 40]), L2W(s, 30, 0, -10, ZT), "Screw spins freely in the 608.")
    stl(f"{P}_sth", "screw_top_holder", s, (0, 0), ZT, [dict(scene=sc, order=1, type="in", frm=V(0, 0, 60))])
    cyl(f"{P}_608", V(ux, uy, ZT - 6.5 + 3.5 - 10), [[22, -3.5, 3.5]], 8, [dict(scene=sc, order=0, type="in", frm=V(0, 0, -50))], cls="steel")
    for q, yy in enumerate((-11, 11)):
        tnut(f"{P}_sth_tn{q}", s, (-3, yy, 10), (1, 0, 0), ZT, sc, 2)
        screw(f"{P}_sth_m5{q}", s, (6, yy, 10), (-1, 0, 0), ZT, "M5×10", sc, 3 + q)
    # --- bed on arms (reuse arms), done in common scene below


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
order += ["Z4.L1", "Z4.L2", "Z5.L", "Z6.L", "Z7.L", "Z9.L1", "Z9.L2", "Z9.L3"]
order += ["Z4.R1", "Z4.R2", "Z5.R", "Z6.R", "Z7.R", "Z9.R1", "Z9.R2", "Z9.R3"]

# the two X beams span both holders
scene("Z8", "X beams", f"Cut two 2020 X beams to {Z.RAIL_L:.0f} mm and drill 2 × Ø4.5 mm vertically on the centre line, {Z.BED_HOLE_U - Z.RAIL_U0:.0f} mm from each end "
      f"({Z.BED_HOLE:.0f} mm apart), for the bed screws. The 6.2 mm slot opening takes the bit through the top and bottom faces; only the core ligament above and below the centre bore is drilled (pilot 3 mm first). "
      "Slide 2 spring T-nuts into each side slot, drop each beam into its two cradles (front beam in the front cradles, rear in the rear) and fit 1 × M5×12 through each cheek. Finger-tight until the bed is on.",
      V(650, -650, ZC + 260), V(0, YC, ZC), "Each beam sits down in both cradles.")
for k, dy in enumerate((-Z.ROD_DY, Z.ROD_DY)):
    M = [[-1, 0, 0, XI], [0, 1, 0, YC + dy - Z.ROD_DY], [0, 0, 1, ZC], [0, 0, 0, 1]]
    obj(f"bedbeam{k}", "stl", [0, 0, 0], [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [dict(scene="Z8", order=0, type="in", frm=V(0, 0, 80))],
        file="z/bed_rail.stl", M=M, cls="metal")
order += ["Z8"]

# bed on arms, level, travel
scene("Z10", "Align and tighten", "Line everything up with the rods, then tighten all pinch screws. Both bed holders must slide the full length without binding.", V(900, -900, 450), V(0, 0, 300), "Smooth travel, no binding.")
sc = "Z11"
scene("Z11", "Bed on the beams", "Put a printed cap on the beam at each bed hole (its key drops into the open top slot). M4×40 goes down through a bed corner hole, a spring, the cap and the beam, "
      f"and a thumb nut (Ø{Z.KNOB_D:.0f} mm max) on the beam's underside sets the level. Then tighten the cradle M5s. "
      f"The bed top sits {Z.BED_ABOVE_ARM:.1f} mm above the beam top (3 mm plate + 10 mm spring + 1.5 mm cap).", V(700, -700, ZC + 220), V(0, YC, ZC + 20), f"Bed top {Z.BED_ABOVE_ARM:.1f} mm above the beams.")
bz = ZC + Z.ARM_RISE + Z.BED_ABOVE_ARM
obj("bed", "box", V(0, YC, bz - 1.5), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [dict(scene="Z11", order=0, type="in", frm=V(0, 0, 120))], dims=[310, 310, 3], cls="dim")
q = 0
for s in (-1, 1):
    for dy in (-Z.ROD_DY, Z.ROD_DY):
        q += 1
        p = L2W(s, XI - Z.BED_HOLE / 2, dy, 0, ZC)
        pad = ZC + Z.ARM_RISE
        obj(f"bedcap{q}", "box", V(p[0], p[1], pad + Z.CAP_T / 2), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [dict(scene="Z11", order=1, type="in", frm=V(0, 0, 60))], dims=[14, 20, Z.CAP_T], cls="print")
        obj(f"spring{q}", "cyl", V(p[0], p[1], pad + Z.CAP_T + 5), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [dict(scene="Z11", order=1, type="in", frm=V(0, 0, 60))], segs=[[9, -5, 5]], hole=4.5, cls="steel")
        fl = ZC + Z.RAIL_Z[0]                          # beam underside
        obj(f"knob{q}", "cyl", V(p[0], p[1], fl - Z.KNOB_H / 2), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [dict(scene="Z11", order=2, type="in", frm=V(0, 0, -60))], segs=[[Z.KNOB_D, -Z.KNOB_H / 2, Z.KNOB_H / 2]], hole=4.0, cls="dark")
        obj(f"m4_{q}", "screw", V(p[0], p[1], bz), axes_z(V(0, 0, -1), (1, 0, 0)), [dict(scene="Z11", order=3, type="in", frm=V(0, 0, 40), spin=4)], spec="M4×40")
scene("Z12", "Level the two sides", "Both Z motors share one driver. With them unpowered, turn each lead screw by hand until the bed is level side to side, then power on. Re-check after any crash.",
      V(0, -800, ZC + 120), V(0, YC, ZC + 20), "Bed level side to side.")
scene("Z13", "Z travel", "Bed travel is about 321 mm (Klipper <code>position_max: 320</code>). At the top the holder clears the top rod clamps by 3.2 mm and the X beams by 4 mm; the beams, caps and knobs ride with the bed.",
      V(900, -900, 450), V(0, 0, 300), "About 3 mm clearance at the top.")
for o in objs:                       # the whole bed assembly rides up 0..320 mm in Z13
    if o["id"].startswith(("bed", "L_bh", "R_bh", "L_rail", "R_rail", "L_lm8", "R_lm8", "L_brass", "R_brass", "spring", "knob", "m4_")) and not o["id"].startswith("bed_ghost"):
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
