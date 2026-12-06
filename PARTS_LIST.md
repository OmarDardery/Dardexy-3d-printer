# Parts List — HyperCube 300 V2 → ZeroG Mercury One.1 (Toolhead Rev 19: E34M1)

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
| 5 | Toolhead: E34M1 Front (basic), Top (no endstop), Rear Inlet (single 5015), Dual Horns, belt grabber (2); own **hotend mount**, **probe mount**, **Bowden cap** (1 each) | none | 4h 52m | 88 g |
| 6 | Y homing bumper L/R (2), X stop block L/R (2) | none, brim | 59m | 21 g |
| 7 | Rear split-loom arm (1), nozzle brush base (1) + holder (1) | none | 2h 10m | 50 g |
| 8 | Z bed holder (1) — **print twice** | none, brim | 4h 05m ×2 | 99 g ×2 |
| 9 | Z rod holder (4), Z motor mount (2) | none | 6h 24m | 160 g |
| 10 | Z rod holder (4), lead-screw top holder (2) | none | 5h 13m | 123 g |
| 11 | Frame foot (4), Z bed arm (4) | none | 5h 25m | 135 g |
| 12 | Enclosure side gusset (8), front gusset (2) | none | 9h 08m | 241 g |
| 13 | Rear gusset (4), rear standoff (4), hinge side/door (3+3), handle (2) | none, brim | 10h 21m | 258 g |
| 14 | Side standoff (8), corner bracket (4), lid corner (4), magnet catch (2), PC4 grommet (1), cable grommet (1) | none | 4h 42m | 108 g |

**Total ≈ 67.2 h and ≈ 1.59 kg PETG-HS** (batch 8 counted twice), so buy **2 kg PETG-HS**.

**Material:**
- All parts are PETG-HS. The E34M1 Dual Horns sit 4.2 mm from the heater block and PETG softens at about 80 °C: fit the silicone sock and do the BUILD_KIT 7a heat check. If the horns droop, reprint them in ASA.
- **E34M1 parts** (batch 5) are the author's published STLs, unchanged, in their print orientation (`stl/toolhead/e34m1/print/`). E34M1 is © 2023 Jonathan Harper, CC BY-NC-SA 4.0 ([LICENSE](stl/toolhead/e34m1/LICENSE), [source](https://github.com/jon-harper/E34M1)); our 3 mounts are shared under the same licence.

**Settings** (already in the sliced files): 0.20 mm layers, 0.40 mm line width, 4 walls, 5 top/bottom layers, 40 % infill.

**Batch 4 spacers:** it holds all three idler spacer sizes. Keep the set that matches your 20T idler's height: 1 dot = 8.5 mm, 2 dots = 9 mm, 3 dots = 10 mm.

### Own toolhead and stop STLs (`stl/toolhead/`)

| File | Qty | Volume | Print orientation | Supports (`cad/printcheck.py`) |
|---|:---:|---:|---|---|
| `toolhead_hotend_mount.stl` | 1 | 20.0 cm³ | Upright, bottom on the bed | None (3.5 mm bridge over the 4010 exhaust) |
| `toolhead_probe_mount.stl` | 1 | 4.1 cm³ | As installed, flat bottom on the bed | None |
| `toolhead_bowden_cap.stl` | 1 | 4.8 cm³ | Plate on the bed | None |
| `y_homing_bumper_left/right.stl` | 1 + 1 | 9.2 cm³ | Inboard side face on the bed | None |
| `x_stop_block_left/right.stl` | 1 + 1 | 2.8 cm³ | Outer face on the bed, slot key up | None |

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
| 124 | M5 spring T-nut | B03D71 | 5 | 620 | gantry 22 (incl. X stop blocks 2), Z 32, enclosure 70 |
| 12 | M3 knurled insert 4.25 OD × 4 | 25583 | 4 | 48 | X-joints 6, front towers 2, spare 4 |
| 2 packs | M5×60 SHCS (cut 12× 30 mm idler pins) | 24956 | 28 | 56 | idler pins |
| 1 pack | M5×50 SHCS | 24973 | 27 | 27 | stepper towers |
| 2 packs | M5×20 SHCS | 23588 | 16 | 32 | tension towers, Z bed arms |
| 2 packs | M5×12 SHCS | 24721 | 12 | 24 | X-joints, frame feet |
| 11 packs | M5×10 SHCS | 24482 | 12 | 132 | Y bumpers, Z holders, enclosure |
| 1 pack | M5×8 SHCS | 24164 | 12 | 12 | tension plates (button head ×2 for the X stop blocks: see Other stores) |
| 7 packs | M3×8 SHCS | 25340 | 12 | 84 | rails, X-joints, toolhead |
| 3 packs | M3×12 SHCS | 25683 | 12 | 36 | brush, probe pinch, Z motors, enclosure handles |
| 4 packs | M3×20 SHCS | 25151 | 14 | 56 | stepper towers, 5015, Z pinch/bearing |
| 1 pack | M3×30 SHCS | 24966 | 18 | 18 | X-joint tops |
| 15 packs | M3 hex nut | 24566 | 5 | 75 | gantry + toolhead 5, Z 32, enclosure 85 |
| 2 packs | M3 flat washer | 25386 | 3 | 6 | |
| 1 | Mini wire brush set (brass one → nozzle brush) | 26721 | 35 | 35 | |

**Flux total ≈ 7,250 EGP**

### Other stores

