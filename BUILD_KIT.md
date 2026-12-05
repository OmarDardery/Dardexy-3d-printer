# Build Kit — What to Print & What to Buy (Cairo, Dec 2026)

Full consolidated parts list: [PARTS_LIST.md](PARTS_LIST.md).

Toolhead: this repo's own toolhead (Rev 11: P1a carriage block, P1b core + H/PR/RB modules, P2, P3 dual-jet duct, P4 blower shelf, W connector plate), built around your existing hotend: **CR-10 heatsink + bimetal heatbreak + Volcano block**, 50 W / 24 V heater, metal-cased NTC 100K thermistor, 0.4 Volcano CHT nozzle. Also reused: M12 probe, 4010 fan and 5015 blower. Homing: sensorless X/Y (TMC2209/2226 in UART mode with DIAG wired).

---

## 1. Print (Bambu X1C, PETG-HS)

Ready-sliced: [`dist/hypercube_300v2_x1c_petg_hs_sliced.zip`](dist/hypercube_300v2_x1c_petg_hs_sliced.zip). Open each `.gcode.3mf` in Bambu Studio (or Bambu Handy) and send it to the printer. Map the filament slot to your PETG-HS spool when asked.

Print the batches in order: each one holds the parts for the next build stage, so you can start assembling while the next batch prints.

| Batch | File | Build stage / contents | Time | Filament |
|---|---|---|---|---|
| 1 | `batch1_tools_petg_hs.gcode.3mf` | **Tools:** 2× rail alignment tool, left + right pulley tools, front tower tool | 39m | 12 g |
| 2 | `batch2_rear_corners_petg_hs.gcode.3mf` | **Rear corners:** 4 stepper mounts | 3h 58m | 83 g |
| 3 | `batch3_front_corners_petg_hs.gcode.3mf` | **Front corners:** 2 front towers (sleeved for Flux 4.25 mm inserts), 2 tension plates | 2h 06m | 50 g |
| 4 | `batch4_xjoints_petg_hs.gcode.3mf` | **X-joints:** 4 X-joint halves (bottoms sleeved for Flux inserts), 8/9/10 mm idler spacers, flange spacers | 3h 04m | 59 g |
| 5 | `batch5_toolhead_body_petg_hs.gcode.3mf` | **Toolhead body:** P1a carriage block, P1b core, H hotend module, PR M12 probe module, P2 CR-10/4010 shroud, P3 dual-jet duct, P4 blower shelf (tree supports, build plate only) | 5h 04m | 102 g |
| 6 | `batch6_toolhead_small_petg_hs.gcode.3mf` | **Toolhead small parts:** W connector plate, RB right brace module, 2 Y homing bumpers | 1h 10m | 17 g |
| 7 | `batch7_extras_petg_hs.gcode.3mf` | **Extras:** rear split-loom arm, nozzle brush base + holder | 2h 10m | 50 g |

**Total: about 18.2 h and 372 g.** All 7 files are sliced for the X1C (0.4 nozzle, PETG-HS, **Textured PEI plate**) and checked: gcode checksums, every part matches the repo STLs, and everything is on the bed.

- The Z axis prints (batches 8-11) are in section 4.
- The enclosure prints (batches 12-14) and acrylic panels are in section 5.
- Batch 4 includes all three idler spacer sizes. Measure your 20T toothed idler's height and keep the matching set (1 dot = 8.5 mm, 2 dots = 9 mm, 3 dots = 10 mm).
- Prefer ASA or ABS for P2, P3 and P4 if you have it, since they sit next to the hotend. PETG-HS works but can soften near the heater block.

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
| 32 | M3 knurled brass insert (4.25 mm OD × 4 mm): 8 frame + 17 toolhead + 4 W plate + 3 spare | 25583 | 4 | 128 |
| 6 | M4 knurled brass insert (6 mm OD × 8 mm), 4 + 2 spare | 25584 | 5 | 30 |
| 2 packs | M5×60 SHCS — cut 12× 30 mm dowel pins from the smooth shank | 24956 | 28 | 56 |
| 1 pack | M5×50 SHCS | 24973 | 27 | 27 |
| 1 pack | M5×20 SHCS | 23588 | 16 | 16 |
| 1 pack | M5×12 SHCS | 24721 | 12 | 12 |
| 1 pack | M5×10 SHCS | 24482 | 12 | 12 |
| 1 pack | M5×8 SHCS | 24164 | 12 | 12 |
| 7 packs | M3×8 SHCS | 25340 | 12 | 84 |
| 1 pack | M3×10 SHCS (price ≈, check stock) | — | 12 | 12 |
| 1 pack | M3×12 SHCS | 25683 | 12 | 12 |
| 1 pack | M4×12 SHCS (hex socket head) | — | 12 | 12 |
| 1 pack | M3×20 SHCS | 25151 | 14 | 14 |
| 1 pack | M3×25 SHCS | 24965 | 16 | 16 |
| 1 pack | M3×30 SHCS | 24966 | 18 | 18 |
| 2 packs | M3 hex nut | 24566 | 5 | 10 |
| 2 packs | M3 flat washer | 25386 | 3 | 6 |
| 1 | Mini Wire Brush Set, 3 pcs (use the **brass** one for the nozzle brush) | 26721 | 35 | 35 |
| | | | **Flux total** | **≈ 5,467 EGP** |

