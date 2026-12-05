# Parts List — HyperCube 300 V2 → ZeroG Mercury One.1 (Toolhead Rev 11.1)

The single list of everything to print and buy: gantry, toolhead, Z axis and enclosure. Prices are in EGP (Cairo, Dec 2026). Assembly: [BUILD_KIT.md](BUILD_KIT.md).

## 1. Print (Bambu X1C, PETG-HS, Textured PEI)

**How to print:**
- Open each `.gcode.3mf` from [`dist/hypercube_300v2_x1c_petg_hs_sliced.zip`](dist/hypercube_300v2_x1c_petg_hs_sliced.zip) (or [`sliced/x1c_petg_hs/`](sliced/x1c_petg_hs/)) in Bambu Studio or Handy.
- Map the filament slot to your PETG-HS spool and send it.
- Print the batches in order: each one holds the parts for the next build stage.

All plates are checked: gcode checksums, every part matches the repo STLs, and everything is inside the bed.

| Batch | Parts (qty) | Supports | Time | Filament |
|---|---|---|---|---|
| 1 | Rail alignment tool (2), left/right pulley tool (1+1), front tower tool (1) | none | 39m | 12 g |
| 2 | Stepper mount bottom L/R + top L/R (4) | none | 3h 58m | 83 g |
| 3 | Front tower L/R, Flux-insert version (2), front tension plate (2) | none, brim | 2h 06m | 50 g |
| 4 | X-joint bottom L/R, Flux-insert version (2), X-joint top L/R (2), idler spacers 8/9/10 mm (3 sets), flange spacer pair (1) | none, brim | 3h 04m | 59 g |
| 5 | Toolhead: **top mount** (carriage block + core), **heatsink mount**, **heatsink fan mount**, **probe mount**, **blower mount**, **part-cooling duct** (1 each) | tree (build plate only) | 5h 49m | 111 g |
| 6 | Y homing bumper L/R (2) | none, brim | 31m | 8 g |
| 7 | Rear split-loom arm (1), nozzle brush base (1) + holder (1) | none | 2h 10m | 50 g |
| 8 | Z bed holder (1) — **print twice** | none, brim | 4h 05m ×2 | 99 g ×2 |
| 9 | Z rod holder (4), Z motor mount (2) | none | 6h 24m | 160 g |
| 10 | Z rod holder (4), lead-screw top holder (2) | none | 5h 13m | 123 g |
| 11 | Frame foot (4), Z bed arm (4) | none | 5h 02m | 125 g |
| 12 | Enclosure side gusset (8), front gusset (2) | none | 9h 08m | 241 g |
| 13 | Rear gusset (4), rear standoff (4), hinge side/door (3+3), handle (2) | none, brim | 10h 21m | 258 g |
| 14 | Side standoff (8), corner bracket (4), lid corner (4), magnet catch (2), PC4 grommet (1), cable grommet (1) | none | 4h 42m | 108 g |

**Total ≈ 67.3 h and ≈ 1.59 kg** (batch 8 counted twice), so buy **2 kg PETG-HS**.

**Material:**
- Print the **heatsink fan mount, part-cooling duct and blower mount in ASA or ABS** (PETG softens at about 80 °C). The duct is 3.1 mm from the heater block and the blower mount about 5 mm.
- Everything else is fine in PETG-HS.

**Settings** (already in the sliced files): 0.20 mm layers, 0.40 mm line width, 4 walls, 5 top/bottom layers, 40 % infill.

**Batch 4 spacers:** it holds all three idler spacer sizes. Keep the set that matches your 20T idler's height: 1 dot = 8.5 mm, 2 dots = 9 mm, 3 dots = 10 mm.

### Custom toolhead STLs (`stl/toolhead/`)

