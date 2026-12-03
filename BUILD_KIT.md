# Build Kit — What to Print & What to Buy (Cairo, Dec 2026)

Toolhead: this repo's own V6 toolhead (P1/P1b/P2/P3), used with a **V6 Bowden heatsink + V6 bi-metal heatbreak** and your existing **Volcano block/nozzle**, M12 probe, 4010 fan and 5015 blower. Homing: sensorless X/Y (TMC2209/2226 in UART mode with DIAG wired).

---

## 1. Print (Bambu X1C, PETG-HS)

Ready-sliced: [`dist/hypercube_300v2_x1c_petg_hs_sliced.zip`](dist/hypercube_300v2_x1c_petg_hs_sliced.zip). Open each `.gcode.3mf` in Bambu Studio (or Bambu Handy) and send it to the printer. Map the filament slot to your PETG-HS spool when asked.

| # | File | Contents | Time | Filament |
|---|---|---|---|---|
| 1 | `print1_rear_mounts_bumpers_tools_shims_petg_hs.gcode.3mf` | 4 stepper mounts, cable arm, tension plates, Y bumpers, alignment tools, 32 M5 shims | 5h 46m | 125 g |
| 2 | `print2_front_towers_xjoints_flux425_p1b_p3_petg_hs.gcode.3mf` | Front towers + X-joints (sleeved for Flux 4.25 mm inserts), idler spacers 8/9/10 mm, flange spacers, P1b belt clamp, P3 Volcano duct | 5h 06m | 110 g |
| 3 | `print3_toolhead_p1_p2_petg_hs.gcode.3mf` | P1 toolhead body, P2 V6/4010 shroud | 2h 36m | 50 g |
| 4 | `print4_spare_rail_tool_extra_shims_petg_hs.gcode.3mf` | 2nd rail alignment tool (ZeroG's manual calls for 2) + 4 spare shims (36 in total) | 17m | 3 g |

**Total: about 13.8 h and 287 g.** All 4 files are sliced for the X1C (0.4 nozzle, PETG-HS, **Textured PEI plate**) and checked: gcode checksums, every part matches the repo STLs, and everything is on the bed.

- Print 2 includes all three idler spacer sizes. Measure your 20T toothed idler's height and keep the matching set (1 dot = 8.5 mm, 2 dots = 9 mm, 3 dots = 10 mm).
- Prefer ASA or ABS for P2 and P3 if you have it, since they sit next to the hotend. PETG-HS works but can soften near the heater block.

---

## 2. Buy

Prices are live from the stores' online catalogs (3 Dec 2026) and may change.

### Flux Electronix — 19 Al Bustan St, Bab El-Louq (free shipping over 5,000 EGP)

| Qty | Item | SKU | Unit | Total |
|---:|---|---|---:|---:|
| 3 | MGN12 Linear Rail Guide – 500 mm (cut to 1× 400 + 2× 350) | 26319 | 650 | 1,950 |
| 3 | MGN12**H** Linear Bearing Block | B02D14 | 550 | 1,650 |
| 1 | 2020 V-Slot extrusion 1 m, black (cut 1× 440 mm) | 24162 | 275 | 275 |
| 22 | F695ZZ flanged bearing 5×13×4 (20 + 2 spare) | B02D36 | 30 | 660 |
| 2 | 20T GT2 **idler** pulley, 6 mm width, 5 mm bore | B01D32S1 | 35 | 70 |
| 50 | M3 spring T-nut, 2020 | 27186 | 5 | 250 |
| 20 | M5 spring T-nut, 2020 | B03D71 | 5 | 100 |
| 10 | M3 knurled brass insert (4.25 mm OD × 4 mm) | 25583 | 4 | 40 |
| 2 packs | M5×60 SHCS — cut 12× 30 mm dowel pins from the smooth shank | 24956 | 28 | 56 |
| 1 pack | M5×50 SHCS | 24973 | 27 | 27 |
| 1 pack | M5×20 SHCS | 23588 | 16 | 16 |
| 1 pack | M5×12 SHCS | 24721 | 12 | 12 |
| 1 pack | M5×10 SHCS | 24482 | 12 | 12 |
| 1 pack | M5×8 SHCS | 24164 | 12 | 12 |
| 7 packs | M3×8 SHCS | 25340 | 12 | 84 |
| 1 pack | M3×12 SHCS | 25683 | 12 | 12 |
| 1 pack | M3×20 SHCS | 25151 | 14 | 14 |
| 1 pack | M3×25 SHCS | 24965 | 16 | 16 |
| 1 pack | M3×30 SHCS | 24966 | 18 | 18 |
| 2 packs | M3 hex nut | 24566 | 5 | 10 |
| 1 pack | M3 flat washer | 25386 | 3 | 3 |
| 1 | E3D V6 heatsink – **Bowden** | B01D54S1 | 45 | 45 |
| 1 | Bimetal E3D V6 heatbreak (titanium/copper) | 26918 | 125 | 125 |
| | | | **Flux total** | **≈ 5,457 EGP** |

### 3duino.com
| Qty | Item | Unit | Total |
|---:|---|---:|---:|
| 5 m | GT2 6 mm open belt, **rubber**, cut to length | 45 /m | 225 |

### Ampere / LampaTronics (counter purchase, not listed online)
| Qty | Item |
|---:|---|
| 1 pack | M3×16 SHCS (Flux has none). Used for the tension towers (2) and 4010 fan (4) |

**Grand total: ≈ 5,700 EGP**

### Check at the counter
- **M5×60:** needs **≥ 30 mm of smooth, unthreaded shank**. Reject fully threaded bolts, and prefer 8.8 grade (12.9 is very hard to cut). Every pin must let an F695 slide on without forcing.
- **20T idler (B01D32S1):** the listing says "teeth: 0". Confirm it has 20 teeth and an internal bearing.
- **V6 Bowden heatsink:** confirm it includes the PC4 push-fit collet. If not, add a PC4 collet (27221, 15 EGP) and clip (27222, 3 EGP).
- **Belt:** do **not** substitute Flux's PU steel-core belt (22899 / 23804).

### Reused from the HyperCube
NEMA17 A/B motors and their 20T 5 mm-bore pulleys, Volcano heater block + nozzle, M12 probe, 4010 fan, 5015 blower, mainboard, PSU, Z axis and bed.
Not reused: the old belts (2× 1,778 mm is too short) and the CR-10 heatsink and heatbreak, which are replaced by the V6 parts above.

---

## 3. Build notes
1. **Cutting rails:** cut 500 → 400 mm (1×) and 500 → 350 mm (2×) with a cut-off disc, keeping the carriage off the rail. Deburr, then clean with IPA. The hole pitch is 25 mm, so cutting at 400 / 350 leaves 12.5 mm end distances.
2. **Loading carriages:** slide each MGN12H block straight from its plastic dummy rail onto the steel rail, end to end. Never let the block come off a rail without one inside it, or the balls fall out. Grease after loading.
3. **Inserts:** only 8 are needed, in the sleeved X-joint bottoms (3 each) and front towers (1 each). The toolhead uses captive M3 nuts.
4. **Shims:** each single idler stack is 3 shims + 2 bearings; each double stack is 5 shims + 4 bearings. Use the printed 1.00 mm shims, not the stores' 1.25 mm washers.
5. **M12 probe:** with the Volcano, the probe sits 8.5 mm lower in P1's clamp, so check it has enough thread. Klipper offset: `x_offset: -28.0`, `y_offset: 0.0`.
6. **Homing:** the Y bumpers in Print 1 are the sensorless hard stops. If your board can't do sensorless homing, the stock `stl/zerog_m1_1/y_endstop.stl` (microswitch + 2× M3×8 + 2 T-nuts) covers Y.
7. **Belt loop:** about 1.84 m each, so 5 m covers both belts with spare.

### Fastener usage (for checking the counts)
| Screw | Used | Where |
|---|---:|---|
| M3×8 | 60 | Rails 44 (every hole), X-joint bottoms 8, cable arm 2, P1 → carriage 4, P3 duct 2 |
| M3×12 | 3 | Belt clamp 2, probe pinch 1 |
| M3×16 | 6 | Tension towers 2, 4010 fan 4 |
| M3×20 | 8 | Stepper towers 6, 5015 blower 2 |
| M3×25 | 2 | V6 clamp |
| M3×30 | 6 | X-joint tops |
| M5×8 / ×10 / ×12 / ×20 / ×50 | 4 / 2 / 4 / 2 / 4 | Tension plates / Y bumpers / X-joints / tension towers / stepper towers |
| M3 T-nut / M5 T-nut | 46 / 16 | |
| M3 nut / M3 washer | 13 / 8 | |
