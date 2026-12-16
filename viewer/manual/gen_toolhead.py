"""Generate data/toolhead.json + _assets/toolhead/*.stl: box toolhead v2 (plate, hex belt clamp, cover, duct).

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
for src, name in (("stl/toolhead_box/box_plate_installed.stl", "plate"), ("stl/toolhead_box/box_clamp_installed.stl", "clamp"),
                  ("stl/toolhead_box/box_cover_installed.stl", "cover"), ("stl/toolhead_box/box_duct_installed.stl", "duct")):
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
YF, YR = B.Y_F, B.Y_R
IN = lambda sc, o, f=V(0, 0, 0): [dict(scene=sc, order=o, type="in", frm=f)]
bf = B._blower_frame()
TABS = [(x, z) for x, z in B.CL_SCREWS if z in B.TAB_Z]
MID = [(x, z) for x, z in B.CL_SCREWS if z not in B.TAB_Z]

# ---------------------------------------------------------------- T1 context + inserts
sc = scene("T1", "Box toolhead: four printed parts", "Plate (MGN12H carrier), hex belt clamp, an open 3-wall cover (4010 on the front, 5015 on the right breathing from inside, "
           "grille and M12 probe block on the left) and a side-mounted duct. It carries your CR-10 heatsink, bimetal heatbreak and Volcano block. "
           "<b>Not printed or test-fitted yet</b>: expect small fit changes. The X beam is drawn as a short stub.", V(180, -200, 640), V(0, -30, 470),
           "Printed in PETG-HS; the clamp prints on its front face, the cover on its fan face, the duct upright.")
box("beamstub", [0, 0, 10], [200, 20, 20], [dict(scene=sc, order=0, type="in", frm=V(0, 0, 0))], 0xaab4c0)
box("railstub", [0, 0, 24], [200, 12, 8], [dict(scene=sc, order=0, type="in", frm=V(0, 0, 0))], 0x8b95a3)
box("carriage", [0, 0, 28], [45.4, 27, 10], [dict(scene=sc, order=0, type="in", frm=V(0, 0, 0))], 0x39424e)
stl("plate_ghost", "plate", "T1.1", -1, frm=V(0, 0, 0))
objs[-1]["acts"].append(dict(scene="T2", order=0, type="out", to=V(0, 0, 0)))      # replaced by the real one in T2 (same pose)
sc = scene("T1.1", "Heat-set inserts: plate (5) and clamp (2)", "Press Flux M3 × 4.25 OD × 4 inserts with the iron, square to the face, flush, never proud: <b>5</b> in the plate's front face for the belt clamp "
           "(left Z −1 / 10 / 21, right Z −1 / 21) and <b>2</b> in the clamp's front face for the heatsink bolts (X ±7).",
           V(120, -220, 640), V(0, -15, 470), "All 7 flush, pockets Ø3.95.")
for k, (x, z) in enumerate(B.CL_SCREWS):
    insert(f"ins_cl{k}", (x, B.BELT_Y0, z), V(0, 1, 0), sc, k)
stl("clamp_pre", "clamp", sc, -1, frm=V(0, 0, 0))
objs[-1]["acts"].append(dict(scene="T3", order=0, type="out", to=V(0, 0, 0)))
for k, x in enumerate((-P.HS_BOLT_X, P.HS_BOLT_X)):
    insert(f"ins_hs{k}", (x, B.CL_Y0, P.hs_bolt_z), V(0, 1, 0), sc, 5 + k)
sc = scene("T1.2", "Heat-set inserts in the cover (5)", "2 on the fan face at diagonal corners (X −16 / +16) and 3 on the right face: 1 for the 5015's rear ear and 2 for the duct.",
           V(-60, -300, 560), V(0, -50, 480), "All 5 flush.")
for k, (x, z) in enumerate(B.FAN_HOLES):
    insert(f"ins_fan{k}", (x, YF, z), V(0, 1, 0), sc, k)
insert("ins_bl", (B.X_R, bf["ears"][1][0], bf["ears"][1][1]), V(-1, 0, 0), sc, 2)
for k, (y, z) in enumerate(B.DUCT_SCREWS):
    insert(f"ins_duct{k}", (B.X_R, y, z), V(-1, 0, 0), sc, 3 + k)
stl("cover_pre", "cover", sc, -1, frm=V(0, 0, 0))
objs[-1]["acts"].append(dict(scene="T5", order=0, type="out", to=V(0, 0, 0)))
# ---------------------------------------------------------------- T2 plate on carriage
sc = scene("T2", "Plate onto the X carriage", "Set the plate on the MGN12H carriage and drive <b>4 × M3×8</b> through the plate's 20 × 20 bores (heads sit in 6.4 mm counterbores). "
           "Confirm the carriage's thread depth first: the screws must clamp without bottoming.", V(150, -140, 640), V(0, -5, 470), "4 screws tight, plate flat on the carriage.")
stl("plate", "plate", sc, 0, frm=V(0, 0, 50))
for k, (x, y) in enumerate(((-10, -10), (10, -10), (-10, 10), (10, 10))):
    screw(f"pl_m3_{k}", (x, y, 37.0), V(0, 0, -1), "M3×8", sc, 1 + k)
# ---------------------------------------------------------------- T3 belts + clamp
sc = scene("T3", "Belt ends under the hex clamp", "Lay the belt ends flat on the plate's front face: belt A at Z +5, belt B at Z +15, teeth facing forward. Fit the hex clamp over them so the teeth sit in its ribbed channels, "
           "then snug the <b>left middle M3×12</b> (it sits between the two belts). The other 4 clamp screws go in with the cover.", V(160, -200, 600), V(0, -20, 470), "Both belts flat in their channels.")
for k, (z0, z1) in enumerate(B.BELT_Z):
    box(f"belt{k}", [0, B.BELT_Y0 - 0.7, (z0 + z1) / 2], [90, 1.4, z1 - z0], IN(sc, 0, V(0, -20, 0)), 0x2b2f36)
stl("clamp", "clamp", sc, 1, frm=V(0, -40, 0))
for k, (x, z) in enumerate(MID):
    screw(f"cl_mid{k}", (x, B.CL_Y0, z), V(0, 1, 0), "M3×12", sc, 2 + k)
# ---------------------------------------------------------------- T4 hotend
sc = scene("T4", "Heatsink and Volcano block onto the clamp", "Bolt the CR-10 heatsink to the clamp's front with <b>2 × M3×16</b> into the inserts (fits 10 and 12 mm heatsinks). "
           "<b>Clock the Volcano block so its heater and thermistor end faces forward (−Y)</b> and the heatsink's set screw faces front; fit the silicone sock.",
           V(-120, -220, 560), V(0, -30, 480), "Heater end forward, nozzle at X 0, Y −34.64.")
box("heatsink", [nx, (hf + hb) / 2, (P.hs_z0 + P.hs_z1) / 2], [P.HS_W, hb - hf, P.hs_z1 - P.hs_z0], IN(sc, 0, V(0, -40, 0)), 0xb8c0cc)
cyl("heatbreak", [nx, ny, (tip + 25 + P.hs_z0) / 2], [[3, -(P.hs_z0 - tip - 25) / 2, (P.hs_z0 - tip - 25) / 2]], IN(sc, 0, V(0, -40, 0)), color=0x8b95a3)
box("heater", [nx, ny - 5.5, tip + 15], [11.5, 20, 20], IN(sc, 0, V(0, -40, 0)), 0xc9a227)
box("sock", [nx, ny - 5.5, tip + 15], [13.5, 22, 22], [dict(scene=sc, order=3, type="in", frm=V(0, -30, 0))], 0xd7793f)
cyl("nozzle", [nx, ny, tip + 2.5], [[7, -2.5, 2.5]], IN(sc, 0, V(0, -40, 0)), color=0xc9a227, hex=True)
cyl("coupler", [nx, ny, P.hs_z1 + 6], [[12.7, -6, 6]], IN(sc, 0, V(0, -40, 0)), cls="steel", hex=True)
for k, x in enumerate((-P.HS_BOLT_X, P.HS_BOLT_X)):
    screw(f"hs_m3_{k}", (x, hf, P.hs_bolt_z), V(0, 1, 0), "M3×16", sc, 1 + k, dist=30)
# ---------------------------------------------------------------- T5 cover
sc = scene("T5", "Cover over the heatsink", "Slide the open cover back over the heatsink until its rear flanges sit on the clamp. Drive the <b>4 × M3×16</b> clamp screws (top and bottom on each side) "
           "through flange and clamp into the plate inserts; they clamp the belts and hold the cover.", V(-150, -240, 620), V(0, -45, 480), "Flanges flat on the clamp, belts tight in their channels.")
stl("cover", "cover", sc, 0, frm=V(0, -60, 0))
for k, (x, z) in enumerate(TABS):
    screw(f"tab_m3_{k}", (x, YR - 3.0, z), V(0, 1, 0), "M3×16", sc, 1 + k, dist=30)
# ---------------------------------------------------------------- T6 5015
sc = scene("T6", "5015 blower on the right face", "Set the 5015 on the right face, intake against the round hole and outlet down: hang its front ear on the peg, "
           "then <b>1 × M3×20</b> through the rear ear into the insert.", V(260, -160, 560), V(30, -45, 480), "Blower flat on the face, 24 V.")
stl("blower", "blower5015", sc, 0, frm=V(40, 0, 0), cls="dark")
screw("bl_m3", (B.X_R + 15.0, bf["ears"][1][0], bf["ears"][1][1]), V(-1, 0, 0), "M3×20", sc, 1)
# ---------------------------------------------------------------- T7 duct
sc = scene("T7", "Duct on the right face", "Clear the small supports, then slide the duct up under the blower: its plenum takes the blower outlet, the two legs pass in front of and behind the Volcano block. "
           "<b>2 × M3×8</b> through the tubes in the duct into the right face's inserts.", V(220, -230, 420), V(10, -40, 460), "Duct bottom 0.7 mm above the nozzle tip, screws tight.")
stl("duct", "duct", sc, 0, frm=V(40, 0, 0))
for k, (y, z) in enumerate(B.DUCT_SCREWS):
    screw(f"duct_m3_{k}", (B.X_R + 2.4, y, z), V(-1, 0, 0), "M3×8", sc, 1 + k, dist=40)
# ---------------------------------------------------------------- T8 4010
sc = scene("T8", "4010 fan on the front face", "Fit the 4010 on the front face with <b>2 × M3×16</b> at diagonal corners into the cover inserts. It blows straight at the heatsink fins.",
           V(0, -280, 560), V(0, -70, 490), "24 V fan, blowing into the cover.")
box("fan4010", [nx, YF - 5.0, B.FAN_ZC], [40, 10, 40], IN(sc, 0, V(0, -40, 0)), 0x232a33)
for k, (x, z) in enumerate(B.FAN_HOLES):
    screw(f"fan_m3_{k}", (x, YF - 10.0, z), V(0, 1, 0), "M3×16", sc, 1 + k, dist=30)
# ---------------------------------------------------------------- T9 probe
z0, z1 = B.PRB_BLOCK_Z
sc = scene("T9", "M12 probe", "Push the M12 up through the block at the bottom of the left face with one of its nuts above and one below the block. Set its tip <b>1.5-2.0 mm above the nozzle tip</b> "
           "with a feeler gauge, then lock the two nuts against the block.", V(-230, -200, 520), V(-30, -40, 470), "Probe tip 1.5-2.0 mm above the nozzle; offsets x −30.5, y −1.36.")
cyl("m12", [B.PRB_X, B.PRB_Y, (P.probe_tip_z + P.probe_tip_z + P.PROBE_BODY_L) / 2], [[12, -P.PROBE_BODY_L / 2, P.PROBE_BODY_L / 2]],
    [dict(scene=sc, order=0, type="in", frm=V(0, 0, -50))], color=0x8b95a3)
cyl("m12_nut_lo", [B.PRB_X, B.PRB_Y, z0 - B.NUT_T / 2], [[17.0 / math.sqrt(3) * 2, -B.NUT_T / 2, B.NUT_T / 2]], [dict(scene=sc, order=1, type="in", frm=V(0, 0, -20))], hole=12, cls="steel", hex=True)
cyl("m12_nut_hi", [B.PRB_X, B.PRB_Y, z1 + B.NUT_T / 2], [[17.0 / math.sqrt(3) * 2, -B.NUT_T / 2, B.NUT_T / 2]], [dict(scene=sc, order=1, type="in", frm=V(0, 0, 20))], hole=12, cls="steel", hex=True)
# ---------------------------------------------------------------- T10 PTFE
sc = scene("T10", "PTFE tube", "Push the 4 mm PTFE down through the open top, fully into the heatsink's push-fit coupler, and fit the collet clip; the tube must not pull out by hand. "
           "Run the heater and thermistor leads up inside the cover and out of the top with the fan and probe leads; leave a service loop.",
           V(90, -170, 660), V(0, -35, 520), "Tube cannot be pulled out; leads not under tension.")
cyl("ptfe", [nx, ny, (P.hs_z1 + 12 + B.Z_T + 25) / 2], [[4, -((B.Z_T + 25) - (P.hs_z1 + 12)) / 2, ((B.Z_T + 25) - (P.hs_z1 + 12)) / 2]],
    [dict(scene=sc, order=0, type="in", frm=V(0, 0, 60))], color=0xe9eef3)
sc = scene("T11", "Final check", "Nozzle at X 0, Y −34.64; probe offset x −30.5, y −1.36; X travel ±155.25 mm. The X stops touch only the plate at nozzle X ±156.5. "
           "Re-check the probe height after any hotend service.", V(200, -260, 640), V(0, -30, 480), "Moves the full X travel without touching the beam or steppers.")
for o in objs:
    if o["kind"] == "screw":
        s0 = o["acts"][0]["scene"]
        c = next(s for s in scenes if s["id"] == s0)["counts"]
        c[o["spec"]] = c.get(o["spec"], 0) + 1
(HERE / "data" / "toolhead.json").write_text(json.dumps(dict(part=dict(id="toolhead", title="Toolhead and hotend", summary="Box toolhead v2, 4 printed parts"), scenes=scenes, objects=objs), separators=(",", ":")))
tot = {}
for o in objs:
    if o["kind"] == "screw":
        tot[o["spec"]] = tot.get(o["spec"], 0) + 1
print(len(scenes), "scenes", len(objs), "objects", tot)
