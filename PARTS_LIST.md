# Parts List — HyperCube 300 V2 → ZeroG Mercury One.1 (Toolhead Rev 11)

Everything needed for the full build: gantry + toolhead, Z axis and enclosure. Prices are in EGP (Cairo, Dec 2026). Assembly steps and per-part hardware are in [BUILD_KIT.md](BUILD_KIT.md).

## 1. Printed parts (Bambu X1C, PETG-HS, textured PEI)

Sliced files: [`dist/hypercube_300v2_x1c_petg_hs_sliced.zip`](dist/hypercube_300v2_x1c_petg_hs_sliced.zip).

| Batch | Parts (qty) | Supports | Time | Filament |
|---|---|---|---|---|
| 1 | Rail alignment tool (2), left/right pulley tool (1+1), front tower tool (1) | none | 39m | 12 g |
| 2 | Stepper mount bottom L/R + top L/R (4) | none | 3h 58m | 83 g |
| 3 | Front tower L/R, Flux-insert version (2), front tension plate (2) | none, brim | 2h 06m | 50 g |
| 4 | X-joint bottom L/R, Flux-insert version (2), X-joint top L/R (2), idler spacers 8/9/10 mm (3 sets), flange spacer pair (1) | none, brim | 3h 04m | 59 g |
| 5 | **P1a carriage block** (1), **P1b core** (1), **H hotend module** (1), **PR M12 probe module** (1), **P2 CR-10/4010 shroud** (1), **P3 dual-jet duct** (1), **P4 blower shelf** (1) | tree | 5h 03m | 102 g |
| 6 | **W connector plate** (1), **RB right brace module** (1), Y homing bumper L/R (2) | none, brim | 1h 10m | 17 g |
| 7 | Rear split-loom arm (1), nozzle brush base (1) + holder (1) | none | 2h 10m | 50 g |
| 8 | Z bed holder (1) — **print twice** | none, brim | 4h 05m ×2 | 99 g ×2 |
| 9 | Z rod holder (4), Z motor mount (2) | none | 6h 24m | 160 g |
| 10 | Z rod holder (4), lead-screw top holder (2) | none | 5h 13m | 123 g |
| 11 | Frame foot (4), Z bed arm (4) | none | 5h 02m | 125 g |
| 12 | Enclosure side gusset (8), front gusset (2) | none | 9h 08m | 241 g |
| 13 | Rear gusset (4), rear standoff (4), hinge side/door (3+3), handle (2) | none, brim | 10h 21m | 258 g |
| 14 | Side standoff (8), corner bracket (4), lid corner (4), magnet catch (2), PC4 grommet (1), cable grommet (1) | none | 4h 42m | 108 g |

**Total ≈ 67.2 h and ≈ 1.59 kg** (batch 8 counted twice) → buy **2 kg PETG-HS**. ASA/ABS is better for P2, P3 and P4 if you have it.

Optional / fallback STLs (not on any plate): `stl/toolhead/idler_bushing_5to3_30mm_x8.stl` (only if reusing 3 mm-bore idlers), `stl/toolhead/m5_idler_shims_x32.stl` (if the bought washers drag), `stl/zerog_m1_1/y_endstop.stl` (if no sensorless homing).

## 2. Laser-cut acrylic

| Qty | Item | Source |
|---:|---|---|
| 1 sheet | 3 mm clear acrylic 1220 × 2440, cut from the 5 DXFs in `dxf/enclosure/` (2 sides, rear, door, lid) | laser-cutting shop (quote) |

## 3. Buy — consolidated by store

### Flux Electronix (19 Al Bustan St, Bab El-Louq)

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
| 2 | TR8x8 brass nut, **pitch 8** | B02D67S1 | 30 | 60 |
| 2 | 608ZZ bearing | B02D60S1 | 15 | 30 |
| 2 | 5×8 mm flexible coupler | B03D33 | 50 | 100 |

**Fasteners**

