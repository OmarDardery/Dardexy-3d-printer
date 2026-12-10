# Parts List — HyperCube 300 V2 → ZeroG Mercury One.1 (Rev 20.6: E34M1, Egypt remix)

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
| 5 | Toolhead: E34M1 Front (basic), Top (no endstop), Rear Inlet (single 5015), Dual Horns, belt grabber (2); own **hotend mount**, **probe mount**, **Bowden cap** (1 each) | none | 4h 58m | 90 g |
| 6 | Y homing bumper L/R (2), X stop block L/R (2) | none, brim | 1h 00m | 21 g |
| 7 | Rear split-loom arm (1). The legacy nozzle brush STLs are no longer in `stl/` (not usable on Rev 20.6); time and filament shown include them, so the real figure is lower | none | 2h 10m | 50 g |
| 8 | Z bed holder (1) — **print twice** | none, brim | 4h 05m ×2 | 99 g ×2 |
| 9 | Z rod holder (4), Z motor mount (2, motor below the frame) | none | 5h 56m | 146 g |
| 10 | Z rod holder (4), lead-screw top holder (2) | none | 5h 27m | 128 g |
| 11 | Frame foot (4, 65 mm tall), Z bed arm (4) | none | 13h 07m | 311 g |
| 12 *(optional, phase 2)* | Enclosure side gusset (8), front gusset (2) | none | 8h 51m | 233 g |
| 13 *(optional, phase 2)* | Rear gusset (4), rear standoff (4), hinge side/door (3+3), handle (2) | none, brim | 10h 02m | 252 g |
| 14 *(optional, phase 2)* | Side standoff (8), corner bracket (4), lid corner (4), magnet catch (2), PC4 grommet (1), cable grommet (1) | none | 4h 29m | 105 g |

**Batches 12–14 are the enclosure (about 23 h, 590 g, a third of the total). PETG does not need it, so print it later, once the printer runs.**

**Total ≈ 73.9 h and ≈ 1.74 kg PETG-HS** (batch 8 counted twice), so buy **2 kg PETG-HS**.

**Material:**
- All parts are PETG-HS. With the Volcano block clocked facing forward, the E34M1 Dual Horns sit 10.0 mm away bare (8.0 mm with a 2 mm silicone sock); still fit the silicone sock and do the BUILD_KIT 7a heat check. If the horns droop, reprint them in ASA.
- **E34M1 parts** (batch 5) are the author's published STLs in their print orientation (`stl/toolhead/e34m1/print/`), with the Front's and Dual Horns' insert holes re-bored to Ø3.95 for Flux's 4.25 OD inserts. Don't swap in the original Front/Horns: their Ø4.7 holes need 5 mm Voron inserts. E34M1 is © 2023 Jonathan Harper, CC BY-NC-SA 4.0 ([LICENSE](stl/toolhead/e34m1/LICENSE), [source](https://github.com/jon-harper/E34M1)); the remix and our 3 mounts are shared under the same licence.

**Settings** (use these in your slicer): 0.20 mm layers, 0.40 mm line width, 4 walls, 5 top/bottom layers, 40 % infill.

**Infill by batch** (not sliced to confirm the savings, roughly 25–35 % less filament and time on these batches): keep 40 % for batches 1–7 and 9–10 (gantry, toolhead, Z clamps). Use **20 %** (still 4 walls) for batch 8 (Z bed holders), batch 11 (frame feet and bed arms) and batches 12–14 (enclosure). These are mostly walls and bolt bosses, not mass.

**Batch 4 spacers:** it holds all three idler spacer sizes. Keep the set that matches your 20T idler's height: 1 dot = 8.5 mm, 2 dots = 9 mm, 3 dots = 10 mm.

### Own toolhead and stop STLs (`stl/toolhead/`)

| File | Qty | Volume | Print orientation | Supports (`cad/printcheck.py`) |
|---|:---:|---:|---|---|
| `toolhead_hotend_mount.stl` | 1 | 19.8 cm³ | Upright, bottom on the bed | None (7.3 mm wire-exit headroom arch under 1.6 mm heat shield, front-right cable rib, 45° rear honeycomb exhaust) |
| `toolhead_probe_mount.stl` | 1 | 6.1 cm³ | Inner face on the bed, +X C-clamp slot down | None |
| `toolhead_bowden_cap.stl` | 1 | 5.0 cm³ | Plate on the bed (pinch slot + rear flex groove vertical, nut pocket + zip-tie tunnels horizontal) | None |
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
| 3 | MGN12 rail 500 mm (cut 1× 375 + 2× 350) | 26319 | 650 | 1,950 |
| 3 | MGN12**H** bearing block | B02D14 | 550 | 1,650 |
| 22 | F695ZZ flanged bearing 5×13×4 (20 + 2 spare) | B02D36 | 30 | 660 |
| 2 | 20T GT2 idler, 6 mm, 5 mm bore (confirm 20 teeth) | B01D32S1 | 35 | 70 |
| 2 | 8 mm chrome rod 1 m (cut to 4 Z rods, 426 mm) | 22926 | 285 | 570 |
| 1 | TR8x8 lead screw 1.5 m (cut to 2, ≈ 372 mm) | 24562 | 375 | 375 |
| 2 | TR8x8 brass nut, **pitch 8** (not the 3duino pitch-2 nuts) | B02D67S1 | 30 | 60 |
| 2 | 608ZZ bearing | B02D60S1 | 15 | 30 |
| 2 | 5×8 mm flexible coupler | B03D33 | 50 | 100 |

