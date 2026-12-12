# Build Kit — Assembly

What to print and buy (print batches, priced shopping list, fastener counts): [PARTS_LIST.md](PARTS_LIST.md).

**Building the 200 mm variant?** This guide describes the 300 mm build; read [§ 200 mm build](#200-mm-build-changes-to-this-guide) at the end for every number that changes.

Toolhead (rev 3, own design, see [docs/toolhead_own.md](docs/toolhead_own.md)): 4 printed parts (carrier plate, heatsink shroud that boxes the heatsink in, probe mount, fan duct) plus the 2 stock **E34M1** belt grabbers (© 2023 Jonathan Harper, CC BY-NC-SA 4.0; the duct derives from E34M1's Dual Horns and Rear Inlet). It carries your existing **CR-10 heatsink + bimetal heatbreak + Volcano block** (50 W / 24 V heater, metal-cased NTC 100K, 0.4 Volcano CHT nozzle) with the 4010 on the shroud, a single 5015 at the rear, and an **M12 probe**. Bowden extruder. Homing: sensorless X/Y. **Not yet printed or test-fitted: print plate 5 first and expect small fit changes.**

---

## 1. Before you start
- Print the batches in order ([PARTS_LIST §1](PARTS_LIST.md#1-print-bambu-x1c-petg-hs-textured-pei)); each holds the parts for the next stage.
- **Frame (Rev 20.6):** 460 × 440 × 420 outside (420 × 400 internal; X sized so the nozzle spans the 310 mm bed plate), all from the original kit (4× 500, 4× 440, 6× 400 — 5 cuts, one 500 spare, no aluminium bought). **Top layer (Mercury):** 2× **440 Y members run through the corners** (kit 440s), 2× **420 X members** between them (2× kit 440s cut by 20). **Bottom layer:** 2× **420 X members** (2× 500s cut by 80) and 2× **400 Y members** (kit 400s), both fitted between the uprights. **Uprights:** 4× **400** (kit 400s) run full height from the floor to the underside of the top Y members. **X beam:** 420 (1× 500 cut by 80). One 500 is spare. Re-tap the cut ends if your joints screw into the profile ends; top-rear corners **must** use tapped-end blind joints (no internal corner L-brackets, since the Y bumpers reach `Y +199.85`). With the Z motors hanging below the frame, Z travel is ≈ 321 mm. Square the frame (equal diagonals) before fitting anything.
- **Material:** everything prints in **PETG-HS**; the duct needs supports. Fit the silicone sock on the Volcano block and run the 7a heat check. If the duct's outlets droop, reprint it in ASA.

---

## 2. Gantry and toolhead
1. **Cutting rails:** cut 500 → 375 mm (1×, 15 holes) and 500 → 350 mm (2×, 14 holes each) with a cut-off disc, keeping the carriage off the rail. Deburr, then clean with IPA. The hole pitch is 25 mm, so cutting at 375 / 350 leaves 12.5 mm end distances.
2. **Loading carriages:** slide each MGN12H block straight from its plastic dummy rail onto the steel rail, end to end. Never let the block come off a rail without one inside it, or the balls fall out. Grease after loading. When bolting the X-joint bottoms to the Y carriages (`8× M3×8`), fit 1–2 M3 washers under each head so the screws do not bottom in 3.5 mm blind MGN12H holes.
3. **Inserts:** all inserts are Flux's **M3 × 4.25 OD × 4 mm** (SKU 25583). 8 go in the sleeved X-joint bottoms (3 each) and front towers (1 each); the bore check is [`docs/img/flux425_bores_and_shims_proof.png`](docs/img/flux425_bores_and_shims_proof.png). The own toolhead takes **14** (plate, shroud, duct; pockets are Ø3.95 for these inserts, step 6). Press each in with the iron until flush, never proud.
4. **Shims:** each single idler stack is 3 washers + 2 bearings (10.7 mm in an 11.2 mm pocket); each double stack is 5 washers + 4 bearings (20.5 mm in 21.2 mm). Use the Uge-One **0.9 mm** M5 washers.
   - That leaves 0.5-0.7 mm of float, which is normal; check that both bearings still spin freely.
   - **Pins (10, 30 mm):** dowel pins, M5×60 cut down (default) or M5 threaded rod cut to 30 mm; see [BOM.md § Idler pins](BOM.md#idler-pins-pick-one-option) for the options and cutting steps. Each pin drops into its bore and sits on the ledge at the bottom; nothing tightens it. The stepper-mount pins sit under the motor, so keep every pin **≤ 30.3 mm**. If a front-tower or X-joint pin slides out freely, add a drop of CA glue or medium threadlocker at its top.
   - The washers' 10 mm OD covers part of the bearing shields. If a bearing drags, swap that washer for a printed one: `stl/toolhead/m5_idler_shims_x32.stl` (1.0 mm, 8 mm OD) is still in the repo.
   - **Don't use 1.25 mm washers** (Flux 25384): 3 of them + 2 bearings is 11.75 mm, which won't fit the 11.2 mm pocket.
5. **M12 probe:** it sits in its own mount on the shroud's left rib, 26.5 mm left of and 12.36 mm in front of the nozzle; check it has enough thread to reach 1.5-2.0 mm above the nozzle tip. Klipper offset: `x_offset: -26.5`, `y_offset: -12.36`.
6. **Toolhead (rev 2b, own 5 parts + 2 E34M1 belt grabbers):**
   - **Screw lengths:** plate to carriage **M3×8** ×4; heatsink to plate **M3×16** ×2 (fits 10 mm and 12 mm CR-10 heatsinks); shroud tabs **M3×8** ×4 along +Y; 4010 **M3×16** ×4; probe mount **M3×8** ×2 + radial **M3×8** with nut; PTFE pinch **M3×12** + nut; duct to plate **M3×30** ×2 (Flux 24966); 5015 **M3×20** + washer. The belt grabbers need no screws.
   - **Inserts first (14):** plate (heatsink seats, shroud tabs, duct screws) and shroud (4010 face, probe rib), each pressed square to its face. Nut pocket: probe clamp 1.
   - **Order:**
     1. Plate onto the X carriage (4× M3×8; confirm the MGN12H thread depth first). Belt grabbers into the plate's notches (0.3 mm fit; check they hold the belts).
     2. Heatsink to the plate's front with 2× M3×16; **clock the Volcano block with its heater/thermistor end facing forward (`−Y`)**; fit the silicone sock.
     3. Slide the shroud over the heatsink and fix its tabs to the plate; fit the 4010 (4× M3×16, cable top-right).
     4. 5015 on the duct, then the duct onto the rear of the plate with 2× M3×30 (clear support from the outlets first).
     5. Zip-tie the heater, thermistor and 4010 leads to the slots in the shroud's right rib and the probe lead to the left rib (step 7 can be done first).
     6. Probe mount onto the shroud's left rib (M3×8 along X); push the M12 up through its C-clamp, set its tip 1.5-2.0 mm above the nozzle tip with a feeler gauge, then snug the radial M3×8 gently.
     7. PTFE down through the bore in the shroud roof and fully into the heatsink's push-fit coupler (fit its collet clip); it must not pull out by hand.
   - Nozzle stays at X 0, Y −34.64 and the probe offset is `x_offset: -26.5`, `y_offset: -12.36` (compact probe mount, Dec 11). X travel ±155.25 mm; the rear stepper gap is at least 5 mm.
   - **Hotend service:** press the coupler collet and pull the PTFE, cut the cable ties, remove the 4010, unscrew the shroud tabs and slide the shroud off; the heatsink then unbolts from the plate (2× M3×16). Re-check the probe offset afterwards.
7. **Hotend & wiring:**
   - **Clocking:** turn the CR-10 heatsink so its **set screw faces front (`−Y`)**, and orient the asymmetric `20 × 11.5 × 20 mm` **Volcano heater block so the heater cartridge & thermistor end faces forward (`−Y`)** (opposite the shorter nozzle end). Rear (`+Y`) or sideways (`±X`) clocking clashes with the plate, shroud and duct.
   - The design assumes the usual 2 mm gap between heatsink and heater block (nozzle tip 54 mm below the heatsink top). If yours differs, check the nozzle-tip-to-duct gap (nominal 0.96 mm below the duct outlets, minimum 0.5 mm).
   - **Toolhead cable path (rev 3, open routing):** the heater and thermistor leave the Volcano block's front and are zip-tied through the slots in the shroud's **right rib** together with the 4010 lead; the **probe lead** is tied through the **left rib** slots. Both run up beside the PTFE. From there zip-tie them back to the **rear split-loom arm** (Batch 7; bolted to the top-rear 2020 with **1× M5×10** on the 5.5 mm rear tab + **1× M5×12** on the 8 mm top tab + **2× M5 T-nuts**, placed off-center at `X ≈ ±30..50 mm` so it clears the center top-rear `enc_standoff_rear`). Leave a service loop so nothing pulls on the cartridge or the glass-bead thermistor.
   - Klipper: `sensor_type: Generic 3950` for the NTC 100K cartridge; run `PID_CALIBRATE HEATER=extruder TARGET=250`. Start PETG-HS at about 18-20 mm³/s max volumetric speed and raise it after a flow test.
7a. **Prototype & acceptance tests (before relying on the toolhead):**
   1. **First prototype:** print plate 5; fit the real hotend, 4010, 5015, probe, inserts and screws. Check every screw clamps tight (no bottoming, M3×8 into the MGN12H), the shroud and duct seat on the plate without forcing, the leads fit their tunnels, and the toolhead clears the beam along the full X travel.
   2. **Cooling:** print a small overhang/bridge coupon at 4 rotations (0/90/180/270°) at a fixed fan speed.
   3. **Stiffness:** with a dial gauge on the nozzle tip, push sideways (X and Y) with a fixed load, cold, hot (250 °C, 10 min), and after removing/refitting the hotend. Readings should repeat within ±0.02 mm.
   4. **Heat check:** measure the nozzle-tip-to-duct gap and the probe tip height cold and again after **1 h at 250 °C with the part-cooling fan off**. The gap must stay ≥ 0.5 mm and the duct outlets must not droop; if they do, reprint the duct in ASA.
8. **Homing and stops:** the Y bumpers (Batch 6) are the sensorless Y hard stops; the **X stop blocks** (Batch 6, left and right) are the X hard stops. Bolt each X stop block to the **front face of the X beam** with 1× **M5×8 SHCS** (Flux 24164) + drop-in T-nut. Its head stands 2 mm proud of the block, 2.2 mm from the belts (checked in the sim); don't use M5×10, which would run 7 mm into the slot and may bottom, outer end 3.5 mm in from the X-joint (block end at frame X ±192); the plate's X-stop faces hit the blocks at nozzle X ±156.5, with 1 mm to spare to the carriage and 8.55 mm of X rail remaining. **Y rails:** mount them at frame **Y −160..+190** (4.5 mm further forward than Rev 18), i.e. **60 mm from the front end of each 440 mm Y member and 30 mm from its rear end**, so the duct's rear inlet clears the rear stepper mounts. The Y bumpers are braced on the stepper towers' front face (Y +195). If your board can't do sensorless homing, the stock `stl/zerog_m1_1/y_endstop.stl` (microswitch + 2× M3×8 + 2 T-nuts) covers Y.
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
| `z_bottom_holder` (v6: 12 mm block on **top** of the bottom side 2020, a rectangle with a zigzag truss inside; a lip with a key clips onto the 2020's inner face; 2 blind rod pockets; the NEMA17 hangs **under** it, inside the frame, in a 3 mm recess) | 1 | 2 | 3× M5×12 + T-nut (down into the 2020's top slot), 4× M3×10 into the motor (from the top) |
| `z_top_holder` (v6: 18 mm block **under** the top side 2020, same layout with a 608ZZ pocket instead of the motor; pockets open downward) | 1 | 2 | 3× M5×12 + T-nut (up into the 2020's bottom slot, from below) |
| `z_bed_holder` (v6: two LM8LUU towers joined at the top by a 10 mm spine with the brass nut under it; from the foot of each tower a web rises to a cradle beside the bed screw that holds that side's X beam. Printed upright at 45°, with supports under the spine) | 1 | 2 | 2× M5×12 + M5 nut (bearing pinch, 1 per tower, from the side), 4× M5×12 + T-nut (1 per cradle cheek, into the beam's side slots), 4× M3×20 + nut (brass nut, upward from below) |
| `z_bed_cap` (1.5 mm cap on the beam's top face at each bed screw: its key drops into the open slot, the spring sits on it) | 2 | 4 | — |
| **2020 X beam**, 324 mm (200 build: 224), not printed: 2 per printer, along X at Y ±120 (200 build: ±104.5), each one spans both holders and rides with the bed; drill 2× Ø4.5 mm vertically on the centre line **42 mm from each end** (200 build: 7.5 mm), i.e. 240 mm apart (209), see step 2 of the Z section | — | 2 | 2× M5 T-nut in each side slot (for the cradle M5s); 2× (M4×40 + cap + spring + thumb nut) |
| `frame_foot` (**65 mm** tall L-foot: the Z motors hang 25 mm below the frame) | — | 4 | 2× M5×12 + T-nut (58 mm deep counterbore from below; poke out the 0.2 mm print bridge; needs a ≥ 65 mm long 4 mm hex key) |

Prints: batches 8–11 in [PARTS_LIST](PARTS_LIST.md) (batches 8–10 twice: one bed holder + two caps, one bottom holder, one top holder per plate).

**Checked:** only the bed holder's spine needs supports. With the bed at its highest point (nozzle on the bed), the bed holder clears the top holder by 3.5 mm (200 build 4.2) and the X beams clear it by 4.0 mm (`python3 cad/z_clearance.py`; `ARM_RISE = 12.0` is the beam top). `python3 cad/z_fit_sim.py` sweeps the bed, beams, caps, springs, screws and knobs through the whole travel on both builds (every 2 mm, exact mesh booleans) against the rods, lead screw, top and bottom holders, coupler, motor and frame: no contact, 3 mm spare above `position_max` (`sim/z_fit.json`, `sim/z_fit_200.json`). The top holder stays under the top 2020; the toolhead never goes lower than −30.5.

Hardware to buy is in [PARTS_LIST §3](PARTS_LIST.md#3-buy--consolidated-by-store). Reused: your 2 Z NEMA17s (anything up to 48 mm long; it ends 25 mm below the frame, 40 mm over the floor on the 65 mm feet) and your bed's springs (the screws are 4× **M4×40** with a thumb nut of Ø30 mm or less under the beam). The two 324 mm X beams need the spare 500 plus **one more 2020 stick** (cut 324 from each; the 176 mm leftovers are spare).

### Where each Z part goes (measure, no jigs)

Every distance is from the frame's **inner** faces (the faces that look into the printer), measured along the 2020 with a ruler or calipers. Front is the side with the door. Both sides are identical, and each top part sits straight above its bottom part. In X nothing needs measuring: every holder bolts flat against the side 2020, which puts the rods and screw 30 mm in from it. Numbers come from `placement()` in `cad/z_axis.py` (printed by `python3 cad/z_axis.py`).

| Part (both sides, top and bottom) | Measure | 300 build | 200 build |
|---|---|---:|---:|
| Bottom + top holder | its **front** edge from the **front** inner face | **49.2** | **14.7** |
| Check: bottom + top holder | its **rear** edge from the **rear** inner face | 84.8 | 50.3 |
| Check: lead screw centre | from front / rear inner face | 182.2 / 217.8 | 132.2 / 167.8 |
| Check: rod centres | front rod from front / rear rod from rear | 62.2 / 97.8 | 27.7 / 63.3 |
| Check: X beam ends (centred) | from each side inner face | 48 | 48 |
| Check: bed plate edge | from side / front / rear inner face | 55 / 27.2 / 62.8 | 53 / 25.2 / 60.8 |

Fix the bottom holder first, set the rods in its pockets and use them to line up the top holder (a square against a rod also works), then tighten. The rods and bed edges are checks: if they are off by more than about 1 mm, re-measure before tightening.

### Build notes (Z axis)
1. **Measure first:** the 240 mm bed-hole spacing comes from seller listings for the common 310 × 310 bed, so check yours with calipers. `BED_HOLE` in `cad/z_axis.py` changes the bearing spacing.
2. **Aluminium X beams (no printed arms):** two 2020 beams run along X, one under the front bed holes and one under the rear ones (Y ±120), and each spans both holders, so they move up and down with the bed. Each holder has a cradle under each beam, beside the bed screw: the beam drops in from above and is clamped by 2× M5×12, one through each cheek into a T-nut in the beam's side slot. Each M4×40 goes down through a bed corner hole, a spring, a printed 1.5 mm `z_bed_cap` (its key sits in the beam's open top slot so the spring can't drop into it) and the beam, into a thumb nut that bears straight on the beam's underside; turn it to level. That stack (3 + 10 + 1.5 + 20 mm) leaves 5.5 mm of thread for the nut. The checks assume the bed top sits 14.5 mm above the beam top (3 mm plate + 10 mm compressed spring + 1.5 mm cap); if yours sits higher, set `BED_ABOVE_ARM` to match. Check that your bed's holes are M4.
   **Aluminium cut list (final):**

   | Piece | 300 build | 200 build | Holes | From |
   |---|---|---|---|---|
   | 2020 X beam ×2 | **324 mm** | **224 mm** | 2× Ø4.5 vertical, centre line, **42 mm** from each end (200: **7.5 mm**), 240 mm apart (200: 209). No tapping | 300: spare 500 + 1 extra stick; 200: both from the spare 500 |
   | Frame, X beam, MGN12 rails, rods, lead screws | as in §1 and step 3 below | see the 200 table | as before | kit |

   **Drilling:** a 2020 has a 6.2 mm slot opening in the middle of its top and bottom faces, so a hole on the centre line only cuts the core's solid ligament above and below the centre bore. Mark the hole from each end on the centre line, clamp the beam, pilot with 3 mm through the slot opening and both ligaments, then open to 4.5 mm and deburr. Keep the drill vertical (drill stand or a square block as a guide). Cut square and deburr the ends. **Heat:** the beams sit 13 mm under the bed; put a 3 mm cork or silicone insulation mat under the heated bed and, on the first long print, check that the holders stay cool enough to touch (about 50 °C); if they get hot, reprint them in ASA. **Printing the holder:** upright, rotated 45°, with the two caps on the same plate, brim 5–8 mm, normal (snug) supports under the spine, on textured PEI with the door closed.
   **Z drive notes:** use a *flexible* 5×8 coupler (the top 608 also locates the screw, so a rigid one over-constrains it). Both Z motors share one driver (wired in parallel, same direction): check the motors and the driver for heat on the first long print (`run_current` is for the driver, split between the two motors).
3. **Cut lengths:** for `H` = 380 mm (the vertical distance from the underside of the top side 2020 to the top of the bottom side 2020): **rods 370 mm** (= H − 10; each rod sits on the 2 mm floor of a bottom-holder pocket and reaches 10 mm into the top holder, 0.5 mm short of its 3 mm roof, so it is captured with no pinch screws) and **lead screws ≈ 351 mm** (12 mm into the coupler, 6 mm into the 608). Poke out the 0.2 mm sacrificial bridge in `frame_foot`. Z travel ≈ 301 mm (`position_max: 298`; the fit simulation finds the first contact at 301, bearings on the bottom holder). The bed holder's towers sit 13 mm higher than v5, as high as they go: at Z 0 they stop 3.5 mm under the top holder. 200 build: rods 290, screws ≈ 271, `position_max: 218`.
4. **Order:**
   - Fit the frame feet first (needs a ≥ 65 mm long 4 mm hex key), then the bottom holder: slide 3 T-nuts into the bottom side 2020's top slot, hook the lip and key over its inner face and fit 3× M5×12 from the top. Push the motor up into the recess from below (shaft up) and fit 4× M3×10 from the top (5 mm of thread in the motor).
   - Fit the bed holder on the rods (an LM8LUU in each tower, pinched with 1× M5×12 + nut from the side), and bolt the brass nut under the plate with 4× **M3×20 upward from below** (nuts on top of the plate).
   - Cut and drill the 2 X beams, slide 2 spring T-nuts into each side slot of each beam (4 per beam), drop the beams into the four cradles and fit 1× M5×12 through each cheek (8 in all). The bed's 4 screws line the beams up, so leave these finger-tight until the bed is on. Then set the bed on the beams: M4×40 down through the bed, spring, cap and beam, thumb nut underneath on the beam.
   - Set the rods in the bottom pockets and the 608 in the top holder, slide 3 T-nuts into the top side 2020's bottom slot, lift the top holder over the rod ends and the lead screw and fit 3× M5×12 from below.
   - Line everything up with the rods, then tighten.
5. **Keeping both sides level (one driver):** with both motors unpowered, turn each lead screw by hand until the bed is level side to side, then power on. Re-check after any crash.
6. **Nozzle brush conflict:** on the Rev 20.6 `460 mm` frame, the −X stop is at `bed X −6.25` (300 mm bed) / `−1.25` (310 mm bed), leaving no room on the left for the 14 mm brush bracket (`bed X −15..−1`) — skip Batch 7's brush parts unless the brush is mounted elsewhere inside reachable XY.

## Before first power-up

Do these in order, with the PSU switched off until step 3 is done.

1. **Fresh Klipper deploy.** On the homeserver run `sudo ./klipper-deploy.sh --fresh --restart` ([homeserver](https://github.com/OmarDardery/homeserver) repo; `--fresh` drops the old HyperCube SAVE_CONFIG block, kept in `deploy-backups/`). A fresh config has no `z_offset`, so add a temporary `z_offset: 1.0` under `[probe]` (see the header of [`klipper/printer.cfg`](klipper/printer.cfg); 200 mm build: `printer_200.cfg`), delete it again after step 5.
2. **Probe voltage divider.** The M12 probe runs from 24 V but the board's `PC14` is 3.3 V logic. With a multimeter, measure the probe's signal wire to GND idle and triggered (hold metal under it). If it can exceed 3.3 V, put a divider between the signal wire and `PC14` (for 24 V, about 68 kΩ in series plus 10 kΩ to GND gives 3.1 V) or use the board's probe-port supply, and remove the `^` pull-up on `PC14` if the divider supplies the level. Confirm with `QUERY_PROBE` (open, then triggered) before any homing.
3. **Measure the bed resistance** with a multimeter, cold, leads disconnected: power is 24² / R = 576 / R. It must stay under the MOSFET (25 A, 600 W at 24 V) and the PSU (300 mm: LRS-600-24, 25 A; 200 mm: LRS-350-24, 14.6 A, with about 5 A for everything else). If the 300 mm bed is above 500 W, upgrade the PSU and MOSFET first. Check the MOSFET input polarity, fuse the PSU feed, and confirm the 4010, 5015 and board fan are 24 V parts.
4. **Dry checks, unpowered heaters:** every motor moves the correct way for X, Y and Z (flip `dir_pin` `!` if not; CoreXY A/B move X and Y together); belts tensioned equally; both Z screws level; thermistors read room temperature; probe triggers and releases; a manual hand on the PSU switch for the first homing.
5. **`G28` and `PROBE_CALIBRATE`.** Tune sensorless `driver_SGTHRS` on X and Y until each axis stops on its printed stop, then home Z and run `PROBE_CALIBRATE` (probe tip 1.5-2.0 mm above the nozzle tip beforehand), `SAVE_CONFIG`, and delete the temporary `z_offset: 1.0`. Then `PID_CALIBRATE` for the extruder (250 °C) and bed, and `BED_MESH_CALIBRATE`.

## Optional upgrades (not part of the base build)

The base build is everything above this section and is complete as it is: print, buy, build and run it without any of these. Each upgrade can be added later without reprinting base parts unless noted.

| Upgrade | Why | What it takes |
|---|---|---|
| **Accelerometer + input shaper** | Faster printing with less ringing; Klipper measures the resonances and picks the shaper | A USB accelerometer (ADXL345 on an RP2040 board, e.g. BTT ADXL345 V2, or a Pi Pico + ADXL345 module), because the homeserver host has no SPI header. Zip-tie it to the toolhead, add it as a second MCU, run `SHAPER_CALIBRATE`, then remove it |
| **Bed thermal cutoff** | Hardware backup if the bed MOSFET fails on (Klipper can't switch it off then) | A normally-closed bimetal thermostat (KSD301 type, about 130 °C) on the bed underside, wired in the MOSFET module's **signal** line, not in the 24 V bed current |
| **Filament runout sensor** | Pauses the print when the spool runs out | Switch-type sensor on the bowden path, into the board's free E0-STOP input (PC15), plus a `[filament_switch_sensor]` section |
| **Separate Z drivers + `Z_TILT_ADJUST`** | Klipper levels the bed side to side by itself instead of by hand | A 5th stepper driver (the SKR Mini E3 V3 uses all four), e.g. a bigger board or a second MCU; config changes only, no printed parts |
| **Direct-drive extruder** | Better for flexible filament and shorter retraction | BMG-style extruder + 34 mm pancake NEMA17; needs a new toolhead mount (**not designed yet**) |

## 4. Enclosure (new, `cad/enclosure.py`)

3 mm clear acrylic all round, a full-height door hinged on the left with magnetic catches, a lift-off lid, and an open bottom (the Z motors hang below the bottom 2020s). Made for PETG/PLA: passive, no heater or filter; leave the door ajar for PLA in hot weather. Picture and panel drawings: `docs/img/enclosure.png`.

**Size:** 484 × 496 × 573 mm (W × D × H, lid included), plus the 65 mm feet. The panels stand off the frame to clear the Mercury parts. The clearances were measured from the gantry model:

| Panel | Inner face | Closest part | Gap |
|---|---|---|---|
| Sides | X ±239 | X-joints (X ±233.5) | 5.5 mm |
| Rear | Y 256 | Rear stepper mounts and XY motors | 4 mm |
| Door | Y −234 | Front tension plates (Y −224) | 10 mm |
| Lid | Z +130 (150 mm above the frame) | XY motors (top ≈ +74; the heatsink coupler top is at about +50, leaving about 80 mm for the PTFE bend) | 56 mm |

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
5. **Filament:** keep the spool and extruder outside at the back. The PTFE tube goes through the PC4 grommet in the rear panel (110 mm above the frame top, 40 mm below the lid), with 72 mm vertical clearance above the cover.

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
| Z rods / lead screws (Z section) | 370 / ≈ 351 | **290 / ≈ 271**; Z travel ≈ 221 mm (`position_max: 218`) |
| Printed Z parts | `z_bed_holder` ×2 | **`z_bed_holder_200` ×2** (plates 15 and 16 replace 8 and 11) |
| Z X beams (2020) | 2× 324 mm, holes 42 mm from the ends | **2× 224 mm**, holes 7.5 mm from the ends, both from the spare 500 |
| Bed | 310 × 310 plate, M4 × 40 screws, 240 mm holes, thumb nuts up to Ø 30 mm | 214 × 214 plate, **M3 × 40 screws**, 209 mm holes, thumb nuts up to Ø 18 mm |
| Acrylic | `dxf/enclosure/` | `dxf/enclosure_200/` (sides 396 × 490, rear 378 × 490, door 377 × 488, lid 384 × 396) |
| Klipper | `printer.cfg` | `printer_200.cfg`: X −6.25..205, Y 0..194.5, bed centre 100,100, mesh 10,10 .. 174,176 |

Printable area is about 200 × 194 mm (nozzle Y reach −117.89..+76.21 against a 214 mm plate). The Z clearance is checked by `cad/z_clearance.py`: with the bed at the nozzle, the bed holder clears the top holder by 4.2 mm (300 build 3.5) and the X beams by 4.0 mm.
