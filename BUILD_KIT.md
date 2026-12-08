# Build Kit — Assembly

What to print and buy (sliced plates, priced shopping list, fastener counts): [PARTS_LIST.md](PARTS_LIST.md).

**Building the 200 mm variant?** This guide describes the 300 mm build; read [§ 200 mm build](#200-mm-build-changes-to-this-guide) at the end for every number that changes.

Toolhead (Rev 20.5): **E34M1** (EVA 3 for Mercury One.1 by Jonathan Harper, CC BY-NC-SA 4.0): Front (basic) + 2 belt grabbers, Top (sensorless, no endstop), Rear Inlet (single 5015) and Dual Horns, **remixed for hardware sold in Egypt**: the Front's and Horns' insert holes are re-bored for Flux's M3 × 4.25 OD inserts, and every screw is a length Flux stocks. This repo adds 3 parts: a **hotend mount** for your existing **CR-10 heatsink + bimetal heatbreak + Volcano block** (50 W / 24 V heater, metal-cased NTC 100K, 0.4 Volcano CHT nozzle) with the 4010 on its face (7.3 mm wire-exit headroom arch under a 1.6 mm heat shield, front-right cable rib with zip-tie loops, exhaust out the Front's rear honeycomb), an **M12 probe mount** on the Front's ABL side holes, and a **Bowden cap** that clamps the PTFE tube (no PC4 fitting) with deck-edge zip-tie ears. Bowden extruder. Homing: sensorless X/Y (TMC2209/2226 in UART mode with DIAG wired) onto printed stops.

---

