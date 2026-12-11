"""Generate data/toolhead.json + _assets/toolhead/*.stl: own toolhead rev 3 (plate, shroud, probe mount, duct + 2 E34M1 belt grabbers).

Positions of every screw and insert come from the CAD (cad/toolhead_own.py cuts, the sim hardware model, and bores detected
in the *_installed.stl files). Installed frame = X-beam frame: nozzle (0, -34.64), beam centre Y 0; world Z = frame Z + 504.85.
The X beam / rail / carriage are drawn as a short stub for context (the XY gantry part is not built yet).
"""
import json
import math
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(REPO / "cad"))
from mercury_toolhead import ToolheadParams  # noqa: E402
from gen_frame import axes_z, mul, V          # noqa: E402

P = ToolheadParams()
from toolhead_own import PP  # noqa: E402  compact probe mount position
ZO = 439.85 + 65.0
objs, scenes = [], []
I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
ASSETS = HERE / "_assets" / "toolhead"
ASSETS.mkdir(parents=True, exist_ok=True)
for src, name in (("stl/toolhead_own/own_plate_installed.stl", "plate"), ("stl/toolhead_own/own_shroud_installed.stl", "shroud"),
                  ("stl/toolhead_own/own_probe_mount_installed.stl", "probe_mount"), ("stl/toolhead_own/own_duct_installed.stl", "duct"),
                  ("stl/toolhead/e34m1/installed/e34m1_belt_grabbers.stl", "grabbers"), ("stl/toolhead/e34m1/installed/ref_5015_blower.stl", "blower5015")):
    shutil.copyfile(REPO / src, ASSETS / f"{name}.stl")


def W(x, y, z):
    return [float(x), float(y), float(z) + ZO]


def scene(sid, title, text, cam, tgt, check=""):
    scenes.append(dict(id=sid, part="toolhead", title=title, text=text, check=check, cam=dict(pos=cam, target=tgt), counts={}))
    return sid


def obj(oid, kind, pos, R, acts, **kw):
    objs.append(dict(id=oid, kind=kind, pos=[float(x) for x in pos], R=R, acts=acts, **kw))


def stl(oid, name, sc, order, frm=V(0, 0, 0), cls="print", color=None):
    M = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, ZO], [0, 0, 0, 1]]
    obj(oid, "stl", [0, 0, 0], I, [dict(scene=sc, order=order, type="in", frm=frm)], file=f"toolhead/{name}.stl", M=M, cls=cls, **({"color": color} if color else {}))


def screw(oid, seat, d, spec, sc, order, spin=3, dist=24):
    p = W(*seat)
    hint = (1, 0, 0) if abs(d[0]) < .9 else (0, 0, 1)
    obj(oid, "screw", p, axes_z(mul(d, -1), hint), [dict(scene=sc, order=order, type="in", frm=mul(d, -dist), spin=spin)], spec=spec)


def insert(oid, c, d, sc, order, depth=4.0):
    """Heat-set insert Ø4.25 x 4, pressed from the pocket mouth c along d (into the part)."""
    hint = (1, 0, 0) if abs(d[0]) < .9 else (0, 0, 1)
    p = W(*c)
    obj(oid, "cyl", [p[0] + d[0] * depth / 2, p[1] + d[1] * depth / 2, p[2] + d[2] * depth / 2], axes_z(d, hint),
        [dict(scene=sc, order=order, type="in", frm=mul(d, -22))], segs=[[4.25, -depth / 2, depth / 2]], hole=3.0, cls="gold")


def nut(oid, c, d, sc, order):
    hint = (1, 0, 0) if abs(d[0]) < .9 else (0, 0, 1)
    obj(oid, "cyl", W(*c), axes_z(d, hint), [dict(scene=sc, order=order, type="in", frm=mul(d, 18))], segs=[[5.6 / math.sqrt(3) * 2, -1.3, 1.3]], hole=3.0, cls="steel", hex=True)


def cyl(oid, c, segs, acts, hole=0, cls="metal", color=None, hex=False, d=(0, 0, 1)):
    kw = dict(segs=segs, hole=hole, cls=cls, hex=hex)
    if color:
        kw["color"] = color
    obj(oid, "cyl", W(*c), axes_z(V(*d), (1, 0, 0)), acts, **kw)


def box(oid, c, dims, acts, color):
    obj(oid, "box", W(*c), I, acts, dims=dims, color=color)


nx, ny, tip = P.NOZZLE_X, P.NOZZLE_Y, P.NOZZLE_TIP_Z
hf, hb = P.hs_y
Y0 = -28.6                                           # plate front face (PLATE_Y0)
IN, FRM = lambda sc, o, f=V(0, 0, 0): [dict(scene=sc, order=o, type="in", frm=f)], None

