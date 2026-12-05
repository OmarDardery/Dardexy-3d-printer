# HyperCube 300 V2 → ZeroG Mercury One.1 Linear-Rail Conversion (`3× MGN12H`, Sensorless Homing + M12 Probe)

Converts the existing **HyperCube 300 V2** (`440 × 400 mm` internal / `480 × 440 mm` outer 2020 V-slot frame) from linear rods to a **ZeroG Mercury One.1 CoreXY linear-rail gantry** using **3× MGN12H** linear rails, official stock ZeroG printed gantry towers & X-joints, **sensorless X/Y homing** with auto-squaring hard-stops, and a custom **CR-10 heatsink + bimetal + Volcano, 4010 + Mirrored 5015 + M12 Probe** toolhead (Rev 7).

> **Building it? Start with [`BUILD_KIT.md`](BUILD_KIT.md)** (14 ready-sliced X1C plates, assembly notes) and [`PARTS_LIST.md`](PARTS_LIST.md) (every printed part, the consolidated priced Cairo shopping list and reused parts).

**Direct print-ready STL bundle:** [`dist/hypercube_300v2_mercury_one1_stls.zip`](https://github.com/OmarDardery/hypercube-reimagined/raw/main/dist/hypercube_300v2_mercury_one1_stls.zip)

**[Open the interactive CAD viewer](https://omardardery.github.io/hypercube-reimagined/)** · **[Exploded motor mounts](https://omardardery.github.io/hypercube-reimagined/#motors)** · **[Exploded front tensioners](https://omardardery.github.io/hypercube-reimagined/#tensioners)**

In **Gantry**, all 12 stock ZeroG Mercury One.1 gantry STLs (front tension towers & plates, rear bottom/top stepper mounts, and left/right X-joints) are positioned from the [ZeroG Mercury 235 STEP assembly](https://github.com/ZeroGDesign/docs/blob/gh-pages/docs/assets/stl/m1_1/mercury_235_assembly.zip) with full real-time **CoreXY 3D belt simulation** (Lower Belt A in orange at `Z=+5 mm`, Upper Belt B in blue at `Z=+15 mm`, live rotating 20T motor pulleys, and `Play path` animation — `0.000 mm³` collision against all 12 real mounts). Use **Motor mounts** or **Tensioners** with **Explode** to inspect the printed shells, NEMA17 motors, pulleys, F695 idler stacks, pins, and adjusters. Purchased hardware is schematic.

![gantry overview](docs/img/mercury_gantry_overview.png)
![toolhead views](docs/img/mercury_toolhead_views.png)

**Rev 7 hotend:** the toolhead now carries the existing Creality CR-10 hotend: the 20 × 12 × 27 mm red heatsink (push-fit coupler on top), a bimetal heatbreak, the Volcano block with a 0.4 CHT nozzle, a 50 W heater and a cartridge NTC 100K thermistor. The heatsink bolts flat to P1 with 2× M3×25 through its top block; the same screws hold P2, a 4010 funnel shroud whose side cheeks force the air through the fins. The heater block and nozzle stay exactly where the V6 version had them (tip `Z = -44.0`), so P3, the probe offset, the brush and every Z check are unchanged. `cad/mercury_simulate.py`: 0 / 207 collision pairs, 0 / 17 blocked fasteners, all insertion and nut sweeps 0.000 mm³.

**Rev 8 stiffness:** the P1 body is now a closed box around the hotend. A 5 mm top plate (flush with the saddle, so it prints on the bed) runs over the hotend and ties the spine, heatsink mount, 5015/duct flange and a new probe column together. Both X bumpers are braced forward into the body above Belt B (Z ≥ 20.5, 1.5 mm inboard of each strike face). A baffle behind the heatsink sends the fin exhaust sideways instead of down onto the Volcano block, and the 5015 moved 1.1 mm forward so it clears the belts by 2.0 mm (was 0.92). The plate has lightening windows, a Ø14 coupler hole, drop-in slots for the 2 heatsink nuts and 4 zip-tie slots for the hotend wires. Measured on P1 sections just in front of the spine: nose-down bending stiffness (second moment) ×4.2 at Y = −28 and ×3.8 at Y = −31, sideways ×1.2–1.6; P1 grows from 39.8 to 51.3 cm³.

**Rev 9 two-part body:** the body is split at the belt plane. **P1a** (carriage block) bolts on top of the MGN12H and drops a leg in front of the carriage/beam (1.0 mm clear of each) whose flat face clamps the belts. **P1b** (front body) carries the GT2 tooth channels, CR-10 heatsink mount, M12 clamp, 5015/duct flange and the Rev 8 box structure, and fastens to P1a with **4× M4×12 into Flux M4 heat-set inserts** (6 mm OD × 8 mm): 2 at the centre (X 0, Z 5 / 15, where there is no belt) and 2 below belt A (X ±15, Z −2.5); 5.75 mm thread engagement. A top lip on P1b hooks over P1a to carry the hotend's weight and locate it in X. The hotend's nose-down moment loads the screws in tension and presses P1b's top against P1a. The belts can be re-seated without taking P1a off the carriage. Rev 9.1 trims it: the bumper braces stay on P1a only, P1a's leg has two back-side pockets (−3.9 cm³ total), and the heatsink screws go into 2 Flux M3 inserts in P1b instead of top-entry nuts (removes the slots through the top plate and gives a 1.45 mm wall to the M4 counterbores). Belts vs M4 hardware: ≥ 1.72 mm (belt A), ≥ 8.2 mm (belt B). Sim: 0/207 collisions, 0/19 blocked fasteners, contact order OK, 0/25 gantry poses.

**Rev 10 rear blower:** the 5015 moves from P1b's right-side flange to a new rear bracket, **P4**.
- **P4 mounting:** its 3 mm flange sits flush in a pocket in P1a's saddle and is clamped by the 2 rear MGN12H M3×8 screws.
- **Blower position:** it hangs upright behind the carriage (Y 17..32, outlet down, intake facing back).
- **Why it sits so high:** the blower is entirely above Z 35, so at the +Y limit it clears the stock rear stepper mounts (top Z 25.65, reaching inboard to frame X ≈ 180). The margin is 1.25 / 1.5 mm at the left / right rear corners, measured against the real STLs and the NEMA17 bodies.
- **P3 route:** it butt-joins the outlet and steps forward at 45°. It then drops behind the beam (clear of the carriage and of the motor mounts) and runs under the beam and P1a's leg into the same 25° chute. It aims 2.7 mm below the Volcano tip, now from behind.
- **P3 mounting:** a left tab, with 2× M3×8 into nuts in P4.
- **Symmetric X stops:** the side flange and blower bosses are gone, so the X bumpers are symmetric (±39.5) and X travel is **±165 (330 mm)**.
- **Mass balance:** the centre of mass moves from Y −28.9 to **Y −17.0 mm** (rail = 0) and up toward the carriage (Z 8.7 → 15.2). Estimated moving mass is ~212 g (+14 g).
- **Sim:** 0/228 collisions, 0/19 blocked fasteners, P3 sealed (13.4 cm³ air path, wall ≥ 1.55 mm), contact order OK, 0/25 gantry poses.

**Rev 11 modular toolhead + low blower:**
- **Modules:** P1b is split into a **core** (spine, belt teeth, top plate) and bolt-on modules: **H** (hotend mount), **PR** (M12 probe), **RB** (right brace). Each module bears on the spine front (`Y −26.6`) and the top-plate underside (`Z 33`), held by 2 horizontal M3 into spine inserts + 2 vertical M3×8 through the top plate. Interface spec: [MODULES.md](MODULES.md).
- **Blower moved down:** the 5015 now lies flat, intake down, on **P4 (blower shelf)** under the beam at `Z −28.5..−13.5`. Its bottom is 15.5 mm above the nozzle tip (screw heads 10.5 mm). Rear edge `Y 25.4`, 5.0 mm clear of both stepper bodies.
- **P3 dual-jet duct:** one inlet splits into front and rear jets, both at 26.2°, aiming 2.95 mm below the Volcano tip. Sealed, 6.8 cm³ air path, wall ≥ 1.04 mm, 0 leaks. Lowest point 1.82 mm above the tip; 3.08 mm from the block.
- **W connector plate:** on P4's rear cap (Z 38..80), NEMA17 31 mm pattern for a toolhead board or connector.
- **Mass:** ~233 g (+21 g); centre of mass `(−1.0, −19.0, 6.3)`, 8.9 mm lower than Rev 10.
- **Volcano only:** with the blower bottom at `Z −28.5`, a V6 (tip `Z −35.5`) leaves 7 mm, too little for the duct. The V6 variant is dropped.
- **Sim:** 0/297 collisions, 0/30 blocked fasteners, contact order OK, 0/25 gantry poses, travel unchanged (330 × 302.1 mm).

![toolhead rev 11](docs/img/toolhead_rev11_all_views.png)

---

## Rev 3 / Rev 4 / Rev 5 CAD Review Fixes (Verified Against Real Stock ZeroG STLs + Full Installed Hardware)

Every finding from three full CAD section reviews (`11f7a4b`, `8299bd7`, `a09b44a`) was resolved and verified directly against the **actual stock ZeroG `XJoint_*` STLs**, **all installed external & recessed SHCS bolts + all 13 captive M3 hex nuts (`5.5 mm AF × 2.4 mm`)**, a **swept nut-slide & screw-insertion audit on exported STLs**, and a **3D volumetric plugged-cavity airtightness + exported-STL ray-aim audit** on P3:

| # | Review Finding | Engineering Fix | Automated Verification (`sim/report.json`) |
| :---: | :--- | :--- | :--- |
| **1a** | **P3 Duct Neck & Elbow Openings** — Inlet sidewalls leaked in Rev 2; elbow at `Z = -26.5 mm` still opened at a coplanar cap in Rev 3 | Rebuilt [`build_p3()`](cad/mercury_toolhead.py) (Rev 4) with a `2.0 mm` straight vertical neck, **slope-compensated outer walls** (`w · √(1 + (dwall/dz)²)`), and the nozzle outer loft starting `+1.6 mm` behind the inner cavity (`X = 34.6` vs. `33.0`) | **3D Plugged-Cavity Test** (inlet & outlet capped on exported STL): **`1` single watertight enclosed air volume (`3.689 cm³`)**, **0 leaks anywhere in 3D**; `min / median` wall **`1.18 / 1.60 mm`**; **`27 / 27` Z-slices** (incl. `Z = -26.5`) + **`6 / 6` X-slices** = **0 leaks** |
| **1b** | **P3 Outlet Aim** — Rev 3 exit sloped only `~1.5°`, projecting onto the heater block | Added a strictly linear `7.5 mm` **`25.0°` downward converging aiming chute** (`X = 23.5 → 16.0`, `16.0 × 3.6 mm` perpendicular exit, `~58 mm²`) | Exported-STL centroid fit: **`25.0°` downward**; centerline passes **`1.14 mm` below** heater block bottom (`Z = -31.64` vs. `-30.50` at `X = 11.5`) and focuses **`1.50 mm` below** nozzle tip (`Z = -37.00` vs. `-35.50` at `X = 0`); lowest outer lip **`+2.21 mm`** above nozzle (`Z = -33.29`), **`+4.50 mm`** clear of heater block |
| **2** | **Rear Y Stop Contact Order** — Arch bumper at `Y = 190.50` overlapped the MGN12H Y-carriage before the X-joint touched | Replaced with mirror-pair **[`y_homing_bumper_left.stl`](stl/toolhead/y_homing_bumper_left.stl)** & **[`y_homing_bumper_right.stl`](stl/toolhead/y_homing_bumper_right.stl)** bolted to the inboard Y-2020 side T-slot (`M5×10 + M5 T-nut`), rising beside (`+1.0 mm` clear) & above (`+1.5 mm` clear) the MGN12H carriage with strike pad at **`Y = +187.85 mm`** | Real-STL final-3 mm sweep: stock `XJoint_Bottom` strikes bumper first at **`Y_beam = +173.85 mm`**; MGN12H carriage contact = **`None` (`0.000 mm³` even `+1.0 mm` past stop)**; **`+2.00 mm`** of `350 mm` Y-rail remaining; **`0.0 mm²` support** |
| **3** | **Bed Centering & Probe Reach** — Frame-centered `300 × 300 mm` bed loses rear Y travel and lacked an explicit nozzle + probe overlay | Computed exact frame-referenced nozzle & M12 probe envelopes and plotted both **frame-centered** vs. **front-shifted** `300 × 300 mm` bed overlays on [`mercury_gantry_overview.png`](docs/img/mercury_gantry_overview.png) | See **Bed Centering & M12 Probe Reach** table below (`15.65 mm` rear loss if centered; **100% nozzle coverage** with `2.10 mm` spare if bed center is shifted to **`Y = -16.70 mm`**) |
| **4** | **`+X` Bumper vs. 5015 SHCS Heads** — Installed `3.0 mm` M3 SHCS heads at `X = +42.3 mm` exceeded the old `X = +41.0` bumper | Extended `P1` `+X` rigid saddle bumper to **`X = +44.0 mm`** aligned squarely with stock `XJoint_Top` flat inboard wall (`X = ±205.50`) | Real-STL `+X` & `-X` sweeps with all SHCS heads: **`+X` bumper strikes first at `X = +161.75 mm`** (`+1.70 mm` plane margin, `+4.96 mm` local clearance); **`-X` bumper strikes first at `X = -166.25 mm`** (`+2.00 mm` over M12 probe ring) |
| **5** | **P2 Upper 4010 Nut vs. V6 Screw Head Clash & Rotated Side-Entry Nut Slots** — Upper 4010 M3 nuts overlapped V6 screw heads by `0.73 mm³`, and `hex_prism_y` was rotated `30°` relative to horizontal side-entry slots (also caught `P1`'s right V6 nut slot blocked by the 5015 flange!) | Fixed [`hex_prism_y()`](cad/mercury_toolhead.py) to true flat-top (`Z = ±AF/2`); separated V6 `M3×25` heads forward (`Y = -54.4 .. -51.4`) from 4010 captive M3 nut slots rearward (`Y = -50.5 .. -47.9`, **`+0.90 mm` solid plastic wall** between them); extended `P1`'s `+X` V6 nut slot cleanly through the right flange face (`X = +24.3`) | Full **`0 / 207` pairs** interference matrix (incl. all external + recessed SHCS + all 13 captive M3 nuts @ `0.05 mm³` tol); swept insertion on exported STLs: **`0.000 mm³`** sliding all 4× `P2` 4010 nuts, **`0.000 mm³`** sliding both `P1` V6 nuts, **`0.000 mm³`** inserting V6 `M3×25` screws with 4010 nuts already seated (order-independent!) |

![rev4 fixes proof](docs/img/mercury_rev3_fixes_proof.png)

> **Recommended First Fit Check:** Before printing the full gantry, print one [`y_homing_bumper_left.stl`](stl/toolhead/y_homing_bumper_left.stl) and one [`XJoint_left_bottom.stl`](stl/zerog_m1_1/XJoint_left_bottom.stl), mount them on a 2020 extrusion with an MGN12H rail & carriage, and slide the carriage to the stop by hand to physically verify the `XJoint_Bottom` strikes first while the MGN12H carriage clears by `≥1 mm` on every face. *(Note: `P3`, `y_homing_bumper_left/right`, and stock gantry STLs are unchanged from Rev 4 — only `P1`, `P1b`, and `P2` updated in Rev 5 for the fastener separation & flat-top nut slots.)*

---

## Core Datum Verification (STEP Ground Truth)

Every datum was extracted from ZeroG's official STEP assembly (`ZeroGDesign/docs`, branch `gh-pages`, `docs/assets/stl/m1_1/mercury_235_assembly.step`, cross-checked against `mercury_370_assembly.step`) and verified with an automated **207-pair 3D interference matrix (all external + recessed SHCS + all 13 captive M3 hex nuts)**, **17-fastener hex-driver access audit**, **swept nut-slide & screw-insertion audit**, **3D plugged-cavity + ray-aim P3 audit**, **real-STL sensorless contact-order sweeps**, and **25-pose CoreXY workspace simulator**:

- **Belt Y-Plane (`Y_BELT`):** **`Y = -20.890 mm`** (`-21.58 .. -20.20`, all 4 ends teeth facing `-Y`), `Z_BELT_A = +5.0 mm`, `Z_BELT_B = +15.0 mm`. `P1b` has carved GT2 2 mm-pitch comb teeth (6 per belt end); `P1a`'s flat front face clamps the belts into them (0.15 mm squeeze) via 4× M4×12 into heat-set inserts.
- **2020 X-Beam Cut Length:** **`440 mm`** (`= X_in`, NOT `430 mm`, so the top M5 X-Joint T-nut engages fully).
- **Linear Rails (Top-Mounted `MGN12H`):** **`1× 400 mm` X-rail** (`411 mm` clear between X-Joints) + **`2× 350 mm` Y-rails** placed at **`Y = -155.5 .. +194.5 mm`** (`+19.5 mm` from Front Tower `-175`, `+0.5 mm` from Rear Stepper Tower `+195`).
- **Toolhead Serviceability & Access:** All `19 / 19` toolhead fasteners have unobstructed hex-key access in assembly order (captive M3 nuts in `P1b`/`P2`, 4 M4 inserts in `P1a`, 2 M3 inserts in `P1b`'s heatsink face), open-air left mounting tab on `P3`, and zip-tie strain-relief slots at the top of `P4` paired with ZeroG's bundled [`RearSplitloomArm_V1-1-0.stl`](stl/zerog_m1_1/RearSplitloomArm_V1-1-0.stl).

![belt clamp cross section](docs/img/mercury_belt_clamp_section.png)

---

## Verified Frame, Travel, Bed Centering & M12 Probe Reach (`HyperCube 300 V2`)

All frame-referenced coordinates use **`(0, 0)` at the center of the `440 × 400 mm` internal 2020 frame** (`X = [-220, +220]`, `Y = [-200, +200]`, `+Y` = rear stepper towers, `-Y` = front tension towers):

| Parameter | Value | Notes |
| :--- | :--- | :--- |
| **Frame 2020 Internal / Outer (X × Y)** | **`440 × 400 mm`** / **`480 × 440 mm`** | Existing HyperCube 300 V2 frame (`500 mm` Z verticals) |
| **2020 X-Gantry Beam** | **`440 mm`** × 1 | `X = [-220, +220]`, bottom face `19.85 mm` above top of frame 2020s |
| **Linear Rails (`MGN12H`)** | **`1× 400 mm` X + `2× 350 mm` Y** | Y-rails at `Y = [-155.5, +194.5] mm` |
| **Collision-Free Nozzle Reach (Frame Coords)** | **`X = [-165.0, +165.0]`**, **`Y = [-167.75, +134.35]`** | **`330.0 × 302.1 mm`** soft travel (`0 / 25` poses); physical hard stops at **`X = ±166.0`** (symmetric, Rev 10), **`Y_nozzle = +134.85`** |
| **Nozzle Local Datum (E3D Volcano)** | `X = 0.0, Y = -39.0, Z = -44.0 mm` | Volcano nozzle tip (`-8.5 mm` lower than V6) sits `24.15 mm` below top face of frame 2020s |
| **M12 Probe Offset (Klipper)** | **`x_offset: -28.0, y_offset: 0.0`** | Probe reach in frame coords: **`X = [-193.0, +137.0]`**, **`Y = [-167.75, +134.35]`** (slide M12 probe `8.5 mm` lower in `P1` split clamp) |
| **Part-Cooling Duct Clearances & Aim (Volcano, Rev 11 dual-jet)** | **`+1.82 mm`** lowest point above the Volcano nozzle tip / **`3.08 mm`** min gap to the block / **`26.2°` aim** (front + rear jets) | `1` sealed 3D cavity (`6.84 cm³`), `1.04 / 1.69 mm` min/median wall (`51` path sections, `0` leaks), both jets aim **`2.95 mm`** below the nozzle tip (`Z=-46.95`) |
| **CoreXY Belt Constancy** | **`±0.0031 mm`** | Verified across 25 poses (`+10/+10` & `-10/+10` per `10 mm` move) |
| **Verification Audits** | **`0 / 297` pairs · `0 / 30` screws · `0.0 mm³` nut/screw sweeps · `1` sealed 3D cavity · `3 / 3` stops · `0 / 25` poses** | Full JSON in [`sim/report.json`](sim/report.json) |

### Bed Centering & M12 Probe Reach Comparison (`300 × 300 mm` Bed)

Because the nozzle sits `39.0 mm` forward of the X-beam center (`Y_nozzle = Y_beam - 39.0`), measure your actual bed corners relative to the `440 × 400 mm` internal frame before locking Klipper limits:

| Bed Placement Option | Bed Corners (Frame Coords) | Nozzle Coverage | M12 Probe Reach on Bed | Trade-off |
| :--- | :--- | :--- | :--- | :--- |
| **Option A — Existing Frame-Centered Bed** | `X = [-150.0, +150.0]`<br>`Y = [-150.0, +150.0]` | **`300.0 × 284.35 mm`**<br>(`15.65 mm` rear shortfall at `Y = +134.35 .. +150.0`) | `X = [-150.0, +132.5]` (`17.50 mm` right edge inset)<br>`Y = [-150.0, +134.35]` | Zero Z-bed frame rework; physical `+Y` stop sits at bed `Y ≈ 284.85 mm` |
| **Option B — Front-Shifted Bed (Recommended)** | `X = [-150.0, +150.0]`<br>`Y = [-166.70, +133.30]`<br>*(bed center shifted `16.70 mm` toward front)* | **`300.0 × 300.0 mm` (100%)**<br>(`2.10 mm` total Y spare: `1.05 mm` front & rear) | `X = [-150.0, +132.5]` (`17.50 mm` right edge inset)<br>`Y = [-166.70, +133.30]` (100% of bed Y) | Full `300 × 300 mm` print area; physical stops sit at bed **`X ≈ -16.0`**, **`Y ≈ 301.55 mm`** |

---

## Printable Parts (`stl/`)

All toolhead & stop STLs in [`stl/toolhead/`](stl/toolhead/) are exported **in their verified print orientations** (`*_installed.stl` are in installed coordinates for CAD assembly inspection and are excluded from the print zip). Official stock ZeroG Mercury One.1 gantry STLs are bundled in [`stl/zerog_m1_1/`](stl/zerog_m1_1/).

![print orientations](docs/img/mercury_print_orientations.png)

### 1. Custom Toolhead & Sensorless Homing Parts (`stl/toolhead/`)

| File | Qty | Volume | Print Orientation | Supports (`cad/printcheck.py`) |
| :--- | :---: | :---: | :--- | :--- |
| [`p1a_carriage_block.stl`](stl/toolhead/p1a_carriage_block.stl) | 1 | 25.1 cm³ | **Upside-down** (saddle & bumpers on bed); 4× M4 + 2× M3 insert holes | Tree (Batch 5): `1.9 cm²` under the leg |
| [`p1b_core.stl`](stl/toolhead/p1b_core.stl) | 1 | 16.5 cm³ | **Upside-down** (top plate on bed, `1237 mm²` contact) | Tree (Batch 5): `0.1 cm²` |
| [`h_hotend_module.stl`](stl/toolhead/h_hotend_module.stl) | 1 | 5.1 cm³ | **Upside-down** (top face on bed) | **None** (bridges only) |
| [`pr_m12_probe_module.stl`](stl/toolhead/pr_m12_probe_module.stl) | 1 | 4.6 cm³ | **Upside-down** (top face on bed) | Tree (Batch 5): `2.2 cm²` under the M12 ring |
| [`rb_right_brace_module.stl`](stl/toolhead/rb_right_brace_module.stl) | 1 | 1.5 cm³ | **Upside-down** | **None** (Batch 6, brim) |
| [`p2_cr10_4010_shroud.stl`](stl/toolhead/p2_cr10_4010_shroud.stl) | 1 | 5.6 cm³ | **Front 4010 face flat on bed** (all M3 bolt holes vertical) | Tree (Batch 5): `4.4 mm²` on part |
| [`p3_dual_jet_duct.stl`](stl/toolhead/p3_dual_jet_duct.stl) | 1 | 6.6 cm³ | **Upside-down** (inlet face on bed) | Tree (Batch 5): `~4.5 cm²`, all external |
| [`p4_blower_shelf.stl`](stl/toolhead/p4_blower_shelf.stl) | 1 | 30.6 cm³ | **As installed** (shelf on bed, `2239 mm²` contact) | Tree (Batch 5): `4.4 cm²` under the carriage flange |
| [`w_connector_plate.stl`](stl/toolhead/w_connector_plate.stl) | 1 | 7.7 cm³ | **Foot on bed** | **None** (Batch 6, brim) |
| [`y_homing_bumper_left.stl`](stl/toolhead/y_homing_bumper_left.stl) | **1** | 3.7 cm³ | **Flat on inboard side face** (`328 mm²` bed contact) | **None** (`0.0 mm²`) |
| [`y_homing_bumper_right.stl`](stl/toolhead/y_homing_bumper_right.stl) | **1** | 3.7 cm³ | **Flat on inboard side face** (`328 mm²` bed contact) | **None** (`0.0 mm²`) |
| [`idler_bushing_5to3_30mm_x8.stl`](stl/toolhead/idler_bushing_5to3_30mm_x8.stl) | 0 or 8 | 0.3 cm³ | Upright (optional — **only** if reusing HyperCube `3 mm`-bore idlers) | **None** (`0.0 mm²`) |

### 2. Stock ZeroG Mercury One.1 Gantry (`stl/zerog_m1_1/`)

- **Motor Mounts (Rear Stepper Towers):** `a_stepper_mount_bottom_left.stl`, `a_stepper_mount_bottom_right.stl`, `a_stepper_mount_top_left.stl`, `a_stepper_mount_top_right.stl`
- **Front Tension Towers:** `a_front_tower_left.stl`, `a_front_tower_right.stl`, `front_tension_plate_t-nut_1.stl`, `front_tension_plate_t-nut_2.stl` (or `*_tapped_1/2.stl`)
- **XY Joiners & Spacers:** `XJoint_left_bottom.stl`, `XJoint_left_top.stl`, `XJoint_right_bottom.stl`, `XJoint_right_top.stl`, `a_FlangeSpacer_pair.stl`, `a_Xjoint_8mm/9mm/10mm_Idler_Spacers.stl`
- **Cable Routing & Alignment Tools:** `RearSplitloomArm_V1-1-0.stl`, `rail_alignment_tool.stl`, `left_pulley_alignment_tool.stl`, `right_pulley_alignment_tool.stl`, `front_tower_tool.stl` (optional `y_endstop.stl` also included)

### Recommended Print Settings (Bambu Lab X1 Carbon)
- **Material:** PETG-HS / ABS / ASA (ABS or ASA recommended for `P2`, `P3` & `P4` near the hotend)
- **Layer height:** `0.20 mm` | **Line width:** `0.40 mm` (forced — exact 4-perimeter `1.6 mm` walls on `P3`)
- **Walls:** `4` | **Top / Bottom:** `5 layers` | **Infill:** `40% Cubic` (or Gyroid)

---

## Hardware & Fastener BOM

### Motion & Gantry Hardware
| Qty | Item |
| :---: | :--- |
| 1 | 2020 V-slot aluminum extrusion, **`440 mm`** (X-gantry beam) |
| 1 + 2 | **`1× 400 mm`** (X) + **`2× 350 mm`** (Y) MGN12 linear rails with MGN12H carriages |
| ~48 | M3×8 SHCS + M3 roll-in T-nuts (MGN12 linear rails) |
| **2** | **`M5×10 SHCS` + `M5 roll-in T-nuts`** (mounts `y_homing_bumper_left/right` into inboard Y-2020 side T-slots, braced against Rear Stepper Towers) |
| 2 | GT2 6 mm belt (~`2.0 m` per belt; simulated loop ≈ `1.84 m` each) |
| 20 + 2 + 2 | `20× F695-2RS` bearings + `2× 20T` 5 mm-bore toothed idlers + `2× 20T` 5 mm-bore motor pulleys + `10×` `5×30 mm` pins + M5 shims *(or reuse HyperCube 3 mm-bore idlers with `8× idler_bushing_5to3_30mm_x8.stl` + `M3×35` SHCS)* |

### Toolhead Fasteners (Rev 11: 4 M4 + 17 M3 heat-set inserts (+4 on W), 5 M3 hex nuts)
| Location | Fasteners | Notes |
| :--- | :--- | :--- |
| **MGN12H Top Mount (`P1a` + `P4` flange)** | `4× M3×8 SHCS` | `20 × 20 mm` pattern; the 2 rear screws also clamp P4's flange in P1a's saddle pocket |
| **Shelf → `P1a`** | `2× M3×10 SHCS` + `2× M3 inserts` (in P1a's leg) | Up through counterbores in P4 at `(X, Y) = (±7, −15.5)` |
| **Core → `P1a` (belt clamp)** | **`4× M4×12 SHCS`** + `4× M4 inserts` (Flux 25584) | `(X, Z) = (0, 5), (0, 15), (±15, −2.5)`; driven before modules go on |
| **H module → core** | `2× M3×10` horizontal (spine inserts `X ±7, Z 26`) + `2× M3×8` vertical (top plate, `X ±8, Y −29.8`) | 4 M3 inserts (2 in core spine, 2 in H top) |
| **PR / RB modules → core** | each `1× M3×12` horizontal (spine inserts `X ±16, Z 25`) + `1× M3×8` vertical (`X ±17, Y −30.5`) | 4 M3 inserts (2 in core spine, 1 in each module) |
| **CR-10 Heatsink + P2 Shroud** | **`2× M3×25 SHCS`** + `2× M3 inserts` (in H) | `X = ±7.0, Z = +6.0`; core has clearance holes behind |
| **4010 Heatsink Fan (`P2`)** | **`4× M3×16` SHCS** + `4× M3 hex nuts` | `32 × 32 mm` pattern; side-entry nut slots |
| **5015 Blower (`P4`)** | `2× M3×20 SHCS` + `2× M3 inserts` (in P4) | Driven up from below; ear 2's screw also passes through P3's tab |
| **`P3` duct → `P4` arm** | `1× M3×10 SHCS` + `1× M3 insert` (in P3 boss) | Driven down through P4's arm at `(X, Y) = (33, −31)` |
| **`W` plate → `P4`** | `2× M3×8 SHCS` + `2× M3 inserts` (in P4 cap, `X ±13, Y 22.5`) | Plate carries `4× M3` inserts on a 31 mm NEMA17 pattern |
| **M12 Probe Pinch (`PR`)** | `1× M3×12 SHCS` + `1× M3 hex nut` | Front pinch ears (`Y=-51.0, Z=0.0`); bolt enters from open `-X` side |

---

## Klipper Reference Config (Sensorless X/Y Homing + M12 Probe)

> **Commissioning note:** Always measure BOTH your **actual physical `-X` and `+Y` hard-stop positions relative to your bed's real front-left corner `(0, 0)`** before printing near the edges. On the modeled **Option B front-shifted bed (`X = [-150.0, +150.0]`, `Y = [-166.70, +133.30]`)**, the physical `-X` stop (`frame X = -166.0`) lies at **`bed X = -16.0 mm`** and the physical `+Y` stop (`frame Y_nozzle = +134.85`) lies at **`bed Y = 301.55 mm`**. Set `position_endstop` from your real measured stop distances so nominal `(0, 0)` matches the true bed corner.

```ini
[stepper_x]
position_min: -16.0          # Physical -X stop (frame X=-166.0 -> 16.0 mm left of bed X=0 at frame -150.0)
position_endstop: -16.0      # Measure actual stop relative to your bed left edge before relying on edge coords!
position_max: 315.0          # Soft limit 1.0 mm shy of +X physical stop (frame X=+166.0 -> bed X=316.0)
homing_retract_dist: 0       # Required for TMC2209 StallGuard sensorless homing

[stepper_y]
position_min: -1.0           # Option B shifted bed (frame Y=-167.70; 1.0 mm front spare ahead of bed Y=0)
position_endstop: 301.5      # Physical +Y stop (frame Y_nozzle=+134.85) measured from Option B bed front edge!
position_max: 301.5          # Keep slicer bed Y = 0..300 (for Option A centered bed, measure ~284.8 instead!)
homing_retract_dist: 0

[probe]
x_offset: -28.0
y_offset: 0.0
# Calibrate z_offset with PROBE_CALIBRATE (set M12 tip ~1.5-2.0 mm above nozzle tip)

[bed_mesh]
mesh_min: 10, 10
mesh_max: 283, 290           # Max probe X = 315.0 + (-28) = 287.0 mm on bed (13 mm inset from right bed edge)
probe_count: 5, 5
```

### Nozzle brush (Batch 7)

The bed-mounted brass brush sits in the only free strip the nozzle can reach, bed X -15 to -1. [`cad/nozzle_brush.py`](cad/nozzle_brush.py) builds [`nozzle_brush_base.stl`](stl/toolhead/nozzle_brush_base.stl) (25.8 cm³) and [`nozzle_brush_holder.stl`](stl/toolhead/nozzle_brush_holder.stl) (8.4 cm³); neither needs supports. The macro is [`klipper/clean_nozzle.cfg`](klipper/clean_nozzle.cfg). Setup is in [BUILD_KIT](BUILD_KIT.md), build note 10.

### Z axis (Batches 8-11)

[`cad/z_axis.py`](cad/z_axis.py) builds a two-sided Z: per side, rod - TR8x8 lead screw - rod in one line along Y, rods 240 mm apart (the 310 mm bed's hole spacing), on the inner faces of the side 2020s. Parts are in [`stl/z_axis/`](stl/z_axis/): rod holder (x8), motor mount (x2), lead-screw top holder with 608ZZ (x2), bed holder with 2x LM8LUU + brass nut (x2), bed arms (x4, the bed bolts straight to them with M4 screws, springs and knobs; no bed frame), and frame feet (x4). None need supports. Bed-at-max clearance to the top holders is 3.15 mm, and all top parts stay below the toolhead's lowest point. Hardware, cut lengths and setup are in [BUILD_KIT](BUILD_KIT.md) section 4.

### Enclosure (Batches 12-14)

[`cad/enclosure.py`](cad/enclosure.py) builds a 504 × 496 × 653 mm enclosure in 3 mm acrylic: a full-height door hinged on the left with magnet catches, a lift-off lid (150 mm above the frame, clearing the XY motors and the Bowden loop), and an open bottom. Every frame joint the panels cover gets a printed gusset corner bracket (12, plus 2 flat ones at the bottom front). These stiffen the frame and carry the panels, with plain standoffs in between. Clearances, measured from the gantry model: X-joints 5.5 mm, rear motors and mounts 4 mm, front tension plates 10 mm. Laser-cut files: [`dxf/enclosure/`](dxf/enclosure/). Printed parts (46 in total): [`stl/enclosure/`](stl/enclosure/). Every panel hole is checked against its part, and the door swing (0-180°) is checked for collisions. See [BUILD_KIT](BUILD_KIT.md) section 5 and [`docs/img/enclosure.png`](docs/img/enclosure.png).

---

## Rebuilding & Verifying Locally

```bash
pip install manifold3d trimesh numpy scipy pillow matplotlib shapely networkx rtree
python3 cad/mercury_toolhead.py   # generates stl/toolhead/*.stl + build_info.json
python3 cad/mercury_simulate.py   # runs 297-pair + 30-screw + swept nut/screw + 3D plugged-cavity dual-jet P3 + real-STL stop + 25-pose audit
python3 cad/printcheck.py stl/toolhead/*.stl
```


## CAD Viewer Build

GitHub Actions builds the viewer from the checked-in CAD assets. To publish it from `main`, set **Settings → Pages → Build and deployment → Source** to **GitHub Actions**, then run the **CAD viewer** workflow. Builds report a notice and skip deployment while Pages is disabled.

```bash
cd viewer
python3 -m pip install -r requirements.txt
npm ci
npm run build
python3 -m http.server --directory site 3000
```
