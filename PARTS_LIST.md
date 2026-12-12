# Parts List — HyperCube 300 V2 → ZeroG Mercury One.1 (Rev 20.6, box toolhead)

The single list of everything to print and buy: gantry, toolhead, Z axis and enclosure. Prices are in EGP (Cairo, Dec 2026). Assembly: [BUILD_KIT.md](BUILD_KIT.md).

## 1. Print (Bambu X1C, PETG-HS, Textured PEI)

**How to print:**
- Print the sliced plates as they are (open the `.3mf` in Bambu Studio or OrcaSlicer: X1C, 0.4 nozzle, PETG HS, Textured PEI at 70 °C), or slice the STLs of each batch ([`stl/`](stl/), or [`dist/hypercube_300v2_mercury_one1_stls.zip`](dist/hypercube_300v2_mercury_one1_stls.zip)) yourself with the settings below. The profiles in [`orca/`](orca/) are for printing **on** the finished Dardexy, not for these parts.
- Print the batches in order: each one holds the parts for the next build stage.


| Batch | Parts (qty) | Supports | Time | Filament |
|---|---|---|---|---|
| 1 | Rail alignment tool (2), left/right pulley tool (1+1), front tower tool (1) | none | 38m | 12 g |
| 2 | Stepper mount bottom L/R + top L/R (4) | none | 4h 07m | 83 g |
| 3 | Front tower L/R, Flux-insert version (2), front tension plate (2) | none | 2h 06m | 49 g |
| 4 | X-joint bottom L/R, Flux-insert version (2), X-joint top L/R (2), idler spacers 8/9/10 mm (3 sets), flange spacer pair (1) | none | 3h 05m | 58 g |
| 5 | Toolhead (box): plate, cover, duct (own, `stl/toolhead_box/`) + 2 E34M1 belt grabbers (`stl/toolhead/e34m1/print/e34m1_belt_grabber.stl`) | tree, build plate only | 4h 34m | 92 g |
| 6 | Y homing bumper L/R (2), X stop block L/R (2) | none | 59m | 20 g |
| 7 | Rear split-loom arm (1) | none | 49m | 17 g |
| 8 | Z bed holder (1) + bed caps (2): **print twice** (upright, 45°) | normal (snug) under the spine | 4h 42m ×2 | 98 g ×2 |
| 9 | Z bottom holder (1): **print twice** (266 mm long: diagonal; top face down, lip up) | none | 5h 00m ×2 | 126 g ×2 |
| 10 | Z top holder (1): **print twice** (diagonal; underside down, lip up) | none | 6h 12m ×2 | 155 g ×2 |
| 11 | Frame foot (4, 65 mm tall), 20 % infill | none | 7h 06m | 192 g |
| 12 *(optional, phase 2)* | Enclosure side gusset (8), front gusset (2), 20 % infill | none | 6h 19m | 189 g |
| 13 *(optional, phase 2)* | Rear gusset (4), rear standoff (4), hinge side/door (3+3), handle (2), 20 % infill | none | 7h 43m | 214 g |
| 14 *(optional, phase 2)* | Side standoff (8), corner bracket (4), lid corner (4), magnet catch (2), PC4 grommet (1), cable grommet (1), 20 % infill | none | 3h 52m | 94 g |

Every batch is sliced (OrcaSlicer 2.3.1, Bambu X1C 0.4 profile with its own start G-code, PETG HS, Textured PEI at 70 °C, auto brim). The ready-to-print `.gcode.3mf` plates are in the project's `final_plates/300/` and `final_plates/200/` folders; each holds every batch for that size.

**Batches 12–14 are the enclosure (about 17.9 h, 497 g). PETG does not need it, so print it later, once the printer runs.**

**Total 73.5 h and 1.77 kg PETG-HS, 17 plates** (batches 8–10 printed twice). 200 mm build: 70.7 h, 1.71 kg, 15 plates ([PARTS_LIST_200](PARTS_LIST_200.md)).