# ---------------------------------------------------------------- T0 context + T1 inserts
sc = scene("T1", "Toolhead rev 3: four printed parts", "Plate (MGN12H carrier), shroud (heatsink cradle, 4010 face, PTFE clamp built in), probe mount and fan duct, plus the 2 stock "
           "E34M1 belt grabbers. It carries your CR-10 heatsink, bimetal heatbreak and Volcano block, a 4010, a 5015 and an M12 probe. "
           "<b>Not printed or test-fitted yet</b>: expect small fit changes. The X beam is drawn as a short stub.", V(180, -170, 640), V(0, -10, 470), "Printed in PETG-HS; duct needs supports.")
box("beamstub", [0, 0, 10], [200, 20, 20], [dict(scene=sc, order=0, type="in", frm=V(0, 0, 0))], 0xaab4c0)
box("railstub", [0, 0, 24], [200, 12, 8], [dict(scene=sc, order=0, type="in", frm=V(0, 0, 0))], 0x8b95a3)
box("carriage", [0, 0, 28], [45.4, 27, 10], [dict(scene=sc, order=0, type="in", frm=V(0, 0, 0))], 0x39424e)
stl("plate_ghost", "plate", "T1.1", -1, frm=V(0, 0, 0))
objs[-1]["acts"].append(dict(scene="T2", order=0, type="out", to=V(0, 0, 0)))      # replaced by the real one in T2 (same pose)
sc = scene("T1.1", "Heat-set inserts in the plate (8)", "Press <b>8</b> Flux M3 × 4.25 OD × 4 inserts into the plate with the iron, square to the face, flush, never proud: 2 for the heatsink bolts "
           "(X ±7), 4 for the shroud tabs (X ±18, Z 2 and 27.5) on the front face, and 2 for the duct screws on the rear face (X ±18, Z 36).",
           V(120, -220, 640), V(0, -5, 470), "All 8 flush, pockets Ø3.95.")
for k, (x, z) in enumerate(((-7, 19.5), (7, 19.5))):
    insert(f"ins_hs{k}", (x, Y0, z), V(0, 1, 0), sc, k)
for k, (x, z) in enumerate(((-18, 2.0), (-18, 27.5), (18, 2.0), (18, 27.5))):
    insert(f"ins_tab{k}", (x, Y0, z), V(0, 1, 0), sc, 2 + k)
for k, x in enumerate((-18, 18)):
    insert(f"ins_duct{k}", (x, 16.6, 36.0), V(0, -1, 0), sc, 6 + k)
sc = scene("T1.2", "Heat-set inserts in the shroud (6)", "4 inserts on the 4010 face (X ±16, Z 2.5 and 34.5) and 2 on the left rib for the probe mount (Y −32.49, Z −5 and 15).",
           V(-60, -300, 560), V(0, -40, 480), "All 6 flush.")
for k, (x, z) in enumerate(((-16, 2.5), (-16, 34.5), (16, 2.5), (16, 34.5))):
    insert(f"ins_fan{k}", (x, -48.15, z), V(0, 1, 0), sc, k)
for k, z in enumerate((-5.0, 15.0)):
    insert(f"ins_probe{k}", (-22.05, -32.49, z), V(1, 0, 0), sc, 4 + k)
stl("shroud_pre", "shroud", sc, -1, frm=V(0, 0, 0))
objs[-1]["acts"].append(dict(scene="T5", order=0, type="out", to=V(0, 0, 0)))
# ---------------------------------------------------------------- T2 plate on carriage
sc = scene("T2", "Plate onto the X carriage", "Set the plate on the MGN12H carriage and drive <b>4 × M3×8</b> through the plate's 20 × 20 bores (heads sit in 6.4 mm counterbores). "
           "Confirm the carriage's thread depth first: the screws must clamp without bottoming.", V(150, -140, 640), V(0, -5, 470), "4 screws tight, plate flat on the carriage.")
stl("plate", "plate", sc, 0, frm=V(0, 0, 50))
for k, (x, y) in enumerate(((-10, -10), (10, -10), (-10, 10), (10, 10))):
    screw(f"pl_m3_{k}", (x, y, 37.0), V(0, 0, -1), "M3×8", sc, 1 + k)
# ---------------------------------------------------------------- T3 grabbers
sc = scene("T3", "Belt grabbers into the plate notches", "Slide the 2 stock E34M1 belt grabbers into the plate's notches from the front. They need no screws: the fit is 0.3 mm, so check they "
           "hold the belt ends later (they are © Jonathan Harper, CC BY-NC-SA 4.0).", V(160, -200, 600), V(0, -20, 470), "Grabbers seated, 0.3 mm fit.")