| File | Qty | Volume | Print orientation | Supports (`cad/printcheck.py`) |
|---|:---:|---:|---|---|
| `top_mount_carriage_block.stl` | 1 | 25.1 cm³ | Upside-down (saddle and bumpers on the bed) | Tree, 1.9 cm² under the leg |
| `top_mount_core.stl` | 1 | 18.2 cm³ | Upside-down (top plate on the bed) | Tree, 0.1 cm² |
| `heatsink_mount.stl` | 1 | 5.1 cm³ | Top face on the bed | None |
| `probe_mount.stl` | 1 | 4.6 cm³ | Top face on the bed | Tree, 2.2 cm² under the M12 ring |
| `heatsink_fan_mount.stl` | 1 | 6.9 cm³ | 4010 face on the bed | Tree, 12 mm² |
| `part_cooling_duct.stl` | 1 | 6.6 cm³ | Upside-down (inlet face on the bed) | Tree, about 4.5 cm², all outside |
| `blower_mount.stl` | 1 | 30.6 cm³ | As installed (shelf frame on the bed; board upright stands vertical, 93.5 mm tall) | Tree, 4.4 cm² under the carriage flange |
| `y_homing_bumper_left/right.stl` | 1 + 1 | 3.7 cm³ | Inboard side face on the bed | None |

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
| 3 | MGN12 rail 500 mm (cut 1× 400 + 2× 350) | 26319 | 650 | 1,950 |
| 3 | MGN12**H** bearing block | B02D14 | 550 | 1,650 |
| 1 | 2020 V-slot 1 m, black (cut 1× 440 mm X beam) | 24162 | 275 | 275 |
| 22 | F695ZZ flanged bearing 5×13×4 (20 + 2 spare) | B02D36 | 30 | 660 |
| 2 | 20T GT2 idler, 6 mm, 5 mm bore (confirm 20 teeth) | B01D32S1 | 35 | 70 |
| 2 | 8 mm chrome rod 1 m (cut to 4 Z rods) | 22926 | 285 | 570 |
| 1 | TR8x8 lead screw 1.5 m (cut to 2) | 24562 | 375 | 375 |
| 2 | TR8x8 brass nut, **pitch 8** (not the 3duino pitch-2 nuts) | B02D67S1 | 30 | 60 |
| 2 | 608ZZ bearing | B02D60S1 | 15 | 30 |
| 2 | 5×8 mm flexible coupler | B03D33 | 50 | 100 |

**Fasteners**

| Qty | Item | SKU | Unit | Total | Used for |
|---:|---|---|---:|---:|---|
| 50 | M3 spring T-nut | 27186 | 5 | 250 | rails, cable arm, brush (48) |
| 122 | M5 spring T-nut | B03D71 | 5 | 610 | gantry 20, Z 32, enclosure 70 |
| 30 | M3 knurled insert 4.25 OD × 4 | 25583 | 4 | 120 | X-joints 6, front towers 2, toolhead 15, board pattern 4, spare 3 |
| 6 | **M4 knurled insert 6 OD × 8** | 25584 | 5 | 30 | carriage block 4, spare 2 |
| 2 packs | M5×60 SHCS (cut 12× 30 mm idler pins) | 24956 | 28 | 56 | idler pins |
| 1 pack | M5×50 SHCS | 24973 | 27 | 27 | stepper towers |
| 2 packs | M5×20 SHCS | 23588 | 16 | 32 | tension towers, Z bed arms |
| 2 packs | M5×12 SHCS | 24721 | 12 | 24 | X-joints, frame feet |
| 11 packs | M5×10 SHCS | 24482 | 12 | 132 | Y bumpers, Z holders, enclosure |
| 1 pack | M5×8 SHCS | 24164 | 12 | 12 | tension plates |
| 7 packs | M3×8 SHCS | 25340 | 12 | 84 | rails, X-joints, carriage, module tops, fan mount |
| 1 pack | M3×10 SHCS (price ≈, check stock) | — | 12 | 12 | toolhead: blower mount, heatsink/probe mount → spine, duct, probe pinch |
| 3 packs | M3×12 SHCS | 25683 | 12 | 36 | brush, Z motors, enclosure handles |
| 1 pack | **M4×12 SHCS** (hex socket head) | — | 12 | 12 | core → carriage block |
| 4 packs | M3×20 SHCS | 25151 | 14 | 56 | stepper towers, 5015 → blower mount, Z pinch/bearing |
| 1 pack | M3×25 SHCS | 24965 | 16 | 16 | heatsink + fan mount |
| 1 pack | M3×30 SHCS | 24966 | 18 | 18 | X-joint tops |
| 15 packs | M3 hex nut | 24566 | 5 | 75 | gantry + toolhead 9, Z 32, enclosure 85 |
| 2 packs | M3 flat washer | 25386 | 3 | 6 | |
| 1 | Mini wire brush set (brass one → nozzle brush) | 26721 | 35 | 35 | |

**Flux total ≈ 7,382 EGP**

### Other stores

