"""Dardexy build site data: BOM, guide, specs and files.

Single source for every page of the site. Numbers come from PARTS_LIST.md, BUILD_KIT.md, README.md and
sim/report.json (Rev 20.2); keep them in step when those change.
"""

REPO = "https://github.com/OmarDardery/Dardexy-3d-printer"
RAW = REPO + "/raw/main/"
BLOB = REPO + "/blob/main/"
TREE = REPO + "/tree/main/"
REV = "Rev 20.3"

# --------------------------------------------------------------------------- headline numbers
HERO_STATS = [
    ("300 × 294 × 312", "mm", "Printable volume"),
    ("176", "g", "Moving toolhead mass"),
    ("75", "h", "Printed parts, one X1C"),
    ("≈ 7,760", "EGP", "New parts to buy"),
]

# --------------------------------------------------------------------------- specs
SPECS = [
    {"id": "machine", "title": "Machine", "rows": [
        ("Kinematics", "CoreXY, ZeroG Mercury One.1 gantry", "3× MGN12H linear rails"),
        ("Base", "HyperCube 300 V2 frame, reused", "No new aluminium"),
        ("Frame (outside)", "480 × 440 × 440 mm", "+ 65 mm feet"),
        ("Frame (inside)", "440 × 400 mm", "Origin (0, 0) at its centre, +Y is the rear"),
        ("Bed", "300 × 300 plate (310 × 310 heated bed fits)", "Centred 17.8 mm forward of the frame centre"),
        ("Printable volume", "300 × 294 × 312 mm", "Rear ≈ 6 mm strip of a 300 bed out of reach"),
        ("Firmware", "Klipper", "Sensorless X / Y, inductive Z probe"),
    ]},
    {"id": "frame", "title": "Frame & cut list", "rows": [
        ("Top layer", "2× 440 Y run through the corners + 2× 440 X between", "Mercury needs Y on the corners"),
        ("Bottom layer", "2× 480 X run through the corners + 2× 400 Y between", "480s cut from 500s"),
        ("Uprights", "4× 400 mm", "Between the top Y and the bottom X members"),
        ("X beam", "1× 440 mm 2020", "Cut from a 500; not 430 (X-joint T-nuts need full engagement)"),
        ("Spare", "1× 500 mm", ""),
    ]},
    {"id": "motion", "title": "Motion", "rows": [
        ("X rail", "MGN12 400 mm + MGN12H", "On the X beam top"),
        ("Y rails", "2× MGN12 350 mm + MGN12H", "At frame Y −160 … +190"),
        ("Nozzle reach X", "−165.25 … +165.27 mm (330.5)", "Hard stops at ±166.25 (X stop blocks)"),
        ("Nozzle reach Y", "−167.89 … +126.21 mm (294.1)", "Limited by rear stepper mounts and front towers"),
        ("Belts", "GT2 6 mm rubber, 2 loops", "Cut 1.95 m each (1822.6 mm path)"),
        ("Belt planes", "A at Z +5, B at Z +15", "Belt length change across the bed ±0.0039 mm"),
        ("Idlers", "F695ZZ stacks + 20T GT2 idlers", "0.9 mm M5 washer shims"),
        ("Homing", "Sensorless X / Y onto printed stops", "TMC2209 / 2226 UART with DIAG"),
    ]},
    {"id": "z", "title": "Z axis", "rows": [
        ("Layout", "Per side: rod — TR8x8 lead screw — rod", "Rods 240 mm apart (bed hole spacing)"),
        ("Rods", "4× 8 mm chrome, 446 mm", "LM8LUU long bearings"),
        ("Lead screws", "2× TR8x8, ≈ 392 mm", "Pitch-8 brass nuts, 608ZZ top bearings"),
        ("Motors", "2× NEMA17 ≤ 48 mm, below the frame", "Both on one driver, wired in parallel"),
        ("Travel", "≈ 312 mm", "Klipper position_max: 310"),
    ]},
    {"id": "toolhead", "title": "Toolhead", "rows": [
        ("Base", "E34M1 (EVA 3 for Mercury One.1)", "Remixed for M3 × 4.25 OD inserts"),
        ("Hotend", "CR-10 heatsink + bimetal heatbreak + Volcano", "50 W 24 V heater, NTC 100K, 0.4 CHT nozzle"),
        ("Extrusion", "Bowden", "PTFE clamped in a printed cap"),
        ("Part cooling", "Single 5015 + E34M1 Dual Horns", "Nozzle tip 0.96 mm below the horns"),
        ("Heatsink fan", "4010 on the hotend mount face", ""),
        ("Probe", "M12 inductive, low C-clamp at the Front's corner", "x_offset −28.5, y_offset −14.66"),
        ("Moving mass", "177.2 g", "CoM (−7.65, −24.36, 18.15) mm"),
    ]},
    {"id": "verify", "title": "Verification (simulation)", "rows": [
        ("Collision pairs", "0 / 406", "Every part vs every part"),
        ("Blocked fasteners", "0 / 18", "Tool access checked"),
        ("Screw lengths", "27 / 27", "Full length and thread engagement"),
        ("Gantry poses", "0 / 25 clashes", "Belts, mounts and toolhead"),
        ("Insertion sweeps", "Clear", "Hotend mount up into the Front over 60 mm"),
        ("Stop contact order", "OK", "X-joints hit the Y bumpers before the carriages"),
    ]},
    {"id": "printing", "title": "Printed parts", "rows": [
        ("Printer", "Bambu Lab X1 Carbon, 0.4 mm", "Textured PEI, 70 °C"),
        ("Material", "PETG-HS (all parts)", "245 °C, 18 mm³/s"),
        ("Process", "0.20 mm layers, 4 walls, 40 % gyroid", "5 top / bottom layers"),
        ("Plates", "14 (batch 8 twice)", "No supports anywhere"),
        ("Total", "≈ 75.3 h, ≈ 1.77 kg", "Buy 2 kg PETG-HS"),
    ]},
]

