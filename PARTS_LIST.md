# Parts List — HyperCube 300 V2 → ZeroG Mercury One.1 (Rev 20.6, own toolhead rev 2b)

The single list of everything to print and buy: gantry, toolhead, Z axis and enclosure. Prices are in EGP (Cairo, Dec 2026). Assembly: [BUILD_KIT.md](BUILD_KIT.md).

## 1. Print (Bambu X1C, PETG-HS, Textured PEI)

**How to print:**
- Slice the STLs of each batch ([`stl/`](stl/), or [`dist/hypercube_300v2_mercury_one1_stls.zip`](dist/hypercube_300v2_mercury_one1_stls.zip)) with the profiles in [`orca/`](orca/) and your PETG-HS spool.
- Print the batches in order: each one holds the parts for the next build stage.


| Batch | Parts (qty) | Supports | Time | Filament |
|---|---|---|---|---|
| 1 | Rail alignment tool (2), left/right pulley tool (1+1), front tower tool (1) | none | 39m | 12 g |
| 2 | Stepper mount bottom L/R + top L/R (4) | none | 3h 58m | 83 g |
| 3 | Front tower L/R, Flux-insert version (2), front tension plate (2) | none, brim | 2h 06m | 50 g |
| 4 | X-joint bottom L/R, Flux-insert version (2), X-joint top L/R (2), idler spacers 8/9/10 mm (3 sets), flange spacer pair (1) | none, brim | 3h 04m | 59 g |
| 5 | Toolhead (rev 3): plate, shroud, probe mount, duct (own, `stl/toolhead_own/`) + 2 E34M1 belt grabbers (`stl/toolhead/e34m1/print/e34m1_belt_grabber.stl`) | tree, build plate only | 4h 58m (sliced) | 83 g | 
| 6 | Y homing bumper L/R (2), X stop block L/R (2) | none, brim | 1h 00m | 21 g |
| 7 | Rear split-loom arm (1). The legacy nozzle brush STLs are no longer in `stl/` (not usable on Rev 20.6); the time and filament shown still include them, so the real figure is lower | none | 2h 10m | 50 g |
| 8 | Z bed holder (1) + bed caps (2) — **print twice, each on its own plate** (upright, 45°; v6 holder, sliced) | normal (snug) under the spine, brim | 4h 40m ×2 | 97 g ×2 |
| 9 | Z bottom holder (1) — **print twice, one per plate** (266 mm long: lay it diagonally; top face down, lip up; sliced) | none | 4h 30m ×2 | 112 g ×2 |
| 10 | Z top holder (1) — **print twice, one per plate** (diagonal; underside down, lip up; sliced) | none | 5h 25m ×2 | 135 g ×2 |
| 11 | Frame foot (4, 65 mm tall) | none | ≈ 11h 07m (est.) | ≈ 264 g |
| 12 *(optional, phase 2)* | Enclosure side gusset (8), front gusset (2) | none | 8h 51m | 233 g |
| 13 *(optional, phase 2)* | Rear gusset (4), rear standoff (4), hinge side/door (3+3), handle (2) | none, brim | 10h 02m | 252 g |
| 14 *(optional, phase 2)* | Side standoff (8), corner bracket (4), lid corner (4), magnet catch (2), PC4 grommet (1), cable grommet (1) | none | 4h 29m | 105 g |

**Batches 12–14 are the enclosure (about 23 h, 590 g, a third of the total). PETG does not need it, so print it later, once the printer runs.**

**Total ≈ 81.6 h and ≈ 1.90 kg PETG-HS** (batches 8–10 counted twice; batches 5 and 8–10 are sliced, batch 11 is an estimate)

**Z holders v6:** one bottom + one top block per side replace the 4 rod holders, motor mount and lead-screw top holder. They are a rectangle with a zigzag truss inside; the 266 mm length only fits the 256 mm X1C plate diagonally, one per plate (200 build: 235 mm, two fit side by side).