### 3duino.com
| Qty | Item | Unit | Total |
|---:|---|---:|---:|
| 5 m | GT2 6 mm open belt, **rubber**, cut to length | 45 /m | 225 |

### Uge-One (uge-one.com)
| Qty | Item | SKU | Unit | Total |
|---:|---|---|---:|---:|
| 40 | M5 flat washer **5.4 × 10 × 0.9 mm** (idler shims: 32 + spares) | B4-8-M5 | 0.57 | ≈ 23 |

### Ampere / LampaTronics (counter purchase, not listed online)
| Qty | Item |
|---:|---|
| 1 pack | M3×16 SHCS (Flux has none). Used for the tension towers (2) and 4010 fan (4) |

**Grand total: ≈ 5,737 EGP**

### Check at the counter
- **M5×60:** needs **≥ 30 mm of smooth, unthreaded shank**. Reject fully threaded bolts, and prefer 8.8 grade (12.9 is very hard to cut). Every pin must let an F695 slide on without forcing.
- **20T idler (B01D32S1):** the listing says "teeth: 0". Confirm it has 20 teeth and an internal bearing.
- **M5 shim washers:** must be **0.9-1.0 mm** thick. Flux's M5 washers (25384) are 1.25 mm and **won't fit** the idler pockets.
- **Belt:** do **not** substitute Flux's PU steel-core belt (22899 / 23804).

### Reused from the HyperCube
NEMA17 A/B motors and their 20T 5 mm-bore pulleys, the whole hotend (CR-10 heatsink + push-fit coupler, bimetal heatbreak, Volcano block, 0.4 CHT nozzle, 50 W heater, cartridge thermistor, sock), M12 probe, 4010 fan, 5015 blower, mainboard, PSU and bed (the Z axis is new: section 4).
Not reused: the old belts (2× 1,778 mm is too short).

---

## 3. Build notes
1. **Cutting rails:** cut 500 → 400 mm (1×) and 500 → 350 mm (2×) with a cut-off disc, keeping the carriage off the rail. Deburr, then clean with IPA. The hole pitch is 25 mm, so cutting at 400 / 350 leaves 12.5 mm end distances.
2. **Loading carriages:** slide each MGN12H block straight from its plastic dummy rail onto the steel rail, end to end. Never let the block come off a rail without one inside it, or the balls fall out. Grease after loading.
3. **Inserts:** 10 M3 inserts: 8 go in the sleeved X-joint bottoms (3 each) and front towers (1 each). 4 M4 inserts go in the toolhead's P1a carriage block (front face, horizontal holes Ø5.6 × 8.6): press them in with the iron until flush with the face, never proud, or the belts won't clamp evenly. The toolhead's M3 inserts are listed in step 6; only P2's 4010 nuts and the probe pinch use captive M3 nuts.
4. **Shims:** each single idler stack is 3 washers + 2 bearings (10.7 mm in an 11.2 mm pocket); each double stack is 5 washers + 4 bearings (20.5 mm in 21.2 mm). Use the Uge-One **0.9 mm** M5 washers.
   - That leaves 0.5-0.7 mm of float, which is normal; tighten the pin so the stack can't rattle, and check that both bearings still spin freely.
   - The washers' 10 mm OD covers part of the bearing shields. If a bearing drags, swap that washer for a printed one: `stl/toolhead/m5_idler_shims_x32.stl` (1.0 mm, 8 mm OD) is still in the repo.
   - **Don't use 1.25 mm washers** (Flux 25384): 3 of them + 2 bearings is 11.75 mm, which won't fit the 11.2 mm pocket.
