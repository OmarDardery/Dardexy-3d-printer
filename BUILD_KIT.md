# Build Kit — Assembly

What to print and buy (sliced plates, priced shopping list, fastener counts): [PARTS_LIST.md](PARTS_LIST.md). Toolhead interfaces: [MODULES.md](MODULES.md).

Toolhead: this repo's own toolhead (Rev 16: top mount (carriage block + core), heatsink mount, heatsink fan mount, probe mount, blower mount, part-cooling duct), built around your existing hotend: **CR-10 heatsink + bimetal heatbreak + Volcano block**, 50 W / 24 V heater, metal-cased NTC 100K thermistor, 0.4 Volcano CHT nozzle. Also reused: M12 probe, 4010 fan and 5015 blower. Homing: sensorless X/Y (TMC2209/2226 in UART mode with DIAG wired).

---

## 1. Before you start
- Print the batches in order ([PARTS_LIST §1](PARTS_LIST.md#1-print-bambu-x1c-petg-hs-textured-pei)); each holds the parts for the next stage.
- **Material:** everything prints in **PETG-HS**. The duct (3.1 mm from the heater block), blower mount (≈ 5 mm) and fan mount are near PETG's ≈ 80 °C softening point, so the **silicone sock is mandatory**, run the sag check in BUILD_KIT 7a, and keep a spare duct.

---

## 2. Gantry and toolhead
1. **Cutting rails:** cut 500 → 400 mm (1×) and 500 → 350 mm (2×) with a cut-off disc, keeping the carriage off the rail. Deburr, then clean with IPA. The hole pitch is 25 mm, so cutting at 400 / 350 leaves 12.5 mm end distances.
2. **Loading carriages:** slide each MGN12H block straight from its plastic dummy rail onto the steel rail, end to end. Never let the block come off a rail without one inside it, or the balls fall out. Grease after loading.
3. **Inserts:** 8 M3 inserts go in the sleeved X-joint bottoms (3 each) and front towers (1 each); the bore check is [`docs/img/flux425_bores_and_shims_proof.png`](docs/img/flux425_bores_and_shims_proof.png). 4 M4 inserts go in the toolhead's carriage block (front face, horizontal holes Ø5.6 × 8.6): press them in with the iron until flush with the face, never proud, or the belts won't clamp evenly. The toolhead's M3 inserts are listed in step 6; only the fan mount's 4010 nuts and the probe pinch use captive M3 nuts.
4. **Shims:** each single idler stack is 3 washers + 2 bearings (10.7 mm in an 11.2 mm pocket); each double stack is 5 washers + 4 bearings (20.5 mm in 21.2 mm). Use the Uge-One **0.9 mm** M5 washers.
   - That leaves 0.5-0.7 mm of float, which is normal; tighten the pin so the stack can't rattle, and check that both bearings still spin freely.
   - The washers' 10 mm OD covers part of the bearing shields. If a bearing drags, swap that washer for a printed one: `stl/toolhead/m5_idler_shims_x32.stl` (1.0 mm, 8 mm OD) is still in the repo.
   - **Don't use 1.25 mm washers** (Flux 25384): 3 of them + 2 bearings is 11.75 mm, which won't fit the 11.2 mm pocket.
5. **M12 probe:** with the Volcano, the probe sits 8.5 mm lower in the probe mount's clamp, so check it has enough thread. Klipper offset: `x_offset: -28.0`, `y_offset: 0.0`.
6. **Toolhead (Rev 16: 6 modular parts):**
   - **Screw lengths matter.** Every blind hole has a 3.2 mm tip-clearance bore past its insert, and the sim checks every toolhead screw's full length. Don't substitute: 5015 ears and 4010 are **M3×18**; the rest are as listed.
   - **Top mount** = carriage block + core (a 2-piece belt clamp). The **carriage block** bolts on top of the MGN12H; its leg's flat front face is one side of the belt clamp. The **core** is a flat spine with the toothed belt channels. Everything else mounts to the top mount.
   - **Heatsink mount** bolts flat to the core's front face; the **probe mount** (M12) bolts to the heatsink mount's left tab and the **heatsink fan mount** (4010) hangs on the heatsink screws. So the hotend, fan mount + 4010 and probe form one **front unit** held by 4 screws.
   - **Blower mount** is a flat shelf bolted under the carriage block's leg; it carries the 5015 flat, intake down, under the beam.
   - **Part-cooling duct** bolts under the blower mount: it runs forward on the right of the hotend, drops down and turns left into one jet aimed just under the nozzle tip.
   - **Inserts first (M3 unless noted):**
     - Carriage block: 4× M4 in the front face (flush, never proud) + 2 in the leg bottom (blower-mount screws).
     - Core: 4 in the spine front (X ±7 Z 26/34).
     - Heatsink mount: 2 in the heatsink face + 2 in the left tab's front (X −16 Z 25/34, probe mount).
     - Blower mount: 2 in the ears (underside). Duct: 2 in the bosses.
   - **Order:**
     1. Carriage block onto the carriage: 4× M3×8.
     2. 2× M3×10 up through the blower mount's counterbores into the carriage block's leg.
     3. Belts into the core's toothed channels (teeth into teeth). **Cut each end at the channel's inner wall (X ±10, 6 teeth engaged).** 4× **M4×12** from the front into the carriage block; tighten evenly (0.15 mm belt squeeze).
     4. Modules on the core:
        - Probe mount onto the heatsink mount's left tab: 2× M3×10 (can be done on the bench first).
        - Heatsink mount: 4× M3×10 into the spine.
     5. Heatsink against the heatsink mount → fan mount → 2× M3×25 → 4010 fan. Probe into the probe mount.
     6. Duct up under the blower mount, inlet against the blower outlet position; 2× M3×10 down through the blower mount's arm into the duct's bosses.
     7. 5015 under the blower mount (intake down, outlet onto the duct's inlet): 2× **M3×18** up into the ear inserts (M3×20 bottoms out). Foam tape around the outlet/inlet joint.
   - X travel is symmetric (±165 mm). The blower clears the rear stepper bodies by 5.0 mm; its rear edge is at Y 25.4, so don't add anything further back below the beam.
   - **Belt service:** undo the heatsink mount's 4× M3×10 (reachable with everything fitted) and let the front unit (hotend, fan mount, 4010, probe mount, probe) hang on its wires; the 4 M4s are then clear. The carriage block, blower mount, 5015 and duct stay on. The probe never moves relative to the nozzle, so no `PROBE_CALIBRATE` is needed; just re-home and check Z offset with a first layer.
7. **Hotend (Rev 7):**
   - **Heatsink screws:** 2× M3×25 go through the fan mount's bosses (heads under the fan), through the heatsink's top-block holes, into the 2 M3 inserts in the heatsink mount's face. Fit order: heatsink against the heatsink mount → fan mount → screws → 4010 fan last.
   - Turn the heatsink so its **set screw faces the front**; with the fan off you reach it through the fan opening.
   - The design assumes the usual 2 mm gap between heatsink and heater block (nozzle tip 54 mm below the heatsink top). If yours differs, check the duct aim (it should point just below the nozzle tip).
   - Wiring: bundle the heater, thermistor, fan and probe wires with small zip ties, run them up past the heatsink mount and over the carriage block, then back along the umbilical to the rear split-loom arm. **Strain relief:** a ≤ 2.5 mm zip tie goes down one slot in the carriage block's top (X 11), through the tunnel and up the other (X 19), around the bundle. Leave a service loop between it and the hotend so no wire pulls on the heater or thermistor.
   - Klipper: `sensor_type: Generic 3950` for the NTC 100K cartridge; run `PID_CALIBRATE HEATER=extruder TARGET=250`. Start PETG-HS at about 18-20 mm³/s max volumetric speed and raise it after a flow test.
7a. **Prototype & acceptance tests (before relying on the toolhead):**
   1. **First prototype:** print the carriage block, blower mount and duct; fit the real 5015, inserts and screws. Check both screw joints clamp tight (no bottoming), the blower outlet seals onto the duct inlet with foam, and the shelf clears the beam (0.5 mm) along the full X travel.
   2. **Cooling:** print a small overhang/bridge coupon at 4 rotations (0/90/180/270°) at a fixed fan speed. Revise the outlet only if one direction is repeatably worse.
   3. **Stiffness:** with a dial gauge on the nozzle tip, push sideways (X and Y) with a fixed load, cold, hot (250 °C, 10 min), and after removing/refitting the heatsink mount. Readings should repeat within ±0.02 mm.
   4. **Hotend stack:** measure A (nozzle tip → duct lip, design 1.82 mm, ≥ 1.5) and B (sock → duct wall, design ≈ 1.6 mm with a 1.5 mm sock, ≥ 0.8) per [`docs/img/toolhead_check_dims.png`](docs/img/toolhead_check_dims.png), cold and after **1 h at 250 °C with the part-cooling fan off** (sag check: B must stay ≥ 0.8 mm and the duct lip must not droop). If B shrinks, the PETG duct is softening: check the sock, or print the duct in ASA/ABS. If A < 1.5 the heatbreak/nozzle stack is longer than assumed: shim or re-seat before printing.
8. **Homing:** the Y bumpers in Batch 6 are the sensorless hard stops. If your board can't do sensorless homing, the stock `stl/zerog_m1_1/y_endstop.stl` (microswitch + 2× M3×8 + 2 T-nuts) covers Y.
9. **Belt loop:** about 1.84 m each, so 5 m covers both belts with spare.
10. **Nozzle brush (Batch 7):** the only free strip the nozzle can reach is **bed X -15 to -1** (left of the bed), so the brush goes there and wipes along Y.
   - Cut the brass brush's head off its handle (keep about 35-40 mm). Clamp it in the holder channel (fits heads up to 12 mm wide) with 2× M3×12 into the drop-in nuts.
   - Bolt the base's plate to the **outside face of a bed-frame 2020** (2x M3x8 + T-nuts, slots give 23 mm of height adjustment). The gusset goes on the side away from the extrusion.
   - Fix the holder to the shelf with 2x M3x16 + washer + nut. The cross-shaped foot lets the channel run along Y whether the extrusion runs along Y (side rail) or along X (front rail).
   - The plate must not sit over the bed: this needs the bed plate's left edge at bed X >= -1 (a 300 mm plate). A 310 mm plate leaves no room on the left.
   - **Height:** the shelf sits 8-31 mm above the top of the extrusion, and the bristle tips about 20 mm above the shelf. Set the **bristle tips flush with the bed surface** (straightedge across). Higher, and the M12 probe (1.5-2 mm above the nozzle, 28 mm to its left) can hit the brush while printing near the left edge.
   - **Klipper:** add [`klipper/clean_nozzle.cfg`](klipper/clean_nozzle.cfg), set `[stepper_z] position_min: -1.0`, and enter your measured `brush_x`, `brush_y0` and `brush_y1`. Start with `wipe_z: -0.5` (nozzle 0.5 mm into the bristles; the duct lip stays about 0.5 mm above them). Call `CLEAN_NOZZLE` in `PRINT_START` after heating, before the purge line.

---

## 3. Z axis (new, `cad/z_axis.py`)

Per side, in one line along Y on the inner face of the left/right 2020s: **8 mm rod — TR8x8 lead screw — 8 mm rod**. The rods are **240 mm apart**, matching the 310 mm bed's 240 × 240 mounting holes, with the screw in the middle, 30 mm in from the frame (X ±190; the bed edge is at ±155). Both sides use the same parts (rotate 180°). The two Z motors stay on one driver (wired in parallel).

| Part (`stl/z_axis/`) | Per side | Total | Hardware each |
|---|---:|---:|---|
| `z_rod_holder` (top and bottom; flip it for the bottom) | 4 | 8 | 2× M5×10 + T-nut, 2× M3×20 + nut (pinch) |
| `z_motor_mount` (motor hangs under the shelf, shaft up) | 1 | 2 | 2× M5×10 + T-nut, 4× M3×12 into the motor |
| `z_screw_top_holder` (608ZZ pocket, opens downward) | 1 | 2 | 2× M5×10 + T-nut |
| `z_bed_holder` (2× LM8LUU + brass nut) | 1 | 2 | 4× M3×20 + nut (bearing pinch), 4× M3×16 + nut (brass nut) |
| `z_bed_arm` (bolts beside each bearing, carries one bed corner) | 2 | 4 | 2× M5×20 + M5 nut into the holder (nut in the side slot); 1× M4×40 + spring + knob from the bed |
| `frame_foot` (12 mm tall L-foot) | — | 4 | 2× M5×12 + T-nut (counterbored from below) |

Prints: batches 8–11 in [PARTS_LIST](PARTS_LIST.md) (print batch 8 twice).

**Checked:** no part needs supports. With the bed at its highest point (nozzle on the bed), the bed holder and arms clear the top holders by 3.2 mm. Everything at the top that sticks inward past the 2020 stays below Z −46.35; the toolhead never goes lower than −44.

Hardware to buy is in [PARTS_LIST §3](PARTS_LIST.md#3-buy--consolidated-by-store). Reused: your 2 Z NEMA17s (anything up to 48 mm long fits above the 12 mm feet) and your bed's 4× M4 screws, springs and knobs (no bed frame needed).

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

## 4. Enclosure (new, `cad/enclosure.py`)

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

Prints: batches 12–14 in [PARTS_LIST](PARTS_LIST.md) (STLs in `stl/enclosure/`).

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

Hardware to buy is in [PARTS_LIST §3](PARTS_LIST.md#3-buy--consolidated-by-store).

### Build notes (enclosure)
1. **Order:** square the frame first. Then put T-nuts in the slots and bolt on the gussets (they lock the frame square) and the standoffs (M5 from the panel side, through the counterbore), then hang the side panels and the rear panel. Fit the corner brackets above the frame, then the hinges, the door and the catches.
2. **Acrylic:** keep the protective film on until assembly. Don't over-tighten the M3s; snug is enough, or the acrylic will crack. Nylon washers under the button heads help.
3. **Door:** with the catches mounted, adjust the washer-and-nut stack on the door so the door closes onto the magnets. The front lid corners stop the door 1 mm inside.
4. **Electronics:** the rear bay between the frame and the rear panel is 36 mm deep. That's enough for a mainboard mounted flat on the rear 2020s, but not for a PSU. Keep the PSU outside or under the printer, and run cables through the cable grommet.
5. **Filament:** keep the spool and extruder outside at the back. The PTFE tube goes through the PC4 grommet in the rear panel, 90 mm above the frame top, and there is room for a 150 mm loop under the lid.