KLIPPER_CFG = """# Dardexy reference config (Rev 20.2), bed option B (shifted 17.8 mm forward)
# Measure your real -X and +Y stop positions against the bed's front-left corner first.

[stepper_x]
position_min: -16.25         # -X stop (frame X -166.25) is 16.25 mm left of bed X 0
position_endstop: -16.25
position_max: 315.0          # 1.25 mm shy of the +X stop
homing_retract_dist: 0       # sensorless (TMC2209 StallGuard)

[stepper_y]
position_min: 0
position_endstop: 294.5      # +Y stop (frame Y_nozzle +126.71)
position_max: 294.5
homing_retract_dist: 0

[stepper_z]
position_max: 310            # ~312 mm of bed travel
# position_min: -1.0         # only with the nozzle brush (clean_nozzle.cfg)

[extruder]
sensor_type: Generic 3950    # metal-cased NTC 100K
# PID_CALIBRATE HEATER=extruder TARGET=250

[probe]
x_offset: -28.5
y_offset: -14.66
# PROBE_CALIBRATE; set the M12 tip ~1.5-2.0 mm above the nozzle tip

[bed_mesh]
mesh_min: 10, 10
mesh_max: 284, 276           # probe reach: bed X <= 286.8, Y <= 279.4
probe_count: 5, 5
"""

# --------------------------------------------------------------------------- BOM
# source: buy | reuse | print | make ; price in EGP (unit, total) where known
def item(name, qty, spec="", source="buy", store="", sku="", unit=None, total=None, note="", tag=""):
    return dict(name=name, qty=qty, spec=spec, source=source, store=store, sku=sku, unit=unit, total=total,
                note=note, tag=tag)