5. **M12 probe:** with the Volcano, the probe sits 8.5 mm lower in PR's clamp, so check it has enough thread. Klipper offset: `x_offset: -28.0`, `y_offset: 0.0`.
6. **Toolhead (Rev 11: core + modules + low blower shelf):**
   - **P1a carriage block** bolts on top of the MGN12H. Its leg hangs in front of the carriage and beam; its flat front face is one side of the belt clamp.
   - **P1b core** (spine + top plate) carries the toothed belt channels. Bolt-on modules hang from it: **H** (hotend), **PR** (M12 probe), **RB** (right brace). Interfaces: [MODULES.md](MODULES.md).
   - **P4 blower shelf** carries the 5015 flat, intake down, under the beam. Its flange sits in P1a's saddle pocket; its rear cap carries the **W** connector plate.
   - **Inserts first (M3 unless noted):** P1a 4× M4 (front face, flush, never proud) + 2 (leg bottom, shelf screws); P1b core 4 (spine front: X ±7 Z 26, X ±16 Z 25); H 2 heatsink face + 2 top; PR 1 top; RB 1 top; P4 2 ears (underside) + 2 cap (W); P3 1 (boss); W 4 (31 mm pattern, optional).
   - **Order:**
     1. P1a + P4 onto the carriage: P4's flange in the saddle pocket, then 4× M3×8 (the rear 2 clamp the flange).
     2. 2× M3×10 up through P4's counterbores into P1a's leg.
     3. Belts into the core's toothed channels (teeth into teeth). **Cut each end at the channel's inner wall (X ±10, 6 teeth engaged).** 4× **M4×12** from the front into P1a; tighten evenly (0.15 mm belt squeeze).
     4. Modules: H (2× M3×10 into the spine + 2× M3×8 down through the top plate), then PR and RB (each 1× M3×12 into the spine + 1× M3×8 from the top).
     5. Heatsink against H → P2 → 2× M3×25 → 4010 fan. Probe into PR.
     6. P3 up under the shelf, inlet against the blower outlet position; 1× M3×10 down through P4's arm into P3's boss.
     7. 5015 under the shelf (intake down, outlet onto P3's inlet): 2× M3×20 up into P4's ear inserts; ear 2's screw passes through P3's tab. Foam tape around the outlet/inlet joint.
     8. W onto P4's cap: 2× M3×8.
   - X travel is symmetric (±165 mm). The blower clears the rear stepper bodies by 5.0 mm; its rear edge is at Y 25.4, so don't add anything further back below the beam.
   - To re-seat a belt: H/P2 or the side modules come off, then the 4 M4s; P1a and P4 stay on the carriage.
7. **Hotend (Rev 7):**
   - **Heatsink screws:** 2× M3×25 go through P2's bosses (heads under the fan), through the heatsink's top-block holes, into the 2 M3 inserts in H's heatsink face. Fit order: heatsink against H → P2 → screws → 4010 fan last.
   - Turn the heatsink so its **set screw faces the front**; with the fan off you reach it through the fan opening.
   - The design assumes the usual 2 mm gap between heatsink and heater block (nozzle tip 54 mm below the heatsink top). If yours differs, check the duct aim (it should point just below the nozzle tip).
   - Wiring: run the heater, thermistor, fan and probe wires up through the top-plate windows and fix them with small zip ties (2-2.5 mm wide) through the slots beside the probe, then back to the W plate's zip-tie slots (mount a toolhead board or connector on W's 31 mm pattern).
   - Klipper: `sensor_type: Generic 3950` for the NTC 100K cartridge; run `PID_CALIBRATE HEATER=extruder TARGET=250`. Start PETG-HS at about 18-20 mm³/s max volumetric speed and raise it after a flow test.