## 1. Before you start
- Print the batches in order ([PARTS_LIST §1](PARTS_LIST.md#1-print-bambu-x1c-petg-hs-textured-pei)); each holds the parts for the next stage.
- **Frame (Rev 20.6):** 460 × 440 × 420 outside (420 × 400 internal; X sized so the nozzle spans the 310 mm bed plate), all from the original kit (4× 500, 4× 440, 6× 400 — 5 cuts, one 500 spare, no aluminium bought). **Top layer (Mercury):** 2× **440 Y members run through the corners** (kit 440s), 2× **420 X members** between them (2× kit 440s cut by 20). **Bottom layer:** 2× **420 X members** (2× 500s cut by 80) and 2× **400 Y members** (kit 400s), both fitted between the uprights. **Uprights:** 4× **400** (kit 400s) run full height from the floor to the underside of the top Y members. **X beam:** 420 (1× 500 cut by 80). One 500 is spare. Re-tap the cut ends if your joints screw into the profile ends; top-rear corners **must** use tapped-end blind joints (no internal corner L-brackets, since the Y bumpers reach `Y +199.85`). With the Z motors hanging below the frame, Z travel is ≈ 286 mm. Square the frame (equal diagonals) before fitting anything.
- **Material:** everything prints in **PETG-HS**. With the Volcano block clocked facing forward, the Dual Horns sit `9.98 mm` away bare (`7.98 mm` with a 2 mm silicone sock); still **fit the silicone sock** and run the 7a heat check. If the horns' outlets droop, reprint the Dual Horns in ASA.

---

## 2. Gantry and toolhead
1. **Cutting rails:** cut 500 → 375 mm (1×, 15 holes) and 500 → 350 mm (2×, 14 holes each) with a cut-off disc, keeping the carriage off the rail. Deburr, then clean with IPA. The hole pitch is 25 mm, so cutting at 375 / 350 leaves 12.5 mm end distances.
2. **Loading carriages:** slide each MGN12H block straight from its plastic dummy rail onto the steel rail, end to end. Never let the block come off a rail without one inside it, or the balls fall out. Grease after loading. When bolting the X-joint bottoms to the Y carriages (`8× M3×8`), fit 1–2 M3 washers under each head so the screws do not bottom in 3.5 mm blind MGN12H holes.
3. **Inserts:** all inserts are Flux's **M3 × 4.25 OD × 4 mm** (SKU 25583). 8 go in the sleeved X-joint bottoms (3 each) and front towers (1 each); the bore check is [`docs/img/flux425_bores_and_shims_proof.png`](docs/img/flux425_bores_and_shims_proof.png). The toolhead takes 25: 14 in the remixed E34M1 Front, 1 in the Dual Horns, 10 in the hotend mount (step 6); its holes are Ø3.95. Press each in with the iron until flush, never proud. **Don't print the toolhead from the original E34M1 STLs:** their Ø4.7 holes are for 5 mm Voron inserts, which aren't sold locally.
4. **Shims:** each single idler stack is 3 washers + 2 bearings (10.7 mm in an 11.2 mm pocket); each double stack is 5 washers + 4 bearings (20.5 mm in 21.2 mm). Use the Uge-One **0.9 mm** M5 washers.
   - That leaves 0.5-0.7 mm of float, which is normal; tighten the pin so the stack can't rattle, and check that both bearings still spin freely.
   - The washers' 10 mm OD covers part of the bearing shields. If a bearing drags, swap that washer for a printed one: `stl/toolhead/m5_idler_shims_x32.stl` (1.0 mm, 8 mm OD) is still in the repo.
   - **Don't use 1.25 mm washers** (Flux 25384): 3 of them + 2 bearings is 11.75 mm, which won't fit the 11.2 mm pocket.
5. **M12 probe:** it sits in its own mount on the Front's left (ABL) side, 28.5 mm left of and 14.66 mm in front of the nozzle, tight against the Front's front-left corner; check it has enough thread to reach 1.5-2.0 mm above the nozzle tip. Klipper offset: `x_offset: -28.5`, `y_offset: -14.66`.
6. **Toolhead (Rev 20.5: E34M1 + 3 own parts):** follow E34M1's own assembly guide for its parts; the order below fits our mounts in.
   - **Screw lengths matter.** The sim checks every screw's full length and thread engagement (27/27), E34M1's joints included. Ours: hotend-mount side **M3×8** ×4, heatsink **M3×16** ×2 (fits both 10 mm and 12 mm CR-10 heatsinks), 4010 **M3×16** ×4, probe plate **M3×8** ×2, probe clamp **M3×8** + nut (radial), Bowden cap **M3×8** ×4 + pinch **M3×12** + nut. E34M1's, with the lengths sold here: Top to carriage M3×8 ×4, core **M3×40** ×4 (E34M1: M3×45; 3.2 mm thread in the insert), horns to Rear Inlet **M3×8** ×1 and belt grabbers **M3×8** ×4 (E34M1: M3×6; the extra 2 mm goes into the existing clearance bores), 5015 M3×20 + washer. Skip E34M1's optional lock washers: they shorten the engagement.
   - **Inserts first:**
     - E34M1 Front: 14 (E34M1's insert map); Dual Horns: 1 (rear tab, for the horns-to-Rear-Inlet screw).
     - Hotend mount: 2 behind the heatsink seat (Y faces, X ±7), 4 in the side walls (2 per side, horizontal), 4 in the 4010 face.
     - Probe mount: 1× M3 nut into the pocket at the back of the clamp's bore (pressed in from the bore, before the probe). Bowden cap: 1× M3 nut into the pinch pocket (pressed in from +X).
   - **Order:**
     1. Top onto the carriage (4× M3×8). Belts into the grabbers, grabbers into the Front (per E34M1).
     2. Hotend into the mount from below (coupler up through the mount's roof, **heatsink set screw facing front**, and **clock the asymmetric `20 × 11.5 × 20 mm` Volcano block so its longer heater-cartridge/thermistor end faces forward (`−Y`)** — `9.98 mm` clear of Dual Horns bare, `7.98 mm` with 2 mm sock; fit the silicone sock): 2× **M3×16** through the heatsink's top block into the seat inserts.
     3. **Mount up into the Front from below, before the Dual Horns go on** (the sim checks this path: 0 mm clash over 60 mm). 4× **M3×8** through the Front's side walls into the mount's side inserts.
     4. Rear Inlet with the 5015 (M3×20 + washer), then the Front onto the Top/Rear Inlet with the 4× **M3×40** core screws (per E34M1).
     5. Dual Horns on (**M3×8** through the Rear Inlet into the horns' insert). Check A on [`docs/img/toolhead_check_dims.png`](docs/img/toolhead_check_dims.png): nozzle tip **0.96 mm** below the horns (≥ 0.5; if less, the heatsink isn't fully up in its seat).
     6. Probe mount onto the Front's left face: 2× **M3×8** into the ABL inserts (heads on the plate's outer face; the lower one sits in a pocket in the web). Push the probe up through the open C-clamp from below, set B (tip 1.5-2.0 mm above the nozzle, feeler gauge), then snug the radial **M3×8** gently from the outside until its tip presses the probe onto the clamp's lips (do not over-torque against the plastic clamp pocket; the screw head stays ≈ 1.5 mm proud).
     7. Wiring (step 7), then the 4010 onto the mount face: 4× **M3×16** into the inserts (route its fan cable out top-right to the cable rib).
     8. Bowden cap onto the Front's deck: 4× **M3×8** into the drive-mount inserts. Push the PTFE tube down through it into the heatsink coupler, then tighten the pinch (M3×12 + nut; the rear relief groove lets the jaws close firmly with light torque) until the tube can't be pulled out by hand.
   - X travel is symmetric (±155.25 mm, 310.5 mm total across the 310 mm bed plate). The toolhead clears the rear stepper bodies by 5.0 mm.
   - **Hotend service:** pinch off the PTFE, snip the hotend/4010 cable ties at the front-right rib (the Bowden-cap deck zip-tie tunnels are side-accessible without unbolting the cap), 4010 off (4× M3×16), Dual Horns off, 4 side M3×8 out, and the mount with the hotend drops out below. The probe stays put; re-check the Z offset after refitting.
7. **Hotend & wiring:**
   - **Clocking:** turn the CR-10 heatsink so its **set screw faces front (`−Y`)**, and orient the asymmetric `20 × 11.5 × 20 mm` **Volcano heater block so the heater cartridge & thermistor end faces forward (`−Y`)** (opposite the shorter nozzle end; `9.98 mm` clear of Dual Horns bare, `7.98 mm` with 2 mm sock). Rear (`+Y`) or sideways (`±X`) clocking clashes with the Front / Dual Horns.
   - The design assumes the usual 2 mm gap between heatsink and heater block (nozzle tip 54 mm below the heatsink top). If yours differs, check A (step 6.5).
   - **Toolhead cable path:** let the vertical heater-cartridge and thermistor leads bend gently right (`+X`) inside the hotend mount's **7.3 mm bottom-front wire-exit arch** (below the 1.6 mm PETG-HS heat shield), route them straight up the **front-right vertical cable rib** through its **2 Y-through zip-tie loops** (ahead of the right-side screws and beside the 4010), gather the 4010 fan lead at the upper loop, pass through the **Bowden cap's right deck-edge zip-tie ear**, and zip-tie through `e34m1_top`'s right cable slots back to the **rear split-loom arm** (Batch 7; bolted to the top-rear 2020 with **1× M5×10** on the 5.5 mm rear tab + **1× M5×12** on the 8 mm top tab + **2× M5 T-nuts**, placed off-center at `X ≈ ±30..50 mm` so it clears the center top-rear `enc_standoff_rear`). Mirror the **M12 probe** cable up the left side via the Bowden cap's left deck ear and `e34m1_top`'s left slots. Leave a service loop at the block so no wire pulls thermally or mechanically on the cartridge or glass-bead thermistor.
   - Klipper: `sensor_type: Generic 3950` for the NTC 100K cartridge; run `PID_CALIBRATE HEATER=extruder TARGET=250`. Start PETG-HS at about 18-20 mm³/s max volumetric speed and raise it after a flow test.
7a. **Prototype & acceptance tests (before relying on the toolhead):**
   1. **First prototype:** print plate 5; fit the real hotend, 4010, 5015, probe, inserts and screws. Check every screw clamps tight (no bottoming), the mount slides up into the Front freely, and the toolhead clears the beam along the full X travel.
   2. **Cooling:** print a small overhang/bridge coupon at 4 rotations (0/90/180/270°) at a fixed fan speed.
   3. **Stiffness:** with a dial gauge on the nozzle tip, push sideways (X and Y) with a fixed load, cold, hot (250 °C, 10 min), and after removing/refitting the hotend. Readings should repeat within ±0.02 mm.
   4. **Heat check:** measure A and B cold and again after **1 h at 250 °C with the part-cooling fan off**. A must stay ≥ 0.5 mm and the horns' outlets must not droop; if they do, reprint the Dual Horns in ASA.
8. **Homing and stops:** the Y bumpers (Batch 6) are the sensorless Y hard stops; the **X stop blocks** (Batch 6, left and right) are the X hard stops. Bolt each X stop block to the **front face of the X beam** with 1× **M5×8 SHCS** (Flux 24164) + drop-in T-nut. Its head stands 2 mm proud of the block, 2.2 mm from the belts (checked in the sim); don't use M5×10, which would run 7 mm into the slot and may bottom, outer end 3.5 mm in from the X-joint (block end at frame X ±192); the E34M1 Top's flat side hits its bumper at nozzle X ±156.25, with 1 mm to spare to the carriage and 8.55 mm of X rail remaining. **Y rails:** mount them at frame **Y −160..+190** (4.5 mm further forward than Rev 18), i.e. **60 mm from the front end of each 440 mm Y member and 30 mm from its rear end**, so the Rear Inlet clears the rear stepper mounts. The Y bumpers are braced on the stepper towers' front face (Y +195). If your board can't do sensorless homing, the stock `stl/zerog_m1_1/y_endstop.stl` (microswitch + 2× M3×8 + 2 T-nuts) covers Y.
9. **Belt loop:** cut each belt to **1.90 m** (1782.6 mm path between the grabbers + ≈ 30 mm in each grabber + ≈ 30 mm spare per end), fit one end, route, tension, then trim. Both loops take 3.8 m of the 5 m.
10. **Nozzle brush (Batch 7, optional — legacy 480 mm frame + 300 mm bed only; skip on Rev 20.6):** on the **Rev 20.6 (`460 mm`) frame**, the −X stop sits at `bed X −6.25` (300 mm bed) / `−1.25` (310 mm bed), leaving no room left of the bed for the 14 mm brush bracket (`bed X −15..−1`). Skip Batch 7's brush parts on Rev 20.6 unless you mount the brush elsewhere inside reachable XY (retained in Batch 7 only for legacy `480 mm` frames on a `300 mm` bed mounted to a 2020 bed frame).
   - Legacy 480 mm setup: cut the brass brush's head off its handle (keep about 35-40 mm). Clamp it in the holder channel (fits heads up to 12 mm wide) with 2× M3×12 into the drop-in nuts.
   - Bolt the base's plate to the **outside face of a bed-frame 2020** (2x M3x8 + T-nuts, slots give 23 mm of height adjustment). The gusset goes on the side away from the extrusion.
   - Fix the holder to the shelf with 2x M3x16 + washer + nut. The cross-shaped foot lets the channel run along Y whether the extrusion runs along Y (side rail) or along X (front rail).
   - The plate must not sit over the bed: this needs the bed plate's left edge at bed X >= -1 (a 300 mm plate on a `480 mm` frame). A 310 mm plate or the Rev 20.6 `460 mm` frame leaves no room on the left, and the Rev 20 Z axis mounts the bed directly on 4 printed arms without a 2020 bed frame.
   - **Height:** the shelf sits 8-31 mm above the top of the extrusion, and the bristle tips about 20 mm above the shelf. Set the **bristle tips flush with the bed surface** (straightedge across). While wiping, the probe (28.5 mm left of the nozzle, tip 1.5 mm above the bristles) passes outside the brush; the Z bed holders below it sit about 43 mm under the bed surface.
   - **Klipper:** add [`klipper/clean_nozzle.cfg`](klipper/clean_nozzle.cfg) (requires `[respond]` in `printer.cfg`), set `[stepper_z] position_min: -1.0`, and enter your measured `brush_x`, `brush_y0` and `brush_y1`. Start with `wipe_z: -0.5` (nozzle 0.5 mm into the bristles; the Dual Horns stay about 0.46 mm above them). Call `CLEAN_NOZZLE` in `PRINT_START` after heating, before the purge line.

---

## 3. Z axis (new, `cad/z_axis.py`)

Per side, in one line along Y on the inner face of the left/right 2020s: **8 mm rod — TR8x8 lead screw — 8 mm rod**. The rods are **240 mm apart**, matching the 310 mm bed's 240 × 240 mounting holes, with the screw in the middle, 30 mm in from the frame (X ±180; the bed edge is at ±155). Both sides use the same parts (rotate 180°). The two Z motors stay on one driver (wired in parallel).

| Part (`stl/z_axis/`) | Per side | Total | Hardware each |
|---|---:|---:|---|
| `z_rod_holder` (top and bottom, all the same way up: the bottom ones' clamp blocks hang **below** the bottom 2020) | 4 | 8 | 2× M5×10 + T-nut, 2× M3×20 + nut (pinch, +y counterbored) |
| `z_motor_mount` (shelf flush with the underside of the bottom 2020; the motor hangs **below the frame**, shaft up) | 1 | 2 | 2× M5×10 + T-nut, 4× M3×12 into the motor |
| `z_screw_top_holder` (608ZZ pocket, opens downward) | 1 | 2 | 2× M5×10 + T-nut (poke out the 0.2 mm print bridge) |
| `z_bed_holder` (2× LM8LUU + brass nut) | 1 | 2 | 4× M3×20 + nut (bearing pinch), 4× M3×16 + nut (brass nut, upward from below) |
| `z_bed_arm` (bolts beside each bearing, carries one bed corner; 10 mm pad clears Ø60 mm leveling knobs) | 2 | 4 | 2× M5×20 + M5 nut into the holder (nut in the side slot, 2 mm tip clearance); 1× M4×40 + spring + knob from the bed |
| `frame_foot` (**65 mm** tall L-foot: the motors hang 55 mm below the frame) | — | 4 | 2× M5×12 + T-nut (58 mm deep counterbore from below; poke out the 0.2 mm print bridge; needs a ≥ 65 mm long 4 mm hex key) |

Prints: batches 8–11 in [PARTS_LIST](PARTS_LIST.md) (print batch 8 twice).

**Checked:** no part needs supports. With the bed at its highest point (nozzle on the bed), the bed holder and arms clear the top holders by 3.15 mm (`ARM_RISE = 13.5`). Everything at the top that sticks inward past the 2020 stays below Z −46.35; the toolhead never goes lower than −30.5.

Hardware to buy is in [PARTS_LIST §3](PARTS_LIST.md#3-buy--consolidated-by-store). Reused: your 2 Z NEMA17s (anything up to 48 mm long fits above the floor on the 65 mm feet) and your bed's 4× M4 screws, springs and knobs (no bed frame needed).

### Build notes (Z axis)
1. **Measure first:** the 240 mm bed-hole spacing comes from seller listings for the common 310 × 310 bed, so check yours with calipers. `BED_HOLE` in `cad/z_axis.py` changes the bearing spacing.
2. **No bed frame:** the bed bolts straight to the 4 arms. Each M4×40 goes down through a bed corner hole, through a spring, through the 10 mm arm pad (hole at X ±120, clears Ø60 mm thumbwheels flush underneath), and a knob under the pad sets the level. The checks assume the bed top sits 13 mm above the pads (3 mm plate + 10 mm compressed spring). If yours sits higher, set `BED_ABOVE_ARM` to match; more height only adds clearance. Check that your bed's holes are M4 (the arm hole is 4.5 mm).
3. **Cut lengths:** for `H` = 380 mm (the vertical distance from the underside of the top side 2020 to the top of the bottom side 2020, with motors and bottom rod clamps hanging below the frame): **rods 426 mm** (from the bottom of the lower clamp block, 52 mm under the bottom 2020's top, to the top of the upper one) and **lead screws ≈ 372 mm** (12 mm into the coupler, 6 mm into the 608). Poke out the 0.2 mm sacrificial bridge layers in `z_screw_top_holder` and `frame_foot`. Z travel ≈ 286 mm (`position_max: 285`).
4. **Order:**
   - Fit the frame feet first (the motor and bottom rod clamps hang below the frame; needs a ≥ 65 mm long 4 mm hex key), then the bottom rod holders (clamp block down, below the 2020) and the motor mount, then the motor from below (4× M3×12 down through the shelf; add a washer if your NEMA17 taps are ≤ 4.5 mm deep).
   - Fit the bed holder on the rods, and bolt the brass nut under the tab with 4× **M3×16 upward from below** (nuts on top of the tab, so screw shanks do not hit the coupler).
   - Bolt the 2 arms to the holder (M5×20, nuts dropped into the side slots), then set the bed on the 4 arms with springs and knobs.
   - Fit the top rod holders and the 608 holder last.
   - Line everything up with the rods, then tighten the pinch screws.
5. **Keeping both sides level (one driver):** with both motors unpowered, turn each lead screw by hand until the bed is level side to side, then power on. Re-check after any crash.
6. **Nozzle brush conflict:** on the Rev 20.6 `460 mm` frame, the −X stop is at `bed X −6.25` (300 mm bed) / `−1.25` (310 mm bed), leaving no room on the left for the 14 mm brush bracket (`bed X −15..−1`) — skip Batch 7's brush parts unless the brush is mounted elsewhere inside reachable XY.

## 4. Enclosure (new, `cad/enclosure.py`)

3 mm clear acrylic all round, a full-height door hinged on the left with magnetic catches, a lift-off lid, and an open bottom (the Z motors hang below the bottom 2020s). Made for PETG/PLA: passive, no heater or filter; leave the door ajar for PLA in hot weather. Picture and panel drawings: `docs/img/enclosure.png`.

**Size:** 484 × 496 × 573 mm (W × D × H, lid included), plus the 65 mm feet. The panels stand off the frame to clear the Mercury parts. The clearances were measured from the gantry model:

| Panel | Inner face | Closest part | Gap |
|---|---|---|---|
| Sides | X ±239 | X-joints (X ±233.5) | 5.5 mm |
| Rear | Y 256 | Rear stepper mounts and XY motors | 4 mm |
| Door | Y −234 | Front tension plates (Y −224) | 10 mm |
| Lid | Z +130 (150 mm above the frame) | XY motors (top ≈ +74; the Bowden cap top is at +58, leaving 72 mm for the PTFE bend) | 56 mm |

**Frame stiffening:** every frame joint the panels cover now has a gusset corner bracket. There are 12 in all, 4 on each side face and 4 on the rear. Each one bolts into both the vertical and the rail with 2 M5 each, and also holds the panel. The 2 bottom front joints get flat brackets. The top front joints are taken by the Mercury tension plates.

**Checked:** no part hits the frame, gantry, motors or panels. All 82 M3 screw holes (plus the 12 mm PC4 pass-through) in the panels line up with a printed part. The 2 door holes for the catch washers have no part behind them, by design. The door swings a full 180° with no collision. No part needs supports.

**Acrylic panels** (`dxf/enclosure/`, also inside the zip as `acrylic_panels_dxf/`): take them to a laser-cutting shop. All holes are in the files (M3 = 3.4 mm, PC4 = 12 mm, cable slot 64 × 24), drawn as seen from outside. All 5 panels fit on one 1220 × 2440 sheet: the two sides together, then the rear and door together, then the lid.

| File | Size (mm) | Holes |
|---|---|---|
| `panel_side_left.dxf` | 496 × 570 | 24 (includes the hinges) |
| `panel_side_right.dxf` | 496 × 570 | 18 |
| `panel_rear.dxf` | 478 × 570 | 25 + cable slot |
| `panel_door.dxf` | 477 × 568 | 10 |
| `panel_lid.dxf` | 484 × 496 | 6 |

Prints: batches 12–14 in [PARTS_LIST](PARTS_LIST.md) (STLs in `stl/enclosure/`).

| Part | Qty | Where | Hardware each |
|---|---:|---|---|
| `enc_gusset_side` (9 mm) | 8 | Every side-face frame joint (top and bottom, front and back) | 4× **M5×8** + T-nut (2 in the vertical, 2 in the rail); 2× M3×10 button head + nut through the panel. Poke out the 0.2 mm M3 print bridge; push the nuts into the back hex pockets from inside the frame |
| `enc_gusset_rear` (36 mm: base plate, posts and rib) | 4 | Rear frame joints | 4× M5×10 + T-nut; 2× M3×10 button head + nut (side-entry nut slots near the panel end) |
| `enc_gusset_front` (5.5 mm, no panel) | 2 | Bottom front joints | 4× M5×10 + T-nut |
| `enc_standoff_side` (9 mm) | 8 | Middle of each side vertical + top/bottom rail centres | **M5×8** + T-nut into the slot (poke out the 0.2 mm bridge; fit it before the panel), 2× M3×10 button head + nut through the panel |
| `enc_standoff_rear` (36 mm) | 4 | Middle of each rear vertical + top/bottom rail centres | M5×10 + T-nut (poke out the 0.2 mm bridge; fit before the panel), 2× M3×10 button head + nut |
| `enc_corner_bracket` | 4 | Inside the rear corners above the 48 mm motors (`Z +84.5 / +107`), joining side to rear | 2× M3×10 + nut |
| `enc_lid_corner` | 4 | Under the lid corners; they locate it, and the front two stop the door | M3×16 from the top + nut |
| `enc_hinge_side` / `enc_hinge_door` | 3 + 3 | Left front corner, outside | Pin M3×50 + nut; 2× M3×10 + nut per leaf |
| `enc_magnet_catch` | 2 | Front face of the front-right vertical | **M5×8** + T-nut (poke out the 0.2 mm bridge); 10×3 mm magnet glued in. Door side: **M3×8** + washer under head (optional) + **steel** M5 washer + nut |
| `enc_handle` | 2 | Door (right edge, below upper catch) + lid (centre) | 2× M3×12 from inside into captive nuts |
| `enc_pc4_grommet` | 1 | Rear panel, top centre: PTFE/PC4 tube to the toolhead | 2× M3×10 + nut |
| `enc_cable_grommet` | 1 | Rear panel, bottom centre: cables to the electronics | 2× M3×10 + nut |

Hardware to buy is in [PARTS_LIST §3](PARTS_LIST.md#3-buy--consolidated-by-store).

### Build notes (enclosure)
1. **Order:** square the frame first. Then put T-nuts in the slots and bolt on the gussets (they lock the frame square) and the standoffs (M5 from the panel side, through the counterbore), then hang the side panels and the rear panel. Fit the corner brackets above the frame, then the hinges, the door and the catches.
2. **Acrylic:** keep the protective film on until assembly. Don't over-tighten the M3s; snug is enough, or the acrylic will crack. Nylon washers under the button heads help.
3. **Door:** with the catches mounted, adjust the washer-and-nut stack on the door so the door closes onto the magnets. The front lid corners stop the door 1 mm inside.
4. **Electronics:** the rear bay between the frame and the rear panel is 36 mm deep. That's enough for a mainboard mounted flat on the rear 2020s, but not for a PSU. Keep the PSU outside or under the printer, and run cables through the cable grommet. Orient the rear A/B stepper motor JST connectors inward (±X) or forward (−Y) so they clear the rear panel (7 mm gap behind the motor bodies).
5. **Filament:** keep the spool and extruder outside at the back. The PTFE tube goes through the PC4 grommet in the rear panel (110 mm above the frame top, 40 mm below the lid), with 72 mm vertical clearance above the Bowden cap.

---

## 200 mm build: changes to this guide

Numbers from [`cad/variants.py`](cad/variants.py) and [`sim/report_200.json`](sim/report_200.json) (`all_clear`). Everything not listed here is identical. BOM and cut table: [PARTS_LIST_200.md](PARTS_LIST_200.md).

| Step | 300 mm | 200 mm |
|---|---|---|
| Frame outside (§ 1) | 460 × 440 × 420 | **360 × 340 × 340** (320 × 300 internal): top Y 2× 340, top X 2× 320, bottom X 2× 320, bottom Y 2× 300, uprights 4× **320** (kit 400s cut by 80), X beam 320 |
| Cut rails (step 1) | 375 (15 holes) + 2× 350 (14 holes) | **275 (11 holes) + 2× 250 (10 holes)**, from three 500 mm rails (275 + 250 does not fit one rail) |
| Y rail position (step 8) | frame Y −160..+190 | **frame Y −110..+140**: still 60 mm from the front end and 30 mm from the rear end of each (now 340 mm) Y member |
| X stop block outer end (step 8) | frame X ±192 | **±142**; the carriage hits it at nozzle X ±106.25 (300: ±156.25), same 1.0 mm and 3.5 mm margins |
| Y bumpers / stepper-tower front face | Y +199.85 / +195 | **Y +149.85 / +145** (everything at the rear moves 50 mm forward; the Y-plus stop contact is at beam Y 111.35) |
| Belt (step 9) | 1.90 m per loop | **1.50 m** per loop (path 1.383 m); both loops use 3.0 m of the 5 m |
| Z rods / lead screws (Z section) | 426 / ≈ 372 | **346 / ≈ 292**; Z travel ≈ 206 mm (`position_max: 205`) |
| Printed Z parts | `z_bed_holder` ×2, `z_bed_arm` ×4 | **`z_bed_holder_200` ×2, `z_bed_arm_200` ×4** (plates 15 and 16 replace 8 and 11) |
| Bed | 310 × 310 plate, M4 × 40 screws, 240 mm holes | 214 × 214 plate, **M3 × 40 screws**, 209 mm holes, knobs up to Ø 20 mm |
| Acrylic | `dxf/enclosure/` | `dxf/enclosure_200/` (sides 396 × 490, rear 378 × 490, door 377 × 488, lid 384 × 396) |
| Klipper | `printer.cfg` | `printer_200.cfg`: X −6.25..205, Y 0..194.5, bed centre 100,100, mesh 10,10 .. 174,176 |

Printable area is about 200 × 194 mm (nozzle Y reach −117.89..+76.21 against a 214 mm plate). The Z arm clearance is checked by `cad/z_clearance.py`: with the bed at the nozzle, the 200 arm clears the top rod clamp by 4.5 mm and the lead-screw top holder by 3.5 mm (300 build: 4.0 and 3.0 mm).