FLUX = "Flux Electronix"
BOM = [
    {"id": "frame", "title": "Frame", "blurb": "Everything from the original HyperCube kit (4× 500, 4× 440, 6× 400). Y runs through the top corners, as Mercury needs.", "items": [
        item("2020 profile, top Y (through)", "2", "440 mm, uncut", "reuse", "HyperCube kit"),
        item("2020 profile, top X", "2", "440 mm, uncut, between the Y members", "reuse", "HyperCube kit"),
        item("2020 profile, bottom X (through)", "2", "500 → 480 mm", "make", "HyperCube kit", note="Cut 20 mm, square the end, re-tap if needed"),
        item("2020 profile, bottom Y", "2", "400 mm, between the X members", "reuse", "HyperCube kit"),
        item("2020 profile, uprights", "4", "400 mm", "reuse", "HyperCube kit"),
        item("2020 profile, X beam", "1", "500 → 440 mm", "make", "HyperCube kit", note="Not 430: X-joint T-nuts need full engagement"),
        item("Frame corner joints / brackets", "—", "As in the HyperCube kit", "reuse", "HyperCube kit"),
    ]},
    {"id": "motion", "title": "Motion", "blurb": "Rails, bearings, idlers and belts for the CoreXY gantry and Z axis.", "items": [
        item("MGN12 linear rail", "3", "500 mm → cut 1× 400 + 2× 350", "buy", FLUX, "26319", 650, 1950),
        item("MGN12H bearing block", "3", "H (long) carriage", "buy", FLUX, "B02D14", 550, 1650),
        item("F695ZZ flanged bearing", "22", "5 × 13 × 4 mm (20 + 2 spare)", "buy", FLUX, "B02D36", 30, 660),
        item("GT2 20T idler", "2", "6 mm, 5 mm bore, internal bearing", "buy", FLUX, "B01D32S1", 35, 70, note="Listing says 'teeth: 0' — confirm 20 teeth"),
        item("GT2 belt, rubber", "5 m", "6 mm open, not PU / steel core", "buy", "3duino.com", "", 45, 225, note="Two loops of 1.95 m"),
        item("M5 washer (idler shims)", "40", "5.4 × 10 × 0.9 mm", "buy", "Uge-One", "B4-8-M5", None, 23, note="Must be 0.9–1.0 mm; Flux 25384 (1.25 mm) won't fit"),
        item("8 mm chrome rod", "2", "1 m → 4 Z rods of 446 mm", "buy", FLUX, "22926", 285, 570),
        item("LM8LUU long linear bearing", "4", "8 mm", "buy", "Uge-One", "M11-2-LM8LUU-LONG", 100, 400),
        item("TR8x8 lead screw", "1", "1.5 m → 2× ≈ 392 mm", "buy", FLUX, "24562", 375, 375),
        item("TR8x8 brass nut", "2", "Pitch 8 (not pitch 2)", "buy", FLUX, "B02D67S1", 30, 60),
        item("608ZZ bearing", "2", "Lead-screw top support", "buy", FLUX, "B02D60S1", 15, 30),
        item("Flexible coupler", "2", "5 × 8 mm", "buy", FLUX, "B03D33", 50, 100),
        item("Nozzle brush", "1", "Mini wire brush set (brass one)", "buy", FLUX, "26721", 35, 35),
    ]},
    {"id": "electronics", "title": "Motors & electronics", "blurb": "Reused from the HyperCube and your stock.", "items": [
        item("NEMA17 stepper, CoreXY A / B", "2", "+ 20T 5 mm-bore GT2 pulleys", "reuse"),
        item("NEMA17 stepper, Z", "2", "Up to 48 mm long", "reuse", note="New: Flux 22942 (17HS8401S), 500 EGP each"),
        item("Mainboard", "1", "TMC2209 / 2226 in UART, DIAG wired for X / Y", "reuse"),
        item("Power supply", "1", "24 V", "reuse", note="Outside or under the printer (no room in the enclosure bay)"),
        item("M12 inductive probe", "1", "Tip 1.5–2.0 mm above the nozzle", "reuse"),
        item("4010 fan", "1", "Heatsink fan", "reuse"),
        item("5015 blower", "1", "Part cooling", "reuse"),
        item("Heated bed", "1", "310 × 310, 240 mm hole spacing + 4× M4 screws, springs, knobs", "reuse", note="Measure the hole spacing"),
    ]},
    {"id": "hotend", "title": "Hotend", "blurb": "Your existing CR-10 / Volcano hotend in the printed mount.", "items": [
        item("CR-10 heatsink + push-fit coupler", "1", "", "reuse"),
        item("Bimetal heatbreak", "1", "", "reuse"),
        item("Volcano heater block + silicone sock", "1", "Fit the sock (PETG-HS horns 4.2 mm away)", "reuse"),
        item("Volcano CHT nozzle", "1", "0.4 mm", "reuse"),
        item("Heater cartridge", "1", "50 W 24 V", "reuse"),
        item("Thermistor", "1", "Metal-cased NTC 100K (Generic 3950)", "reuse"),
        item("PTFE tube", "1", "Bowden, clamped by the printed cap", "reuse"),
    ]},
    {"id": "fasteners", "title": "Fasteners", "blurb": "Flux Electronix packs unless noted. Counts are what the build uses.", "items": [
        item("M3 spring T-nut", "50", "Rails, cable arm, brush (48 used)", "buy", FLUX, "27186", 5, 250),
        item("M5 spring T-nut", "124", "Gantry 22, Z 32, enclosure 70", "buy", FLUX, "B03D71", 5, 620),
        item("M3 heat-set insert", "40", "4.25 OD × 4 mm (33 used, 7 spare)", "buy", FLUX, "25583", 4, 160),
        item("M5×60 SHCS", "2 packs", "Cut to 12× 30 mm idler pins", "buy", FLUX, "24956", 28, 56, note="Needs ≥ 30 mm smooth shank; 8.8 grade"),
        item("M5×50 SHCS", "1 pack", "Stepper towers (4)", "buy", FLUX, "24973", 27, 27),
        item("M5×20 SHCS", "2 packs", "Tension towers, Z bed arms", "buy", FLUX, "23588", 16, 32),
        item("M5×12 SHCS", "2 packs", "X-joints, frame feet", "buy", FLUX, "24721", 12, 24),
        item("M5×10 SHCS", "11 packs", "Y bumpers, Z holders, enclosure", "buy", FLUX, "24482", 12, 132),
        item("M5×8 SHCS", "1 pack", "Tension plates, X stop blocks", "buy", FLUX, "24164", 12, 12),
        item("M3×8 SHCS", "7 packs", "Rails, X-joints, toolhead (76 used)", "buy", FLUX, "25340", 12, 84),
        item("M3×12 SHCS", "3 packs", "Brush, cap pinch, Z motors, handles", "buy", FLUX, "25683", 12, 36),
        item("M3×16 SHCS", "2 packs", "22 used: towers, brush, heatsink, 4010, Z nuts, lid", "buy", "Ampere / LampaTronics"),
        item("M3×20 SHCS", "4 packs", "Stepper towers, 5015, Z pinch", "buy", FLUX, "25151", 14, 56),
        item("M3×30 SHCS", "1 pack", "X-joint tops (6)", "buy", FLUX, "24966", 18, 18),
        item("M3×40 SHCS", "1 pack", "E34M1 core (4)", "buy", FLUX, "25236", 25, 25),
        item("M3 hex nut", "15 packs", "Gantry 5, Z 32, enclosure 85", "buy", FLUX, "24566", 5, 75),
        item("M3 flat washer", "2 packs", "", "buy", FLUX, "25386", 3, 6),
        item("M5 hex nut", "8", "Z bed arms", "buy", "Counter / Flux"),
    ]},
    {"id": "printed", "title": "Printed parts", "blurb": "14 sliced Bambu X1C plates in PETG-HS. Print them in order: each batch is the next build stage.", "items": [
        item("Batch 1 — alignment tools", "5", "Rail tool ×2, pulley tools L/R, front tower tool", "print", note="39m · 12 g", tag="b1"),
        item("Batch 2 — rear stepper mounts", "4", "Bottom L/R + top L/R", "print", note="3h 58m · 83 g", tag="b2"),
        item("Batch 3 — front towers", "4", "Front tower L/R (Flux-insert) + 2 tension plates", "print", note="2h 06m · 50 g", tag="b3"),
        item("Batch 4 — X-joints", "11", "X-joint bottom / top L/R, idler spacer sets, flange spacers", "print", note="3h 04m · 59 g", tag="b4"),
        item("Batch 5 — toolhead", "9", "E34M1 Front, Top, Rear Inlet, Dual Horns, 2 grabbers + hotend mount, probe mount, Bowden cap", "print", note="4h 52m · 88 g", tag="b5"),
        item("Batch 6 — stops", "4", "Y homing bumpers L/R, X stop blocks L/R", "print", note="1h 00m · 21 g", tag="b6"),
        item("Batch 7 — extras", "3", "Rear split-loom arm, nozzle brush base + holder", "print", note="2h 10m · 50 g", tag="b7"),
        item("Batch 8 — Z bed holder", "2", "Print the plate twice", "print", note="4h 05m · 99 g each", tag="b8"),
        item("Batch 9 — Z bottom", "6", "Z rod holders ×4, Z motor mounts ×2", "print", note="5h 44m · 140 g", tag="b9"),
        item("Batch 10 — Z top", "6", "Z rod holders ×4, lead-screw top holders ×2", "print", note="5h 13m · 123 g", tag="b10"),
        item("Batch 11 — feet & bed arms", "8", "Frame feet ×4 (65 mm), Z bed arms ×4", "print", note="14h 12m · 338 g", tag="b11"),
        item("Batch 12 — enclosure A", "10", "Side gussets ×8, front gussets ×2", "print", note="9h 08m · 241 g · optional", tag="b12"),
        item("Batch 13 — enclosure B", "16", "Rear gussets, rear standoffs, hinges, handles", "print", note="10h 21m · 258 g · optional", tag="b13"),
        item("Batch 14 — enclosure C", "20", "Side standoffs, brackets, lid corners, catches, grommets", "print", note="4h 42m · 108 g · optional", tag="b14"),
        item("PETG-HS filament", "2 kg", "≈ 1.77 kg used", "buy", "Any"),
    ]},
    {"id": "enclosure", "title": "Enclosure (optional)", "blurb": "Passive acrylic box for PETG / PLA. Build the printer first.", "items": [
        item("Clear acrylic sheet", "1", "3 mm, 1220 × 2440, laser-cut from 5 DXFs", "buy", "Laser-cutting shop", note="Quote"),
        item("M3×10 button head", "74", "Panels, outside", "buy", "Counter"),
        item("M3×50 SHCS", "3", "Hinge pins", "buy", "Counter"),
        item("Neodymium magnet", "2", "10 × 3 mm, door catch", "buy", "Ampere / Uge-One"),
        item("Steel M5 flat washer", "2", "Door catch strike", "buy", "Counter"),
    ]},
]