stl("grabbers", "grabbers", sc, 0, frm=V(0, -40, 0), cls="metal")
# ---------------------------------------------------------------- T4 hotend
sc = scene("T4", "Heatsink and Volcano block onto the plate", "Bolt the CR-10 heatsink to the plate's front with <b>2 × M3×16</b> into the inserts (fits 10 and 12 mm heatsinks). "
           "<b>Clock the Volcano block so its heater and thermistor end faces forward (−Y)</b> and the heatsink's set screw faces front; fit the silicone sock. "
           "Rear or sideways clocking clashes with the plate, shroud and duct.", V(-120, -220, 560), V(0, -30, 480), "Heater end forward, nozzle at X 0, Y −34.64.")
box("heatsink", [nx, (hf + hb) / 2, (P.hs_z0 + P.hs_z1) / 2], [P.HS_W, hb - hf, P.hs_z1 - P.hs_z0], IN(sc, 0, V(0, -40, 0)), 0xb8c0cc)
cyl("heatbreak", [nx, ny, (tip + 25 + P.hs_z0) / 2], [[3, -(P.hs_z0 - tip - 25) / 2, (P.hs_z0 - tip - 25) / 2]], IN(sc, 0, V(0, -40, 0)), color=0x8b95a3)
box("heater", [nx, ny - 4.25, tip + 15], [11.5, 20, 20], IN(sc, 0, V(0, -40, 0)), 0xc9a227)
box("sock", [nx, ny - 4.25, tip + 15], [13.5, 22, 22], [dict(scene=sc, order=3, type="in", frm=V(0, -30, 0))], 0xd7793f)
cyl("nozzle", [nx, ny, tip + 2.5], [[7, -2.5, 2.5]], IN(sc, 0, V(0, -40, 0)), color=0xc9a227, hex=True)
cyl("coupler", [nx, ny, P.hs_z1 + 6], [[12.7, -6, 6]], IN(sc, 0, V(0, -40, 0)), cls="steel", hex=True)
for k, x in enumerate((-P.HS_BOLT_X, P.HS_BOLT_X)):
    screw(f"hs_m3_{k}", (x, hf, P.hs_bolt_z), V(0, 1, 0), "M3×16", sc, 1 + k, dist=30)
# ---------------------------------------------------------------- T5 shroud + tabs
sc = scene("T5", "Shroud over the heatsink, tabs to the plate", "Slide the shroud on from the front over the heatsink (it carries the PTFE clamp boss and the cable ribs). "
           "Fix its 4 tabs to the plate: <b>4 × M3×8 along +Y</b> into the plate inserts (X ±18, Z 2 and 27.5).", V(-110, -240, 600), V(0, -30, 490), "Tabs flush on the plate, shroud clear of the heatsink fins.")
stl("shroud", "shroud", sc, 0, frm=V(0, -50, 0))
for k, (x, z) in enumerate(((-18, 2.0), (-18, 27.5), (18, 2.0), (18, 27.5))):
    screw(f"tab_m3_{k}", (x, Y0 - 4.0, z), V(0, 1, 0), "M3×8", sc, 1 + k)
# ---------------------------------------------------------------- T6 4010
sc = scene("T6", "4010 fan on the shroud", "Fit the 4010 on the shroud's front face with <b>4 × M3×16</b> into its inserts, cable at the top right. It blows through the funnel across the whole fin stack.",
           V(0, -260, 580), V(0, -50, 490), "Cable top-right, 24 V fan.")
fy0, fy1 = P.FRONT_Y0 - 10.0, P.FRONT_Y0
box("fan4010", [nx, (fy0 + fy1) / 2, P.FAN_Z_CTR], [40, 10, 40], IN(sc, 0, V(0, -40, 0)), 0x232a33)
for k, (x, z) in enumerate(P.fan_holes):
    screw(f"fan_m3_{k}", (x, fy0, z), V(0, 1, 0), "M3×16", sc, 1 + k, dist=30)
# ---------------------------------------------------------------- T7 duct + 5015
sc = scene("T7", "Duct and 5015 blower", "Press the 5015 blower onto the duct's inlet (1 × M3×20 + washer), then fit the duct to the rear of the plate with <b>2 × M3×30</b> from the inlet's rear face "
           "into the plate inserts (X ±18, Z 36). Clear the supports from the outlets first. <b>5015 screw position approximate.</b>", V(110, 260, 600), V(0, 0, 470), "Outlets clear, nozzle 0.96 mm below the outlets.")
