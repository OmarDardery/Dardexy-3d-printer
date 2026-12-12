"""Dardexy build site data: BOM, guide, specs and files.

Single source for every page of the site. Numbers come from PARTS_LIST.md, BUILD_KIT.md, README.md and
sim/report.json (Rev 20.6); keep them in step when those change.
"""

REPO = "https://github.com/OmarDardery/Dardexy-3d-printer"
RAW = REPO + "/raw/main/"
BLOB = REPO + "/blob/main/"
TREE = REPO + "/tree/main/"
REV = "Rev 20.6"

# --------------------------------------------------------------------------- key numbers (guide header)
REFERENCE = [
    ("Frame", "460 × 440 × 420 mm + 65 mm feet"),
    ("Print volume", "300 × 294 × 301 mm"),
    ("Kinematics", "CoreXY, ZeroG Mercury One.1, 3× MGN12H"),
    ("Rails", "X 375 mm · Y 2× 350 mm at Y −160 … +190"),
    ("Belts", "2 loops × 1.90 m (path 1782.6 mm), A at Z +5, B at Z +15"),
    ("Z", "Rod–screw–rod per side, 2 printed holders · rods 4× 370 mm · screws 2× 351 mm"),
    ("Bed", "310 × 310, 240 × 240 holes, centred 17.8 mm forward"),
    ("Toolhead", "Own 4-part · CR-10 + Volcano · 5015 · M12 probe"),
    ("Klipper limits", "X −6.25 … 305 · Y 0 … 294.5 · Z 298"),
    ("Probe offset", "x −26.5 · y −12.36"),
    ("Printing", "PETG-HS · 0.20 mm · 4 walls · 40 % gyroid · 245 °C / 70 °C"),
    ("Print time", "≈ 81.6 h · ≈ 1.90 kg · 17 plates (batches 8–10 ×2)"),
]

KLIPPER_CFG = """# Dardexy reference config (Rev 20.6), bed option B (shifted 17.8 mm forward)
# Measure your real -X and +Y stop positions against the bed's front-left corner first.

[stepper_x]
position_min: -6.25          # -X stop (frame X -156.25) is 6.25 mm left of bed X 0
position_endstop: -6.25
position_max: 305.0          # 1.27 mm shy of the +X stop (frame X +156.27)
homing_retract_dist: 0       # sensorless (TMC2209 StallGuard)

[stepper_y]
position_min: 0
position_endstop: 294.5      # +Y stop (frame Y_nozzle +126.71)
position_max: 294.5
homing_retract_dist: 0

[stepper_z]
endstop_pin: probe:z_virtual_endstop
position_min: -2.0           # probe Z-offset calibration
position_max: 298            # ~301 mm of bed travel

[safe_z_home]
home_xy_position: 176.5, 162.36   # centres M12 probe (-26.5, -12.36) at X 150, Y 150; klipper/printer.cfg does the same move in its _HOME_Z macro
speed: 100
z_hop: 10
z_hop_speed: 10

[extruder]
sensor_type: Generic 3950    # metal-cased NTC 100K
# PID_CALIBRATE HEATER=extruder TARGET=250

[probe]
x_offset: -26.5
y_offset: -12.36
# PROBE_CALIBRATE; set the M12 tip ~1.5-2.0 mm above the nozzle tip

[bed_mesh]
mesh_min: 10, 10
mesh_max: 276, 278           # probe reach: bed X <= 278.8, Y <= 281.7
probe_count: 5, 5
"""

# --------------------------------------------------------------------------- BOM
# qty: pieces needed. buy: what to order if different. used: where they go.
# source: buy | reuse | print | make ; unit/total prices are kept in the data but not shown on the site.
def item(name, qty, spec="", source="buy", store="", sku="", unit=None, total=None, note="", buy="", used="",
         file="", batch="", tag=""):
    return dict(name=name, qty=qty, spec=spec, source=source, store=store, sku=sku, unit=unit, total=total,
                note=note, buy=buy, used=used, file=file, batch=batch, tag=tag)


def printed(name, qty, file, batch, used="", tag=""):
    return item(name, str(qty), source="print", file=file, batch=batch, used=used, tag=tag)


FLUX = "Flux Electronix"
ZG, TH, E3, ZA, EN = "stl/zerog_m1_1/", "stl/toolhead/", "stl/toolhead/e34m1/print/", "stl/z_axis/", "stl/enclosure/"
ENC = "enc"  # tag: enclosure-only (optional)

