"""Generate data/board.json: mainboard (SKR Mini E3 V3) and wiring part of the 3D scroll manual.

The repo has no board model, no board mount and no motor/PSU placements for this section, so the board is a schematic
(connector colours explained on each card; positions NOT the real connector layout), and endpoints (motors, PSU,
extruder) are placeholders. Pin names come from klipper/printer.cfg.
"""
import json
from pathlib import Path
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from gen_frame import axes_z, mul, V  # noqa: E402

objs, scenes = [], []
I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
BC = V(0, 238, 250)          # board centre (plane XZ, normal +Y); mount position is an assumption
LIFT = 65.0


def scene(sid, title, text, cam, tgt, check=""):
    scenes.append(dict(id=sid, part="board", title=title, text=text, check=check, cam=dict(pos=cam, target=tgt), counts={}))
    return sid


def obj(oid, kind, pos, R, acts, **kw):
    objs.append(dict(id=oid, kind=kind, pos=[float(x) for x in pos], R=R, acts=acts, **kw))


def box(oid, c, dims, color, sc, order, frm=V(0, 60, 0)):
    obj(oid, "box", c, I, [dict(scene=sc, order=order, type="in", frm=frm)], dims=dims, color=color)


def bp(x, z, dy=0.0):        # point on the board plane (x, z are board-local)
    return V(BC[0] + x, BC[1] + dy, BC[2] + z)


def wire(oid, pts, color, sc, order, r=1.6):
    obj(oid, "tube", [0, 0, 0], I, [dict(scene=sc, order=order, type="in")], pts=[list(map(float, p)) for p in pts], r=r, color=color)


CAMB = V(0, 420, 330)
# ---- E1 board
sc = scene("E1", "Mount the SKR Mini E3 V3", "The BIGTREETECH SKR Mini E3 V3 carries 4 on-board TMC2209 drivers (UART) and sits flat in the rear bay: the bay between the frame and the rear panel is "
           "36 mm deep, enough for a board but not for a PSU. <b>The mounting method is not decided yet</b>, so the board is drawn on 4 standoffs. "
           "Hole pattern shown is approximate: check it against your board.", V(0, 560, 300), BC, "Board clear of the rear panel (36 mm bay).")
box("brd", V(BC[0], BC[1] + 8, BC[2]), [100, 1.6, 70], 0x1f6f4a, sc, 0, frm=V(0, 60, 0))
for k, (sx, sz) in enumerate(((-45, -30), (45, -30), (-45, 30), (45, 30))):
    obj(f"standoff{k}", "cyl", bp(sx, sz, 4), axes_z(V(0, 1, 0), (1, 0, 0)), [dict(scene=sc, order=1, type="in", frm=V(0, 40, 0))], segs=[[5.5, -4, 4]], hole=0, cls="gold")
    obj(f"bscrew{k}", "screw", bp(sx, sz, 9), axes_z(V(0, 1, 0), (1, 0, 0)), [dict(scene=sc, order=2 + k, type="in", frm=V(0, 30, 0), spin=2)], spec="M3×6")
# ---- E2 drivers
sc = scene("E2", "Drivers: 4 on-board TMC2209 in UART mode", "X, Y, Z and E each have a soldered TMC2209 on UART. For sensorless homing the <b>DIAG</b> link must be fitted on X (PC0) and Y (PC1): "
           "check your board revision for the DIAG jumpers. Both Z motors share the Z driver, wired in parallel.", V(120, 330, 300), BC, "DIAG fitted on X and Y only.")
for k, (nm, x, col) in enumerate((("X", -30, 0x232a33), ("Y", -10, 0x232a33), ("Z", 10, 0x232a33), ("E", 30, 0x232a33))):
    box(f"drv{nm}", bp(x, 12, 10), [14, 3, 14], col, sc, k, frm=V(0, 40, 0))
for k, x in enumerate((-30, -10)):
    box(f"diag{k}", bp(x, -3, 10), [5, 3, 3], 0xf5b942, sc, 4 + k, frm=V(0, 30, 0))
# ---- E3 motors
def motor(oid, c, sc, order, dims=(42, 42, 48)):
    box(oid, c, list(dims), 0x8b95a3, sc, order, frm=V(0, 0, 0))
