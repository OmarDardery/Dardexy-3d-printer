# Build Kit — Assembly

What to print and buy (print batches, priced shopping list, fastener counts): [PARTS_LIST.md](PARTS_LIST.md).

**Building the 200 mm variant?** This guide describes the 300 mm build; read [§ 200 mm build](#200-mm-build-changes-to-this-guide) at the end for every number that changes.

Toolhead (hex-clamp, own 4-part design, see [docs/toolhead_hex.md](docs/toolhead_hex.md)): `hex_plate`, `hex_clamp`, `hex_cover`, and `hex_duct` (`stl/toolhead_hex/`). Zero E34M1 parts are printed. It carries your existing **CR-10 heatsink + bimetal heatbreak + Volcano block** (50 W / 24 V heater, metal-cased NTC 100K, 0.4 Volcano CHT nozzle) with the 4010 on the cover's front, the 5015 on its right face (feeding a Bambu-style U-duct), and an **M12 probe** in a flush left-side pinch clamp. Bowden extruder. Homing: sensorless X/Y. **Not yet printed or test-fitted: print the 4 hex-clamp STLs first and expect small fit changes.**

---

## 1. Before you start
- Print the batches in order ([PARTS_LIST §1](PARTS_LIST.md#1-print-bambu-x1c-petg-hs-textured-pei)); each holds the parts for the next stage.
- **Frame (Rev 20.6):** 460 × 440 × 420 outside (420 × 400 internal; X sized so the nozzle spans the 310 mm bed plate), all from the original kit (4× 500, 4× 440, 6× 400 — 5 cuts, one 500 spare, no aluminium bought). **Top layer (Mercury):** 2× **440 Y members run through the corners** (kit 440s), 2× **420 X members** between them (2× kit 440s cut by 20). **Bottom layer:** 2× **420 X members** (2× 500s cut by 80) and 2× **400 Y members** (kit 400s), both fitted between the uprights. **Uprights:** 4× **400** (kit 400s) run full height from the floor to the underside of the top Y members. **X beam:** 420 (1× 500 cut by 80). One 500 is spare. Re-tap the cut ends if your joints screw into the profile ends; top-rear corners **must** use tapped-end blind joints (no internal corner L-brackets, since the Y bumpers reach `Y +199.85`). With the Z motors hanging below the frame, Z travel is ≈ 299 mm (`position_max: 294`; 200 build 214). Square the frame (equal diagonals) before fitting anything.
- **Material:** everything prints in **PETG-HS**; `hex_plate`, `hex_clamp`, and `hex_duct` need **0 mm²** supports, and `hex_cover` needs only tiny edge support (`2.8 mm²` bed / `8.6 mm²` model). Fit the silicone sock on the Volcano block and run the 7a heat check. If the duct's outlets droop, reprint it in ASA.

---

## 2. Gantry and toolhead
1. **Cutting rails:** cut 500 → 375 mm (1×, 15 holes) and 500 → 350 mm (2×, 14 holes each) with a cut-off disc, keeping the carriage off the rail. Deburr, then clean with IPA. The hole pitch is 25 mm, so cutting at 375 / 350 leaves 12.5 mm end distances.
2. **Loading carriages:** slide each MGN12H block straight from its plastic dummy rail onto the steel rail, end to end. Never let the block come off a rail without one inside it, or the balls fall out. Grease after loading. When bolting the X-joint bottoms to the Y carriages (`8× M3×8`), fit 1–2 M3 washers under each head so the screws do not bottom in 3.5 mm blind MGN12H holes.
3. **Inserts:** all inserts are Flux's **M3 × 4.25 OD × 4 mm** (SKU 25583). 8 go in the sleeved X-joint bottoms (3 each) and front towers (1 each); the bore check is [`docs/img/flux425_bores_and_shims_proof.png`](docs/img/flux425_bores_and_shims_proof.png). The hex-clamp toolhead takes **12** (`hex_plate` 5, `hex_clamp` 2, `hex_cover` 5; pockets are Ø3.95, step 6). Press each in with the iron until flush, never proud.
4. **Shims:** each single idler stack is 3 washers + 2 bearings (10.7 mm in an 11.2 mm pocket); each double stack is 5 washers + 4 bearings (20.5 mm in 21.2 mm). Use the Uge-One **0.9 mm** M5 washers.
   - That leaves 0.5-0.7 mm of float, which is normal; check that both bearings still spin freely.
   - **Pins (10, 30 mm):** dowel pins, M5×60 cut down (default) or M5 threaded rod cut to 30 mm; see [BOM.md § Idler pins](BOM.md#idler-pins-pick-one-option) for the options and cutting steps. Each pin drops into its bore and sits on the ledge at the bottom; nothing tightens it. The stepper-mount pins sit under the motor, so keep every pin **≤ 30.3 mm**. If a front-tower or X-joint pin slides out freely, add a drop of CA glue or medium threadlocker at its top.
   - The washers' 10 mm OD covers part of the bearing shields. If a bearing drags, swap that washer for a printed one: `stl/toolhead/m5_idler_shims_x32.stl` (1.0 mm, 8 mm OD) is still in the repo.
   - **Don't use 1.25 mm washers** (Flux 25384): 3 of them + 2 bearings is 11.75 mm, which won't fit the 11.2 mm pocket.
5. **M12 probe:** it sits in the flush clamp on the cover's left face (`(-27.0, -35.64)`), 27.0 mm left of and 1.0 mm in front of the nozzle. Remove both hex jam nuts from the probe barrel before inserting; check it has enough thread to reach 1.5-2.0 mm above the nozzle tip. Klipper offset: `x_offset: -27.0`, `y_offset: -1.0`.
6. **Toolhead (hex-clamp, 4 parts, no E34M1 parts printed):**
   - **Screw lengths:** plate to carriage **M3×8** ×4 (fits M3 washers in raised `Z=38.0` Ø7.4 bores); hex clamp center to plate **M3×8** ×1 (recessed behind heatsink); cover flanges + hex clamp to plate corners **M3×16** ×4; heatsink to hex clamp **M3×16** ×2 (fits 10 mm and 12 mm CR-10 heatsinks); 4010 **M3×16** ×2 (diagonal corners); 5015 **M3×20** ×1 (upper-rear ear); duct to cover **M3×8** ×2 (right face); probe clamp **M3×16** + nut across the lugs.
   - **Inserts first (12):** `hex_plate` 5 (4 corners + 1 center), `hex_clamp` 2 (heatsink), `hex_cover` 5 (4010 diagonal 2, duct right face 2, 5015 upper-rear ear 1), each pressed square to its face. Nut: probe clamp 1.
   - **Order:**
     1. Plate onto the X carriage (`4× M3×8` into MGN12H; `3.0 mm` thread depth into `3.5 mm` blind holes).
     2. Thread both belt loops into the plate tracks with equal tooth engagement, clamp `hex_clamp` over them, and tighten the center **`1× M3×8`** first (recessed behind the heatsink).
     3. Bolt the CR-10 heatsink to the clamp with **`2× M3×16`**; **clock the Volcano block with its heater/thermistor end facing forward (`−Y`)** and heatsink set screw forward (`−Y`); fit the silicone sock.
     4. Slide `hex_cover`'s rear flanges over the clamp corners and bolt corners through clamp + cover into the plate with **`4× M3×16`**.
     5. Bolt `hex_duct` onto the cover's lower-right face with **`2× M3×8`**; seat the `5015` snout into the duct's top collar and fasten its upper-rear ear with **`1× M3×20`**; mount the `4010` on the cover front with **`2× M3×16`** (diagonal corners).
     6. Remove the hex jam nuts from the M12 barrel, push the probe through the left clamp, set its tip 1.5-2.0 mm above the nozzle tip with a feeler gauge, then snug **`1× M3×16` + M3 nut** gently.
     7. Push PTFE down through the open cover top fully into the heatsink's push-fit coupler (fit its collet clip); it must not pull out by hand.
   - Nozzle stays at X 0, Y −34.64; the probe offset is `x_offset: -27.0`, `y_offset: -1.0`. X travel ±155.5 mm (the plate still makes sole first X-stop contact at nozzle ±156.5).
   - **Hotend service:** press the coupler collet and pull the PTFE, unbolt the `4010` (`2× M3×16`) or duct (`2× M3×8`) if desired, unscrew the 4 corner `M3×16`s and slide the cover off; the heatsink then unbolts from `hex_clamp` (`2× M3×16`) without disturbing belt tension (the center `M3×8` holds the clamp). Re-check probe height afterwards.
7. **Hotend & wiring:**
   - **Clocking:** turn the CR-10 heatsink so its **set screw faces front (`−Y`)**, and orient the asymmetric `20 × 11.5 × 20 mm` **Volcano heater block so the heater cartridge & thermistor end faces forward (`−Y`)** (opposite the shorter nozzle end). Rear (`+Y`) or sideways (`±X`) clocking clashes with the clamp, cover and duct.
   - The design assumes the usual 2 mm gap between heatsink and heater block (nozzle tip 54 mm below the heatsink top). If yours differs, check the nozzle-tip-to-duct gap (nominal 0.96 mm below the duct's lower faces, minimum 0.5 mm).
   - **Toolhead cable path:** the cover is open at top and bottom with no closed funnel. Route the heater, thermistor, and probe leads cleanly up and behind the cover without rubbing the 4010 or blocking the 5015 intake, bundle them with the PTFE above the toolhead, and zip-tie back to the **rear split-loom arm** (Batch 7; bolted to the top-rear 2020 with **1× M5×10** on the 5.5 mm rear tab + **1× M5×12** on the 8 mm top tab + **2× M5 T-nuts**, placed off-center at `X ≈ ±30..50 mm` so it clears the center top-rear `enc_standoff_rear`). Leave a service loop so nothing pulls on the cartridge or glass-bead thermistor. **Or** use the optional drag chain instead of the split-loom arm ([docs/drag_chain.md](docs/drag_chain.md)): Open Drag Chain 22.5 from Printables 220142 (28 links + both end pieces, download separately, CC BY-NC-SA), toolhead mount on the deck under the two rear carriage screws (`M3×16` instead of `M3×8`), L start on the rear face of the rear top X 2020 at X 40 (`2× M5×10` + T-nuts); the cables leave through the L's leg and drop down its chute at the back. The loop hangs behind the printer. It only follows Y, so check the sides at X ±155 before you rely on it.
   - Klipper: `sensor_type: Generic 3950` for the NTC 100K cartridge; run `PID_CALIBRATE HEATER=extruder TARGET=250`. Start PETG-HS at about 18-20 mm³/s max volumetric speed and raise it after a flow test.
7a. **Prototype & acceptance tests (before relying on the toolhead):**
   1. **First prototype:** print the 4 hex-clamp STLs (`stl/toolhead_hex/`); fit the real hotend, 4010, 5015, probe, 12 inserts and screws. Check every screw clamps tight (no bottoming, M3×8 into the MGN12H), the clamp bites both belts firmly, the cover seats cleanly without forcing, the leads clear the 5015 intake and duct, and the toolhead clears the beam along the full X travel. Check cold-end cooling too: because `hex_cover` has no internal shroud around the CR-10 heatsink, watch for heat creep during long high-temp prints and add a simple internal baffle if needed.
   2. **Cooling:** print a small overhang/bridge coupon at 4 rotations (0/90/180/270°) at a fixed fan speed.
   3. **Stiffness:** with a dial gauge on the nozzle tip, push sideways (X and Y) with a fixed load, cold, hot (250 °C, 10 min), and after removing/refitting the hotend. Readings should repeat within ±0.02 mm.
   4. **Heat check:** measure the nozzle-tip-to-duct gap and the probe tip height cold and again after **1 h at 250 °C with the part-cooling fan off**. The gap must stay ≥ 0.5 mm and the duct outlets must not droop; if they do, reprint the duct in ASA.
8. **Homing and stops:** the Y bumpers (Batch 6) are the sensorless Y hard stops; the **X stop blocks** (Batch 6, left and right) are the X hard stops. Bolt each X stop block to the **front face of the X beam** with 1× **M5×8 SHCS** (Flux 24164) + drop-in T-nut. Its head stands 2 mm proud of the block, 2.2 mm from the belts (checked in the sim); don't use M5×10, which would run 7 mm into the slot and may bottom, outer end 3.5 mm in from the X-joint (block end at frame X ±192); the plate's X-stop faces hit the blocks at nozzle X ±156.5, with 1 mm to spare to the carriage and 8.55 mm of X rail remaining. **Y rails:** mount them at frame **Y −160..+190** (4.5 mm further forward than Rev 18), i.e. **60 mm from the front end of each 440 mm Y member and 30 mm from its rear end**, so the duct/toolhead clears the rear stepper mounts. The Y bumpers are braced on the stepper towers' front face (Y +195). If your board can't do sensorless homing, the stock `stl/zerog_m1_1/y_endstop.stl` (microswitch + 2× M3×8 + 2 T-nuts) covers Y.
9. **Belt loop:** cut each belt to **1.90 m** (1782.6 mm path between the clamps + ≈ 30 mm in each clamp + ≈ 30 mm spare per end), fit one end into `hex_plate` and pinch with `hex_clamp`, route, pull tension, then trim. Both loops take 3.8 m of the 5 m.
10. **Nozzle brush:** not part of the base build: on the Rev 20.6 frame there is no reachable strip left of the bed. `klipper/clean_nozzle.cfg` stays in the repo, unused, for a future optional wipe station.

---

## 3. Z axis (new, `cad/z_axis.py`)

Per side, in one line along Y on the inner face of the left/right 2020s: **8 mm rod — TR8x8 lead screw — 8 mm rod**. The rods are **209.4 mm apart** (200 build: **177 mm**), lined up with the Flux steel carriage plate's bolt points (the bed's 240 × 240 screws, 200 build 209 × 209, go through the plate's corner holes), with the screw in the middle, 30 mm in from the frame (X ±180; the bed edge is at ±155). Both sides use the same parts (rotate 180°). The two Z motors stay on one driver (wired in parallel).

| Part (`stl/z_axis/`) | Per side | Total | Hardware each |
|---|---:|---:|---|
| `z_bottom_holder` (v6: 12 mm block on **top** of the bottom side 2020, a rectangle with a zigzag truss inside; a 45° chamfered lip + key clips onto the 2020's inner face; 2 blind rod pockets with 4 mm floors; the NEMA17 hangs **under** it in a 3 mm recess) | 1 | 2 | 3× M5×12 + T-nut (down into the 2020's top slot, poke out 0.2 mm print bridges), 4× M3×10 into the motor (from the top, 4 mm thread engagement, Ø7.4 washer counterbores + 0.2 mm bridges) |
| `z_top_holder` (v7: 12 mm block **under** the top side 2020, same layout with a 608ZZ pocket + 45° cone that runs out through the top so the screw never jams; **open rod holes** (through, 0.8 mm lead-in chamfers both ends) so the rods drop in from above and any cut from 368 to 384 mm fits (200 build: 288–304); one M3 pinch screw per rod from the holder's end into an M3 nut dropped into a slot from the top) | 1 | 2 | 3× M5×12 + T-nut (up into the 2020's bottom slot, from below; poke out 0.2 mm print bridges), 2× M3×10 (200 build: M3×8) + M3 nut (rod pinch) |
| `z_bed_holder` (v9: **one flat 12 mm plate**, the same thickness everywhere, its top face against the Flux steel plate's underside (200 build: the Flux 214 plate, bearings 177 mm apart, M4 carriage bolts). Two LM8LUU bosses 209.4 mm apart grip only the **top 10.5 mm** of each bearing (pushed up from below against a 1.5 mm lip); the rest hangs under the plate. A spine joins them to the brass-nut boss; one arm per bearing runs inward to a pad under the plate's carriage bolt (outer slot's narrow end). Prints flat, top face down, **no supports**) | 1 | 2 | 2× M3×16 + M3 nut (bearing pinch ears, from the side), 2× M5×25 (200 build: M4×25) + fender washer (top) + washer + hex nut (under the pad, through the steel plate's slots), 4× M3×12 + nut (brass nut, upward from below into 6 mm nut traps) |
| `z_rod_spacers` (1, 2 and 3 mm Ø7.6 discs, 4 of each; the rim notches give the thickness). Only for a rod cut shorter than 368 mm (200 build 288): drop one into the bottom pocket under it | — | 1 set | — |
| **Steel Y-axis carriage plate** (Flux SKU `26737` for 300 mm, SKU `26813` for 200 mm), not printed: 1 per printer, 2.5 mm steel X-plate (214 plate: 3 mm assumed) spanning both bed holders and riding with the bed; zero drilling required | — | 1 | 4× M5×25 + M5 fender washer + M5 washer + M5 hex nut (200: M4×25 + M4 fender washer + M4 washer + M4 nut) through the narrow ends of the plate's 4 outer slots into the printed pads; 4× (M4×40 FHCS + spring + thumb nut; 200 build: M3×40 FHCS) |
| `frame_foot` (**65 mm** tall L-foot: the Z motors hang 25 mm below the frame) | — | 4 | 2× M5×12 + T-nut (58 mm deep counterbore from below; poke out the 0.2 mm print bridge; needs a ≥ 65 mm long 4 mm hex key) |

![Z side section with the flat bed holder at Z 0](docs/img/z_flat_bed_holder_section.png)

Prints: batches 8–11 in [PARTS_LIST](PARTS_LIST.md) (both flat bed holders on one plate in batch 8; 300 build: batches 9–10 twice; 200 build: two 197 mm holders fit one plate in batches 9 and 10). The rod spacers are in batch 6.

**Checked:** no Z part needs supports. With the bed at its highest point (nozzle on the bed), the bed holder clears the top holder by **6.2 mm** (200 build **6.7 mm**), the steel carriage plate by **34.5 mm** (200 build **6.6 mm**) and the brass nut by **8.9 mm** (200 build **9.3 mm**); the longest allowed rod (8 mm above the top holder) stays **2.3 mm** under the toolhead at the X stops (`python3 cad/z_clearance.py`). This assumes the springs hold the bed top **25 mm** above the steel plate top (`BED_ABOVE_ARM`); the flat holder needs **at least 20.9 mm** there to reach the nozzle with 2 mm to spare, so measure yours. `python3 cad/z_fit_sim.py` sweeps the bed, steel carriage plate, carriage bolts, springs, bed screws, brass nuts + M3 heads/nuts, the hanging LM8LUUs and knobs through the whole travel on both builds (every 2 mm, exact mesh booleans) against the rods, lead screw, top and bottom holders, coupler, motor and frame: no contact from −2 to 294 mm (200 build 214 mm), first contact going down at **304 mm** (200 build **223 mm**), 10 / 9 mm past `position_max` (`sim/z_fit.json`, `sim/z_fit_200.json`). The top holder stays under the top 2020; the toolhead never goes lower than −30.5.

Hardware to buy is in [PARTS_LIST §3](PARTS_LIST.md#3-buy--consolidated-by-store). Reused: your 2 Z NEMA17s (anything up to 48 mm long; it ends 25 mm below the frame, 40 mm over the floor on the 65 mm feet) and your bed's springs (the screws are 4× **M4×40 FHCS** countersunk (stock HyperCube M4×40; with the bed ~25 mm over the plate an M4×35 leaves too little for the thumb nut) with a thumb nut of Ø22 mm or less directly under the steel carriage plate (it sits 2.6 mm from the bed holder)). No extra 2020 extrusion is needed.

### Where each Z part goes (measure, no jigs)

Every distance is from the frame's **inner** faces (the faces that look into the printer), measured along the 2020 with a ruler or calipers. Front is the side with the door. Both sides are identical, and each top part sits straight above its bottom part. In X nothing needs measuring: every holder bolts flat against the side 2020, which puts the rods and screw 30 mm in from it. Numbers come from `placement()` in `cad/z_axis.py` (printed by `python3 cad/z_axis.py`).

| Part (both sides, top and bottom) | Measure | 300 build | 200 build |
|---|---|---:|---:|
| Bottom + top holder | its **front** edge from the **front** inner face | **64.5** | **33.7** |
| Check: bottom + top holder | its **rear** edge from the **rear** inner face | 100.1 | 69.3 |
| Check: lead screw centre | from front / rear inner face | 182.2 / 217.8 | 132.2 / 167.8 |
| Check: rod centres | front rod from front / rear rod from rear | 77.5 / 113.1 | 43.7 / 79.3 |
| Check: bed plate edge | from side / front / rear inner face | 55 / 27.2 / 62.8 | 53 / 25.2 / 60.8 |
| Check: rod / lead screw centres | from the **side** inner face, at the top and at the bottom (rods plumb) | 30.0 | 30.0 |
| Carriage bolt (bed holder pad slot) | from side inner face; along Y it lines up with the rod | 105.3 (±1.5 slot) | 71.5 (±1.5 slot) |
| Bed screw / thumb nut | from side inner face / front / rear inner face | 90.0 / 62.2 / 97.8 | 55.5 / 27.7 / 63.3 |
| Rod top | above (+) or below (−) the top holder's top face | −1 (nominal 375); OK from −8 to +8 | −1 (nominal 295); OK from −8 to +8 |
| Lead screw top | above (+) or below (−) the top holder's top face | −2 (≈ 350); OK from −4 to +8 | −2 (≈ 270); OK from −4 to +8 |
| LM8LUU | below the bed holder's underside (it hangs) | 34.5 | 34.5 |
| Bed top | above the steel carriage plate top (springs) | ≥ 20.9, design 25 | ≥ 20.9, design 25 |
| Level the two sides | bed holder underside above the bottom holder's top face, measured next to each lead screw | equal within 0.5 | equal within 0.5 |

Fix the bottom holders first (front edge at the number above), then the top holders straight above them with the M5s finger-tight. Drop the rods in from above (the top holes are open), check each rod against the side face at the top and the bottom (30 mm both: plumb), then tighten the top holder. Before fitting the steel plate, turn the lead screws by hand until both bed holders measure the same above their bottom holders. The rods, bolts, screws and bed edges are checks: if one is off by more than about 1 mm, re-measure before tightening.

### Build notes (Z axis)
1. **Measure first:** the 240 mm bed-hole spacing comes from seller listings for the common 310 × 310 bed, so check yours with calipers (`BED_HOLE` in `cad/z_axis.py`). The bearing spacing follows the steel plate's carriage bolts instead (`CAR_BOLT`: 104.7 on the 310 plate, 88.5 on the 214 plate, scaled from Flux's drawings, ±0.5 mm): check the narrow ends of the plate's outer slots are 209.4 mm apart (214 plate: 177 mm).
2. **Steel Y-axis carriage plate (zero drilling):** instead of cutting and drilling two 2020 X beams, the bed sits on a single off-the-shelf Flux steel Y-axis carriage plate (**SKU `26737`** for 300 mm / 310×310 bed, **SKU `26813`** for 200 mm / 214×214 bed). Each `z_bed_holder` (v9, one flat 12 mm plate) has two pads straight under the narrow ends of the plate's four outer teardrop slots, (±104.7, ±104.7) from the plate centre (214 plate: ±88.5), with a ±1.5 mm bolt slot along X for the frame width. Drop **4× M5×25 SHCS + M5 fender washer (~15 mm OD)** (200 build: **M4×25 + M4 fender washer (~12 mm OD)**; the 214 plate's slot ends are Ø5.4) down through the steel plate and the printed pads, and secure underneath each pad with a flat washer + hex nut (open underside pocket for easy wrench access; clears the leveling thumb nuts cleanly). Each **M4×40 FHCS** (200: **M3×40 FHCS**) goes down through a bed corner hole, a spring, and the steel plate's corner hole into a thumb nut bearing straight on the steel plate's underside (3 + 22 + 2.5 = 27.5 mm stack, leaving 12.5 mm for an 8 mm thumb nut, Ø22 max on the 300 build, Ø18 on the 200 build). The checks assume the springs hold the bed top **25 mm** above the steel plate top (`BED_ABOVE_ARM`, about an inch); the flat bed holder reaches the nozzle as long as this is **at least 20.9 mm**, so measure yours and set `BED_ABOVE_ARM` to match. Check that your bed's holes are M4 (300) / M3 (200).
   **Heat:** the steel plate sits about 22 mm under the bed; put a 3 mm cork or silicone insulation mat under the heated bed (310 × 310 for 300 mm, 214 × 214 for 200 mm) and, on the first long print, check that the holders stay cool enough to touch (about 50 °C); if they get hot, reprint them in ASA. **Printing the holder:** flat, top face down (bearing lips and pads on the plate), rotated 45°, brim 5 mm, no supports.
   **Z drive notes:** use a *flexible* 5×8 coupler with a **5–6 mm steel ball** dropped inside between the motor shaft and lead screw so axial load rides on the ball instead of compressing the coupler spring (the top 608 also locates the screw, so a rigid coupler over-constrains it). TR8×8 lead screws have an 8 mm lead and can back-drive slowly when motors are unpowered, dropping the bed gently onto the bottom stops on power-off. Both Z motors share one driver (wired in parallel, same direction): check the motors and the driver for heat on the first long print (`run_current` is for the driver, split between the two motors).
3. **Cut lengths:** for `H` = 380 mm (the vertical distance from the underside of the top side 2020 to the top of the bottom side 2020): **rods 375 mm** (= H − 5; anything from **368 to 384 mm** works: each rod sits on the 4 mm floor of a bottom-holder pocket and its top must end between 8 mm inside the top holder and 8 mm above it; shorter than 368: put a `z_rod_spacers` disc under it, down to 365) and **lead screws ≈ 350 mm** (= H − 30; anything from **348 to 360 mm**: 12 mm into the coupler above the 5 mm ball and at least 1 mm through the top 608, whose 45° cone runs out through the holder's top so the screw never bottoms/jams). Poke out all `0.2 mm` sacrificial print bridges in `frame_foot`, `z_bottom_holder`, and `z_top_holder`. Z travel ≈ 304 mm (`position_max: 294`; the fit simulation finds the first contact at 304). The LM8LUUs hang under the flat bed holder; its top face stops 6.2 mm under the top holder at Z 0. 200 build: rods 295 (288–304), screws ≈ 270 (268–280), `position_max: 214`, first contact at 223.
4. **Order (assemble Z before fitting the heated bed):**
   - Fit the frame feet first (needs a ≥ 65 mm long 4 mm hex key), then the bottom holders: slide 3 T-nuts into each bottom side 2020's top slot, hook the 45° chamfered lip onto its inner face, and fit 3× M5×12 from the top (poke out the 0.2 mm bridges first). Push each Z motor up into its 3 mm recess from below (shaft up) and fit 4× M3×10 (+ optional M3 washer in the Ø7.4 counterbore; **4 mm thread engagement** in the motor faceplate). Fit a 5×8 coupler onto each motor shaft with a **5–6 mm steel ball** inside.
   - Assemble both bed holders before putting them in the frame: push two LM8LUUs **up from below** into each holder's bores until they sit against the 1.5 mm lips (only their top 10.5 mm is held; the rest hangs under the plate) and pinch each with 1× M3×16 + M3 nut through the ear on the frame side, snug, not tight (it must not squeeze the bearing out of round). Drop 4 `M3` nuts into the nut traps from the top and bolt the TR8×8 brass nut under the plate with **4× M3×12 upward from below**.
   - Thread each bed holder's brass nut onto its lead screw and seat the screw in the coupler onto the ball. Press the 608ZZ into each top holder, slide 3 T-nuts into the top side 2020's bottom slot, lift the top holder over the lead screw, and fit 3× M5×12 from below (finger-tight). Drop an M3 nut into each rod's slot from the top of the top holder.
   - **Rods last, from above:** push each rod down through the top holder's open hole and the LM8LUU into the bottom pocket until it sits on the 4 mm floor. Its top should end between 8 mm below and 8 mm above the top holder's top face (nominal 375 mm: 1 mm below). Then fit the M3×10 (200 build: M3×8) pinch screw from the holder's end, snug, so the rod can't walk up.
   - Set the Flux steel Y-axis carriage plate onto the four flat pads of both bed holders and fit 4× M5×25 + M5 fender washers (top) + M5 washers + M5 hex nuts (underneath; 200 build: the same in M4×25) through the narrow ends of the plate's four outer slots, leaving them finger-tight.
   - Set the heated bed onto the steel carriage plate **last**: drop 4× M4×40 FHCS (200: M3×40 FHCS) down through the bed corner holes, springs, and steel plate into thumb nuts underneath, centre the plate so both sides run freely, then tighten the 4 carriage bolts evenly. Line the rods/holders up, tighten the holder T-nuts, and re-check smooth motion.
5. **Keeping both sides level (one driver):** with both motors unpowered, turn each lead screw by hand until the bed is level side to side, then power on. Re-check after any crash, and run `SCREWS_TILT_CALCULATE` before printing.

## Before first power-up

Do these in order, with the PSU switched off until step 3 is done.

1. **Fresh Klipper deploy.** On the homeserver run `sudo ./klipper-deploy.sh --fresh --restart` ([homeserver](https://github.com/OmarDardery/homeserver) repo; `--fresh` drops the old HyperCube SAVE_CONFIG block, kept in `deploy-backups/`). A fresh config has no `z_offset`, so add a temporary `z_offset: 1.0` under `[probe]` (see the header of [`klipper/printer.cfg`](klipper/printer.cfg); 200 mm build: `printer_200.cfg`), delete it again after step 5.
2. **Probe wiring.** Wire the M12 probe as in [M12 probe wiring](#m12-probe-wiring) below: meter the probe first, then connect its signal to `PC14` through a BAT85 diode. Confirm with `QUERY_PROBE` (open, then triggered) before any homing.
3. **Measure the bed resistance** with a multimeter, cold, leads disconnected: power is 24² / R = 576 / R. It must stay under the MOSFET (25 A, 600 W at 24 V) and the PSU (300 mm: LRS-600-24, 25 A; 200 mm: LRS-350-24, 14.6 A, with about 5 A for everything else). If the 300 mm bed is above 500 W, upgrade the PSU and MOSFET first. Check the MOSFET input polarity, fuse the PSU feed, and confirm the 4010, 5015 and board fan are 24 V parts.
4. **Dry checks, unpowered heaters:** every motor moves the correct way for X, Y and Z (flip `dir_pin` `!` if not; CoreXY A/B move X and Y together); belts tensioned equally; both Z screws level; thermistors read room temperature; probe triggers and releases; a manual hand on the PSU switch for the first homing.
5. **`G28` and `PROBE_CALIBRATE`.** Tune sensorless `driver_SGTHRS` on X and Y until each axis stops on its printed stop, then home Z and run `PROBE_CALIBRATE` (probe tip 1.5-2.0 mm above the nozzle tip beforehand), `SAVE_CONFIG`, and delete the temporary `z_offset: 1.0`. Then `PID_CALIBRATE` for the extruder (250 °C) and bed, and `BED_MESH_CALIBRATE`.

## M12 probe wiring

The reused M12 probe is a 6–36 V NPN probe that runs on 24 V, but the board's probe input `PC14` is a 3.3 V microcontroller pin. An inductive probe's signal can sit at about its supply voltage ([Voron electrical docs](https://docs.vorondesign.com/build/electrical/)), so never wire the signal straight to `PC14`. Use one BAT85 Schottky diode (30 V, DO-35) in the signal line.

**How it works:** when the probe is idle, the diode blocks the 24 V side, and Klipper's pull-up (`^` in `pin: ^!PC14`) holds `PC14` at 3.3 V. When the probe triggers, its NPN output pulls the signal to ground, current flows from `PC14` through the diode and the probe to ground, and `PC14` reads low. The config in `klipper/printer.cfg` and `printer_200.cfg` already has `pin: ^!PC14`, so no config change is needed.

**Where each wire goes** (SKR Mini E3 V3 **Z-PROBE** header, pins top to bottom: `PC14`, GND, `PA1`, 5 V, GND, per [TH3D's SKR Mini E3 V3 pinout](https://tickets.th3dstudio.com/help-guides/article/skr-e3-mini-v3-0v3-0-1-pinout)):

| Probe wire (usual colour; check the label on the barrel) | Goes to |
|---|---|
| Brown, + supply | 24 V: the PSU `V+` or the board's 24 V power input terminal (not a fan or heater output, those are switched) |
| Blue, − supply | GND pin of the Z-PROBE header (pin 2), so the probe and board share ground |
| Black, signal (NPN output) | BAT85 **banded end (cathode)**; the BAT85's other end goes to the Z-PROBE header's `PC14` pin (pin 1) |

```
 PSU V+ 24 V ─────────────── brown  ┐
                                    │  M12 NPN probe
 Z-PROBE pin 2 (GND) ─────── blue   ┤
                                    │
 Z-PROBE pin 1 (PC14) ──►|── black  ┘
                     BAT85: band (cathode) on the probe side
```

Solder the diode inline near the board end, cover it with heatshrink, and leave `PA1` and the header's 5 V pin unused. The band always faces the probe, never the board ([Voron electrical docs](https://docs.vorondesign.com/build/electrical/)).

**Meter it before connecting to the board:**
1. **Probe alone:** power the probe from 24 V (brown +, blue −) with the black wire not connected to anything. Measure black to blue: once with nothing under the tip, once with a steel part under it (the probe's LED should light). Triggered must read below about 1 V. If triggered reads near 24 V and idle reads near 0 V, it is a PNP probe: stop, because the diode method does not work for PNP.
2. **Diode:** on diode range, red lead on the plain end and black lead on the band reads about 0.2–0.4 V; reversed reads open. A BAT85 drops about 0.24 V at 0.1 mA and blocks up to 30 V ([MCC BAT85 datasheet](https://www.mccsemi.com/pdf/Products/BAT85(DO-35).pdf)), so the 24 V supply leaves it plenty of margin.
3. **On the board, heaters off, before homing:** measure `PC14` (header pin 1) to GND (pin 2). Idle must read about 3.3 V and never more. Triggered must read below about 0.8 V. Then run `QUERY_PROBE` twice in the Klipper console: `open` with nothing under the tip, `TRIGGERED` with steel under it.

**If you have no BAT85:** a 1N4148 works the same way and is rated 75 V or more, but its higher drop gives a less clean low level, so check the triggered reading in step 3 is still under about 0.8 V. Do not use a resistor divider (68 kΩ + 10 kΩ) unless step 1 shows the idle signal sits at the supply voltage: a divider only works if the probe has its own internal pull-up, and then the `^` must be removed from `pin:`.

**Normally open caveat:** this probe is NO, so a broken signal wire reads as "not triggered" and the nozzle can drive into the bed. Keep a hand on the PSU switch for the first Z homes, and re-run `QUERY_PROBE` after any toolhead service.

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
5. **Filament:** keep the spool and extruder outside at the back. The PTFE tube goes through the PC4 grommet in the rear panel (110 mm above the frame top, 40 mm below the lid), with 82 mm vertical clearance above the cover (`79 mm` above the 5015 top).

---

## 200 mm build: changes to this guide

Numbers from [`cad/variants.py`](cad/variants.py) and [`sim/report_200.json`](sim/report_200.json) (`all_clear`). Everything not listed here is identical. BOM and cut table: [PARTS_LIST_200.md](PARTS_LIST_200.md).

| Step | 300 mm | 200 mm |
|---|---|---|
| Frame outside (§ 1) | 460 × 440 × 420 | **360 × 340 × 340** (320 × 300 internal): top Y 2× 340, top X 2× 320, bottom X 2× 320, bottom Y 2× 300, uprights 4× **320** (kit 400s cut by 80), X beam 320 |
| Cut rails (step 1) | 375 (15 holes) + 2× 350 (14 holes) | **275 (11 holes) + 2× 250 (10 holes)**, from three 500 mm rails (275 + 250 does not fit one rail) |
| Y rail position (step 8) | frame Y −160..+190 | **frame Y −110..+140**: still 60 mm from the front end and 30 mm from the rear end of each (now 340 mm) Y member |
| X stop block outer end (step 8) | frame X ±192 | **±142**; the carriage hits it at nozzle X ±106.50 (300: ±156.50), same 1.0 mm and 3.5 mm margins |
| Y bumpers / stepper-tower front face | Y +199.85 / +195 | **Y +149.85 / +145** (everything at the rear moves 50 mm forward; the Y-plus stop contact is at beam Y 111.35) |
| Belt (step 9) | 1.90 m per loop | **1.50 m** per loop (path 1.383 m); both loops use 3.0 m of the 5 m |
| Z rods / lead screws (Z section) | 375 (368–384) / ≈ 350 (348–360) | **295 (288–304) / ≈ 270 (268–280)**; Z travel ≈ 223 mm (`position_max: 214`, first contact at 223) |
| Printed Z parts | `z_bed_holder`, `z_bottom_holder`, `z_top_holder` ×2 | **`z_bed_holder_200`, `z_bottom_holder_200`, `z_top_holder_200` ×2** (batches 8–10; two 235 mm holders fit one plate) |
| Steel Y-axis carriage plate | Flux SKU `26737` (310×310 bed, 300 EGP) | **Flux SKU `26813`** (214×214 bed, 200 EGP); M4 carriage bolts through the narrow ends of its 4 outer slots, rods 177 mm apart |
| Bed | 310 × 310 plate, **M4 × 40 FHCS** screws, 240 mm holes, thumb nuts up to Ø 22 mm | 214 × 214 plate, **M3 × 40 FHCS** screws, 209 mm holes, thumb nuts up to Ø 18 mm |
| Acrylic | `dxf/enclosure/` | `dxf/enclosure_200/` (sides 396 × 490, rear 378 × 490, door 377 × 488, lid 384 × 396) |
| Klipper | `printer.cfg` | `printer_200.cfg`: X −6.25..205, Y 0..194.5, Z −2..214, bed centre 100,100, mesh 10,10 .. 175,190, `home_xy_position: 127, 101`, `CW-M3` screws tilt |

Printable area is about 200 × 194 mm (nozzle Y reach −117.89..+76.21 against a 214 mm plate). The Z clearance is checked by `cad/z_clearance.py`: with the bed at the nozzle, the bed holder clears the top holder by **6.7 mm** (300 build **6.2 mm**) and the steel carriage plate clears it by **6.6 mm** (300 build **34.5 mm**).