**Z holders v6:** one bottom + one top block per side replace the 4 rod holders, motor mount and lead-screw top holder. They are a rectangle with a zigzag truss inside; the 266 mm length only fits the 256 mm X1C plate diagonally, one per plate (200 build: 235 mm, two fit side by side).

**Material:**
- All parts are PETG-HS. Fit the silicone sock on the Volcano block and do the BUILD_KIT 7a heat check. If the duct's outlets droop, reprint it in ASA.
- **E34M1 licence:** the belt grabbers are unchanged from [E34M1](https://github.com/jon-harper/E34M1), and the duct derives from its Dual Horns and Rear Inlet. E34M1 is © 2023 Jonathan Harper, CC BY-NC-SA 4.0 ([LICENSE](stl/toolhead/e34m1/LICENSE)); the own parts are shared under the same licence.
- **Superseded, do not print:** the earlier E34M1-based toolhead files are in [`stl/legacy/`](stl/legacy/) for reference only. They are not on any plate or in the zip.

**Settings** (use these in your slicer): 0.20 mm layers, 0.40 mm line width, 4 walls, 5 top/bottom layers, 40 % infill.

**Infill by batch** (as sliced): 40 % for batches 1–10 (gantry, toolhead, Z). **20 %** (still 4 walls) for batch 11 (frame feet) and batches 12–14 (enclosure): these are mostly walls and bolt bosses, not mass.

**Batch 4 spacers:** it holds all three idler spacer sizes. Keep the set that matches your 20T idler's height: 1 dot = 8.5 mm, 2 dots = 9 mm, 3 dots = 10 mm.

### Toolhead and stop STLs (`stl/toolhead_box/`, `stl/toolhead/`)

| File | Qty | Volume | Notes |
|---|:---:|---:|---|
| `toolhead_box/box_plate.stl` | 1 | 41.0 cm³ | MGN12H carrier plate + heatsink front plate, print-oriented STL |
| `toolhead_box/box_cover.stl` | 1 | 24.3 cm³ | 3-face cover: 4010 front, 5015 right, hex grille + M12 clamp left; prints on its fan face, no supports |
| `toolhead_box/box_duct.stl` | 1 | 17.9 cm³ | Part-cooling duct (E34M1 Dual Horns) fed by the 5015; small supports |
| `toolhead/e34m1/print/e34m1_belt_grabber.stl` | 2 | | Stock E34M1 part, held by the plate notches |
| `toolhead/y_homing_bumper_left/right.stl` | 1 + 1 | 9.2 cm³ | Inboard side face on the bed, no supports |
| `toolhead/x_stop_block_left/right.stl` | 1 + 1 | 2.8 cm³ | Outer face on the bed, slot key up, no supports |

The `*_installed.stl` files are the same parts in assembly coordinates (viewer only; do not print). Details and checks: [docs/toolhead_box.md](docs/toolhead_box.md). The rev 3 parts are in `stl/legacy/rev3_toolhead/` (do not print).

**Optional / fallback STLs** (not on any plate):
- `stl/toolhead/idler_bushing_5to3_30mm_x8.stl`: only if you reuse 3 mm-bore idlers.
- `stl/toolhead/m5_idler_shims_x32.stl`: if the bought washers drag.
- `stl/zerog_m1_1/y_endstop.stl`: if you don't use sensorless homing.

## 2. Laser-cut acrylic

| Qty | Item | Source |
|---:|---|---|
| 1 sheet | 3 mm clear acrylic 1220 × 2440, cut from the 5 DXFs in `dxf/enclosure/` (2 sides, rear, door, lid) | laser-cutting shop (quote) |

## 3. Buy — consolidated by store

Prices are from the stores' online catalogs (3 Dec 2026) and may change.

### Flux Electronix (19 Al Bustan St, Bab El-Louq; free shipping over 5,000 EGP)

**Motion**

| Qty | Item | SKU | Unit | Total |
|---:|---|---|---:|---:|
| 3 | MGN12 rail 500 mm (cut 1× 375 + 2× 350) | 26319 | 650 | 1,950 |
| 3 | MGN12**H** bearing block | B02D14 | 550 | 1,650 |
| 22 | F695ZZ flanged bearing 5×13×4 (20 + 2 spare). **Flux had none: buy at Al Hutaib** (alhutaibcompany.com); Flux's list price shown | B02D36 | 30 | 660 |
| 2 | 20T GT2 idler, 6 mm, 5 mm bore (confirm 20 teeth) | B01D32S1 | 35 | 70 |
| 2 | 8 mm chrome rod 1 m (cut to 4 Z rods, 370 mm) | 22926 | 285 | 570 |
| 1 | TR8x8 lead screw 1.5 m (cut to 2, ≈ 351 mm) | 24562 | 375 | 375 |
| 2 | TR8x8 brass nut, **pitch 8** (not the 3duino pitch-2 nuts) | B02D67S1 | 30 | 60 |
| 2 | 608ZZ bearing | B02D60S1 | 15 | 30 |
| 2 | 5×8 mm flexible coupler | B03D33 | 50 | 100 |

**Fasteners**

| Qty | Item | SKU | Unit | Total | Used for |
|---:|---|---|---:|---:|---|
| 50 | M3 spring T-nut | 27186 | 5 | 250 | rails 43 (50 per pack) |
| 140 | M5 spring T-nut | B03D71 | 5 | 700 | gantry 20 (incl. X stop blocks 2, cable arm 2), Z 28, enclosure 70, spare 22 |
| 30 | M3 knurled insert 4.25 OD × 4 | 25583 | 4 | 120 | X-joints 6, front towers 2, box toolhead 12, buy 30 for spares |
| 2 packs | M5×60 SHCS, partially threaded (cut 12× 30 mm idler pins: 10 + 2 spare) | 24956 | 28 | 56 | idler pins, option B (default); options A/C in [BOM.md](BOM.md#idler-pins-pick-one-option) |
| 1 pack | M5×50 SHCS | 24973 | 27 | 27 | stepper towers |
| 1 pack | M5×20 SHCS | 23588 | 16 | 16 | tension towers 2 |
| 4 packs | M5×12 SHCS | 24721 | 12 | 48 | X-joints 4, frame feet 8, cable arm 1, Z holders 12, Z beam cradles 8, bed-holder pinch 4 (37 needed) |
| 3 packs | M5×10 SHCS | 24482 | 12 | 36 | Y bumpers 2, cable arm 1, enclosure 28 (31 needed) |
| 5 packs | M5×8 SHCS | 24164 | 12 | 60 | tension plates 4, X stop blocks 2, enclosure 42 (48 needed) |
| 6 packs | M3×8 SHCS | 25340 | 12 | 72 | rails 43, X-joints 8 (+ washers), box toolhead 8, door catches 2 (61 needed; 200 mm: 5 packs) |
| 1 pack | M3×12 SHCS | 25683 | 12 | 12 | enclosure handles 4 |
| 2 packs | M3×20 SHCS | 25151 | 14 | 28 | stepper towers 6, 5015 2, Z brass nuts 8 (16 needed) |
| 1 pack | M3×30 SHCS | 24966 | 18 | 18 | X-joint tops 6 |
| 15 packs | M3 hex nut | 24566 | 5 | 75 | gantry + toolhead 6, Z 8 (brass nuts), enclosure 85 (99 needed) |
| 4 packs | M3 flat washer | 25386 | 3 | 12 | toolhead, X-joint M3×8 washers 8–16, optional Z motors 8 |

**Flux total ≈ 7,154 EGP**

### Other stores

| Qty | Item | Store / SKU | Total |
|---:|---|---|---:|
| 5 m | GT2 6 mm open belt, **rubber** (not PU/steel) | 3duino.com, 45/m | 225 |
| 40 | M5 washer 5.4 × 10 × **0.9 mm** (idler shims) | Uge-One B4-8-M5 | ≈ 23 |
| 4 | LM8LUU long linear bearing | Uge-One M11-2-LM8LUU-LONG | 400 |
| 3 packs | M3×16 SHCS (11 needed: tension towers 2, heatsink 2, 4010 fan 2, probe clamp 1, lid corners 4) | Ampere / LampaTronics counter | — |
| 2 | M3×25 SHCS (duct to cover) | counter (or cut 2 spare M3×30 to 25 mm) | — |
| 8 | M3×10 SHCS (Z motors, from the top of the bottom holder) | counter | — |
| 72 | M3×10 button head (enclosure, outside — door magnet strikes use M3×8) | counter | — |
| 3 | M3×50 SHCS (hinge pins) | counter | — |
| 1 | 3 mm cork or silicone insulation mat, 310 × 310 (under the heated bed) | counter | — |
| 2 | 10 × 3 mm neodymium magnet (enclosure door) | Ampere / Uge-One counter | — |
| 2 | Steel M5 flat washer (door catch) | counter | — |
| 4 | M5 hex nut (Z bed-holder bearing pinch, 1 per tower) | counter | — |
| 14 | 2020 L corner bracket (frame joints: 8 bottom, 4 top uprights, 2 top-front X/Y) | counter / Flux | — |
| 28 + 2 | M5×8 SHCS (2 per bracket) + M5×30 SHCS (2 top-rear tapped-end joints); 28 M5 T-nuts are in addition to the 140 above | counter / Flux | — |
| 2 kg | PETG-HS | any | — |

**Grand total ≈ 7,802 EGP** + acrylic + counter items + filament.

### Check at the counter
- **Idler pins (10 + 2 spare, 30 mm):** pick one option ([BOM.md](BOM.md#idler-pins-pick-one-option)): **A** 5×30 mm dowel pins (exact fit), **B** M5×60 cut down (default), or **C** M5 threaded rod cut to 30 mm (cheapest, slight play on the threads; an M5×30 bolt's head won't fit).
- **M5×60 (option B):** needs **≥ 30 mm of smooth, unthreaded shank** and confirm the pack quantity gives **≥ 12 bolts total** (1 pin per bolt).
  - Reject fully threaded bolts for option B.
  - Prefer 8.8 grade; 12.9 is very hard to cut.
  - Every pin must let an F695 slide on without forcing.
- **20T idler (B01D32S1):** the listing says "teeth: 0". Confirm it has 20 teeth and an internal bearing.
- **M5 shim washers:** must be **0.9–1.0 mm** thick. Flux's M5 washers (25384) are 1.25 mm and **won't fit** the idler pockets.
- **Belt:** don't substitute Flux's PU steel-core belt (22899 / 23804).

## 4. Reused from the HyperCube / your stock

| Item | Notes |
|---|---|
| 2× NEMA17 (A/B) + 20T 5 mm-bore pulleys | CoreXY motors |
| 2× NEMA17 (Z) | up to 48 mm long (new: Flux 22942, 17HS8401S, 500 EGP each) |
| Hotend: CR-10 heatsink + push-fit coupler, bimetal heatbreak, Volcano block, 0.4 CHT Volcano nozzle, 50 W 24 V heater, metal-cased NTC 100K, **silicone sock** | Klipper `sensor_type: Generic 3950` |
| M12 inductive probe | `x_offset: -28.0`, `y_offset: -20.36` |
| 4010 fan (heatsink), 5015 blower (part cooling) | |
| **CR-10S dual-gear Bowden extruder** (with its NEMA17 motor, 1.75 mm) | Mounted outside the enclosure at the back (BUILD_KIT enclosure step 5), on any bracket you like: there is no printed mount in this repo. Klipper `[extruder]` is already set up for it (`rotation_distance 22.96`, `max_extrude_only_distance 100`, `pressure_advance 0.65`, motor `run_current 0.65`): re-calibrate E-steps and PA |
| **PTFE tube**, 4 mm OD / 2 mm ID, ≈ 450 mm (the `BOWDEN=450` default in `klipper/macros.cfg`) + the extruder's own PC4 fitting | The toolhead end pushes into the CR-10 heatsink's own push-fit coupler, through the bore in the plate's top; the tube passes the rear panel through the 12 mm PC4 grommet. Measure extruder outlet → grommet → cap with a slack loop and set `BOWDEN=` to that length (same length for the 200 mm build ± 50 mm) |
| Mainboard (TMC2209/2226 in UART with DIAG wired for sensorless X/Y), PSU | |
| Bed 310 × 310 + springs | check the 240 mm hole spacing; the screws become 4× M4×40 + M4 thumb nut Ø ≤ 30 mm (buy) |
| HyperCube 2020 frame | Rev 20.6, all from the original kit (5 cuts). Top (Y through the corners): 2× 440 Y + **2× 440 cut to 420** X between. Bottom (between the full-height uprights): **2× 500 cut to 420** X + 2× 400 Y. 4× 400 uprights run from the floor to the top Y members. **1× 500 cut to 420 → X beam**; 1× 500 spare. Frame 460 × 440 × 420. The spare 500 becomes **one Z bed X beam (324 mm)**; **buy one more 2020 stick (500 mm, any ≥ 324 mm)** for the second beam (200 mm build: both 224 mm beams fit in the spare 500). Drill each beam 2× Ø4.5 vertically on the centre line, 42 mm from each end (200 build: 7.5 mm). |

Not reused: the old belts (2× 1,778 mm is too short for the 1,783 mm path + grabber ends).

## 5. Toolhead hardware (box)

Details: [`docs/toolhead_box.md`](docs/toolhead_box.md). 12 M3 heat-set inserts (plate 6, cover 6).

| Joint | Hardware |
|---|---|
| Plate → MGN12H carriage | 4× M3×8 |
| Belt grabbers → plate | none (held by the notches) |
| Heatsink → plate | 2× M3×16 into inserts |
| Cover → plate | 4× M3×8 into inserts (2 down through the top flange, 2 up through the bottom tabs) |
| 4010 fan → cover front | 2× M3×16, diagonal corners |
| 5015 → cover right face | 2× M3×20 through its ears |
| Duct → cover floor | 2× M3×25 up through the posts |
| Probe clamp | 1× M3×16 + 1 nut |

## 6. Fastener counts — gantry + toolhead

Z-axis and enclosure hardware is listed per part in [BUILD_KIT](BUILD_KIT.md) sections 3 and 4.

| Screw | Used | Where |
|---|---:|---|
| M3×8 | 59 | Rails 43 (every hole), X-joint bottoms 8 (+ 1–2 M3 washers each), box toolhead 8 (carriage 4, cover 4) |
| M3×16 | 7 | Tension towers 2, heatsink 2, 4010 fan 2, probe clamp 1 |
| M3×20 | 16 | Stepper towers 6, 5015 2, Z brass nuts 8 |
| M3×25 / M3×30 | 2 / 6 | Duct to cover / X-joint tops |
| M5×8 / ×10 / ×12 / ×20 / ×50 | 6 / 3 / 5 / 2 / 4 | Tension plates + X stop blocks / Y bumpers + cable arm / X-joints + cable arm / tension towers / stepper towers |
| M3 T-nut / M5 T-nut | 43 / 20 | Rails 43; cable arm uses 2 of the 20 M5 T-nuts |
| M3 nut / M3 washer | 1 / 9–17 | Nuts: probe clamp 1. Washers: X-joint bottoms 8–16 (+ 8 optional on Z motors) |
