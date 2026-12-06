# Parts List — HyperCube 300 V2 → ZeroG Mercury One.1 (Toolhead Rev 17)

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
| 5 | Toolhead: **carriage block**, **body** (with the U duct), **front cover** (1 each) | tree on the model, blocked inside the duct | 4h 51m | 106 g |
| 6 | Y homing bumper L/R (2) | none, brim | 31m | 8 g |
| 7 | Rear split-loom arm (1), nozzle brush base (1) + holder (1) | none | 2h 10m | 50 g |
| 8 | Z bed holder (1) — **print twice** | none, brim | 4h 05m ×2 | 99 g ×2 |
| 9 | Z rod holder (4), Z motor mount (2) | none | 6h 24m | 160 g |
| 10 | Z rod holder (4), lead-screw top holder (2) | none | 5h 13m | 123 g |
| 11 | Frame foot (4), Z bed arm (4) | none | 5h 02m | 125 g |
| 12 | Enclosure side gusset (8), front gusset (2) | none | 9h 08m | 241 g |
| 13 | Rear gusset (4), rear standoff (4), hinge side/door (3+3), handle (2) | none, brim | 10h 21m | 258 g |
| 14 | Side standoff (8), corner bracket (4), lid corner (4), magnet catch (2), PC4 grommet (1), cable grommet (1) | none | 4h 42m | 108 g |

**Total ≈ 66.3 h and ≈ 1.58 kg PETG-HS** (batch 8 counted twice), so buy **2 kg PETG-HS**.

**Material:**
- All parts are PETG-HS. The body's duct sits 2.75 mm from the heater block and PETG softens at about 80 °C: fit the silicone sock and do the BUILD_KIT 7a sag check. If the duct softens, reprint the body in ASA.
- **Batch 5 supports:** the body prints upside down with Tree Slim supports on its outside. A support blocker fills the sealed duct, so nothing is left inside the air path; don't re-slice the body from the bare STL without one (`stl/toolhead/slicer/toolhead_body_duct_support_blocker.stl`, added as a *support blocker* part).

**Settings** (already in the sliced files): 0.20 mm layers, 0.40 mm line width, 4 walls, 5 top/bottom layers, 40 % infill.

**Batch 4 spacers:** it holds all three idler spacer sizes. Keep the set that matches your 20T idler's height: 1 dot = 8.5 mm, 2 dots = 9 mm, 3 dots = 10 mm.

### Custom toolhead STLs (`stl/toolhead/`)

| File | Qty | Volume | Print orientation | Supports (`cad/printcheck.py`) |
|---|:---:|---:|---|---|
| `toolhead_carriage_block.stl` | 1 | 27.7 cm³ | Upside-down (saddle and bumpers on the bed) | None |
| `toolhead_body.stl` | 1 | 42.9 cm³ | Upside-down (top plate on the bed), 80 mm tall | Tree on the model (outside of the duct and bosses); blocker inside the duct |
| `toolhead_cover.stl` | 1 | 22.2 cm³ | Front face on the bed (R5 edges are chamfered to 45° where they meet it) | Tree on the model, 296 mm² (inside the funnel) |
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
| 20 | M3 knurled insert 4.25 OD × 4 | 25583 | 4 | 80 | X-joints 6, front towers 2, toolhead 4, spare 8 |
| 6 | **M4 knurled insert 6 OD × 8** | 25584 | 5 | 30 | carriage block 4, spare 2 |
| 2 packs | M5×60 SHCS (cut 12× 30 mm idler pins) | 24956 | 28 | 56 | idler pins |
| 1 pack | M5×50 SHCS | 24973 | 27 | 27 | stepper towers |
| 2 packs | M5×20 SHCS | 23588 | 16 | 32 | tension towers, Z bed arms |
| 2 packs | M5×12 SHCS | 24721 | 12 | 24 | X-joints, frame feet |
| 11 packs | M5×10 SHCS | 24482 | 12 | 132 | Y bumpers, Z holders, enclosure |
| 1 pack | M5×8 SHCS | 24164 | 12 | 12 | tension plates |
| 7 packs | M3×8 SHCS | 25340 | 12 | 84 | rails, X-joints, carriage |
| 1 pack | M3×10 SHCS (price ≈, check stock) | — | 12 | 12 | probe pinch |
| 3 packs | M3×12 SHCS | 25683 | 12 | 36 | brush, Z motors, enclosure handles |
| 1 pack | **M4×12 SHCS** (hex socket head) | — | 12 | 12 | body → carriage block (belt clamp) |
| 4 packs | M3×20 SHCS | 25151 | 14 | 56 | stepper towers, Z pinch/bearing |
| 1 pack | M3×30 SHCS | 24966 | 18 | 18 | X-joint tops |
| 15 packs | M3 hex nut | 24566 | 5 | 75 | gantry + toolhead 9, Z 32, enclosure 85 |
| 2 packs | M3 flat washer | 25386 | 3 | 6 | |
| 1 | Mini wire brush set (brass one → nozzle brush) | 26721 | 35 | 35 | |