BOM = [
    {"id": "frame", "title": "Frame (2020 profile)", "items": [
        item("2020, top Y (through corners)", "2", "440 mm", "reuse", "HyperCube kit"),
        item("2020, top X", "2", "420 mm", "make", "HyperCube kit", note="Cut from 440"),
        item("2020, bottom X (between uprights)", "2", "420 mm", "make", "HyperCube kit", note="Cut from 500"),
        item("2020, bottom Y", "2", "400 mm", "reuse", "HyperCube kit"),
        item("2020, uprights", "4", "400 mm", "reuse", "HyperCube kit"),
        item("2020, X beam", "1", "420 mm", "make", "HyperCube kit", note="Cut from 500"),
        item("2020, Z bed X beams", "2", "324 mm", "make", "HyperCube kit", note="1 from the spare 500, 1 from the extra 500; drill 2× Ø4.5 per beam on the centre line, 42 mm from each end"),
        item("2020 profile 500 mm, extra", "1", "For the 2nd bed X beam", "buy", "Counter / Flux", note="Any 2020 ≥ 324 mm works"),
        item("Corner joints + screws", "kit", "HyperCube kit set", "reuse", "HyperCube kit"),
    ]},
    {"id": "motion", "title": "Motion & Z hardware", "items": [
        item("MGN12 linear rail", "3", "1× 375 + 2× 350 mm", "buy", FLUX, "26319", 650, 1950, buy="3× 500 mm"),
        item("MGN12H carriage", "3", "Long block", "buy", FLUX, "B02D14", 550, 1650),
        item("F695ZZ flanged bearing", "22", "5 × 13 × 4 mm", "buy", "Al Hutaib", "", used="Idler stacks 20 · spare 2", note="Flux had none; buying F695 (ZZ) at alhutaibcompany.com"),
        item("GT2 20T idler, toothed", "2", "6 mm belt, 5 mm bore", "buy", FLUX, "B01D32S1", 35, 70, note="Confirm 20 teeth + internal bearing"),
        item("GT2 belt, rubber", "2 × 1.90 m", "6 mm open", "buy", "3duino.com", "", 45, 225, buy="5 m", note="Not PU / steel core"),
        item("M5 washer (idler shims)", "40", "5.4 × 10 × 0.9 mm", "buy", "Uge-One", "B4-8-M5", None, 23, note="0.9–1.0 mm only"),
        item("8 mm chrome rod", "4", "370 mm (Z rods)", "buy", FLUX, "22926", 285, 570, buy="2× 1 m"),
        item("LM8LUU long linear bearing", "4", "8 mm", "buy", "Uge-One", "M11-2-LM8LUU-LONG", 100, 400),
        item("TR8x8 lead screw", "2", "≈ 351 mm", "buy", FLUX, "24562", 375, 375, buy="1× 1.5 m"),
        item("TR8x8 brass nut", "2", "Pitch 8", "buy", FLUX, "B02D67S1", 30, 60),
        item("608ZZ bearing", "2", "Lead-screw top", "buy", FLUX, "B02D60S1", 15, 30),
        item("Flexible coupler", "2", "5 × 8 mm", "buy", FLUX, "B03D33", 50, 100),
        item("Brass wire brush", "1", "Nozzle brush head", "buy", FLUX, "26721", None, None, buy="Mini brush set", note="Skip: legacy 480 mm frame only"),
    ]},
    {"id": "fasteners", "title": "Fasteners", "items": [
        item("M3×8 SHCS", "64", "", "buy", FLUX, "25340", 12, 72, buy="6 packs", used="Rails 43 · X-joints 8 · toolhead 11 (carriage 4, shroud tabs 4, probe 2, probe clamp 1) · door catches 2", note="Add 1–2 M3 washers on X-joint carriage bolts"),
        item("M3×10 button head", "72", "", "buy", "Counter", buy="72", used="Enclosure panels 72", tag=ENC),
        item("M3×12 SHCS", "4", "", "buy", FLUX, "25683", 12, 12, buy="1 pack", used="Handles 4"),
        item("M3×10 SHCS", "8", "", "buy", "Counter", used="Z motors 8 (from the top of the bottom holder)"),
        item("M3×16 SHCS", "12", "", "buy", "Ampere / LampaTronics", buy="2 packs", used="4010 fan 4 · lid corners 4 · heatsink 2 · tension towers 2"),
        item("M3×20 SHCS", "15", "", "buy", FLUX, "25151", 14, 28, buy="2 packs", used="Z brass nuts 8 · stepper towers 6 · 5015 1"),
        item("M3×30 SHCS", "8", "", "buy", FLUX, "24966", 18, 18, buy="1 pack", used="X-joint tops 6 · toolhead duct to plate 2"),
        item("M3×40 SHCS", "0", "", "buy", FLUX, "25236", note="300 mm: not needed (200 mm bed screws only)"),
        item("M3×50 SHCS", "3", "", "buy", "Counter", used="Hinge pins 3", tag=ENC),
        item("M5×8 SHCS", "48", "", "buy", FLUX, "24164", 12, 60, buy="5 packs", used="Enclosure 42 · tension plates 4 · X stop blocks 2"),
        item("M5×10 SHCS", "31", "", "buy", FLUX, "24482", 12, 36, buy="3 packs", used="Enclosure 28 · Y bumpers 2 · cable arm 1"),
        item("M5×12 SHCS", "37", "", "buy", FLUX, "24721", 12, 48, buy="4 packs", used="Frame feet 8 · X-joints 4 · cable arm 1 · Z holders 12 · Z beam cradles 8 · bed-holder pinch 4"),
        item("M5×20 SHCS", "2", "", "buy", FLUX, "23588", 16, 16, buy="1 pack", used="Tension towers 2"),
        item("M5×50 SHCS", "4", "", "buy", FLUX, "24973", 27, 27, buy="1 pack", used="Stepper towers 4"),
        item("Idler pins · B (default): M5×60 SHCS", "12", "Partially threaded; cut to 30 mm pins from the smooth shank", "buy", FLUX, "24956", 28, 56, buy="2 packs", used="10 pins + 2 spare", note="≥ 30 mm smooth shank, 8.8 grade; pin ≤ 30.3 mm. Cutting steps in Guide → Gantry → Idler pins"),
        item("Idler pins · A: 5×30 mm dowel pin", "12", "ISO 8734 hardened, exact fit, no cutting", "buy", "Bearing / tool shop", used="10 pins + 2 spare", note="Alternative to B (Mercury One.1 kit part); not in the total"),
        item("Idler pins · C: M5 threaded rod, 30 mm", "12", "Headless pieces cut from M5 rod (or M5×30 set screws)", "buy", "Counter", used="10 pins + 2 spare", note="Cheapest, but slight play: the bearings ride on the threads. An M5×30 bolt's head won't fit. Not in the total"),
        item("M4×40 SHCS", "4", "Bed screws + M4 thumb nuts (springs reused)", "buy", "Counter", note="Thumb nut Ø30 mm max, tightens on the beam's underside"),
        item("M3 spring T-nut", "45", "", "buy", FLUX, "27186", 5, 250, buy="50", used="Rails 43 · brush 2 (opt)"),
        item("M5 spring T-nut", "118", "", "buy", FLUX, "B03D71", 5, 700, buy="140", used="Enclosure 70 · Z 28 · gantry 20"),
        item("M3 hex nut", "106", "", "buy", FLUX, "24566", 5, 75, buy="15 packs", used="Enclosure 85 · Z 16 · gantry + toolhead + brush 5"),
        item("M3 flat washer", "21–37", "", "buy", FLUX, "25386", 3, 12, buy="4 packs", used="Toolhead + brush 13 · X-joints 8–16 · Z motors 8 (opt)"),
        item("Steel M5 flat washer", "2", "Magnet strike", "buy", "Counter", used="Door catch 2", tag=ENC),
        item("Bed insulation mat", "1", "3 mm cork or silicone, 310 × 310", "buy", "Counter", note="Under the heated bed; the X beams sit 13 mm below it"),
        item("M3 heat-set insert", "22", "4.25 OD × 4 mm", "buy", FLUX, "25583", 4, 120, buy="30", used="Toolhead 14 · X-joints 6 · front towers 2"),
    ]},
    {"id": "electronics", "title": "Motors & electronics", "items": [
        item("NEMA17 stepper (A / B)", "2", "+ 20T GT2 pulley, 5 mm bore", "reuse"),
        item("NEMA17 stepper (Z)", "2", "≤ 48 mm long", "reuse", note="New: Flux 22942"),
        item("Mainboard", "1", "TMC2209 / 2226 UART, DIAG on X / Y", "reuse"),
        item("Power supply 24 V", "1", "300 mm: Mean Well LRS-600-24 (25 A); 200 mm: LRS-350-24 (14.6 A)", "buy", "Ampere", "LRS-350-24", note="Ampere lists the LRS-350-24 (200 mm build); ask them for the LRS-600-24 for the 300 mm build"),
        item("M12 inductive probe", "1", "6–36 V NPN NO, 24 V", "reuse", note="PC14 is 3.3 V logic: use a divider or the probe port supply, check before powering"),
        item("4010 fan", "1", "Heatsink, 24 V", "reuse"),
        item("5015 blower", "1", "Part cooling, 24 V", "reuse"),
        item("Heated bed", "1", "310 × 310, 240 × 240 M4 holes", "reuse"),
        item("Bed MOSFET module 25 A", "1", "12–50 V, 70 × 45 × 29 mm", "buy", FLUX, "B04D09", 200, 200, note="Board bed output (PC9) drives its input, the PSU feeds the bed through it. Confirm bed current < 25 A"),
        item("Heavy wire 14 AWG, red + black", "≈ 2 m each", "PSU → MOSFET → bed", "buy", "Counter", note="Bed leads carry the full bed current"),
        item("Mains cord, switch / inlet, fuse, wire, ferrules, sleeving, zip ties", "1 set", "", "buy", "Counter", note="Not specified yet: choose before the electronics phase"),
        item("USB cable, board to host", "1", "", "buy", "Counter", note="Host is the NixOS homeserver"),
    ]},
    {"id": "hotend", "title": "Hotend", "items": [
        item("CR-10 heatsink + push-fit coupler", "1", "", "reuse"),
        item("Bimetal heatbreak", "1", "", "reuse"),
        item("Volcano heater block + silicone sock", "1", "", "reuse"),
        item("Volcano CHT nozzle", "1", "0.4 mm", "reuse"),
        item("Heater cartridge", "1", "50 W 24 V", "reuse"),
        item("Thermistor", "1", "NTC 100K, metal-cased", "reuse"),
        item("CR-10S dual-gear Bowden extruder", "1", "outside, at the back", "reuse"),
        item("PTFE tube 4 mm OD", "1", "≈ 450 mm + extruder PC4 fitting", "reuse"),
    ]},
    {"id": "printed", "title": "Printed parts", "items": [
        printed("Rail alignment tool", 2, ZG + "rail_alignment_tool.stl", 1, "Tool"),
        printed("Pulley alignment tool, left", 1, ZG + "left_pulley_alignment_tool.stl", 1, "Tool"),
        printed("Pulley alignment tool, right", 1, ZG + "right_pulley_alignment_tool.stl", 1, "Tool"),
        printed("Front tower tool", 1, ZG + "front_tower_tool.stl", 1, "Tool"),
        printed("Stepper mount bottom, left", 1, ZG + "a_stepper_mount_bottom_left.stl", 2, "Gantry"),
        printed("Stepper mount bottom, right", 1, ZG + "a_stepper_mount_bottom_right.stl", 2, "Gantry"),
        printed("Stepper mount top, left", 1, ZG + "a_stepper_mount_top_left.stl", 2, "Gantry"),
        printed("Stepper mount top, right", 1, ZG + "a_stepper_mount_top_right.stl", 2, "Gantry"),
        printed("Front tower, left (Flux insert)", 1, ZG + "a_front_tower_left_flux425.stl", 3, "Gantry"),
        printed("Front tower, right (Flux insert)", 1, ZG + "a_front_tower_right_flux425.stl", 3, "Gantry"),
        printed("Front tension plate 1", 1, ZG + "front_tension_plate_t-nut_1.stl", 3, "Gantry"),
        printed("Front tension plate 2", 1, ZG + "front_tension_plate_t-nut_2.stl", 3, "Gantry"),
        printed("X-joint bottom, left (Flux insert)", 1, ZG + "XJoint_left_bottom_flux425.stl", 4, "Gantry"),
        printed("X-joint bottom, right (Flux insert)", 1, ZG + "XJoint_right_bottom_flux425.stl", 4, "Gantry"),
        printed("X-joint top, left", 1, ZG + "XJoint_left_top.stl", 4, "Gantry"),
        printed("X-joint top, right", 1, ZG + "XJoint_right_top.stl", 4, "Gantry"),
        printed("X-joint idler spacers, 8 / 9 / 10 mm", "3 sets", ZG + "a_Xjoint_9mm_Idler_Spacers.stl", 4, "Gantry · keep the set matching your idler"),
        printed("Flange spacer pair", 1, ZG + "a_FlangeSpacer_pair.stl", 4, "Gantry"),
        printed("Carrier plate (own)", 1, "stl/toolhead_own/own_plate.stl", 5, "Toolhead"),
        printed("Heatsink shroud (own)", 1, "stl/toolhead_own/own_shroud.stl", 5, "Toolhead"),
        printed("Probe mount (M12)", 1, "stl/toolhead_own/own_probe_mount.stl", 5, "Toolhead"),
        printed("Fan duct (E34M1 Dual Horns + inlet)", 1, "stl/toolhead_own/own_duct.stl", 5, "Toolhead · needs supports"),
        printed("E34M1 belt grabber", 2, E3 + "e34m1_belt_grabber.stl", 5, "Toolhead"),
        printed("Y homing bumper, left", 1, TH + "y_homing_bumper_left.stl", 6, "Gantry"),
        printed("Y homing bumper, right", 1, TH + "y_homing_bumper_right.stl", 6, "Gantry"),
        printed("X stop block, left", 1, TH + "x_stop_block_left.stl", 6, "Gantry"),
        printed("X stop block, right", 1, TH + "x_stop_block_right.stl", 6, "Gantry"),
        printed("Rear split-loom arm", 1, ZG + "RearSplitloomArm_V1-1-0.stl", 7, "Wiring"),
        printed("Z bed holder", 2, ZA + "z_bed_holder.stl", 8, "Z · plate printed twice · cradles the 2 X beams"),
        printed("Z bed cap", 4, ZA + "z_bed_cap.stl", 8, "Z · 2 on each batch 8 plate · on the beam under each bed spring"),
        printed("Z bottom holder", 2, ZA + "z_bottom_holder.stl", 9, "Z · one per plate, diagonal · rods + motor"),
        printed("Z top holder", 2, ZA + "z_top_holder.stl", 10, "Z · one per plate, diagonal · rods + 608"),
        printed("Frame foot, 65 mm", 4, ZA + "frame_foot.stl", 11, "Frame"),
        printed("Enclosure side gusset", 8, EN + "enc_gusset_side.stl", 12, "Enclosure", ENC),
        printed("Enclosure front gusset", 2, EN + "enc_gusset_front.stl", 12, "Enclosure", ENC),
        printed("Enclosure rear gusset", 4, EN + "enc_gusset_rear.stl", 13, "Enclosure", ENC),
        printed("Enclosure rear standoff", 4, EN + "enc_standoff_rear.stl", 13, "Enclosure", ENC),
        printed("Hinge, side leaf", 3, EN + "enc_hinge_side.stl", 13, "Enclosure", ENC),
        printed("Hinge, door leaf", 3, EN + "enc_hinge_door.stl", 13, "Enclosure", ENC),
        printed("Handle", 2, EN + "enc_handle.stl", 13, "Enclosure", ENC),
        printed("Enclosure side standoff", 8, EN + "enc_standoff_side.stl", 14, "Enclosure", ENC),
        printed("Corner bracket", 4, EN + "enc_corner_bracket.stl", 14, "Enclosure", ENC),
        printed("Lid corner", 4, EN + "enc_lid_corner.stl", 14, "Enclosure", ENC),
        printed("Magnet catch", 2, EN + "enc_magnet_catch.stl", 14, "Enclosure", ENC),
        printed("PC4 grommet", 1, EN + "enc_pc4_grommet.stl", 14, "Enclosure", ENC),
        printed("Cable grommet", 1, EN + "enc_cable_grommet.stl", 14, "Enclosure", ENC),
        item("PETG-HS filament", "1.90 kg", "", "buy", "Any", buy="2 kg"),
    ]},
    {"id": "enclosure", "title": "Enclosure (optional)", "items": [
        item("Acrylic panel, left side", "1", "496 × 570 mm, 3 mm clear", "make", "Laser-cut shop", file="dxf/enclosure/panel_side_left.dxf", tag=ENC),
        item("Acrylic panel, right side", "1", "496 × 570 mm, 3 mm clear", "make", "Laser-cut shop", file="dxf/enclosure/panel_side_right.dxf", tag=ENC),
        item("Acrylic panel, rear", "1", "478 × 570 mm, 3 mm clear", "make", "Laser-cut shop", file="dxf/enclosure/panel_rear.dxf", tag=ENC),
        item("Acrylic panel, door", "1", "477 × 568 mm, 3 mm clear", "make", "Laser-cut shop", file="dxf/enclosure/panel_door.dxf", tag=ENC),
        item("Acrylic panel, lid", "1", "484 × 496 mm, 3 mm clear", "make", "Laser-cut shop", file="dxf/enclosure/panel_lid.dxf", tag=ENC),
        item("Clear acrylic sheet", "1", "3 mm, 1220 × 2440 (all 5 panels)", "buy", "Laser-cut shop", tag=ENC),
        item("Neodymium magnet", "2", "10 × 3 mm", "buy", "Ampere / Uge-One", tag=ENC),
    ]},
]

