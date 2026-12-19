"""Generate data/toolhead.json + _assets/toolhead/*.stl: hex-clamp toolhead (plate, clamp, cover, duct).

Positions of every screw and insert come from the CAD (cad/toolhead_hex.py constants and cuts). Installed frame = X-beam frame: nozzle (0, -34.64), beam centre Y 0; world Z = frame Z + 504.85.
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
import toolhead_hex as H  # noqa: E402
from toolhead_hex import _tm  # noqa: E402
ZO = 439.85 + 65.0
objs, scenes = [], []
I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
ASSETS = HERE / "_assets" / "toolhead"
ASSETS.mkdir(parents=True, exist_ok=True)
(ASSETS / "grabbers.stl").unlink(missing_ok=True)
for src, name in (("stl/toolhead_hex/hex_plate_installed.stl", "plate"),
                  ("stl/toolhead_hex/hex_clamp_installed.stl", "clamp"),
                  ("stl/toolhead_hex/hex_cover_installed.stl", "cover"),
                  ("stl/toolhead_hex/hex_duct_installed.stl", "duct")):
    shutil.copyfile(REPO / src, ASSETS / f"{name}.stl")
_tm(H.blower()).export(ASSETS / "blower5015.stl")     # the 5015 as it sits on the cover's right face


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


nx, ny, tip = P.NOZZLE_X, P.NOZZLE_Y, H.HEX_TIP_Z   # real hotend: block + nozzle 4 mm below the shared datum
hf, hb = P.hs_y
YF, ZB = H.Y_F, H.Z_B
IN = lambda sc, o, f=V(0, 0, 0): [dict(scene=sc, order=o, type="in", frm=f)]

# ---------------------------------------------------------------- T1 context + inserts
sc = scene("T1", "Hex-clamp toolhead: four printed parts", "Plate (MGN12H carrier + belt backing), hex belt clamp, plain 40×50 three-sided cover (open top and bottom, 4010 front, "
           "5015 right, flush M12 probe clamp left) and Bambu-style U-duct. Zero E34M1 parts are printed. Carries your CR-10 heatsink, bimetal heatbreak and Volcano block. "
           "<b>Not printed or test-fitted yet</b>: expect small fit changes.", V(180, -200, 640), V(0, -30, 470),
           "PETG-HS; plate, clamp and duct need 0 mm² supports.")
box("beamstub", [0, 0, 10], [200, 20, 20], [dict(scene=sc, order=0, type="in", frm=V(0, 0, 0))], 0xaab4c0)
box("railstub", [0, 0, 24], [200, 12, 8], [dict(scene=sc, order=0, type="in", frm=V(0, 0, 0))], 0x8b95a3)
box("carriage", [0, 0, 28], [45.4, 27, 10], [dict(scene=sc, order=0, type="in", frm=V(0, 0, 0))], 0x39424e)
stl("plate_ghost", "plate", "T1.1", -1, frm=V(0, 0, 0))
objs[-1]["acts"].append(dict(scene="T2", order=0, type="out", to=V(0, 0, 0)))      # replaced by the real one in T2 (same pose)

sc = scene("T1.1", "Heat-set inserts in the plate (5)", "Press <b>5</b> Flux M3 × 4.25 OD × 4 inserts into the plate front belt wall (Y −20.20), square to the face, flush, never proud: "
           "4 clamp/cover corner inserts (±14, 23.5 / −2) and 1 center clamp insert (0, 10).",
           V(120, -220, 640), V(0, -5, 470), "All 5 flush in Ø4.25 pockets.")
for k, (x, z) in enumerate(H.CLAMP_CORNERS + [H.CLAMP_CENTER]):
    insert(f"ins_pl{k}", (x, H.PLATE_Y_FRONT, z), V(0, 1, 0), sc, k)

sc = scene("T1.2", "Heat-set inserts in the hex clamp (2)", "Press <b>2</b> inserts into the front face of <code>hex_clamp</code> at (±7, 19.5) for the CR-10 heatsink.",
           V(-90, -220, 560), V(0, -24, 490), "Both flush on the clamp front face.")
for k, sx in enumerate((-1, 1)):
    insert(f"ins_cl{k}", (sx * P.HS_BOLT_X, H.CLAMP_Y_FRONT, P.hs_bolt_z), V(0, 1, 0), sc, k)
stl("clamp_pre", "clamp", sc, -1, frm=V(0, 0, 0))
objs[-1]["acts"].append(dict(scene="T3", order=0, type="out", to=V(0, 0, 0)))

sc = scene("T1.3", "Heat-set inserts in the cover (5)", "Press <b>5</b> inserts into <code>hex_cover</code>: 2 on the 4010 front face (diagonal), 1 in the right upper-rear 5015 ear, "
           "and 2 in the right lower-front duct boss.", V(120, -260, 550), V(0, -40, 480), "All 5 flush (12 inserts toolhead total).")
for k, (x, z) in enumerate(H.FAN_HOLES):
    insert(f"ins_fan{k}", (x, YF, z), V(0, 1, 0), sc, k)
insert("ins_bl0", (H.X_R, H.BLOWER_EAR[0], H.BLOWER_EAR[1]), V(-1, 0, 0), sc, 2)
for k, (y, z) in enumerate(H.DUCT_HOLES):
    insert(f"ins_duct{k}", (H.X_R, y, z), V(-1, 0, 0), sc, 3 + k)
stl("cover_pre", "cover", sc, -1, frm=V(0, 0, 0))
objs[-1]["acts"].append(dict(scene="T5", order=0, type="out", to=V(0, 0, 0)))

# ---------------------------------------------------------------- T2 plate on carriage
sc = scene("T2", "Plate onto the X carriage", "Set <code>hex_plate</code> on the MGN12H carriage and drive <b>4 × M3×8</b> down into the raised Z=38.0 Ø7.4 counterbores "
           "(fits M3 washers; 3.0 mm engagement into 3.5 mm blind holes).", V(150, -140, 640), V(0, -5, 470), "4 screws tight, plate flat on the carriage.")
stl("plate", "plate", sc, 0, frm=V(0, 0, 50))
for k, (x, y) in enumerate(H.O.CARR_HOLES):
    screw(f"pl_m3_{k}", (x, y, 38.0), V(0, 0, -1), "M3×8", sc, 1 + k)

# ---------------------------------------------------------------- T3 hex clamp over belts
sc = scene("T3", "Seat belts and clamp hex_clamp", "Seat both GT2 belt loops horizontally in the plate's belt tracks, place <code>hex_clamp</code> over them so its ribs interlock with the teeth, "
           "and tighten the recessed center <b>1 × M3×8</b> first (behind where the heatsink will mount).",
           V(160, -200, 600), V(0, -22, 490), "Belts bitten firmly; center M3×8 flush in its counterbore.")
stl("clamp", "clamp", sc, 0, frm=V(0, -40, 0))
screw("cl_center_m3", (H.CLAMP_CENTER[0], H.CLAMP_Y_FRONT + 4.10, H.CLAMP_CENTER[1]), V(0, 1, 0), "M3×8", sc, 1, dist=30)

# ---------------------------------------------------------------- T4 hotend
sc = scene("T4", "Heatsink and Volcano block onto the hex clamp", "Bolt the CR-10 heatsink onto the clamp front face with <b>2 × M3×16</b> into the inserts (fits 10 and 12 mm heatsinks). "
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
sc = scene("T5", "Slide cover over clamp and bolt corners", "Slide <code>hex_cover</code> back over the heatsink and hex clamp until its rear flanges seat against the clamp corners. "
           "Fasten all 4 corners through cover + clamp into the plate inserts with <b>4 × M3×16</b> (bottom corners reach through the front wall driver notches).",
           V(-150, -240, 620), V(0, -45, 480), "All 4 corner screws clamp cover + clamp onto the plate.")
stl("cover", "cover", sc, 0, frm=V(0, -60, 0))
for k, (x, z) in enumerate(H.CLAMP_CORNERS):
    screw(f"ccorn_m3_{k}", (x, H.FLANGE_Y_FRONT, z), V(0, 1, 0), "M3×16", sc, 1 + k, dist=36)

# ---------------------------------------------------------------- T6 duct
sc = scene("T6", "U-duct onto cover right face", "Bolt <code>hex_duct</code> onto the lower-right face of <code>hex_cover</code> with <b>2 × M3×8</b> from the right. "
           "The U-plenum wraps around the Volcano block and sock, 0.96 mm above the nozzle tip.", V(180, -210, 440), V(10, -35, 470), "U-plenum 0.96 mm above the nozzle tip, screws tight.")
stl("duct", "duct", sc, 0, frm=V(40, 0, 0))
for k, (y, z) in enumerate(H.DUCT_HOLES):
    screw(f"duct_m3_{k}", (22.8, y, z), V(-1, 0, 0), "M3×8", sc, 1 + k, dist=24)

# ---------------------------------------------------------------- T7 4010
sc = scene("T7", "4010 fan on the front face", "Fit the 4010 on the cover front face with <b>2 × M3×16</b> at diagonal corners into the cover inserts, blowing inward across the CR-10 fins.",
           V(0, -280, 560), V(0, -70, 490), "24 V fan, blowing into the cover.")
box("fan4010", [nx, YF - 5.0, H.FAN_ZC], [40, 10, 40], IN(sc, 0, V(0, -40, 0)), 0x232a33)
for k, (x, z) in enumerate(H.FAN_HOLES):
    screw(f"fan_m3_{k}", (x, YF - 10.0, z), V(0, 1, 0), "M3×16", sc, 1 + k, dist=30)

# ---------------------------------------------------------------- T8 5015
sc = scene("T8", "5015 blower on the right face", "Drop the 5015 blower onto the right face so its intake faces the teardrop vents and its snout seals inside the top collar of <code>hex_duct</code>. "
           "Fasten its upper-rear ear with <b>1 × M3×20</b> into the cover insert.", V(260, -160, 560), V(30, -45, 480), "Snout seated in the duct collar, 24 V blower.")
stl("blower", "blower5015", sc, 0, frm=V(40, 0, 0), cls="dark")
screw("bl_m3_0", (H.X_R + 15.0, H.BLOWER_EAR[0], H.BLOWER_EAR[1]), V(-1, 0, 0), "M3×20", sc, 1)

# ---------------------------------------------------------------- T9 probe
sc = scene("T9", "Bare M12 probe in the left clamp", "Remove both hex jam nuts from the M12 barrel first, push the probe up through the flush left clamp (−27.0, −35.64), "
           "set its tip <b>1.5–2.0 mm above the nozzle tip</b> with a feeler gauge, then tighten the <b>M3×16 + M3 nut</b> across the pinch lugs gently.",
           V(-230, -200, 520), V(-27, -36, 480), "Probe tip 1.5–2.0 mm above the nozzle; offsets x −27.0, y −1.0.")
cyl("m12", [H.PRB_X, H.PRB_Y, (P.probe_tip_z + P.probe_tip_z + P.PROBE_BODY_L) / 2], [[12, -P.PROBE_BODY_L / 2, P.PROBE_BODY_L / 2]],
    [dict(scene=sc, order=0, type="in", frm=V(0, 0, -50))], color=0x8b95a3)
screw("probe_pinch", (-35.2, H.PRB_PINCH_Y, H.PRB_PINCH_Z), V(1, 0, 0), "M3×16", sc, 1)
nut("probe_nut", (-21.2, H.PRB_PINCH_Y, H.PRB_PINCH_Z), V(1, 0, 0), sc, 1)

# ---------------------------------------------------------------- T10 PTFE
sc = scene("T10", "PTFE tube and wiring", "Push the 4 mm PTFE down through the open cover top fully into the heatsink's push-fit coupler and fit the collet clip; it must not pull out by hand. "
           "Route the heater, thermistor, fan and probe leads neatly behind the cover up with the PTFE and bundle to the split-loom arm with a service loop.",
           V(90, -170, 660), V(0, -35, 520), "Tube cannot be pulled out; leads clear the 5015 intake and U-duct.")
cyl("ptfe", [nx, ny, (P.hs_z1 + 12 + H.Z_T + 25) / 2], [[4, -((H.Z_T + 25) - (P.hs_z1 + 12)) / 2, ((H.Z_T + 25) - (P.hs_z1 + 12)) / 2]],
    [dict(scene=sc, order=0, type="in", frm=V(0, 0, 60))], color=0xe9eef3)

sc = scene("T11", "Final check", "Nozzle at X 0, Y −34.64; probe offset x −27.0, y −1.0; X travel ±155.5 mm. <code>hex_plate</code> makes sole first X-stop contact at nozzle X ±156.50. "
           "Watch cold-end heatsink temperature on initial high-temp prints (open top/bottom cover has no internal shroud); re-check probe height after hotend service.",
           V(200, -260, 640), V(0, -30, 480), "Full X/Y travel clear of beam, front towers, and rear steppers.")

for o in objs:
    if o["kind"] == "screw":
        s0 = o["acts"][0]["scene"]
        c = next(s for s in scenes if s["id"] == s0)["counts"]
        c[o["spec"]] = c.get(o["spec"], 0) + 1
(HERE / "data" / "toolhead.json").write_text(json.dumps(dict(part=dict(id="toolhead", title="Toolhead and hotend", summary="Hex-clamp toolhead, 4 printed parts"), scenes=scenes, objects=objs), separators=(",", ":")))
tot = {}
for o in objs:
    if o["kind"] == "screw":
        tot[o["spec"]] = tot.get(o["spec"], 0) + 1
print(len(scenes), "scenes", len(objs), "objects", tot)
