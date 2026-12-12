"""Generate data/toolhead.json + _assets/toolhead/*.stl: box toolhead (plate, cover, duct + 2 E34M1 belt grabbers).

Positions of every screw and insert come from the CAD (cad/toolhead_box.py constants and cuts). Installed frame = X-beam frame: nozzle (0, -34.64), beam centre Y 0; world Z = frame Z + 504.85.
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
import toolhead_box as B  # noqa: E402
from toolhead_box import _tm  # noqa: E402
ZO = 439.85 + 65.0
objs, scenes = [], []
I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
ASSETS = HERE / "_assets" / "toolhead"
ASSETS.mkdir(parents=True, exist_ok=True)
for src, name in (("stl/toolhead_box/box_plate_installed.stl", "plate"), ("stl/toolhead_box/box_cover_installed.stl", "cover"),
                  ("stl/toolhead_box/box_duct_installed.stl", "duct"), ("stl/toolhead/e34m1/installed/e34m1_belt_grabbers.stl", "grabbers")):
    shutil.copyfile(REPO / src, ASSETS / f"{name}.stl")
_tm(B.blower()).export(ASSETS / "blower5015.stl")     # the 5015 as it sits on the cover's right face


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
YF, ZB = B.Y_F, B.Z_B
IN = lambda sc, o, f=V(0, 0, 0): [dict(scene=sc, order=o, type="in", frm=f)]

# ---------------------------------------------------------------- T1 context + inserts
sc = scene("T1", "Box toolhead: three printed parts", "Plate (MGN12H carrier), cover (a box round the heatsink: 4010 on the front, 5015 on the right breathing from inside, "
           "hex grille and M12 clamp on the left) and duct, plus the 2 stock E34M1 belt grabbers. It carries your CR-10 heatsink, bimetal heatbreak and Volcano block. "
           "<b>Not printed or test-fitted yet</b>: expect small fit changes. The X beam is drawn as a short stub.", V(180, -200, 640), V(0, -30, 470), "Printed in PETG-HS; the cover prints on its fan face, the duct on its rear face.")
box("beamstub", [0, 0, 10], [200, 20, 20], [dict(scene=sc, order=0, type="in", frm=V(0, 0, 0))], 0xaab4c0)
box("railstub", [0, 0, 24], [200, 12, 8], [dict(scene=sc, order=0, type="in", frm=V(0, 0, 0))], 0x8b95a3)
box("carriage", [0, 0, 28], [45.4, 27, 10], [dict(scene=sc, order=0, type="in", frm=V(0, 0, 0))], 0x39424e)
stl("plate_ghost", "plate", "T1.1", -1, frm=V(0, 0, 0))
objs[-1]["acts"].append(dict(scene="T2", order=0, type="out", to=V(0, 0, 0)))      # replaced by the real one in T2 (same pose)
sc = scene("T1.1", "Heat-set inserts in the plate (6)", "Press <b>6</b> Flux M3 × 4.25 OD × 4 inserts into the plate with the iron, square to the face, flush, never proud: 2 on the front face for the heatsink bolts "
           "(X ±7), 2 in the top for the cover's top flange (X ±15, Y −23.5) and 2 in the bottom for its bottom tabs (X ±15, Y −25.5).",
           V(120, -220, 640), V(0, -5, 470), "All 6 flush, pockets Ø3.95.")
for k, x in enumerate((-P.HS_BOLT_X, P.HS_BOLT_X)):
    insert(f"ins_hs{k}", (x, Y0, P.hs_bolt_z), V(0, 1, 0), sc, k)
for k, (x, y) in enumerate(B.COVER_TOP_SCREWS):
    insert(f"ins_top{k}", (x, y, B.PLATE_TOP), V(0, 0, -1), sc, 2 + k)
for k, (x, y) in enumerate(B.COVER_BOT_SCREWS):
    insert(f"ins_bot{k}", (x, y, B.PLATE_BOT), V(0, 0, 1), sc, 4 + k)
bf = B._blower_frame()
sc = scene("T1.2", "Heat-set inserts in the cover (6)", "2 on the fan face at diagonal corners (X −16 / +16), 2 on the right face for the 5015's ears and 2 in the floor for the duct posts (X ±14.5, Y −49).",
           V(-60, -300, 560), V(0, -50, 480), "All 6 flush.")
for k, (x, z) in enumerate(B.FAN_HOLES):
    insert(f"ins_fan{k}", (x, YF, z), V(0, 1, 0), sc, k)
for k, (y, z) in enumerate(bf["ears"]):
    insert(f"ins_bl{k}", (B.X_R, y, z), V(-1, 0, 0), sc, 2 + k)
for k, (x, y) in enumerate(B.DUCT_POSTS):
    insert(f"ins_duct{k}", (x, y, ZB), V(0, 0, 1), sc, 4 + k)
stl("cover_pre", "cover", sc, -1, frm=V(0, 0, 0))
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
           "<b>Clock the Volcano block so its heater and thermistor end faces forward (−Y)</b> and the heatsink's set screw faces front; fit the silicone sock.",
           V(-120, -220, 560), V(0, -30, 480), "Heater end forward, nozzle at X 0, Y −34.64.")
box("heatsink", [nx, (hf + hb) / 2, (P.hs_z0 + P.hs_z1) / 2], [P.HS_W, hb - hf, P.hs_z1 - P.hs_z0], IN(sc, 0, V(0, -40, 0)), 0xb8c0cc)
cyl("heatbreak", [nx, ny, (tip + 25 + P.hs_z0) / 2], [[3, -(P.hs_z0 - tip - 25) / 2, (P.hs_z0 - tip - 25) / 2]], IN(sc, 0, V(0, -40, 0)), color=0x8b95a3)
box("heater", [nx, ny - 4.25, tip + 15], [11.5, 20, 20], IN(sc, 0, V(0, -40, 0)), 0xc9a227)
box("sock", [nx, ny - 4.25, tip + 15], [13.5, 22, 22], [dict(scene=sc, order=3, type="in", frm=V(0, -30, 0))], 0xd7793f)
cyl("nozzle", [nx, ny, tip + 2.5], [[7, -2.5, 2.5]], IN(sc, 0, V(0, -40, 0)), color=0xc9a227, hex=True)
cyl("coupler", [nx, ny, P.hs_z1 + 6], [[12.7, -6, 6]], IN(sc, 0, V(0, -40, 0)), cls="steel", hex=True)
for k, x in enumerate((-P.HS_BOLT_X, P.HS_BOLT_X)):
    screw(f"hs_m3_{k}", (x, hf, P.hs_bolt_z), V(0, 1, 0), "M3×16", sc, 1 + k, dist=30)
# ---------------------------------------------------------------- T5 cover
sc = scene("T5", "Cover over the heatsink", "Slide the cover back over the heatsink until its open rear meets the plate's front face. Fix it with <b>2 × M3×8 down</b> through the top flange "
           "and <b>2 × M3×8 up</b> through the bottom tabs into the plate inserts.", V(-150, -240, 620), V(0, -45, 480), "Cover flat on the plate, heatsink centred in its pocket.")
stl("cover", "cover", sc, 0, frm=V(0, -60, 0))
for k, (x, y) in enumerate(B.COVER_TOP_SCREWS):
    screw(f"ctop_m3_{k}", (x, y, B.PLATE_TOP + 3.2), V(0, 0, -1), "M3×8", sc, 1 + k)
for k, (x, y) in enumerate(B.COVER_BOT_SCREWS):
    screw(f"cbot_m3_{k}", (x, y, B.PLATE_BOT - 3.2), V(0, 0, 1), "M3×8", sc, 3 + k)
# ---------------------------------------------------------------- T6 duct
sc = scene("T6", "Duct under the cover", "Clear the supports from the duct, then lift it into place: the blower channel sits under the right face and the 2 posts in front of the nozzle reach the cover floor. "
           "<b>2 × M3×25 up</b> through the posts into the floor inserts.", V(140, -230, 420), V(0, -30, 460), "Horn outlets 1 mm above the nozzle tip, posts tight.")
stl("duct", "duct", sc, 0, frm=V(0, 0, -50))
for k, (x, y) in enumerate(B.DUCT_POSTS):
    screw(f"duct_m3_{k}", (x, y, -21.0), V(0, 0, 1), "M3×25", sc, 1 + k, dist=30)
# ---------------------------------------------------------------- T7 4010
sc = scene("T7", "4010 fan on the front face", "Fit the 4010 on the front face with <b>2 × M3×16</b> at diagonal corners into the cover inserts. It blows through the funnel into the heatsink fins.",
           V(0, -280, 560), V(0, -70, 490), "24 V fan, blowing into the cover.")
box("fan4010", [nx, YF - 5.0, B.FAN_ZC], [40, 10, 40], IN(sc, 0, V(0, -40, 0)), 0x232a33)
for k, (x, z) in enumerate(B.FAN_HOLES):
    screw(f"fan_m3_{k}", (x, YF - 10.0, z), V(0, 1, 0), "M3×16", sc, 1 + k, dist=30)
# ---------------------------------------------------------------- T8 5015
sc = scene("T8", "5015 blower on the right face", "Set the 5015 on the right face, intake against the round hole, outlet down into the duct channel between its lips. "
           "<b>2 × M3×20</b> through its ears into the cover inserts.", V(260, -160, 560), V(30, -45, 480), "Outlet seated in the channel lips, 24 V blower.")
stl("blower", "blower5015", sc, 0, frm=V(40, 0, 0), cls="dark")
for k, (y, z) in enumerate(bf["ears"]):
    screw(f"bl_m3_{k}", (B.X_R + 15.0, y, z), V(-1, 0, 0), "M3×20", sc, 1 + k)
# ---------------------------------------------------------------- T9 probe
pz = (B.PRB_RING_Z[0] + B.PRB_RING_Z[1]) / 2
sc = scene("T9", "M12 probe", "Push the M12 up through the clamp at the bottom of the left face, set its tip <b>1.5-2.0 mm above the nozzle tip</b> with a feeler gauge, "
           "then tighten the <b>M3×16 + nut</b> across the clamp lugs gently.", V(-230, -200, 520), V(-28, -55, 470), "Probe tip 1.5-2.0 mm above the nozzle; offsets x −28.0, y −20.36.")
cyl("m12", [B.PRB_X, B.PRB_Y, (P.probe_tip_z + P.probe_tip_z + P.PROBE_BODY_L) / 2], [[12, -P.PROBE_BODY_L / 2, P.PROBE_BODY_L / 2]],
    [dict(scene=sc, order=0, type="in", frm=V(0, 0, -50))], color=0x8b95a3)
screw("probe_pinch", (B.PRB_X - 6.0, B.PRB_Y - 12.0, pz), V(1, 0, 0), "M3×16", sc, 1)
nut("probe_nut", (B.PRB_X + 7.3, B.PRB_Y - 12.0, pz), V(1, 0, 0), sc, 1)
# ---------------------------------------------------------------- T10 PTFE
sc = scene("T10", "PTFE tube", "Push the 4 mm PTFE down through the hole in the cover's top, fully into the heatsink's push-fit coupler, and fit the collet clip; the tube must not pull out by hand. "
           "Route the heater, thermistor, fan and probe leads out under the cover's rear edge; leave a service loop.",
           V(90, -170, 660), V(0, -35, 520), "Tube cannot be pulled out; leads not under tension.")
cyl("ptfe", [nx, ny, (P.hs_z1 + 12 + B.Z_T + 25) / 2], [[4, -((B.Z_T + 25) - (P.hs_z1 + 12)) / 2, ((B.Z_T + 25) - (P.hs_z1 + 12)) / 2]],
    [dict(scene=sc, order=0, type="in", frm=V(0, 0, 60))], color=0xe9eef3)
sc = scene("T11", "Final check", "Nozzle at X 0, Y −34.64; probe offset x −28.0, y −20.36; X travel ±155.25 mm. The X stops touch only the plate at nozzle X ±156.5 "
           "(duct and 5015 keep 2 mm). Re-check the probe offset after any hotend service.", V(200, -260, 640), V(0, -30, 480), "Moves the full X travel without touching the beam or steppers.")
for o in objs:
    if o["kind"] == "screw":
        s0 = o["acts"][0]["scene"]
        c = next(s for s in scenes if s["id"] == s0)["counts"]
        c[o["spec"]] = c.get(o["spec"], 0) + 1
(HERE / "data" / "toolhead.json").write_text(json.dumps(dict(part=dict(id="toolhead", title="Toolhead and hotend", summary="Box toolhead, 3 printed parts"), scenes=scenes, objects=objs), separators=(",", ":")))
tot = {}
for o in objs:
    if o["kind"] == "screw":
        tot[o["spec"]] = tot.get(o["spec"], 0) + 1
print(len(scenes), "scenes", len(objs), "objects", tot)