TOOLS = ["Hex keys 1.5–4 mm", "Soldering iron (inserts)", "Saw + file (2020)", "Cut-off disc (rails, M5 pins)",
         "Calipers", "Feeler gauge", "Square", "IPA + grease", "Dial gauge"]

# --------------------------------------------------------------------------- guide
# each step: title, body (HTML), optional tip / warn, parts list
GUIDE = [
    {"id": "prepare", "title": "Prepare", "time": "1 week", "summary": "Print the plates, buy the parts and check the critical ones at the counter.", "steps": [
        {"title": "Print the batches in order", "body": "Slice each batch's STLs for your printer with your own PETG-HS profile (see <code>orca/</code>) and print. Every batch holds the parts for the next stage, so you can start building while the rest prints.", "parts": ["Batches 1–11", "2 kg PETG-HS"], "tip": "Batches 8–10 (Z bed holder, bottom holder, top holder) print twice. Batches 12–14 are only for the enclosure."},
        {"title": "Buy the hardware", "body": "Almost everything comes from Flux Electronix, so order it in one go to share shipping. The belt, shim washers and LM8LUU bearings come from 3duino and Uge-One.", "parts": ["BOM: Motion", "BOM: Fasteners"]},
        {"title": "Check at the counter", "body": "<ul><li><b>Idler pins</b> (pick one): <b>A</b> 5×30 mm dowel pins, exact fit; <b>B</b> (default) M5×60 with ≥ 30 mm smooth shank, 8.8 grade (12.9 is very hard to cut), ≥ 12 bolts total; <b>C</b> M5 threaded rod cut to 30 mm, cheapest but with slight play on the threads.</li><li><b>20T idler</b>: confirm 20 teeth and an internal bearing.</li><li><b>Shim washers</b>: 0.9–1.0 mm thick.</li><li><b>Belt</b>: rubber GT2, not the PU steel-core belt.</li></ul>", "warn": "Flux's M5 washers (25384) are 1.25 mm and won't fit the idler pockets."},
    ]},
    {"id": "frame", "title": "Frame", "time": "2 h", "summary": "Make 5 cuts across the kit profiles, build the top and bottom layers and stand the uprights.", "steps": [
        {"title": "Cut the profiles", "body": "Cut 2× 440 → <b>420 mm</b> (top X), 2× 500 → <b>420 mm</b> (bottom X) and 1× 500 → <b>420 mm</b> (X beam); one 500 stays spare. Square and deburr the ends; re-tap the centre bore if your joints screw into the profile ends.", "parts": ["2020: 500 ×3, 440 ×2"]},
        {"title": "Top layer — Y runs through", "body": "The two <b>440 Y members run through the corners</b>; the two 420 X members fit between them. Outside: 460 × 440.", "parts": ["2020: 440 ×2", "2020: 420 ×2"], "tip": "Mercury's stepper mounts and front towers sit on the Y members' ends, so Y must own the corners."},
        {"title": "Bottom layer — between the uprights", "body": "The two <b>420 X members</b> and the two 400 Y members fit between the uprights (stand the uprights on the floor first). Same 460 × 440 outside.", "parts": ["2020: 420 ×2", "2020: 400 ×2"]},
        {"title": "Uprights", "body": "The 4× 400 uprights run full height, from the floor to the underside of the top Y members (frame 420 tall). Square everything: equal diagonals on every face before fitting anything else.", "parts": ["2020: 400 ×4"]},
    ]},
    {"id": "z", "title": "Z axis", "time": "3 h", "summary": "Two rod–screw–rod sides, each held by one bottom and one top holder.", "steps": [
        {"title": "Measure the bed", "body": "Check the bed's hole spacing with calipers (expected 240 × 240 on a 310 bed, M4 holes). <code>BED_HOLE</code> in <code>cad/z_axis.py</code> changes the bearing spacing if yours differs."},
        {"title": "Cut rods and lead screws", "body": "Rods: <b>4× 370 mm</b> from the two 1 m rods. Lead screws: <b>2× ≈ 351 mm</b> from the 1.5 m TR8x8.", "parts": ["8 mm rod ×2", "TR8x8 1.5 m"]},
        {"title": "Mark where the Z parts go", "body": "No jigs: measure along each side 2020 from the frame's <b>inner</b> faces (front = door side). Both sides are the same, and the top holder sits straight above the bottom one; each holder clips onto the side 2020's inner face, so X needs no measuring.<ul><li>Bottom and top holders: front edge <b>49.2 mm</b> from the front inner face</li><li>Check: their rear edge <b>84.8 mm</b> from the rear inner face</li></ul>", "tip": "Checks: lead screw centre 182.2 mm from the front face, rods 62.2 mm from the front and 97.8 mm from the rear, X beam ends 48 mm from each side, bed edge 55 mm from the sides and 27.2 mm from the front."},
        {"title": "Feet, bottom holders and motors", "body": "Poke out the 0.2 mm sacrificial bridges in the 4 frame feet (65 mm) and bolt with 2× M5×12 each (needs a ≥ 65 mm long 4 mm hex key through the bottom clearance bore). Then fit the bottom holders: 3 T-nuts in the bottom side 2020's top slot, hook the lip over its inner face and bolt 3× M5×12 from the top. Push each motor up into its recess from below, shaft up, and fit 4× M3×10 from the top.", "parts": ["Batch 11 feet", "Batch 9 ×2", "NEMA17 ×2"]},
        {"title": "Bed holders and X beams", "body": "Slide each bed holder onto its rods (2× LM8LUU each, 1× M5×12 + nut pinch per bearing from the side) and fit the brass nut under the spine (on top of the towers) with <b>4× M3×20 inserted upward from below</b>, nuts on top. Cut the two 2020 X beams to 324 mm and drill 2× Ø4.5 vertically on the centre line, 42 mm from each end (through the slot openings and the core ligaments). Slide 2 T-nuts into each side slot, drop each beam into its two cradles (one on each holder) and fit 1× M5×12 through each cheek, finger-tight for now.", "parts": ["Batch 8 ×2", "LM8LUU ×4", "Brass nut ×2", "2020: 324 ×2"]},
        {"title": "Top holders, align, bed on", "body": "Set the rods in the bottom holders' pockets and press a 608ZZ into each top holder. Slide 3 T-nuts into the top side 2020's bottom slot, lift the top holder over the rod ends and the lead screw, hook the lip over the inner face and bolt 3× M5×12 from below. The rods are captured between the pockets (no pinch screws). The bed bolts to the 2 X beams: M4×40 down through the bed, spring, a printed cap on the beam and the beam, with a thumb nut (Ø30 max) on the beam's underside. Tighten the cradle M5s once the bed is on.", "parts": ["Batch 10 ×2", "608ZZ ×2"]},
        {"title": "Level the two sides", "body": "Both Z motors share one driver. With them unpowered, turn each lead screw by hand until the bed is level side to side, then power on. Re-check after any crash.", "tip": "Bed at its highest (nozzle on the bed): the bed holder clears the top holder by 3.5 mm and the X beams by 4 mm. Total travel ≈ 301 mm (Klipper <code>position_max: 298</code>)."},
    ]},
    {"id": "gantry", "title": "Gantry", "time": "4 h", "summary": "Rails, stepper mounts, front towers, X-joints and the X beam.", "steps": [
        {"title": "Cut the rails", "body": "Cut 500 → 375 (1×, 15 holes) and 500 → 350 (2×, 14 holes) with a cut-off disc, carriage off the rail. Deburr and clean with IPA. The 25 mm hole pitch leaves 12.5 mm at each end.", "parts": ["MGN12 500 ×3"]},
        {"title": "Load the carriages", "body": "Slide each MGN12H straight from its plastic dummy rail onto the steel rail, end to end, then grease.", "warn": "Never let a block leave a rail without one inside it, or the balls fall out."},
        {"title": "Heat-set inserts", "body": "Flux M3 × 4.25 OD × 4 inserts: 3 in each X-joint bottom and 1 in each front tower. Press in until flush, never proud.", "parts": ["Inserts ×8"]},
        {"title": "Y rails", "body": "Mount at frame <b>Y −160 … +190</b>: <b>60 mm from the front end</b> of each 440 mm Y member and <b>30 mm from its rear end</b> (use the batch 1 rail tool). Every hole gets an M3×8 + T-nut.", "parts": ["MGN12 350 ×2", "Batch 1"]},
        {"title": "Stepper mounts and front towers", "body": "Rear stepper mounts (batch 2) with M5×50 and M3×20; front towers and tension plates (batch 3) with M5×20 / M5×8. Use the pulley and tower tools from batch 1.", "parts": ["Batch 2", "Batch 3", "NEMA17 A/B"]},
        {"title": "Idler pins", "body": "10 pins, 30 mm: <b>A</b> dowel pins (no work), <b>B</b> M5×60 cut down (default) or <b>C</b> M5 threaded rod cut to 30 mm. To cut B: <ol><li>Mark 30 mm on the smooth shank, starting just below the neck under the head.</li><li>Clamp it in soft jaws. If the mark lands on the first threads, lock two nuts on past it.</li><li>Cut the head off, then cut at the mark (hacksaw or Dremel cut-off wheel; cool it in water).</li><li>File both ends square, chamfer about 0.5 mm, back the nuts off to clean the thread.</li><li>Check: 29.7–30.3 mm long and an F695 slides on freely.</li></ol>", "parts": ["Idler pins ×10"], "warn": "Keep every pin ≤ 30.3 mm: the stepper-mount pins sit right under the motor."},
        {"title": "Idler stacks", "body": "Single stack: 3 washers + 2 F695 (10.7 mm in an 11.2 mm pocket); double: 5 washers + 4 F695. Drop each pin into its bore through the stack; it sits on the ledge at the bottom of the hole and nothing tightens it. The motor caps the stepper-mount pins. Check both bearings spin.", "parts": ["F695ZZ ×20", "0.9 mm washers"], "tip": "0.5–0.7 mm float is normal. If a bearing drags, use the printed 1.0 mm shims instead. If a front-tower or X-joint pin slides out freely, add a drop of CA glue or medium threadlocker at its top."},
        {"title": "X-joints and X beam", "body": "X-joint bottoms on the Y carriages (8× M3×8 with <b>1–2 M3 flat washers under each head</b> so screws clamp without bottoming in 3.5 mm blind MGN12H holes), the 420 beam into the joints (M5×12), tops with M3×30. Then the 375 X rail on the beam (M3×8 + T-nuts) and its carriage.", "parts": ["Batch 4", "2020 420 beam", "MGN12 375"]},
        {"title": "Stops", "body": "Y homing bumpers on the Y members, braced on the stepper towers' front face (Y +195). X stop blocks on the <b>front face of the X beam</b>, 1× M5×8 + T-nut each, outer end 3.5 mm in from the X-joint.", "parts": ["Batch 6"], "warn": "Don't use M5×10 on the stop blocks: it runs 7 mm into the slot and may bottom."},
    ]},
    {"id": "toolhead", "title": "Toolhead", "time": "3 h", "summary": "Own 4-part toolhead: carrier plate, heatsink shroud (boxes the heatsink in, no top cap), probe mount and fan duct, with the CR-10 + Volcano hotend.", "steps": [
        {"title": "Inserts first", "body": "Press <b>14 M3 heat-set inserts</b> into the printed pockets with the iron, square to the face: carrier plate (heatsink bolts, shroud tabs, duct screws), shroud (4010 face, probe rib) and the duct. The nut pocket in the probe clamp takes an M3 nut. <a href=\"https://github.com/OmarDardery/Dardexy-3d-printer/blob/main/docs/toolhead_own.md\">docs/toolhead_own.md</a> lists every part.", "parts": ["Batch 5", "Inserts ×14", "M3 nut ×1"]},
        {"title": "Plate onto the carriage and belt grabbers", "body": "Carrier plate onto the X MGN12H carriage (4× M3×8, heads sit in the plate's bores). Stock E34M1 belt grabbers go into the plate's notches; the fit is 0.3 mm, so check they hold the belts.", "parts": ["Carrier plate", "Belt grabbers ×2"], "tip": "Confirm the MGN12H thread depth fits the M3×8 before tightening all four."},
        {"title": "Hotend and shroud", "body": "Heatsink onto the plate's front with 2× M3×16 into the inserts; <b>clock the asymmetric Volcano block with its cartridge/thermistor end facing forward (−Y)</b> (fit the silicone sock). Slide the shroud onto the heatsink and fix its tabs to the plate (M3×8 along +Y), then the 4010 on the shroud face (4× M3×16, cable top-right).", "parts": ["CR-10 hotend", "4010", "Shroud"]},
        {"title": "Duct and 5015", "body": "5015 blower on the duct, then the duct onto the back of the plate with 2× <b>M3×30</b> from the rear. The duct is printed with supports; clear them from the horn outlets first.", "parts": ["5015", "M3×30 ×2", "Fan duct"]},
        {"title": "Probe and PTFE", "body": "Probe mount on the shroud's left rib (M3×8 along X); push the M12 up through its C-clamp, set the tip 1.5–2.0 mm above the nozzle (feeler gauge) and snug the radial M3×8 gently. Zip-tie the probe lead to the left rib slots, then push the PTFE down through the shroud roof fully into the heatsink's push-fit coupler (fit the collet clip) so it cannot be pulled out.", "parts": ["M12 probe", "PTFE"]},
    ]},
    {"id": "belts", "title": "Belts", "time": "1 h", "summary": "Two 1.90 m loops, routed and tensioned.", "steps": [
        {"title": "Cut and route", "body": "Cut each belt to <b>1.90 m</b>: 1782.6 mm path between the grabbers + ≈ 30 mm in each grabber + ≈ 30 mm spare per end. Fit one end, route belt A at Z +5 and belt B at Z +15, then the other end.", "parts": ["GT2 5 m"]},
        {"title": "Tension and trim", "body": "Tension both loops equally with the front tension plates, check the gantry is square (sensorless homing auto-squares against the stops), then trim the spare.", "tip": "The sim shows belt length changes only ±0.004 mm across the whole bed, so tension stays even everywhere."},
    ]},
    {"id": "electronics", "title": "Electronics", "time": "2 h", "summary": "Mainboard, drivers, wiring and the umbilical.", "steps": [
        {"title": "Drivers", "body": "TMC2209 / 2226 in UART mode with <b>DIAG wired</b> on X and Y for sensorless homing. Both Z motors on one driver, in parallel."},
        {"title": "Toolhead wiring", "body": "Leave the heater-cartridge and thermistor leads long enough for the full X and Y travel, zip-tie them with the 4010 wire to the slots in the shroud's right rib and the probe lead to the left rib, then back to the rear split-loom arm (batch 7), mounted with <b>1× M5×10</b> (rear tab) + <b>1× M5×12</b> (top tab) + <b>2× M5 T-nuts</b> offset ~30–50 mm from the top-rear <code>enc_standoff_rear</code>. Leave a service loop so nothing pulls on the heater or thermistor.", "parts": ["Batch 7"]},
        {"title": "Power", "body": "Mount the board flat on the rear 2020s. Keep the PSU outside or under the printer."},
    ]},
    {"id": "powerup", "title": "Before first power-up", "time": "1 h", "summary": "Fresh Klipper deploy, probe voltage divider, bed resistance and PROBE_CALIBRATE.", "steps": [
        {"title": "Fresh Klipper deploy", "body": "On the homeserver run <code>sudo ./klipper-deploy.sh --fresh --restart</code> (drops the old HyperCube SAVE_CONFIG block, kept in <code>deploy-backups/</code>). A fresh config has no <code>z_offset</code>: add a temporary <code>z_offset: 1.0</code> under <code>[probe]</code> and delete it after PROBE_CALIBRATE."},
        {"title": "Probe voltage divider", "body": "The M12 probe runs from 24 V but <code>PC14</code> is 3.3 V logic. Measure the signal wire to GND idle and triggered. If it can exceed 3.3 V, add a divider (24 V: about 68 kΩ in series plus 10 kΩ to GND gives 3.1 V) or use the probe-port supply, and drop the <code>^</code> pull-up if the divider sets the level. Confirm with <code>QUERY_PROBE</code> before homing.", "warn": "Never connect a 24 V signal straight to PC14."},
        {"title": "Measure the bed resistance", "body": "Cold, leads disconnected: power = 576 / R. It must stay under the 25 A MOSFET and the PSU (300 mm: LRS-600-24; 200 mm: LRS-350-24). If the 300 mm bed is above 500 W, upgrade the PSU and MOSFET first. Check the MOSFET input polarity, fuse the PSU feed, and confirm all fans are 24 V."},
        {"title": "Dry checks", "body": "Motor directions for X, Y and Z (flip <code>dir_pin</code> <code>!</code> if wrong), equal belt tension, thermistors at room temperature, probe triggers and releases, a hand on the PSU switch for the first homing."},
        {"title": "Home and PROBE_CALIBRATE", "body": "Tune <code>driver_SGTHRS</code> on X and Y, home Z, run <code>PROBE_CALIBRATE</code> (tip 1.5–2.0 mm above the nozzle beforehand), <code>SAVE_CONFIG</code>, delete the temporary <code>z_offset</code>, then PID for the extruder and bed and a bed mesh."},
    ]},
    {"id": "klipper", "title": "Klipper & tuning", "time": "2 h", "summary": "Config, homing, PID, probe offset and the bed mesh.", "steps": [
        {"title": "Load the reference config", "body": "Start from the <a href=\"#klipper-config\">reference config</a> (below): X −6.25 … 305, Y 0 … 294.5, Z max 298 (<code>probe:z_virtual_endstop</code> + <code>[safe_z_home]</code> at <code>176.5, 162.36</code>), probe offset (−26.5, −12.36), 5 × 5 mesh.", "tip": "Measure your real −X and +Y stop positions against the bed's front-left corner before printing near the edges."},
        {"title": "Sensorless homing", "body": "Tune StallGuard on X and Y so each axis stops cleanly on its printed stop (the X stop blocks and Y bumpers). <code>homing_retract_dist: 0</code>."},
        {"title": "Hotend", "body": "<code>sensor_type: Generic 3950</code>, then <code>PID_CALIBRATE HEATER=extruder TARGET=250</code>. Start PETG-HS at 18–20 mm³/s and raise it after a flow test."},
        {"title": "Probe and mesh", "body": "<code>PROBE_CALIBRATE</code>, then a 5 × 5 mesh (10,10 → 276,278). The probe can't reach the right ≈ 21 mm or rear ≈ 18 mm, so the mesh extrapolates there."},
    ]},
    {"id": "verify", "title": "Acceptance tests", "time": "2 h", "summary": "Prove the toolhead before relying on it.", "steps": [
        {"title": "Prototype fit", "body": "Every screw clamps tight without bottoming, the shroud and duct seat on the plate without forcing, and the toolhead clears the beam over the full X travel."},
        {"title": "Cooling", "body": "Print a small overhang / bridge coupon at 0 / 90 / 180 / 270° with a fixed fan speed."},
        {"title": "Stiffness", "body": "Dial gauge on the nozzle tip, fixed sideways load in X and Y: cold, hot (250 °C, 10 min) and after refitting the hotend. Repeat within ±0.02 mm."},
        {"title": "Heat check", "body": "Measure the nozzle-to-duct gap and the probe tip height cold and after <b>1 h at 250 °C with the part fan off</b>. The nozzle tip must stay below the duct outlets and the duct must not droop.", "warn": "If the duct droops, reprint it in ASA."},
        {"title": "Nozzle brush (optional)", "body": "Legacy 480 mm frame setup: brush on the left of the bed (bed X −15 … −1, wipes along Y), bristle tips flush with the bed. Enable <code>[respond]</code> in <code>printer.cfg</code>, include <code>clean_nozzle.cfg</code>, set <code>position_min: -1.0</code> on Z and call <code>CLEAN_NOZZLE</code> in PRINT_START.", "parts": ["Batch 7", "Brass brush"], "warn": "Rev 20.6's narrower 460 mm frame puts the −X stop at bed X −6.25 (−1.25 on a 310 mm bed), leaving no room left of the bed for this bracket: skip Batch 7's brush parts unless you have a legacy 480 mm frame or relocate the brush inside reachable XY."},
    ]},
    {"id": "enclosure", "title": "Enclosure", "time": "4 h", "optional": True, "summary": "Optional acrylic box: 484 × 496 × 573 mm, door on the left, lift-off lid.", "steps": [
        {"title": "Gussets and standoffs", "body": "With the frame square, poke out the 0.2 mm sacrificial bridges in the standoffs and gussets, fit the 14 gussets (8 side with 4× M5×8 each, 4 rear + 2 front with 4× M5×10 each) and the standoffs (side M5×8, rear M5×10). They lock the frame square and carry the panels.", "parts": ["Batches 12–14"]},
        {"title": "Panels", "body": "Laser-cut the 5 DXFs from one 1220 × 2440 sheet of 3 mm acrylic. Hang the sides and rear with 72× M3×10 button heads + nuts (side gussets take M3 nuts in their back hex pockets; rear gussets have side-entry nut slots).", "warn": "Snug, not tight: over-tightened M3s crack acrylic. Nylon washers help."},
        {"title": "Door and lid", "body": "Corner brackets sit at Z +84.5 / +107 mm (clear above the 48 mm NEMA17 motors), hinges (M3×50 pins), door, magnet catches (M5×8 + 0.2 mm bridge on frame; M3×8 + steel M5 washer + nut on the door) and door handle at Z −180 mm (clear of the upper catch); adjust the washer stack so it closes onto the magnets. Lid sits on its 4 corners."},
        {"title": "Filament and cables", "body": "Spool and extruder outside at the back; PTFE through the PC4 grommet (110 mm above the frame top). Cables through the rear cable grommet. Orient the rear A/B motor JST plugs inward (±X) or forward (−Y) to clear the rear panel (the angled motors come within about 1 mm of it)."},
    ]},
    {"id": "upgrades", "title": "Optional upgrades", "time": "—", "optional": True, "summary": "Not part of the base build: the printer is complete without these. Add any of them later.", "steps": [
        {"title": "Accelerometer + input shaper", "body": "Faster printing with less ringing. Use a USB accelerometer (ADXL345 on an RP2040 board, e.g. BTT ADXL345 V2, or a Pi Pico + ADXL345 module): the homeserver host has no SPI header. Zip-tie it to the toolhead, add it as a second MCU, run <code>SHAPER_CALIBRATE</code>, save, then remove it."},
        {"title": "Bed thermal cutoff", "body": "A hardware backup if the bed MOSFET fails on. Fit a normally-closed bimetal thermostat (KSD301 type, about 130 °C) under the bed, wired in the MOSFET module's <b>signal</b> line, not in the 24 V bed current."},
        {"title": "Filament runout sensor", "body": "Pauses the print when the spool runs out. A switch-type sensor on the bowden path into the board's free E0-STOP input (<code>PC15</code>) and a <code>[filament_switch_sensor]</code> section."},
        {"title": "Separate Z drivers + Z_TILT_ADJUST", "body": "Klipper levels the bed side to side by itself. Needs a 5th stepper driver (the SKR Mini E3 V3 uses all four): a bigger board or a second MCU. Config only, no printed parts."},
        {"title": "Direct-drive extruder", "body": "Better for flexible filament and shorter retraction: BMG-style extruder with a 34 mm pancake NEMA17.", "warn": "Needs a new toolhead mount, not designed yet."},
    ]},
]