**Fasteners**

| Qty | Item | SKU | Unit | Total | Used for |
|---:|---|---|---:|---:|---|
| 50 | M3 spring T-nut | 27186 | 5 | 250 | rails 43, optional legacy brush 2 (45) |
| 124 | M5 spring T-nut | B03D71 | 5 | 620 | gantry 20 (incl. X stop blocks 2, cable arm 2), Z 32, enclosure 70, spare 2 |
| 40 | M3 knurled insert 4.25 OD × 4 | 25583 | 4 | 160 | X-joints 6, front towers 2, toolhead 25 (E34M1 Front 14, Horns 1, hotend mount 10), spare 7 |
| 2 packs | M5×60 SHCS (cut 12× 30 mm idler pins) | 24956 | 28 | 56 | idler pins |
| 1 pack | M5×50 SHCS | 24973 | 27 | 27 | stepper towers |
| 2 packs | M5×20 SHCS | 23588 | 16 | 32 | tension towers, Z bed arms |
| 2 packs | M5×12 SHCS | 24721 | 12 | 24 | X-joints 4, frame feet 8, cable arm 1 (13 needed) |
| 6 packs | M5×10 SHCS | 24482 | 12 | 72 | Y bumpers 2, cable arm 1, Z holders 24, enclosure 28 (55 needed) |
| 5 packs | M5×8 SHCS | 24164 | 12 | 60 | tension plates 4, X stop blocks 2, enclosure 42 (48 needed) |
| 8 packs | M3×8 SHCS | 25340 | 12 | 96 | rails 43, X-joints 8 (+ washers), toolhead 20, door catches 2, optional brush 2 (75 needed; 73 without brush) |
| 2 packs | M3×12 SHCS | 25683 | 12 | 24 | Z motors 8, enclosure handles 4, optional brush 2, Bowden-cap pinch 1 (15 needed) |
| 4 packs | M3×20 SHCS | 25151 | 14 | 56 | stepper towers, 5015, Z pinch/bearing |
| 1 pack | M3×30 SHCS | 24966 | 18 | 18 | X-joint tops |
| 1 pack | M3×40 SHCS | 25236 | 25 | 25 | E34M1 core (4) |
| 15 packs | M3 hex nut | 24566 | 5 | 75 | gantry + toolhead + brush 6, Z 32, enclosure 85 (123 needed) |
| 4 packs | M3 flat washer | 25386 | 3 | 12 | toolhead + brush 13, X-joint M3×8 washers 8–16, optional Z motors 8 |
| 1 | Mini wire brush set (optional — legacy 480 mm frame only; skip on Rev 20.6 460 mm frame) | 26721 | 35 | 35 | |

**Flux total ≈ 7,107 EGP**

### Other stores

| Qty | Item | Store / SKU | Total |
|---:|---|---|---:|
| 5 m | GT2 6 mm open belt, **rubber** (not PU/steel) | 3duino.com, 45/m | 225 |
| 40 | M5 washer 5.4 × 10 × **0.9 mm** (idler shims) | Uge-One B4-8-M5 | ≈ 23 |
| 4 | LM8LUU long linear bearing | Uge-One M11-2-LM8LUU-LONG | 400 |
| 3 packs | M3×16 SHCS (22 needed; 20 without optional brush: tension towers 2, brush holder 2, heatsink 2, 4010 fan 4, Z brass nuts 8, lid corners 4) | Ampere / LampaTronics counter | — |
| 72 | M3×10 button head (enclosure, outside — door magnet strikes use M3×8) | counter | — |
| 3 | M3×50 SHCS (hinge pins) | counter | — |
| 8 | M5 hex nut (Z arms) | counter / Flux | — |
| 2 | 10 × 3 mm neodymium magnet (enclosure door) | Ampere / Uge-One counter | — |
| 2 | Steel M5 flat washer (door catch) | counter | — |
| 2 kg | PETG-HS | any | — |

**Grand total ≈ 7,755 EGP** + acrylic + counter items + filament.