| Qty | Item | Store / SKU | Total |
|---:|---|---|---:|
| 5 m | GT2 6 mm open belt, **rubber** (not PU/steel) | 3duino.com, 45/m | 225 |
| 40 | M5 washer 5.4 × 10 × **0.9 mm** (idler shims) | Uge-One B4-8-M5 | ≈ 23 |
| 4 | LM8LUU long linear bearing | Uge-One M11-2-LM8LUU-LONG | 400 |
| 2 packs | M3×16 SHCS (18 needed: tension towers 2, brush holder 2, heatsink 2, Z brass nuts 8, lid corners 4) | Ampere / LampaTronics counter | — |
| 30 | **Voron-style M3 heat-set insert, 5 OD × 4 mm** (E34M1 Front 14, hotend mount 10, spare 6). Flux's 25583 (4.25 OD) is too small for the 4.7 mm holes. Not stocked at Flux, Makers or Lampatronics (Dec 2026); Amazon.eg 40-pc pack B09GL68ST1 was unavailable. Order ruthex / CNC Kitchen M3x5x4 (100 pcs) from AliExpress | online | — |
| 9 | M3×6 SHCS (hotend-mount sides 4, belt grabbers 4, horns 1). Not at Flux. Uge-One lists M3×6 304 button head (fine here) | Uge-One / counter | — |
| 4 | **M3×14** (4010 fan). No SHCS at Flux; Flux's M3×14 Phillips pan head (pack of 10) works | Flux / counter | — |
| 4 | **M3×45 SHCS** (E34M1 core). Not at Flux (max M3×40, too short) | counter | — |
| 2 | **M5×8 button head** (X stop blocks). Not at Flux; fallback: Flux M5×8 SHCS 24164 (already bought for the tension plates), 2 mm proud, 2.2 mm to the belts | counter | — |
| 1 | PC4-M10 (PC4-01) push-fit coupler (Bowden cap). Not at Flux (only collets/clips); Makers Electronics PC4-01 ≈ 15 EGP, Amazon.eg BIQU 10-pack B01IB81IHG; or reuse a spare from the old extruder | Makers / Amazon.eg | ≈ 15 |
| ≈ 15 | *M3 lock washers* (optional, E34M1 guide) | counter | — |
| 74 | M3×10 button head (enclosure, outside) | counter | — |
| 3 | M3×50 SHCS (hinge pins) | counter | — |
| 8 | M5 hex nut (Z arms) | counter / Flux | — |
| 2 | 10 × 3 mm neodymium magnet (enclosure door) | Ampere / Uge-One counter | — |
| 2 | Steel M5 flat washer (door catch) | counter | — |
| 2 kg | PETG-HS | any | — |

**Grand total ≈ 7,900 EGP** + acrylic + counter items + filament.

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
| M12 inductive probe | `x_offset: -35.0`, `y_offset: -14.86` |
| 4010 fan (heatsink), 5015 blower (part cooling) | |
| Mainboard (TMC2209/2226 in UART with DIAG wired for sensorless X/Y), PSU | |
| Bed 310 × 310 + 4× M4 screws, springs, knobs | check the 240 mm hole spacing |
| HyperCube 2020 frame | 440 × 400 internal |

Not reused: the old belts (2× 1,778 mm is too short).

## 5. Toolhead hardware (Rev 19)

E34M1's own joints follow its assembly guide; the sim checks all of them plus ours.

| Joint | Hardware |
|---|---|
| E34M1 Top → MGN12H | 4× M3×8 |
| E34M1 core (Front ↔ Top ↔ Rear Inlet) | 4× M3×45 |
| Belt grabbers → Front | 4× M3×6 |
| Dual Horns → Rear Inlet | 1× M3×6 |
| 5015 → Rear Inlet | 1× M3×20 + washer |
| Heatsink → hotend mount | 2× **M3×16** through the heatsink top block into 2 inserts in the seat (X ±7) |
| Hotend mount → Front (from the sides) | 4× **M3×6** through the Front's walls into 4 inserts in the mount |
| 4010 fan → hotend mount | 4× **M3×14** into 4 inserts in the mount face |
| Probe mount → Front (ABL holes) | 2× M3×8 into the Front's inserts |
| M12 probe pinch | 1× M3×12 + 1 nut |
| Bowden cap → Front deck | 4× M3×8 into the deck inserts; PC4-M10 coupler threads into the boss |
| X stop block → X beam (each) | 1× **M5×8** button head + T-nut |
| Belts | Per E34M1 (belt grabbers), ≈ 1.84 m per loop |

## 6. Fastener counts — gantry + toolhead

Z-axis and enclosure hardware is listed per part in [BUILD_KIT](BUILD_KIT.md) sections 3 and 4.

| Screw | Used | Where |
|---|---:|---|
| M3×6 | 9 | Hotend-mount sides 4, belt grabbers 4, horns 1 |
| M3×8 | 66 | Rails 44 (every hole), X-joint bottoms 8, cable arm 2, toolhead 10 (Top 4, probe plate 2, Bowden cap 4), brush base 2 |
| M3×12 | 3 | Brush clamp 2, probe pinch 1 |
| M3×14 | 4 | 4010 fan |
| M3×16 | 6 | Tension towers 2, brush holder 2, heatsink 2 |
| M3×20 | 7 | Stepper towers 6, 5015 1 |
| M3×45 | 4 | E34M1 core |
| M3×30 | 6 | X-joint tops |
| M5×8 / ×10 / ×12 / ×20 / ×50 | 4 + 2 button / 2 / 4 / 2 / 4 | Tension plates + X stop blocks / Y bumpers / X-joints / tension towers / stepper towers |
| M3 T-nut / M5 T-nut | 48 / 18 | |
| M3 nut / M3 washer | 5 / 13 | Toolhead: probe pinch 1, 5015 washer 1; brush 4 |