8. **Homing:** the Y bumpers in Batch 6 are the sensorless hard stops. If your board can't do sensorless homing, the stock `stl/zerog_m1_1/y_endstop.stl` (microswitch + 2× M3×8 + 2 T-nuts) covers Y.
9. **Belt loop:** about 1.84 m each, so 5 m covers both belts with spare.
10. **Nozzle brush (Batch 7):** the only free strip the nozzle can reach is **bed X -15 to -1** (left of the bed), so the brush goes there and wipes along Y.
   - Cut the brass brush's head off its handle (keep about 35-40 mm). Clamp it in the holder channel (fits heads up to 12 mm wide) with 2x M3x12 into the drop-in nuts.
   - Bolt the base's plate to the **outside face of a bed-frame 2020** (2x M3x8 + T-nuts, slots give 23 mm of height adjustment). The gusset goes on the side away from the extrusion.
   - Fix the holder to the shelf with 2x M3x16 + washer + nut. The cross-shaped foot lets the channel run along Y whether the extrusion runs along Y (side rail) or along X (front rail).
   - The plate must not sit over the bed: this needs the bed plate's left edge at bed X >= -1 (a 300 mm plate). A 310 mm plate leaves no room on the left.
   - **Height:** the shelf sits 8-31 mm above the top of the extrusion, and the bristle tips about 20 mm above the shelf. Set the **bristle tips flush with the bed surface** (straightedge across). Higher, and the M12 probe (1.5-2 mm above the nozzle, 28 mm to its left) can hit the brush while printing near the left edge.
   - **Klipper:** add [`klipper/clean_nozzle.cfg`](klipper/clean_nozzle.cfg), set `[stepper_z] position_min: -1.0`, and enter your measured `brush_x`, `brush_y0` and `brush_y1`. Start with `wipe_z: -0.5` (nozzle 0.5 mm into the bristles; the duct lip stays about 0.5 mm above them). Call `CLEAN_NOZZLE` in `PRINT_START` after heating, before the purge line.

### Fastener usage (for checking the counts)
| Screw | Used | Where |
|---|---:|---|
| M3×8 | 66 | Rails 44 (every hole), X-joint bottoms 8, cable arm 2, P1a + P4 → carriage 4, module tops 4, W → P4 2, brush base 2 |
| M3×10 | 5 | Shelf → P1a 2, H → spine 2, P3 boss 1 |
| M3×12 | 5 | Probe pinch 1, PR/RB → spine 2, brush clamp 2 |
| M4×12 | 4 | P1b core → P1a (into M4 inserts) |
| M3×16 | 8 | Tension towers 2, 4010 fan 4, brush holder 2 |
| M3×20 | 8 | Stepper towers 6, 5015 blower → P4 2 |
| M3×25 | 2 | Heatsink + P2 shroud |
| M3×30 | 6 | X-joint tops |
| M5×8 / ×10 / ×12 / ×20 / ×50 | 4 / 2 / 4 / 2 / 4 | Tension plates / Y bumpers / X-joints / tension towers / stepper towers |
| M3 T-nut / M5 T-nut | 48 / 16 | |
| M3 nut / M3 washer | 9 / 12 | Toolhead: P2 4, probe 1 |

---

## 4. Z axis (new, `cad/z_axis.py`)

Per side, in one line along Y on the inner face of the left/right 2020s: **8 mm rod — TR8x8 lead screw — 8 mm rod**. The rods are **240 mm apart**, matching the 310 mm bed's 240 × 240 mounting holes, with the screw in the middle, 30 mm in from the frame (X ±190; the bed edge is at ±155). Both sides use the same parts (rotate 180°). The two Z motors stay on one driver (wired in parallel).

| Part (`stl/z_axis/`) | Per side | Total | Hardware each |
|---|---:|---:|---|
| `z_rod_holder` (top and bottom; flip it for the bottom) | 4 | 8 | 2× M5×10 + T-nut, 2× M3×20 + nut (pinch) |
| `z_motor_mount` (motor hangs under the shelf, shaft up) | 1 | 2 | 2× M5×10 + T-nut, 4× M3×12 into the motor |
| `z_screw_top_holder` (608ZZ pocket, opens downward) | 1 | 2 | 2× M5×10 + T-nut |
| `z_bed_holder` (2× LM8LUU + brass nut) | 1 | 2 | 4× M3×20 + nut (bearing pinch), 4× M3×16 + nut (brass nut) |
| `z_bed_arm` (bolts beside each bearing, carries one bed corner) | 2 | 4 | 2× M5×20 + M5 nut into the holder (nut in the side slot); 1× M4×40 + spring + knob from the bed |
| `frame_foot` (12 mm tall L-foot) | — | 4 | 2× M5×12 + T-nut (counterbored from below) |