**Flux total ≈ 7,326 EGP**

### Other stores

| Qty | Item | Store / SKU | Total |
|---:|---|---|---:|
| 5 m | GT2 6 mm open belt, **rubber** (not PU/steel) | 3duino.com, 45/m | 225 |
| 40 | M5 washer 5.4 × 10 × **0.9 mm** (idler shims) | Uge-One B4-8-M5 | ≈ 23 |
| 4 | LM8LUU long linear bearing | Uge-One M11-2-LM8LUU-LONG | 400 |
| 2 packs | M3×16 SHCS (18 needed: tension towers 2, brush holder 2, heatsink 2, Z brass nuts 8, lid corners 4) | Ampere / LampaTronics counter | — |
| 6 | **M3×18 SHCS** (5015 ears 2, 4010 fan 4); not M3×16/M3×20, see BUILD_KIT step 6 | Ampere / LampaTronics counter | — |
| 74 | M3×10 button head (enclosure, outside) | counter | — |
| 3 | M3×50 SHCS (hinge pins) | counter | — |
| 8 | M5 hex nut (Z arms) | counter / Flux | — |
| 2 | 10 × 3 mm neodymium magnet (enclosure door) | Ampere / Uge-One counter | — |
| 4 | **6 × 3 mm neodymium disc magnet** (toolhead cover, 2 pairs) | Ampere / Uge-One counter | — |
| 2 | Steel M5 flat washer (door catch) | counter | — |
| 2 kg | PETG-HS | any | — |

**Grand total ≈ 7,976 EGP** + acrylic + counter items + filament.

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
| M12 inductive probe | `x_offset: 30.0`, `y_offset: 0.0` |
| 4010 fan (heatsink), 5015 blower (part cooling) | |
| Mainboard (TMC2209/2226 in UART with DIAG wired for sensorless X/Y), PSU | |
| Bed 310 × 310 + 4× M4 screws, springs, knobs | check the 240 mm hole spacing |
| HyperCube 2020 frame | 440 × 400 internal |

Not reused: the old belts (2× 1,778 mm is too short).

## 5. Toolhead hardware (Rev 17)

| Joint | Hardware |
|---|---|
| Carriage block → MGN12H | 4× M3×8 |
| Body → carriage block (clamps both belts) | 4× M4×12 through the body's channels into 4× M4 inserts in the carriage block |
| Heatsink → body | 2× **M3×16** through the heatsink top block into 2× M3 inserts in the body's seat (X ±7) |
| 5015 → body (from the intake side) | 2× **M3×18** into 2 inserts in the ear bosses |
| M12 probe pinch | 1× M3×10 + 1 nut |
| 4010 fan → cover | 4× **M3×18** from the front + 4 captive nuts |
| Cover → body | 2 magnet pairs (4× 6×3 mm discs, glued; check polarity), no screws |
| Belts | 2 ends per side, cut flush at X ±10 (6 teeth engaged), ≈ 1.84 m per loop |

## 6. Fastener counts — gantry + toolhead

Z-axis and enclosure hardware is listed per part in [BUILD_KIT](BUILD_KIT.md) sections 3 and 4.

| Screw | Used | Where |
|---|---:|---|
| M3×8 | 60 | Rails 44 (every hole), X-joint bottoms 8, cable arm 2, carriage block → carriage 4, brush base 2 |
| M3×10 | 1 | Probe pinch |
| M3×12 | 2 | Brush clamp |
| M4×12 | 4 | Body → carriage block (into M4 inserts) |
| M3×16 | 6 | Tension towers 2, brush holder 2, heatsink 2 |
| M3×18 | 6 | 4010 fan → cover 4, 5015 → body 2 |
| M3×20 | 6 | Stepper towers 6 |
| M3×30 | 6 | X-joint tops |
| M5×8 / ×10 / ×12 / ×20 / ×50 | 4 / 2 / 4 / 2 / 4 | Tension plates / Y bumpers / X-joints / tension towers / stepper towers |
| M3 T-nut / M5 T-nut | 48 / 16 | |
| M3 nut / M3 washer | 9 / 12 | Toolhead: cover (4010) 4, probe pinch 1; brush 4 |