| Qty | Item | Store / SKU | Total |
|---:|---|---|---:|
| 5 m | GT2 6 mm open belt, **rubber** (not PU/steel) | 3duino.com, 45/m | 225 |
| 40 | M5 washer 5.4 × 10 × **0.9 mm** (idler shims) | Uge-One B4-8-M5 | ≈ 23 |
| 4 | LM8LUU long linear bearing | Uge-One M11-2-LM8LUU-LONG | 400 |
| 2 packs | M3×16 SHCS (20 needed: tension towers 2, 4010 fan 4, brush holder 2, Z brass nuts 8, lid corners 4) | Ampere / LampaTronics counter | — |
| 74 | M3×10 button head (enclosure, outside) | counter | — |
| 3 | M3×50 SHCS (hinge pins) | counter | — |
| 8 | M5 hex nut (Z arms) | counter / Flux | — |
| 2 | 10 × 3 mm neodymium magnet | Ampere / Uge-One counter | — |
| 2 | Steel M5 flat washer (door catch) | counter | — |
| 2 kg + ~60 g | PETG-HS + ASA/ABS (fan mount, duct, blower mount) | any | — |

**Grand total ≈ 8,032 EGP** + acrylic + counter items + filament.

### Check at the counter
- **M5×60:** needs **≥ 30 mm of smooth, unthreaded shank**.
  - Reject fully threaded bolts.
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
| M12 inductive probe | `x_offset: -28.0`, `y_offset: 0.0` |
| 4010 fan (heatsink), 5015 blower (part cooling) | |
| Mainboard (TMC2209/2226 in UART with DIAG wired for sensorless X/Y), PSU | |
| Bed 310 × 310 + 4× M4 screws, springs, knobs | check the 240 mm hole spacing |
| HyperCube 2020 frame | 440 × 400 internal |

Not reused: the old belts (2× 1,778 mm is too short).

## 5. Toolhead hardware (Rev 12)

| Joint | Hardware |
|---|---|
| Top mount + blower mount → MGN12H | 4× M3×8 (the rear 2 also clamp the blower mount's flange) |
| Blower mount → carriage-block leg | 2× M3×10 up into 2 inserts in the carriage block |
| Core → carriage block (clamps both belts) | 4× M4×12 into 4× M4 inserts in the carriage block |
| Heatsink mount → core | 2× M3×10 into spine inserts + 2× M3×8 down through the top plate into its inserts; the key tab locates it |
| Probe mount → core | 1× M3×10 into a spine insert (head counterbored) + 1× M3×8 from the top into its insert |
| Heatsink + fan mount → heatsink mount | 2× M3×25 into 2× M3 inserts in the heatsink mount |
| Fan mount → top plate | 2× M3×8 down through the top plate into 2 inserts in the fan mount's towers (X 0 and +13.5, Y −51.5) |
| 4010 fan → fan mount | 4× M3×16 + 4 nuts |
| 5015 → blower mount (from below) | 2× M3×20 into 2 inserts; ear 2's screw also holds the duct's tab |
| Duct → blower-mount arm | 1× M3×10 down into an insert in the duct's boss |
| Toolhead board → blower mount upright | 4 M3 inserts on a NEMA17 31 mm pattern (optional) |
| M12 probe pinch | 1× M3×10 + 1 nut |
| Belts | 2 ends per side, cut flush at X ±10 (6 teeth engaged), ≈ 1.84 m per loop |

## 6. Fastener counts — gantry + toolhead

Z-axis and enclosure hardware is listed per part in [BUILD_KIT](BUILD_KIT.md) sections 3 and 4.

| Screw | Used | Where |
|---|---:|---|
| M3×8 | 65 | Rails 44 (every hole), X-joint bottoms 8, cable arm 2, carriage block + blower mount → carriage 4, module tops 3, fan mount → top plate 2, brush base 2 |
| M3×10 | 7 | Blower mount → carriage block 2, heatsink mount → spine 2, probe mount → spine 1, duct boss 1, probe pinch 1 |
| M3×12 | 2 | Brush clamp |
| M4×12 | 4 | Core → carriage block (into M4 inserts) |
| M3×16 | 8 | Tension towers 2, 4010 fan 4, brush holder 2 |
| M3×20 | 8 | Stepper towers 6, 5015 blower → blower mount 2 |
| M3×25 | 2 | Heatsink + fan mount |
| M3×30 | 6 | X-joint tops |
| M5×8 / ×10 / ×12 / ×20 / ×50 | 4 / 2 / 4 / 2 / 4 | Tension plates / Y bumpers / X-joints / tension towers / stepper towers |
| M3 T-nut / M5 T-nut | 48 / 16 | |
| M3 nut / M3 washer | 9 / 12 | Toolhead: fan mount 4, probe pinch 1; brush 4 |