# --------------------------------------------------------------------------- files
PLATES = [
    (1, "Alignment tools", "", "39m", 12, "Rail tool ×2, pulley tools, front tower tool"),
    (2, "Rear stepper mounts", "", "3h 58m", 83, "Bottom L/R + top L/R"),
    (3, "Front towers", "", "2h 06m", 50, "Towers L/R + tension plates"),
    (4, "X-joints", "", "3h 04m", 59, "Bottom / top L/R, spacers"),
    (5, "Toolhead", "", "4h 58m", 83, "Own toolhead (plate, shroud, probe mount, duct), belt grabbers · tree supports, build plate only"),
    (6, "Stops", "", "1h 00m", 21, "Y bumpers, X stop blocks"),
    (7, "Extras", "", "2h 10m", 50, "Split-loom arm"),
    (8, "Z bed holder ×2", "", "4h 40m", 97, "Print twice · each plate: 1 holder + 2 bed caps · upright, 45°, supports under the spine"),
    (9, "Z bottom ×2", "", "4h 30m", 112, "Print twice · one bottom holder per plate, diagonal, top face down"),
    (10, "Z top ×2", "", "5h 25m", 135, "Print twice · one top holder per plate, diagonal, underside down"),
    (11, "Feet", "", "11h 07m", 264, "Feet ×4 (65 mm) · estimated"),
    (12, "Enclosure A", "", "8h 51m", 233, "Side + front gussets"),
    (13, "Enclosure B", "", "10h 02m", 252, "Rear gussets, hinges, handles"),
    (14, "Enclosure C", "", "4h 29m", 105, "Standoffs, brackets, catches"),
]

BUNDLES = [
    ("All STLs", "dist/hypercube_300v2_mercury_one1_stls.zip", "9.3 MB", "Print-oriented STLs + acrylic DXFs"),
]

OTHER_FILES = [
    ("Acrylic panels (DXF)", TREE + "dxf/enclosure", "5 panels, one 1220 × 2440 sheet"),
    ("Nozzle brush macro", BLOB + "klipper/clean_nozzle.cfg", "Klipper CLEAN_NOZZLE"),
    ("Reference config", "../files/dardexy_reference.cfg", "Klipper starting point"),
    ("Sim report", BLOB + "sim/report.json", "Every verification number"),
    ("CAD source", TREE + "cad", "Python CAD + simulation"),
    ("E34M1 licence", BLOB + "stl/toolhead/e34m1/LICENSE", "CC BY-NC-SA 4.0"),
]