sc = scene("E3", "Motor leads", "<b>X</b> (blue) to the left rear motor and <b>Y</b> (green) to the right rear motor (CoreXY A/B), <b>Z</b> (orange) to <b>both</b> Z motors in parallel, "
           "<b>E</b> (purple) to the extruder motor. Point the rear JST plugs inward (±X) or forward (−Y) so they clear the rear panel (the angled motors come within about 1 mm of it).",
           V(0, 950, 600), V(0, 120, 300), "Each axis moves the right way later (flip dir_pin ! if not).")
mz = 530.5 + 24
motor("mA", V(-200, 228 - 0, mz), sc, 0); motor("mB", V(200, 228, mz), sc, 0)
motor("mZl", V(-180, -17.8, 14), sc, 0); motor("mZr", V(180, -17.8, 14), sc, 0)
box("mE", V(0, 330, 300), [60, 40, 60], 0x8b95a3, sc, 0, frm=V(0, 0, 0))
top = BC[2] + 30
wire("wX", [bp(-30, 30, 10), bp(-30, 40, 40), V(-200, 260, mz + 60), V(-200, 232, mz + 24)], 0x447eae, sc, 1)
wire("wY", [bp(-10, 30, 10), bp(-10, 40, 44), V(200, 262, mz + 70), V(200, 232, mz + 24)], 0x35877d, sc, 2)
wire("wZ", [bp(10, 30, 10), bp(10, 40, 46), V(180, 280, 100), V(180, 120, 20), V(180, -17.8, 14)], 0xd7793f, sc, 3)
wire("wZ2", [bp(10, 30, 10), bp(10, 42, 48), V(-180, 282, 100), V(-180, 120, 20), V(-180, -17.8, 14)], 0xd7793f, sc, 4)
wire("wE", [bp(30, 30, 10), bp(30, 40, 38), V(10, 330, 330), V(0, 330, 330)], 0x816ba5, sc, 5)
# ---- E4 heaters and sensors
sc = scene("E4", "Heaters and temperature sensors", "Hotend cartridge on <b>HE0 (PC8)</b>, bed on <b>HB (PC9)</b>. Hotend NTC 100K on <b>TH0 (PA0)</b>, bed thermistor on <b>TB (PC4)</b>. "
           "Measure the bed's cold resistance first (power = 576 / R) and check it against the 25 A / 600 W MOSFET and the PSU.", V(0, 520, 330), BC, "Thermistors read room temperature.")
box("hotendEnd", V(40, 225, 492), [10, 10, 10], 0xd7793f, sc, 0, frm=V(0, 0, 0))
box("bedEnd", V(0, 137, 258), [40, 8, 8], 0xd7793f, sc, 0, frm=V(0, 0, 0))
wire("wHE", [bp(5, -30, 10), bp(5, -40, 40), V(30, 250, 400), V(40, 228, 490)], 0xe5484d, sc, 1)
wire("wTH", [bp(-15, -30, 10), bp(-15, -42, 40), V(32, 252, 410), V(38, 228, 490)], 0xf5b942, sc, 2, r=1.1)
wire("wHB", [bp(-15 - 20, -30, 10), bp(-40, -40, 40), V(-60, 300, 200), V(0, 160, 215), V(0, 137, 258)], 0xe5484d, sc, 3, r=2.2)
wire("wTB", [bp(-45, -10, 10), bp(-48, 0, 40), V(-70, 290, 210), V(-10, 160, 220), V(-8, 137, 258)], 0xf5b942, sc, 4, r=1.1)
# ---- E5 fans
sc = scene("E5", "Fans", "Part-cooling 5015 on <b>FAN0 (PC6)</b>, hotend 4010 on <b>FAN1 (PC7)</b> (heater_fan), board fan on <b>FAN2 (PB15)</b>. <b>All three must be 24 V parts.</b>",
           V(0, 520, 330), BC, "Every fan is a 24 V part.")
for k, (nm, x, col) in enumerate((("FAN0", 25, 0x447eae), ("FAN1", 35, 0x35877d), ("FAN2", 45, 0x816ba5))):
    wire(f"w{nm}", [bp(x, -30, 10), bp(x, -40, 40), V(20 + 4 * k, 250, 380), V(40 + 3 * k, 228, 488)], col, sc, k, r=1.1)
# ---- E6 probe
sc = scene("E6", "M12 probe and BAT85 diode", "The probe runs from 24 V but <code>PC14</code> is 3.3 V logic. Brown to 24 V, blue to the Z-PROBE header GND (pin 2), black through a <b>BAT85 diode</b> "
           "(band toward the probe) to <code>PC14</code> (pin 1). Klipper's pull-up (<code>^!PC14</code>) holds the pin at 3.3 V; the probe pulls it low through the diode. Meter it first (BUILD_KIT: M12 probe wiring).",
           V(80, 360, 300), bp(30, 0), "PC14 reads 3.3 V idle, below 0.8 V triggered; QUERY_PROBE reads open and triggered.")