TOOLS = ["Hex keys 1.5–4 mm", "Soldering iron (heat-set inserts)", "Hacksaw or chop saw + file (2020)",
         "Cut-off disc (rails, M5 pins)", "Calipers", "Feeler gauge", "Square / diagonal tape",
         "IPA + grease (rails)", "Dial gauge (acceptance tests)"]

# --------------------------------------------------------------------------- guide
# each step: title, body (HTML), optional tip / warn, parts list
GUIDE = [
    {"id": "prepare", "title": "Prepare", "time": "1 week", "summary": "Print the plates, buy the parts and check the critical ones at the counter.", "steps": [
        {"title": "Print the batches in order", "body": "Open each <code>.gcode.3mf</code> in Bambu Studio, map the slot to your PETG-HS spool and print. Every batch holds the parts for the next stage, so you can start building while the rest prints.", "parts": ["Batches 1–11", "2 kg PETG-HS"], "tip": "Batch 8 (Z bed holder) prints twice. Batches 12–14 are only for the enclosure."},
        {"title": "Buy the hardware", "body": "Almost everything comes from Flux Electronix in one order (≈ 7,110 EGP, free shipping over 5,000). The belt, shim washers and LM8LUU bearings come from 3duino and Uge-One.", "parts": ["BOM: Motion", "BOM: Fasteners"]},
        {"title": "Check at the counter", "body": "<ul><li><b>M5×60</b>: ≥ 30 mm smooth shank, not fully threaded; 8.8 grade (12.9 is very hard to cut).</li><li><b>20T idler</b>: confirm 20 teeth and an internal bearing.</li><li><b>Shim washers</b>: 0.9–1.0 mm thick.</li><li><b>Belt</b>: rubber GT2, not the PU steel-core belt.</li></ul>", "warn": "Flux's M5 washers (25384) are 1.25 mm and won't fit the idler pockets."},
    ]},
    {"id": "frame", "title": "Frame", "time": "2 h", "summary": "Cut two 500s, build the top and bottom layers and stand the uprights.", "steps": [
        {"title": "Cut the profiles", "body": "Cut 2× 500 → <b>480 mm</b> (bottom X) and 1× 500 → <b>440 mm</b> (X beam). Square and deburr the ends; re-tap the centre bore if your joints screw into the profile ends.", "parts": ["2020: 500 ×3"]},
        {"title": "Top layer — Y runs through", "body": "The two <b>440 Y members run through the corners</b>; the two 440 X members fit between them. Outside: 480 × 440.", "parts": ["2020: 440 ×4"], "tip": "Mercury's stepper mounts and front towers sit on the Y members' ends, so Y must own the corners."},
        {"title": "Bottom layer — X runs through", "body": "The two <b>480 X members run through the corners</b>; the two 400 Y members fit between them. Same 480 × 440 outside.", "parts": ["2020: 480 ×2", "2020: 400 ×2"]},
        {"title": "Uprights", "body": "Fit the 4× 400 uprights between the top Y members and the bottom X members (frame 440 tall). Square everything: equal diagonals on every face before fitting anything else.", "parts": ["2020: 400 ×4"]},
    ]},
    {"id": "z", "title": "Z axis", "time": "3 h", "summary": "Two rod–screw–rod sides with the motors hanging below the frame.", "steps": [
        {"title": "Measure the bed", "body": "Check the bed's hole spacing with calipers (expected 240 × 240 on a 310 bed, M4 holes). <code>BED_HOLE</code> in <code>cad/z_axis.py</code> changes the bearing spacing if yours differs."},
        {"title": "Cut rods and lead screws", "body": "Rods: <b>4× 446 mm</b> from the two 1 m rods. Lead screws: <b>2× ≈ 392 mm</b> from the 1.5 m TR8x8.", "parts": ["8 mm rod ×2", "TR8x8 1.5 m"]},
        {"title": "Feet, bottom holders and motors", "body": "Fit the 4 frame feet (65 mm, 2× M5×12 each). Then the bottom rod holders (clamp block <b>below</b> the 2020) and the motor mounts; the motor goes in from below with 4× M3×12, shaft up.", "parts": ["Batch 11 feet", "Batch 9", "NEMA17 ×2"]},
        {"title": "Bed holders and arms", "body": "Slide each bed holder onto its rods (2× LM8LUU each, M3×20 pinch), fit the brass nut under the tab (4× M3×16 + nuts), bolt on the 2 arms (M5×20 + nut in the side slot).", "parts": ["Batch 8 ×2", "LM8LUU ×4", "Brass nut ×2"]},
        {"title": "Top holders, align, bed on", "body": "Fit the top rod holders and the 608 lead-screw holder last, line everything up, then tighten the pinch screws. The bed bolts straight to the 4 arms: M4×40 down through the bed, spring, arm pad, knob underneath.", "parts": ["Batch 10", "608ZZ ×2"]},
        {"title": "Level the two sides", "body": "Both Z motors share one driver. With them unpowered, turn each lead screw by hand until the bed is level side to side, then power on. Re-check after any crash.", "tip": "Bed at its highest: the holder and arms clear the top holders by 3.2 mm."},
    ]},
    {"id": "gantry", "title": "Gantry", "time": "4 h", "summary": "Rails, stepper mounts, front towers, X-joints and the X beam.", "steps": [
        {"title": "Cut the rails", "body": "Cut 500 → 400 (1×) and 500 → 350 (2×) with a cut-off disc, carriage off the rail. Deburr and clean with IPA. The 25 mm hole pitch leaves 12.5 mm at each end.", "parts": ["MGN12 500 ×3"]},
        {"title": "Load the carriages", "body": "Slide each MGN12H straight from its plastic dummy rail onto the steel rail, end to end, then grease.", "warn": "Never let a block leave a rail without one inside it, or the balls fall out."},
        {"title": "Heat-set inserts", "body": "Flux M3 × 4.25 OD × 4 inserts: 3 in each X-joint bottom and 1 in each front tower. Press in until flush, never proud.", "parts": ["Inserts ×8"]},
        {"title": "Y rails", "body": "Mount at frame <b>Y −160 … +190</b>: 40 mm from the front end of each Y member and 10 mm from its rear (use the batch 1 rail tool). Every hole gets an M3×8 + T-nut.", "parts": ["MGN12 350 ×2", "Batch 1"]},
        {"title": "Stepper mounts and front towers", "body": "Rear stepper mounts (batch 2) with M5×50 and M3×20; front towers and tension plates (batch 3) with M5×20 / M5×8. Use the pulley and tower tools from batch 1.", "parts": ["Batch 2", "Batch 3", "NEMA17 A/B"]},
        {"title": "Idler stacks", "body": "Pins are M5×60 cut to 30 mm. Single stack: 3 washers + 2 F695 (10.7 mm in an 11.2 mm pocket); double: 5 washers + 4 F695. Tighten so the stack can't rattle and check both bearings spin.", "parts": ["F695ZZ ×20", "0.9 mm washers"], "tip": "0.5–0.7 mm float is normal. If a bearing drags, use the printed 1.0 mm shims instead."},
        {"title": "X-joints and X beam", "body": "X-joint bottoms on the Y carriages (M3×8), the 440 beam into the joints (M5×12), tops with M3×30. Then the 400 X rail on the beam (M3×8 + T-nuts) and its carriage.", "parts": ["Batch 4", "2020 440 beam", "MGN12 400"]},
        {"title": "Stops", "body": "Y homing bumpers on the Y members, braced on the stepper towers' front face (Y +195). X stop blocks on the <b>front face of the X beam</b>, 1× M5×8 + T-nut each, outer end 3.5 mm in from the X-joint.", "parts": ["Batch 6"], "warn": "Don't use M5×10 on the stop blocks: it runs 7 mm into the slot and may bottom."},
    ]},
    {"id": "toolhead", "title": "Toolhead", "time": "3 h", "summary": "E34M1 remix with the CR-10 hotend mount, M12 probe mount and Bowden cap.", "steps": [
        {"title": "Inserts first", "body": "E34M1 Front: 14 (per E34M1's map); Dual Horns: 1. Hotend mount: 2 behind the heatsink seat, 4 in the side walls, 4 in the fan face. One M3 nut into the probe clamp's bore-side pocket and one into the Bowden-cap pinch pocket.", "parts": ["Inserts ×25", "Batch 5"], "warn": "Don't print the original E34M1 Front / Horns: their Ø4.7 holes need 5 mm Voron inserts."},
        {"title": "Top and belt grabbers", "body": "Top onto the X carriage (4× M3×8). Belts into the grabbers, grabbers into the Front (4× M3×8)."},
        {"title": "Hotend into the mount", "body": "Heatsink set screw facing front, coupler up through the mount's roof; 2× M3×16 through the heatsink top block into the seat inserts.", "parts": ["CR-10 hotend"]},
        {"title": "Mount up into the Front", "body": "Before the Dual Horns go on, slide the mount up into the Front from below and fix it with 4× M3×8 through the Front's side walls."},
        {"title": "Rear Inlet, core and horns", "body": "Rear Inlet with the 5015 (M3×20 + washer), then the Front onto the Top / Rear Inlet with 4× <b>M3×40</b>. Dual Horns on with 1× M3×8. Check A: nozzle tip <b>0.96 mm</b> below the horns (≥ 0.5).", "parts": ["5015", "M3×40 ×4"]},
        {"title": "Probe, fan and Bowden cap", "body": "Probe mount on the Front's left (ABL) holes, 2× M3×8; push the M12 up through the C-clamp, set its tip 1.5–2.0 mm above the nozzle (feeler gauge) and snug the radial M3×8. Wire up, then the 4010 (4× M3×16). Bowden cap on the deck (4× M3×8), PTFE through it into the coupler, pinch until it can't be pulled out.", "parts": ["M12 probe", "4010", "PTFE"]},
    ]},
    {"id": "belts", "title": "Belts", "time": "1 h", "summary": "Two 1.95 m loops, routed and tensioned.", "steps": [
        {"title": "Cut and route", "body": "Cut each belt to <b>1.95 m</b>: 1822.6 mm path between the grabbers + ≈ 30 mm in each grabber + ≈ 35 mm spare per end. Fit one end, route belt A at Z +5 and belt B at Z +15, then the other end.", "parts": ["GT2 5 m"]},
        {"title": "Tension and trim", "body": "Tension both loops equally with the front tension plates, check the gantry is square (sensorless homing auto-squares against the stops), then trim the spare.", "tip": "The sim shows belt length changes only ±0.004 mm across the whole bed, so tension stays even everywhere."},
    ]},
    {"id": "electronics", "title": "Electronics", "time": "2 h", "summary": "Mainboard, drivers, wiring and the umbilical.", "steps": [
        {"title": "Drivers", "body": "TMC2209 / 2226 in UART mode with <b>DIAG wired</b> on X and Y for sensorless homing. Both Z motors on one driver, in parallel."},
        {"title": "Toolhead wiring", "body": "Bundle heater, thermistor, fans and probe wires up the Front, along the Top to the umbilical, then back to the rear split-loom arm (batch 7). Leave a service loop so nothing pulls on the heater or thermistor.", "parts": ["Batch 7"]},
        {"title": "Power", "body": "Mount the board flat on the rear 2020s. Keep the PSU outside or under the printer."},
    ]},
    {"id": "klipper", "title": "Klipper & tuning", "time": "2 h", "summary": "Config, homing, PID, probe offset and the bed mesh.", "steps": [
        {"title": "Load the reference config", "body": "Start from the <a href=\"../specs/#klipper\">reference config</a>: X −16.25 … 315, Y 0 … 294.5, Z max 310, probe offset (−28.5, −14.66), 5 × 5 mesh.", "tip": "Measure your real −X and +Y stop positions against the bed's front-left corner before printing near the edges."},
        {"title": "Sensorless homing", "body": "Tune StallGuard on X and Y so each axis stops cleanly on its printed stop (the X stop blocks and Y bumpers). <code>homing_retract_dist: 0</code>."},
        {"title": "Hotend", "body": "<code>sensor_type: Generic 3950</code>, then <code>PID_CALIBRATE HEATER=extruder TARGET=250</code>. Start PETG-HS at 18–20 mm³/s and raise it after a flow test."},
        {"title": "Probe and mesh", "body": "<code>PROBE_CALIBRATE</code>, then a 5 × 5 mesh (10,10 → 284,276). The probe can't reach the right ≈ 13 mm or rear ≈ 21 mm, so the mesh extrapolates there."},
    ]},
    {"id": "verify", "title": "Acceptance tests", "time": "2 h", "summary": "Prove the toolhead before relying on it.", "steps": [
        {"title": "Prototype fit", "body": "Every screw clamps tight without bottoming, the mount slides into the Front freely, and the toolhead clears the beam over the full X travel."},
        {"title": "Cooling", "body": "Print a small overhang / bridge coupon at 0 / 90 / 180 / 270° with a fixed fan speed."},
        {"title": "Stiffness", "body": "Dial gauge on the nozzle tip, fixed sideways load in X and Y: cold, hot (250 °C, 10 min) and after refitting the hotend. Repeat within ±0.02 mm."},
        {"title": "Heat check", "body": "Measure A and B cold and after <b>1 h at 250 °C with the part fan off</b>. A must stay ≥ 0.5 mm and the horns must not droop.", "warn": "If the horns droop, reprint the Dual Horns in ASA."},
        {"title": "Nozzle brush (optional)", "body": "Brush on the left of the bed (bed X −15 … −1, wipes along Y), bristle tips flush with the bed. Add <code>clean_nozzle.cfg</code>, set <code>position_min: -1.0</code> on Z and call <code>CLEAN_NOZZLE</code> in PRINT_START.", "parts": ["Batch 7", "Brass brush"], "warn": "Needs a 300 mm bed plate: a 310 plate leaves no room on the left."},
    ]},
    {"id": "enclosure", "title": "Enclosure", "time": "4 h", "optional": True, "summary": "Optional acrylic box: 504 × 496 × 593 mm, door on the left, lift-off lid.", "steps": [
        {"title": "Gussets and standoffs", "body": "With the frame square, fit the 12 gussets (4 per side face, 4 on the rear; 4× M5×10 each) and the standoffs. They lock the frame square and carry the panels.", "parts": ["Batches 12–14"]},
        {"title": "Panels", "body": "Laser-cut the 5 DXFs from one 1220 × 2440 sheet of 3 mm acrylic. Hang the sides and rear with M3×10 button heads + nuts.", "warn": "Snug, not tight: over-tightened M3s crack acrylic. Nylon washers help."},
        {"title": "Door and lid", "body": "Corner brackets, hinges (M3×50 pins), door and magnet catches; adjust the door's washer stack so it closes onto the magnets. Lid sits on its 4 corners."},
        {"title": "Filament and cables", "body": "Spool and extruder outside at the back; PTFE through the PC4 grommet. Cables through the rear cable grommet."},
    ]},
]