### Check at the counter
- **M5×60:** needs **≥ 30 mm of smooth, unthreaded shank** and confirm the pack quantity gives **≥ 12 bolts total** (1 pin per bolt).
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
| M12 inductive probe | `x_offset: -28.5`, `y_offset: -14.66` |
| 4010 fan (heatsink), 5015 blower (part cooling) | |
| **CR-10S dual-gear Bowden extruder** (with its NEMA17 motor, 1.75 mm) | Mounted outside the enclosure at the back (BUILD_KIT enclosure step 5), on any bracket you like: there is no printed mount in this repo. Klipper `[extruder]` is already set up for it (`rotation_distance 22.96`, `max_extrude_only_distance 100`, `pressure_advance 0.65`, motor `run_current 0.65`): re-calibrate E-steps and PA |
| **PTFE tube**, 4 mm OD / 2 mm ID, ≈ 450 mm (the `BOWDEN=450` default in `klipper/macros.cfg`) + the extruder's own PC4 fitting | The toolhead end is clamped by the printed Bowden cap (4.0 mm OD tube, no fitting); the tube passes the rear panel through the 12 mm PC4 grommet. Measure extruder outlet → grommet → cap with a slack loop and set `BOWDEN=` to that length (same length for the 200 mm build ± 50 mm) |
| Mainboard (TMC2209/2226 in UART with DIAG wired for sensorless X/Y), PSU | |
| Bed 310 × 310 + 4× M4 screws, springs, knobs | check the 240 mm hole spacing |
| HyperCube 2020 frame | Rev 20.6, all from the original kit (5 cuts). Top (Y through the corners): 2× 440 Y + **2× 440 cut to 420** X between. Bottom (between the full-height uprights): **2× 500 cut to 420** X + 2× 400 Y. 4× 400 uprights run from the floor to the top Y members. **1× 500 cut to 420 → X beam**; 1× 500 spare. Frame 460 × 440 × 420. **No aluminium to buy.** |

Not reused: the old belts (2× 1,778 mm is too short for the 1,783 mm path + grabber ends).

## 5. Toolhead hardware (Rev 20.6)

E34M1's own joints follow its assembly guide, with the lengths below (all sold by Flux); the sim checks every one.

| Joint | Hardware |
|---|---|
| E34M1 Top → MGN12H | 4× M3×8 |
| E34M1 core (Front ↔ Top ↔ Rear Inlet) | 4× **M3×40** (E34M1: M3×45; 3.2 mm in the insert) |
| Belt grabbers → Front | 4× **M3×8** (E34M1: M3×6) |
| Dual Horns → Rear Inlet | 1× **M3×8** into the horns' insert (E34M1: M3×6) |
| 5015 → Rear Inlet | 1× M3×20 + washer |
| Heatsink → hotend mount | 2× **M3×16** through the heatsink top block into 2 inserts in the seat (X ±7) |
| Hotend mount → Front (from the sides) | 4× **M3×8** through the Front's walls into 4 inserts in the mount |
| 4010 fan → hotend mount | 4× **M3×16** into 4 inserts in the mount face |
| Probe mount → Front (ABL holes) | 2× M3×8 into the Front's inserts |
| M12 probe clamp | 1× M3×8 (radial, from outside — snug gently so the clamp holds without stressing the boss) + 1 nut in the bore-side pocket |
| Bowden cap → Front deck | 4× M3×8 into the deck inserts; PTFE pinch 1× M3×12 + 1 nut |
| X stop block → X beam (each) | 1× **M5×8** SHCS + T-nut (head 2 mm proud, 2.2 mm from the belts) |
| Belts | Per E34M1 (belt grabbers), cut **1.90 m** per loop (1.78 m path + grabber ends + trim) |

## 6. Fastener counts — gantry + toolhead

Z-axis and enclosure hardware is listed per part in [BUILD_KIT](BUILD_KIT.md) sections 3 and 4.

| Screw | Used | Where |
|---|---:|---|
| M3×8 | 73 | Rails 43 (every hole), X-joint bottoms 8 (+ 1–2 M3 washers each), toolhead 20 (Top 4, probe plate 2, probe clamp 1, Bowden cap 4, mount sides 4, belt grabbers 4, horns 1), brush base 2 (optional) |
| M3×12 | 3 | Brush clamp 2 (optional), Bowden-cap pinch 1 |
| M3×16 | 10 | Tension towers 2, brush holder 2 (optional), heatsink 2, 4010 fan 4 |
| M3×20 | 7 | Stepper towers 6, 5015 1 |
| M3×40 | 4 | E34M1 core |
| M3×30 | 6 | X-joint tops |
| M5×8 / ×10 / ×12 / ×20 / ×50 | 6 / 3 / 5 / 2 / 4 | Tension plates + X stop blocks / Y bumpers + cable arm / X-joints + cable arm / tension towers / stepper towers |
| M3 T-nut / M5 T-nut | 45 / 20 | Rails 43 + optional brush 2; cable arm uses 2 of the 20 M5 T-nuts |
| M3 nut / M3 washer | 6 / 21–29 | Nuts: probe clamp 1, cap pinch 1, optional brush 4. Washers: 5015 1, X-joint bottoms 8–16, optional brush 4 (+ 8 optional on Z motors) |