| Qty | Item | SKU | Unit | Total | Used for |
|---:|---|---|---:|---:|---|
| 50 | M3 spring T-nut | 27186 | 5 | 250 | rails, cable arm, brush (48) |
| 122 | M5 spring T-nut | B03D71 | 5 | 610 | gantry 20, Z 32, enclosure 70 |
| 32 | M3 knurled insert 4.25 OD × 4 | 25583 | 4 | 128 | X-joints 6, front towers 2, toolhead 17, W plate 4, spare 3 |
| 6 | **M4 knurled insert 6 OD × 8** | 25584 | 5 | 30 | P1a 4, spare 2 |
| 2 packs | M5×60 SHCS (cut 12× 30 mm idler pins) | 24956 | 28 | 56 | idler pins |
| 1 pack | M5×50 SHCS | 24973 | 27 | 27 | stepper towers |
| 2 packs | M5×20 SHCS | 23588 | 16 | 32 | tension towers, Z bed arms |
| 2 packs | M5×12 SHCS | 24721 | 12 | 24 | X-joints, frame feet |
| 11 packs | M5×10 SHCS | 24482 | 12 | 132 | Y bumpers, Z holders, enclosure |
| 1 pack | M5×8 SHCS | 24164 | 12 | 12 | tension plates |
| 7 packs | M3×8 SHCS | 25340 | 12 | 84 | rails, X-joints, P1a + P4 → carriage, module tops, W |
| 1 pack | M3×10 SHCS (price ≈, check stock) | — | 12 | 12 | shelf → P1a, H → spine, P3 boss |
| 3 packs | M3×12 SHCS | 25683 | 12 | 36 | probe pinch, PR/RB → spine, brush, Z motors, handles |
| 1 pack | **M4×12 SHCS** (hex socket head) | — | 12 | 12 | P1b core → P1a |
| 4 packs | M3×20 SHCS | 25151 | 14 | 56 | stepper towers, 5015 → P4, Z pinch/bearing |
| 1 pack | M3×25 SHCS | 24965 | 16 | 16 | heatsink + P2 |
| 1 pack | M3×30 SHCS | 24966 | 18 | 18 | X-joint tops |
| 15 packs | M3 hex nut | 24566 | 5 | 75 | gantry + toolhead 9, Z 32, enclosure 85 |
| 2 packs | M3 flat washer | 25386 | 3 | 6 | |
| 1 | Mini wire brush set (brass one → nozzle brush) | 26721 | 35 | 35 | |

**Flux total ≈ 7,390 EGP**

### Other stores

| Qty | Item | Store / SKU | Total |
|---:|---|---|---:|
| 5 m | GT2 6 mm open belt, **rubber** (not PU/steel) | 3duino.com, 45/m | 225 |
| 40 | M5 washer 5.4 × 10 × **0.9 mm** (idler shims) | Uge-One B4-8-M5 | ≈ 23 |
| 4 | LM8LUU long linear bearing | Uge-One M11-2-LM8LUU-LONG | 400 |
| 2 packs | M3×16 SHCS (20 needed: tension towers 2, 4010 fan 4, brush holder 2, Z brass nuts 8, lid corners 4) | Ampere / LampaTronics counter | — |
| 74 | M3×10 button head | counter | — |
| 3 | M3×50 SHCS (hinge pins) | counter | — |
| 8 | M5 hex nut (Z arms) | counter / Flux | — |
| 2 | 10 × 3 mm neodymium magnet | Ampere / Uge-One counter | — |
| 2 | Steel M5 flat washer (door catch) | counter | — |
| 2 kg | PETG-HS filament | any | — |

**Grand total ≈ 8,040 EGP** + acrylic + counter items + filament.

## 4. Reused from the HyperCube / your stock

| Item | Notes |
|---|---|
| 2× NEMA17 (A/B) + 20T 5 mm-bore pulleys | CoreXY motors |
| 2× NEMA17 (Z) | up to 48 mm long |
| Hotend: CR-10 heatsink + push-fit coupler, bimetal heatbreak, Volcano block, 0.4 CHT Volcano nozzle, 50 W 24 V heater, metal-cased NTC 100K, silicone sock | Klipper `sensor_type: Generic 3950` |
| M12 inductive probe | `x_offset: -28.0`, `y_offset: 0.0` |
| 4010 fan (heatsink), 5015 blower (part cooling) | |
| Mainboard (TMC2209/2226 in UART with DIAG wired for sensorless X/Y), PSU | |
| Bed 310 × 310 + 4× M4 screws, springs, knobs | check the 240 mm hole spacing |
| HyperCube 2020 frame | 440 × 400 internal |

## 5. Toolhead hardware at a glance (Rev 11)

| Joint | Hardware |
|---|---|
| P1a + P4 → MGN12H | 4× M3×8 (the rear 2 also clamp P4's flange) |
| P4 shelf → P1a leg | 2× M3×10 up into 2 inserts in P1a |
| P1b core → P1a (clamps both belts) | 4× M4×12 into 4× M4 inserts in P1a |
| H → core | 2× M3×10 into the spine + 2× M3×8 down through the top plate (4 inserts) |
| PR / RB → core | each 1× M3×12 into the spine + 1× M3×8 from the top (2 inserts each) |
| Heatsink + P2 → H | 2× M3×25 into 2× M3 inserts in H |
| 4010 fan → P2 | 4× M3×16 + 4 nuts |
| 5015 → P4 (from below) | 2× M3×20 into 2 inserts in P4; ear 2's screw also holds P3's tab |
| P3 duct → P4 arm | 1× M3×10 down into an insert in P3's boss |
| W → P4 cap | 2× M3×8 into 2 inserts in P4 |
| M12 probe pinch | 1× M3×12 + 1 nut |
| Belts | 2 ends per side, cut flush at X ±10 (6 teeth engaged), ≈1.84 m per loop |