# --------------------------------------------------------------------------- files
PLATES = [
    (1, "Alignment tools", "batch1_tools_petg_hs.gcode.3mf", "39m", 12, "Rail tool ×2, pulley tools, front tower tool"),
    (2, "Rear stepper mounts", "batch2_rear_corners_petg_hs.gcode.3mf", "3h 58m", 83, "Bottom L/R + top L/R"),
    (3, "Front towers", "batch3_front_corners_petg_hs.gcode.3mf", "2h 06m", 50, "Towers L/R + tension plates"),
    (4, "X-joints", "batch4_xjoints_petg_hs.gcode.3mf", "3h 04m", 59, "Bottom / top L/R, spacers"),
    (5, "Toolhead", "batch5_toolhead_petg_hs.gcode.3mf", "4h 56m", 89, "E34M1 remix + 3 own mounts"),
    (6, "Stops", "batch6_stops_petg_hs.gcode.3mf", "1h 00m", 21, "Y bumpers, X stop blocks"),
    (7, "Extras", "batch7_extras_petg_hs.gcode.3mf", "2h 10m", 50, "Split-loom arm, nozzle brush"),
    (8, "Z bed holder ×2", "batch8_z_bed_holder_petg_hs.gcode.3mf", "4h 05m", 99, "Print twice"),
    (9, "Z bottom", "batch9_z_bottom_petg_hs.gcode.3mf", "5h 44m", 140, "Rod holders ×4, motor mounts ×2"),
    (10, "Z top", "batch10_z_top_petg_hs.gcode.3mf", "5h 13m", 123, "Rod holders ×4, screw top holders ×2"),
    (11, "Feet & bed arms", "batch11_feet_bed_arms_petg_hs.gcode.3mf", "14h 12m", 338, "Feet ×4 (65 mm), bed arms ×4"),
    (12, "Enclosure A", "batch12_enclosure_a_petg_hs.gcode.3mf", "9h 08m", 241, "Side + front gussets"),
    (13, "Enclosure B", "batch13_enclosure_b_petg_hs.gcode.3mf", "10h 21m", 258, "Rear gussets, hinges, handles"),
    (14, "Enclosure C", "batch14_enclosure_c_petg_hs.gcode.3mf", "4h 42m", 108, "Standoffs, brackets, catches"),
]

BUNDLES = [
    ("All sliced plates", "dist/hypercube_300v2_x1c_petg_hs_sliced.zip", "77 MB", "14 × .gcode.3mf for Bambu X1C, PETG-HS"),
    ("All STLs", "dist/hypercube_300v2_mercury_one1_stls.zip", "10 MB", "Print-oriented STLs + acrylic DXFs"),
]

OTHER_FILES = [
    ("Acrylic panels (DXF)", TREE + "dxf/enclosure", "5 panels, one 1220 × 2440 sheet"),
    ("Nozzle brush macro", BLOB + "klipper/clean_nozzle.cfg", "Klipper CLEAN_NOZZLE"),
    ("Reference config", "../files/dardexy_reference.cfg", "Klipper starting point"),
    ("Sim report", BLOB + "sim/report.json", "Every verification number"),
    ("CAD source", TREE + "cad", "Python CAD + simulation"),
    ("E34M1 licence", BLOB + "stl/toolhead/e34m1/LICENSE", "CC BY-NC-SA 4.0"),
]