stl("duct", "duct", sc, 0, frm=V(0, 60, 0))
stl("blower", "blower5015", sc, 1, frm=V(0, 50, 0), cls="dark")
screw("blower_m3", (7.5, 22.7, 39.0), V(0, -1, 0), "M3×20", sc, 2)
for k, x in enumerate((-18, 18)):
    screw(f"duct_m3_{k}", (x, 38.6, 36.0), V(0, -1, 0), "M3×30", sc, 3 + k, dist=30)
# ---------------------------------------------------------------- T8 probe
sc = scene("T8", "M12 probe and its mount", "Probe mount onto the shroud's left rib with <b>2 × M3×8 along X</b> (Y −32.49, Z −5 and 15). Push the M12 up through its C-clamp, set its tip "
           "<b>1.5-2.0 mm above the nozzle tip</b> with a feeler gauge, then snug the radial M3×8 + nut gently.", V(-230, -170, 520), V(-28, -45, 470), "Probe tip 1.5-2.0 mm above the nozzle; offsets x −26.5, y −12.36.")
stl("probemount", "probe_mount", sc, 0, frm=V(-40, 0, 0))
for k, z in enumerate((-5.0, 15.0)):
    screw(f"pm_m3_{k}", (-26.05, -32.49, z), V(1, 0, 0), "M3×8", sc, 1 + k)
cyl("m12", [PP.PROBE_X, PP.PROBE_Y, (P.probe_tip_z + P.probe_tip_z + P.PROBE_BODY_L) / 2], [[12, -P.PROBE_BODY_L / 2, P.PROBE_BODY_L / 2]],
    [dict(scene=sc, order=3, type="in", frm=V(0, 0, -50))], color=0x8b95a3)
py, pz, ph, (pn0, pn1) = PP.probe_screw
screw("probe_radial", (ph, py, pz), V(1, 0, 0), "M3×8", sc, 4)
nut("probe_nut", ((pn0 + pn1) / 2, py, pz), V(1, 0, 0), sc, 4)
# ---------------------------------------------------------------- T9 PTFE
cy, cz = P.cap_pinch
sc = scene("T9", "PTFE tube and pinch", "Push the 4 mm PTFE down through the clamp boss on the shroud roof into the heatsink coupler, then tighten the pinch (<b>M3×12 + nut</b>) until the tube cannot be pulled out by hand. "
           "Zip-tie the heater, thermistor and 4010 leads through the right rib slots and the probe lead through the left rib; leave a service loop.",
           V(90, -150, 640), V(0, -35, 520), "Tube cannot be pulled out; leads not under tension.")
cyl("ptfe", [nx, ny, (P.hs_z1 + 12 + P.DECK_Z + P.CAP_T + P.CAP_BOSS_H + 25) / 2], [[4, -((P.DECK_Z + P.CAP_T + P.CAP_BOSS_H + 25) - (P.hs_z1 + 12)) / 2,
    ((P.DECK_Z + P.CAP_T + P.CAP_BOSS_H + 25) - (P.hs_z1 + 12)) / 2]], [dict(scene=sc, order=0, type="in", frm=V(0, 0, 60))], color=0xe9eef3)
screw("ptfe_pinch", (nx - 6.0, cy, cz), V(1, 0, 0), "M3×12", sc, 1)
nut("ptfe_nut", (nx + 4.8, cy, cz), V(1, 0, 0), sc, 1)
sc = scene("T10", "Final check", "Nozzle at X 0, Y −34.64; probe offset x −26.5, y −12.36; X travel ±155.25 mm; at least 5 mm to the rear steppers. The X stops touch only the plate at nozzle X ±156.5. "
           "Re-check the probe offset after any hotend service.", V(200, -250, 640), V(0, -10, 480), "Moves the full X travel without touching the beam or steppers.")
for o in objs:
    if o["kind"] == "screw":
        s0 = o["acts"][0]["scene"]
        c = next(s for s in scenes if s["id"] == s0)["counts"]
        c[o["spec"]] = c.get(o["spec"], 0) + 1
(HERE / "data" / "toolhead.json").write_text(json.dumps(dict(part=dict(id="toolhead", title="Toolhead and hotend", summary="Rev 3, 4 printed parts"), scenes=scenes, objects=objs), separators=(",", ":")))
tot = {}
for o in objs:
    if o["kind"] == "screw":
        tot[o["spec"]] = tot.get(o["spec"], 0) + 1
print(len(scenes), "scenes", len(objs), "objects", tot)