box("dBAT85", bp(35, -4, 12), [8, 2.5, 2.5], 0xc9a227, sc, 0, frm=V(0, 40, 0))
box("dBand", bp(38.5, -4, 12), [1.2, 2.7, 2.7], 0x232a33, sc, 1, frm=V(0, 40, 0))
wire("wPR", [bp(40, -12, 10), bp(42, -4, 30), V(40, 250, 420), V(-28.5, 228, 488)], 0xaa8a3f, sc, 2, r=1.1)
# ---- E7 power
sc = scene("E7", "Power: PSU and fuse", "LRS-600-24 (200 mm: LRS-350-24) lives <b>outside or under the printer</b>, not in the bay. Fuse the PSU feed, check the board's input polarity, and keep the PSU switched "
           "off until the dry checks are done. If the 300 mm bed is above 500 W, upgrade the PSU and MOSFET first.", V(300, 600, 300), V(0, 300, 120), "Polarity checked, feed fused, PSU switched off.")
box("psu", V(0, 330, 20), [215, 115, 50], 0x39424e, sc, 0, frm=V(0, 0, 0))
box("fuse", V(-40, 300, 40), [12, 12, 12], 0xe5484d, sc, 1, frm=V(0, 0, 40))
wire("wV+", [V(-30, 330, 45), V(-30, 330, 120), bp(-35, -26, 20), bp(-35, -30, 10)], 0xe5484d, sc, 2, r=2.4)
wire("wV-", [V(-20, 330, 45), V(-20, 330, 120), bp(-31, -26, 20), bp(-31, -30, 10)], 0x232a33, sc, 3, r=2.4)
# ---- E8 umbilical
sc = scene("E8", "Umbilical: toolhead leads to the rear split-loom arm", "Zip-tie the toolhead leads back to the rear split-loom arm, bolted to the top-rear 2020 with 1 × M5×10 on its 5.5 mm rear tab and "
           "1 × M5×12 on its 8 mm top tab, plus 2 M5 T-nuts, placed off-centre at X ≈ ±30..50 mm so it clears the centre standoff. Leave a service loop so nothing pulls on the cartridge or the thermistor. "
           "<b>Arm position drawn approximately.</b>", V(120, 330, 560), V(40, 220, 485), "Service loop in place.")
ax = 40.0
box("arm", V(ax, 224, 490), [20, 12, 20], 0x3f8f86, sc, 0, frm=V(0, 40, 0))
for k in range(2):
    obj(f"armtn{k}", "tnut", V(ax + 10 * (k * 2 - 1) * 0, 215 + 0, 475) if False else V(ax, 220 - 3, 470 + 10 * k), axes_z(V(0, 1, 0), (1, 0, 0)) if k == 0 else axes_z(V(0, 0, 1), (1, 0, 0)),
        [dict(scene=sc, order=1, type="in", frm=V(0, 40 if k == 0 else 0, 0 if k == 0 else 40))])
obj("armM5a", "screw", V(ax, 226, 475), axes_z(V(0, 1, 0), (1, 0, 0)), [dict(scene=sc, order=2, type="in", frm=V(0, 30, 0), spin=3)], spec="M5×10")
obj("armM5b", "screw", V(ax, 210, 493), axes_z(V(0, 0, 1), (1, 0, 0)), [dict(scene=sc, order=3, type="in", frm=V(0, 0, 30), spin=3)], spec="M5×12")
wire("wUmb", [V(40, 224, 490), V(30, 240, 470), V(10, 246, 400), V(-10, 244, 330), bp(0, -35, 12)], 0x232a33, sc, 4, r=5)
for o in objs:
    if o["kind"] == "screw":
        sid = o["acts"][0]["scene"]
        c = next(s for s in scenes if s["id"] == sid)["counts"]
        c[o["spec"]] = c.get(o["spec"], 0) + 1
(HERE / "data" / "board.json").write_text(json.dumps(dict(part=dict(id="board", title="Mainboard", summary="SKR Mini E3 V3 and wiring"), scenes=scenes, objects=objs), separators=(",", ":")))
print(len(scenes), "scenes", len(objs), "objects")