**Material:**
- All parts are PETG-HS. Fit the silicone sock on the Volcano block and do the BUILD_KIT 7a heat check. If the duct's outlets droop, reprint it in ASA.
- **E34M1 licence:** the belt grabbers are unchanged from [E34M1](https://github.com/jon-harper/E34M1), and the duct derives from its Dual Horns and Rear Inlet. E34M1 is © 2023 Jonathan Harper, CC BY-NC-SA 4.0 ([LICENSE](stl/toolhead/e34m1/LICENSE)); the own parts are shared under the same licence.
- **Superseded, do not print:** the earlier E34M1-based toolhead files (`stl/toolhead/e34m1/print/` except the belt grabber, `toolhead_hotend_mount`, `toolhead_probe_mount`, `toolhead_bowden_cap`) stay in the repo only because the CAD scripts and viewer reference them. They are not in the zip.

**Settings** (use these in your slicer): 0.20 mm layers, 0.40 mm line width, 4 walls, 5 top/bottom layers, 40 % infill.

**Infill by batch** (not sliced to confirm the savings, roughly 25–35 % less filament and time on these batches): keep 40 % for batches 1–7 and 9–10 (gantry, toolhead, Z holders). Use **20 %** (still 4 walls) for batch 11 (frame feet) and batches 12–14 (enclosure). These are mostly walls and bolt bosses, not mass.

**Batch 4 spacers:** it holds all three idler spacer sizes. Keep the set that matches your 20T idler's height: 1 dot = 8.5 mm, 2 dots = 9 mm, 3 dots = 10 mm.

### Toolhead and stop STLs (`stl/toolhead_own/`, `stl/toolhead/`)

| File | Qty | Volume | Notes |
|---|:---:|---:|---|
| `toolhead_own/own_plate.stl` | 1 | 37.7 cm³ | MGN12H carrier plate, print-oriented STL |
| `toolhead_own/own_shroud.stl` | 1 | 9.5 cm³ | Heatsink shroud: boxes the heatsink in (front, sides, top) and carries the 4010; no cap on top |
| `toolhead_own/own_probe_mount.stl` | 1 | 2.5 cm³ | M12 probe C-clamp (compact) |
| `toolhead_own/own_duct.stl` | 1 | 23.8 cm³ | Part-cooling duct with 5015 inlet; **needs supports** |
| `toolhead/e34m1/print/e34m1_belt_grabber.stl` | 2 | | Stock E34M1 part, held by the plate notches |
| `toolhead/y_homing_bumper_left/right.stl` | 1 + 1 | 9.2 cm³ | Inboard side face on the bed, no supports |
| `toolhead/x_stop_block_left/right.stl` | 1 + 1 | 2.8 cm³ | Outer face on the bed, slot key up, no supports |

The `*_installed.stl` files are the same parts in assembly coordinates (viewer only; do not print). Details and checks: [docs/toolhead_own.md](docs/toolhead_own.md).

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
| 22 | F695ZZ flanged bearing 5×13×4 (20 + 2 spare) | B02D36 | 30 | 660 |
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
| 30 | M3 knurled insert 4.25 OD × 4 | 25583 | 4 | 120 | X-joints 6, front towers 2, own toolhead 18, buy 30 for spares |
| 2 packs | M5×60 SHCS, partially threaded (cut 12× 30 mm idler pins: 10 + 2 spare) | 24956 | 28 | 56 | idler pins, option B (default); options A/C in [BOM.md](BOM.md#idler-pins-pick-one-option) |
| 1 pack | M5×50 SHCS | 24973 | 27 | 27 | stepper towers |
| 1 pack | M5×20 SHCS | 23588 | 16 | 16 | tension towers 2 |
| 4 packs | M5×12 SHCS | 24721 | 12 | 48 | X-joints 4, frame feet 8, cable arm 1, Z holders 12, Z beam cradles 8, bed-holder pinch 4 (37 needed) |
| 3 packs | M5×10 SHCS | 24482 | 12 | 36 | Y bumpers 2, cable arm 1, enclosure 28 (31 needed) |
| 5 packs | M5×8 SHCS | 24164 | 12 | 60 | tension plates 4, X stop blocks 2, enclosure 42 (48 needed) |
| 6 packs | M3×8 SHCS | 25340 | 12 | 72 | rails 43, X-joints 8 (+ washers), own toolhead 15, door catches 2 (68 needed; 200 mm: 5 packs) |
| 1 pack | M3×12 SHCS | 25683 | 12 | 12 | enclosure handles 4 |
| 2 packs | M3×20 SHCS | 25151 | 14 | 28 | stepper towers 6, 5015 1, Z brass nuts 8 (15 needed) |
| 1 pack | M3×30 SHCS | 24966 | 18 | 18 | X-joint tops 6, duct to plate 2 |
| 15 packs | M3 hex nut | 24566 | 5 | 75 | gantry + toolhead 6, Z 16, enclosure 85 (107 needed) |
| 4 packs | M3 flat washer | 25386 | 3 | 12 | toolhead, X-joint M3×8 washers 8–16, optional Z motors 8 |

**Flux total ≈ 7,154 EGP**

### Other stores

| Qty | Item | Store / SKU | Total |
|---:|---|---|---:|
| 5 m | GT2 6 mm open belt, **rubber** (not PU/steel) | 3duino.com, 45/m | 225 |
| 40 | M5 washer 5.4 × 10 × **0.9 mm** (idler shims) | Uge-One B4-8-M5 | ≈ 23 |
| 4 | LM8LUU long linear bearing | Uge-One M11-2-LM8LUU-LONG | 400 |
| 3 packs | M3×16 SHCS (12 needed: tension towers 2, heatsink 2, 4010 fan 4, lid corners 4) | Ampere / LampaTronics counter | — |
| 8 | M3×10 SHCS (Z motors, from the top of the bottom holder) | counter | — |
| 72 | M3×10 button head (enclosure, outside — door magnet strikes use M3×8) | counter | — |
| 3 | M3×50 SHCS (hinge pins) | counter | — |
| 1 | 3 mm cork or silicone insulation mat, 310 × 310 (under the heated bed) | counter | — |
| 2 | 10 × 3 mm neodymium magnet (enclosure door) | Ampere / Uge-One counter | — |
| 2 | Steel M5 flat washer (door catch) | counter | — |
| 14 | 2020 L corner bracket (frame joints: 8 bottom, 4 top uprights, 2 top-front X/Y) | counter / Flux | — |
| 28 + 2 | M5×8 SHCS (2 per bracket) + M5×30 SHCS (2 top-rear tapped-end joints); 28 M5 T-nuts are in addition to the 124 above | counter / Flux | — |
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
| M12 inductive probe | `x_offset: -26.5`, `y_offset: -12.36` |
| 4010 fan (heatsink), 5015 blower (part cooling) | |
| **CR-10S dual-gear Bowden extruder** (with its NEMA17 motor, 1.75 mm) | Mounted outside the enclosure at the back (BUILD_KIT enclosure step 5), on any bracket you like: there is no printed mount in this repo. Klipper `[extruder]` is already set up for it (`rotation_distance 22.96`, `max_extrude_only_distance 100`, `pressure_advance 0.65`, motor `run_current 0.65`): re-calibrate E-steps and PA |
| **PTFE tube**, 4 mm OD / 2 mm ID, ≈ 450 mm (the `BOWDEN=450` default in `klipper/macros.cfg`) + the extruder's own PC4 fitting | The toolhead end pushes into the CR-10 heatsink's own push-fit coupler, through the bore in the shroud roof; the tube passes the rear panel through the 12 mm PC4 grommet. Measure extruder outlet → grommet → cap with a slack loop and set `BOWDEN=` to that length (same length for the 200 mm build ± 50 mm) |
| Mainboard (TMC2209/2226 in UART with DIAG wired for sensorless X/Y), PSU | |
| Bed 310 × 310 + springs | check the 240 mm hole spacing; the screws become 4× M4×40 + M4 thumb nut Ø ≤ 30 mm (buy) |
| HyperCube 2020 frame | Rev 20.6, all from the original kit (5 cuts). Top (Y through the corners): 2× 440 Y + **2× 440 cut to 420** X between. Bottom (between the full-height uprights): **2× 500 cut to 420** X + 2× 400 Y. 4× 400 uprights run from the floor to the top Y members. **1× 500 cut to 420 → X beam**; 1× 500 spare. Frame 460 × 440 × 420. The spare 500 becomes **one Z bed X beam (324 mm)**; **buy one more 2020 stick (500 mm, any ≥ 324 mm)** for the second beam (200 mm build: both 224 mm beams fit in the spare 500). Drill each beam 2× Ø4.5 vertically on the centre line, 42 mm from each end (200 build: 7.5 mm). |

Not reused: the old belts (2× 1,778 mm is too short for the 1,783 mm path + grabber ends).

## 5. Toolhead hardware (own design, rev 2b)

All sold by Flux except M3×30 (not a stocked length yet). Details: [`docs/toolhead_own.md`](docs/toolhead_own.md).

| Joint | Hardware |
|---|---|
| Plate → MGN12H carriage | 4× M3×8 |
| Belt grabbers → plate | 4× M3×8 |
| Heatsink → plate | 2× M3×16 into inserts (X ±7) |
| Shroud → plate (tabs) | M3×8 into inserts (X ±18) |
| 4010 fan → shroud | 4× M3×16 |
| Probe mount → shroud | 2× M3×8; probe clamp 1× M3×8 radial + 1 nut |
| Duct → plate | 2× M3×30 from the Rear Inlet's rear face |
| 5015 → duct | 1× M3×20 + washer |

## 6. Fastener counts — gantry + toolhead

Z-axis and enclosure hardware is listed per part in [BUILD_KIT](BUILD_KIT.md) sections 3 and 4.

| Screw | Used | Where |
|---|---:|---|
| M3×8 | 62 | Rails 43 (every hole), X-joint bottoms 8 (+ 1–2 M3 washers each), own toolhead 11 (carriage 4, shroud tabs 4, probe mount 2, probe clamp 1) |
| M3×16 | 8 | Tension towers 2, heatsink 2, 4010 fan 4 |
| M3×20 | 15 | Stepper towers 6, 5015 1, Z brass nuts 8 |
| M3×30 | 8 | X-joint tops 6, duct to plate 2 |
| M5×8 / ×10 / ×12 / ×20 / ×50 | 6 / 3 / 5 / 2 / 4 | Tension plates + X stop blocks / Y bumpers + cable arm / X-joints + cable arm / tension towers / stepper towers |
| M3 T-nut / M5 T-nut | 43 / 20 | Rails 43; cable arm uses 2 of the 20 M5 T-nuts |
| M3 nut / M3 washer | 1 / 9–17 | Nuts: probe clamp 1. Washers: 5015 1, X-joint bottoms 8–16 (+ 8 optional on Z motors) |
