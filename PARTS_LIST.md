# Parts List — HyperCube 300 V2 → ZeroG Mercury One.1 (Rev 20.6, hex-clamp toolhead)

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
| 5 | **Toolhead (hex-clamp):** `hex_plate`, `hex_clamp`, `hex_cover`, `hex_duct` (`stl/toolhead_hex/`; no E34M1 parts) | none (auto brim) | 2h 37m | 54 g |
| 6 | Y homing bumper L/R (2), X stop block L/R (2), Z rod spacer set (`z_rod_spacers`, 12 discs; only needed for short rods) | none | ≈ 1h 09m | 21 g |
| 7 | Rear split-loom arm (1) | none | 49m | 17 g |
| 7b *(optional, instead of 7)* | **Drag chain** ([docs/drag_chain.md](docs/drag_chain.md), `stl/drag_chain/`): L start (1, arm top down), toolhead mount (1, pad top down). Chain from [Printables 220142](https://www.printables.com/model/220142) (22.5 size, download separately): 28 links, 1 female end, 1 male end | none | not sliced | ≈ 37 g for the 2 parts + ≈ 79 g chain (estimate) |
| 8 | Z bed holder v9 (2, flat 12 mm, bolts to the Flux 310 steel plate): **both on one plate**, top face down | none | ≈ 4h 40m | ≈ 150 g |
| 9 | Z bottom holder (1): **print twice** (235 mm long, straight; top face down, lip up) | none | 3h 47m ×2 | 116 g ×2 |
| 10 | Z top holder v7 (1): **print twice** (235 mm long, 12 mm thick, straight; underside down, lip up) | none | ≈ 3h 15m ×2 | ≈ 101 g ×2 |
| 11 | Frame foot (4, 65 mm tall), 20 % infill | none | 7h 06m | 192 g |
| 12 *(optional, phase 2)* | Enclosure side gusset (8), front gusset (2), 20 % infill | none | 6h 19m | 189 g |
| 13 *(optional, phase 2)* | Rear gusset (4), rear standoff (4), hinge side/door (3+3), handle (2), 20 % infill | none | 7h 43m | 214 g |
| 14 *(optional, phase 2)* | Side standoff (8), corner bracket (4), lid corner (4), magnet catch (2), PC4 grommet (1), cable grommet (1), 20 % infill | none | 3h 52m | 94 g |

All batches are sliced in OrcaSlicer 2.3.1 (Bambu X1C 0.4 profile, PETG HS, Textured PEI at 70 °C, auto brim) and go in `final_plates/300/` and `final_plates/200/`. Batches 5 and 9 were re-sliced for Rev 20.6 with the Orca command line and its stock X1C presets (0.20 mm Standard, Generic PETG HF, 4 walls, 5 top/bottom layers, 40 % gyroid). Their weights match the older plates within about 1 g, but the time estimates can differ by up to about 20 % from the GUI-sliced plates, so treat print times as estimates. Batches 6, 8 and 10 (spacers, flat bed holder v9, 12 mm top holder v7, Dec 2026) are **not re-sliced yet**: their times and weights are scaled from the CAD volumes, so re-slice before you rely on them.

**Batches 12–14 are the enclosure (about 17.9 h, 497 g). PETG does not need it, so print it later, once the printer runs.**

**Total ≈ 58.2 h and ~1.57 kg PETG-HS, 16 plates** (batches 9–10 printed twice; without the enclosure ≈ 40.4 h and ~1.08 kg). 200 mm build: ~54.5 h, ~1.47 kg, 14 plates ([PARTS_LIST_200](PARTS_LIST_200.md)). Estimates until batches 6, 8 and 10 are re-sliced.

**Z holders (bottom v6, top v7):** one bottom + one top block per side replace the 4 rod holders, motor mount and lead-screw top holder. They are a rectangle with a zigzag truss inside and 0.2 mm sacrificial print bridges; 235 mm long on the 300 build (rods 209.4 mm apart, bed holder v9), one per plate, and 197 mm on the 200 build (rods 177 mm apart), two side by side.

**Material:**
- All parts are PETG-HS. Fit the silicone sock on the Volcano block and do the BUILD_KIT 7a heat check. If the duct's outlets droop, reprint it in ASA.
- **Superseded, do not print:** no E34M1 parts are printed on the hex-clamp toolhead (`stl/toolhead/e34m1/` is kept only for legacy reference scripts; [LICENSE](stl/toolhead/e34m1/LICENSE)). Earlier toolhead STLs (`e34m1_toolhead/`, `rev3_toolhead/`, `box_toolhead/`) live in [`stl/legacy/`](stl/legacy/).

**Settings** (use these in your slicer): 0.20 mm layers, 0.40 mm line width, 4 walls, 5 top/bottom layers, 40 % infill.

**Infill by batch** (as sliced): 40 % for batches 1–10 (gantry, toolhead, Z). **20 %** (still 4 walls) for batch 11 (frame feet) and batches 12–14 (enclosure): these are mostly walls and bolt bosses, not mass.

**Batch 4 spacers:** it holds all three idler spacer sizes. Keep the set that matches your 20T idler's height: 1 dot = 8.5 mm, 2 dots = 9 mm, 3 dots = 10 mm.

### Toolhead and stop STLs (`stl/toolhead_hex/`, `stl/toolhead/`)

| File | Qty | Volume | Notes |
|---|:---:|---:|---|
| `toolhead_hex/hex_plate.stl` | 1 | 26.3 cm³ | MGN12H carrier plate (`Z=38` Ø7.4 washer-friendly bores) + belt-backing wall with 5 inserts; print on `+X` side, **0 mm²** support |
| `toolhead_hex/hex_clamp.stl` | 1 | 8.9 cm³ | Hexagonal GT2 belt clamp over the belts with 2 heatsink inserts; print on front face, **0 mm²** support |
| `toolhead_hex/hex_cover.stl` | 1 | 13.0 cm³ | Plain 40×50 3-sided box (open top/bottom): 4010 front, flush M12 probe left, 5015 + duct mount right, 5 inserts; print on fan face, **2.8 mm²** bed / **8.6 mm²** model |
| `toolhead_hex/hex_duct.stl` | 1 | 7.8 cm³ | Bambu-style U-duct bolted to cover right face, top blower collar; prints upright, **0 mm²** support |
| `toolhead/y_homing_bumper_left/right.stl` | 1 + 1 | 9.2 cm³ | Inboard side face on the bed, no supports |
| `toolhead/x_stop_block_left/right.stl` | 1 + 1 | 2.8 cm³ | Outer face on the bed, slot key up, no supports |

The `*_installed.stl` files are the same parts in assembly coordinates (viewer only; do not print). Details and checks: [docs/toolhead_hex.md](docs/toolhead_hex.md). Legacy toolhead STLs are in `stl/legacy/`.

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
| 2 | 8 mm chrome rod 1 m (cut to 4 Z rods, 375 mm; anything 368–384 fits the open top holder) | 22926 | 285 | 570 |
| 1 | TR8x8 lead screw 1.5 m (cut to 2, ≈ 350 mm; 348–360 fits) | 24562 | 375 | 375 |
| 2 | TR8x8 brass nut, **pitch 8** (not the 3duino pitch-2 nuts) | B02D67S1 | 30 | 60 |
| 2 | 608ZZ bearing | B02D60S1 | 15 | 30 |
| 2 | 5×8 mm flexible coupler | B03D33 | 50 | 100 |
| 1 | Steel Y-axis carriage plate, 310×310 bed (200 mm: SKU `26813`, 200 EGP) | 26737 | 300 | 300 |

**Fasteners**

| Qty | Item | SKU | Unit | Total | Used for |
|---:|---|---|---:|---:|---|
| 50 | M3 spring T-nut | 27186 | 5 | 250 | rails 43 (50 per pack) |
| 140 | M5 spring T-nut | B03D71 | 5 | 700 | gantry 20 (incl. X stop blocks 2, cable arm 2), Z 20, enclosure 70, drag chain start 2 (optional), spare 28 |
| 30 | M3 knurled insert 4.25 OD × 4 | 25583 | 4 | 120 | X-joints 6, front towers 2, hex toolhead 12, buy 30 for spares |
| 2 packs | M5×60 SHCS, partially threaded (cut 12× 30 mm idler pins: 10 + 2 spare) | 24956 | 28 | 56 | idler pins, option B (default); options A/C in [BOM.md](BOM.md#idler-pins-pick-one-option) |
| 1 pack | M5×50 SHCS | 24973 | 27 | 27 | stepper towers |
| 1 pack | M5×20 SHCS | 23588 | 16 | 16 | tension towers 2 |
| 3 packs | M5×12 SHCS | 24721 | 12 | 36 | X-joints 4, frame feet 8, cable arm 1, Z holders 12 (25 needed) |
| 3 packs | M5×10 SHCS | 24482 | 12 | 36 | Y bumpers 2, cable arm 1, enclosure 28, drag chain start 2 (optional) (33 needed) |
| 5 packs | M5×8 SHCS | 24164 | 12 | 60 | tension plates 4, X stop blocks 2, enclosure 42 (48 needed) |
| 6 packs | M3×8 SHCS | 25340 | 12 | 72 | rails 43, X-joints 8 (+ washers), hex toolhead 7, door catches 2, drag chain end pieces 4 (optional) (64 needed; 200 mm: 5 packs) |
| 2 packs | M3×12 SHCS | 25683 | 12 | 24 | enclosure handles 4, Z brass nuts 8, (12 needed) |
| 1 pack | M3×20 SHCS | 25151 | 14 | 14 | stepper towers 6, 5015 1 (7 needed) |
| 1 pack | M3×30 SHCS | 24966 | 18 | 18 | X-joint tops 6 |
| 15 packs | M3 hex nut | 24566 | 5 | 75 | gantry + toolhead 6, Z 16 (brass nuts 8, bed-holder pinch 4, rod pinch 4), enclosure 85, drag chain end pieces 4 (optional) (111 needed) |
| 4 packs | M3 flat washer | 25386 | 3 | 12 | toolhead, X-joint M3×8 washers 8–16, optional Z motors 8 |

**Flux total ≈ 7,440 EGP** (200 mm: **7,328 EGP**)

### Other stores

| Qty | Item | Store / SKU | Total |
|---:|---|---|---:|
| 5 m | GT2 6 mm open belt, **rubber** (not PU/steel) | 3duino.com, 45/m | 225 |
| 40 | M5 washer 5.4 × 10 × **0.9 mm** (idler shims 32 + Z carriage nuts 4 = 36 used) | Uge-One B4-8-M5 | ≈ 23 |
| 4 | LM8LUU long linear bearing | Uge-One M11-2-LM8LUU-LONG | 400 |
| 21 | M3×16 SHCS (tension towers 2, hex toolhead 9 [corners 4, heatsink 2, 4010 2, probe clamp 1], lid corners 4, Z bed-holder bearing pinch 4, drag chain mount 2 [optional]) | Ampere / LampaTronics counter | — |
| 12 | M3×10 SHCS (Z motors 8, from the top of the bottom holder, 4 mm thread engagement; Z rod pinch 4 in the top holders, 200 build: M3×8) | counter | — |
| 72 | M3×10 button head (enclosure, outside — door magnet strikes use M3×8) | counter | — |
| 3 | M3×50 SHCS (hinge pins) | counter | — |
| 4 | M4×40 FHCS countersunk + M4 thumb nut Ø22 mm max (bed screws; stock HyperCube M4×40; the springs hold the bed ~25 mm over the plate, so M4×35 is too short; 200 build: M3×40 FHCS + M3 thumb nut Ø18 mm max) | counter | — |
| 4 | M5×25 SHCS + 4× M5 fender washer (~15 mm OD, top of the steel carriage plate's slots; 200 build: M4×25 + M4 fender washer ~12 mm OD + M4 washer + M4 nut) | counter | — |
| 1 | 3 mm cork or silicone insulation mat, 310 × 310 (under the heated bed; 200 build: 214 × 214) | counter | — |
| 2 | 5–6 mm steel ball (one inside each 5×8 Z coupler to prevent spring windup) | counter / bearing shop | — |
| 2 | 10 × 3 mm neodymium magnet (enclosure door) | Ampere / Uge-One counter | — |
| 2 | Steel M5 flat washer (door catch) | counter | — |
| 4 | M5 hex nut (Z steel carriage plate 4) | counter | — |
| 14 | 2020 L corner bracket (frame joints: 8 bottom, 4 top uprights, 2 top-front X/Y) | counter / Flux | — |
| 28 + 2 | M5×8 SHCS (2 per bracket) + M5×30 SHCS (2 top-rear tapped-end joints); 28 M5 T-nuts are in addition to the 140 above | counter / Flux | — |
| 2 kg | PETG-HS | any | — |

**Grand total ≈ 8,088 EGP** (200 mm: **7,976 EGP**) + acrylic + counter items + filament.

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
| M12 inductive probe | `x_offset: -27.0`, `y_offset: -1.0` (remove hex jam nuts before clamping) |
| 4010 fan (heatsink), 5015 blower (part cooling) | |
| **CR-10S dual-gear Bowden extruder** (with its NEMA17 motor, 1.75 mm) | Mounted outside the enclosure at the back (BUILD_KIT enclosure step 5), on any bracket you like: there is no printed mount in this repo. Klipper `[extruder]` is already set up for it (`rotation_distance 22.96`, `max_extrude_only_distance 100`, `pressure_advance 0.65`, motor `run_current 0.65`): re-calibrate E-steps and PA |
| **PTFE tube**, 4 mm OD / 2 mm ID, ≈ 450 mm (the `BOWDEN=450` default in `klipper/macros.cfg`) + the extruder's own PC4 fitting | The toolhead end pushes into the CR-10 heatsink's own push-fit coupler through the open cover top; the tube passes the rear panel through the 12 mm PC4 grommet. Measure extruder outlet → grommet → cap with a slack loop and set `BOWDEN=` to that length (same length for the 200 mm build ± 50 mm) |
| Mainboard (TMC2209/2226 in UART with DIAG wired for sensorless X/Y), PSU | |
| Bed 310 × 310 + springs | check the 240 mm hole spacing; uses 4× M4×40 FHCS (stock HyperCube M4×40) + M4 thumb nut Ø ≤ 22 mm directly under the steel carriage plate |
| HyperCube 2020 frame | Rev 20.6, all from the original kit (5 cuts). Top (Y through the corners): 2× 440 Y + **2× 440 cut to 420** X between. Bottom (between the full-height uprights): **2× 500 cut to 420** X + 2× 400 Y. 4× 400 uprights run from the floor to the top Y members. **1× 500 cut to 420 → X beam**; 1× 500 spare. Frame 460 × 440 × 420. No extra 2020 needed (the bed rides on the Flux steel Y-axis carriage plate). |

Not reused: the old belts (2× 1,778 mm is too short for the 1,783 mm path + clamp ends).

## 5. Toolhead hardware (hex-clamp)

Details: [`docs/toolhead_hex.md`](docs/toolhead_hex.md). **12 M3 heat-set inserts** (`hex_plate` 5, `hex_clamp` 2, `hex_cover` 5).

| Joint | Hardware |
|---|---|
| Plate → MGN12H carriage | 4× M3×8 (raised `Z=38.0` Ø7.4 counterbores, fits M3 washers) |
| Hex clamp center → plate | 1× M3×8 into center insert (recessed behind heatsink) |
| Cover flanges + hex clamp → plate corners | 4× M3×16 into plate corner inserts |
| Heatsink → hex clamp | 2× M3×16 into clamp inserts |
| 4010 fan → cover front | 2× M3×16, diagonal corners into cover inserts |
| 5015 → cover right face | 1× M3×20 through upper-rear ear into cover insert |
| Duct → cover right face | 2× M3×8 into cover lower-front inserts |
| M12 probe clamp | 1× M3×16 + 1 M3 nut across pinch lugs (bare M12 barrel, no jam nuts) |
| Drag chain (optional) | toolhead mount: the two **rear** carriage screws become **M3×16** through the mount (same 3.0 mm thread); L start: 2× M5×10 + 2 M5 T-nuts in the rear slot of the rear top X 2020; each chain end piece: 2× M3×8 + 2 M3 nuts |

## 6. Fastener counts — gantry + toolhead

Z-axis and enclosure hardware is listed per part in [BUILD_KIT](BUILD_KIT.md) sections 3 and 4.

| Screw | Used | Where |
|---|---:|---|
| M3×8 | 58 | Rails 43 (every hole), X-joint bottoms 8 (+ 1–2 M3 washers each), hex toolhead 7 (carriage 4, clamp center 1, duct 2) |
| M3×16 | 11 | Tension towers 2, hex toolhead 9 (cover/clamp corners 4, heatsink 2, 4010 fan 2, probe clamp 1) |
| M3×20 | 7 | Stepper towers 6, 5015 1 |
| M3×30 | 6 | X-joint tops 6 |
| M5×8 / ×10 / ×12 / ×20 / ×50 | 6 / 3 / 5 / 2 / 4 | Tension plates + X stop blocks / Y bumpers + cable arm / X-joints + cable arm / tension towers / stepper towers |
| M3 T-nut / M5 T-nut | 43 / 20 | Rails 43; cable arm uses 2 of the 20 M5 T-nuts |
| M3 nut / M3 washer | 1 / 8–24 | Nuts: probe clamp 1. Washers: X-joint bottoms 8–16 (+ 8 optional on Z motors, + 4 optional on carriage) |