**Prints:**

| Batch | File | Contents | Time | Filament |
|---|---|---|---|---|
| 8 | `batch8_z_bed_holder_petg_hs.gcode.3mf` | **Bed holder, print this plate twice** (one per side; laid at 42° to fit the plate) | 4h 05m ×2 | 99 g ×2 |
| 9 | `batch9_z_bottom_petg_hs.gcode.3mf` | **Z bottom:** 4 rod holders + 2 motor mounts | 6h 24m | 160 g |
| 10 | `batch10_z_top_petg_hs.gcode.3mf` | **Z top:** 4 rod holders + 2 lead-screw top holders | 5h 13m | 123 g |
| 11 | `batch11_feet_bed_arms_petg_hs.gcode.3mf` | **Frame feet** ×4 + **bed arms** ×4 | 5h 02m | 125 g |

Z total: **about 25 h and 605 g** (with batch 8 printed twice).

**Checked:** no part needs supports. With the bed at its highest point (nozzle on the bed), the bed holder and arms clear the top holders by 3.2 mm. Everything at the top that sticks inward past the 2020 stays below Z −46.35; the toolhead never goes lower than −44.

### Buy (Z axis)
| Qty | Item | Store / SKU | Unit | Total |
|---:|---|---|---:|---:|
| 2 | 8 mm chrome rod, 1 m (cut to 4 rods) | Flux 22926 | 285 | 570 |
| 1 | TR8x8 lead screw, 1.5 m (cut to 2) | Flux 24562 | 375 | 375 |
| 2 | TR8x8 brass nut (**pitch 8**, not the 3duino pitch-2 nuts) | Flux B02D67S1 | 30 | 60 |
| 4 | LM8LUU long linear bearing | Uge-One M11-2-LM8LUU-LONG | 100 | 400 |
| 2 | 608ZZ bearing | Flux B02D60S1 | 15 | 30 |
| 2 | 5×8 mm flexible coupler | Flux B03D33 | 50 | 100 |
| 32 | M5 spring T-nut | Flux B03D71 | 5 | 160 |
| 3 packs | M5×10 SHCS | Flux 24482 | 12 | 36 |
| 1 pack | M5×20 SHCS (8 needed) | Flux 23588 | 16 | 16 |
| 8 | M5 hex nut (arm → holder) | counter / Flux | — | — |
| 1 pack | M5×12 SHCS | Flux 24721 | 12 | 12 |
| 3 packs | M3×20 SHCS | Flux 25151 | 14 | 42 |
| 1 pack | M3×12 SHCS | Flux 25683 | 12 | 12 |
| 4 packs | M3 hex nut | Flux 24566 | 5 | 20 |
| 1 pack | M3×16 SHCS (counter, Flux has none) | Ampere / LampaTronics | — | — |
| | | | **Z total** | **≈ 1,834 EGP** |

Reused: your 2 Z NEMA17s (if you need new ones: Flux 22942, 17HS8401S 48 mm, 500 EGP each; anything up to 48 mm long fits above the 12 mm feet) and your bed's 4× M4 screws, springs and knobs (no bed frame needed).

### Build notes (Z axis)
1. **Measure first:** the 240 mm bed-hole spacing comes from seller listings for the common 310 × 310 bed, so check yours with calipers. `BED_HOLE` in `cad/z_axis.py` changes the bearing spacing.
2. **No bed frame:** the bed bolts straight to the 4 arms. Each M4×40 goes down through a bed corner hole, through a spring, through the arm's pad (hole at X ±120), and a knob under the pad sets the level. The checks assume the bed top sits 13 mm above the pads (3 mm plate + 10 mm compressed spring). If yours sits higher, set `BED_ABOVE_ARM` to match; more height only adds clearance. Check that your bed's holes are M4 (the arm hole is 4.5 mm).
3. **Cut lengths:** let `H` = the vertical distance from the underside of the top side 2020 to the top of the bottom side 2020.
   - **Rods:** `H − 13 mm`, so each rod runs fully through both holders' 25.5 mm blocks.
   - **Lead screw:** about `H − 34 mm`. That's 12 mm into the coupler and 6 mm through the 608.
4. **Order:**
   - Fit the bottom rod holders and the motor mount, then the motor (the motor covers the mount's lower screw access).
   - Fit the bed holder on the rods, and the brass nut under the tab with M3s from the top.
   - Bolt the 2 arms to the holder (M5×20, nuts dropped into the side slots), then set the bed on the 4 arms with springs and knobs.
   - Fit the top rod holders and the 608 holder last.
   - Line everything up with the rods, then tighten the pinch screws.
5. **Keeping both sides level (one driver):** with both motors unpowered, turn each lead screw by hand until the bed is level side to side, then power on. Re-check after any crash.
6. **Nozzle brush conflict:** the brush bracket (Batch 7) needs the bed's left edge at bed X ≥ −1, which is a 300 mm plate. **A 310 mm bed leaves no room for it on the left,** so skip Batch 7's brush parts unless the brush is moved.

## 5. Enclosure (new, `cad/enclosure.py`)

3 mm clear acrylic all round, a full-height door hinged on the left with magnetic catches, a lift-off lid, and an open bottom (the Z motors hang below the bottom 2020s). Made for PETG/PLA: passive, no heater or filter; leave the door ajar for PLA in hot weather. Picture and panel drawings: `docs/img/enclosure.png`.

**Size:** 504 × 496 × 653 mm (W × D × H, lid included), plus the 12 mm feet. The panels stand off the frame to clear the Mercury parts. The clearances were measured from the gantry model:

| Panel | Inner face | Closest part | Gap |
|---|---|---|---|
| Sides | X ±249 | X-joints (X ±243.5) | 5.5 mm |
| Rear | Y 256 | Rear stepper mounts and XY motors | 4 mm |
| Door | Y −234 | Front tension plates (Y −224) | 10 mm |
| Lid | Z +130 (150 mm above the frame) | XY motors (top ≈ +74; the hotend coupler top is at about +42) | 56 mm |

**Frame stiffening:** every frame joint the panels cover now has a gusset corner bracket. There are 12 in all, 4 on each side face and 4 on the rear. Each one bolts into both the vertical and the rail with 2 M5 each, and also holds the panel. The 2 bottom front joints get flat brackets. The top front joints are taken by the Mercury tension plates.

**Checked:** no part hits the frame, gantry, motors or panels. All 73 screw holes in the panels line up with a printed part. The 2 door holes for the catch washers have no part behind them, by design. The door swings a full 180° with no collision. No part needs supports.

**Acrylic panels** (`dxf/enclosure/`, also inside the zip as `acrylic_panels_dxf/`): take them to a laser-cutting shop. All holes are in the files (M3 = 3.4 mm, PC4 = 12 mm, cable slot 64 × 24), drawn as seen from outside. All 5 panels fit on one 1220 × 2440 sheet: the two sides together, then the rear and door together, then the lid.

| File | Size (mm) | Holes |
|---|---|---|
| `panel_side_left.dxf` | 496 × 650 | 24 (includes the hinges) |
| `panel_side_right.dxf` | 496 × 650 | 18 |
| `panel_rear.dxf` | 498 × 650 | 25 + cable slot |
| `panel_door.dxf` | 497 × 648 | 10 |
| `panel_lid.dxf` | 504 × 496 | 6 |

**Prints** (in this STL folder: `stl/enclosure/`):

| Batch | File | Contents | Time | Filament |
|---|---|---|---|---|
| 12 | `batch12_enclosure_a_petg_hs.gcode.3mf` | 8 side frame gussets, 2 front frame gussets | 9h 08m | 241 g |
| 13 | `batch13_enclosure_b_petg_hs.gcode.3mf` | 4 rear frame gussets, 4 rear standoffs, 3+3 hinge leaves, 2 handles (4 mm brim) | 10h 21m | 258 g |
| 14 | `batch14_enclosure_c_petg_hs.gcode.3mf` | 8 side standoffs, 4 corner brackets, 4 lid corners, 2 magnet catches, PC4 grommet, cable grommet | 4h 42m | 108 g |

Enclosure total: **about 24 h and 608 g**.

| Part | Qty | Where | Hardware each |
|---|---:|---|---|
| `enc_gusset_side` (9 mm) | 8 | Every side-face frame joint (top and bottom, front and back) | 4× M5×10 + T-nut (2 in the vertical, 2 in the rail); 2× M3×10 button head + nut through the panel. The nuts go in hex pockets on the back of the web, reached from inside the frame |
| `enc_gusset_rear` (36 mm: base plate, posts and rib) | 4 | Rear frame joints | Same |
| `enc_gusset_front` (5 mm, no panel) | 2 | Bottom front joints | 4× M5×10 + T-nut |
| `enc_standoff_side` (9 mm) | 8 | Middle of each side vertical + top/bottom rail centres | M5×10 + T-nut into the slot (fit it before the panel), 2× M3×10 button head + nut through the panel |
| `enc_standoff_rear` (36 mm) | 4 | Middle of each rear vertical + top/bottom rail centres | Same |
| `enc_corner_bracket` | 4 | Inside the rear corners above the frame (Z +45 / +90), joining side to rear | 2× M3×10 + nut |
| `enc_lid_corner` | 4 | Under the lid corners; they locate it, and the front two stop the door | M3×16 from the top + nut |
| `enc_hinge_side` / `enc_hinge_door` | 3 + 3 | Left front corner, outside | Pin M3×50 + nut; 2× M3×10 + nut per leaf |
| `enc_magnet_catch` | 2 | Front face of the front-right vertical | M5×10 + T-nut; 10×3 mm magnet glued in. Door side: M3×10 + **steel** M5 washer + nut |
| `enc_handle` | 2 | Door (right edge) + lid (centre) | 2× M3×12 from inside into captive nuts |
| `enc_pc4_grommet` | 1 | Rear panel, top centre: PTFE/PC4 tube to the toolhead | 2× M3×10 + nut |
| `enc_cable_grommet` | 1 | Rear panel, bottom centre: cables to the electronics | 2× M3×10 + nut |

### Buy (enclosure)
| Qty | Item | Store / SKU | Unit | Total |
|---:|---|---|---:|---:|
| 1 sheet | 3 mm clear acrylic 1220 × 2440, laser-cut from the 5 DXFs | Laser-cutting shop (quote; usually sheet + cutting) | — | — |
| 70 | M5 spring T-nut | Flux B03D71 | 5 | 350 |
| 7 packs | M5×10 SHCS | Flux 24482 | 12 | 84 |
| 74 | M3×10 **button head** (outside screws; SHCS also works) | Ampere / LampaTronics (counter) | — | — |
| 4 | M3×12 SHCS | Flux 25683 (1 pack) | 12 | 12 |
| 4 | M3×16 SHCS | counter (Flux has none) | — | — |
| 3 | M3×50 SHCS (hinge pins) | counter | — | — |
| 9 packs | M3 hex nut (85 needed) | Flux 24566 | 5 | 45 |
| 2 | 10 × 3 mm neodymium disc magnet | Ampere / Uge-One (counter) | — | — |
| 2 | Steel M5 flat washer | counter | — | — |
| | | | **Flux part** | **≈ 491 EGP** + acrylic + counter items |

### Build notes (enclosure)
1. **Order:** square the frame first. Then put T-nuts in the slots and bolt on the gussets (they lock the frame square) and the standoffs (M5 from the panel side, through the counterbore), then hang the side panels and the rear panel. Fit the corner brackets above the frame, then the hinges, the door and the catches.
2. **Acrylic:** keep the protective film on until assembly. Don't over-tighten the M3s; snug is enough, or the acrylic will crack. Nylon washers under the button heads help.
3. **Door:** with the catches mounted, adjust the washer-and-nut stack on the door so the door closes onto the magnets. The front lid corners stop the door 1 mm inside.
4. **Electronics:** the rear bay between the frame and the rear panel is 36 mm deep. That's enough for a mainboard mounted flat on the rear 2020s, but not for a PSU. Keep the PSU outside or under the printer, and run cables through the cable grommet.
5. **Filament:** keep the spool and extruder outside at the back. The PTFE tube goes through the PC4 grommet in the rear panel, 90 mm above the frame top, and there is room for a 150 mm loop under the lid.
