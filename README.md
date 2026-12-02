# HyperCube 300 V2 → ZeroG Mercury One.1 Linear-Rail Conversion (`3× MGN12H`, Sensorless Homing + M12 Probe)

Converts the existing **HyperCube 300 V2** (`440 × 400 mm` internal / `480 × 440 mm` outer 2020 V-slot frame) from linear rods to a **ZeroG Mercury One.1 CoreXY linear-rail gantry** using **3× MGN12H** linear rails, official stock ZeroG printed gantry towers & X-joints, **sensorless X/Y homing** with auto-squaring hard-stops, and a finalized custom **E3D V6 + 4010 + Mirrored 5015 + M12 Probe** toolhead.

**Direct print-ready STL bundle:** [`dist/hypercube_300v2_mercury_one1_stls.zip`](https://github.com/OmarDardery/hypercube-reimagined/raw/main/dist/hypercube_300v2_mercury_one1_stls.zip)

![gantry overview](docs/img/mercury_gantry_overview.png)
![toolhead views](docs/img/mercury_toolhead_views.png)

---

## Rev 3 CAD Review Fixes (Verified Against Real Stock ZeroG STLs + Installed Hardware)

Following a section-by-section CAD review of Rev 2 (`11f7a4b`), four mechanical & kinematic issues were resolved and verified directly against the **actual stock ZeroG `XJoint_*` STLs** (aligned to `0.01 mm` vs. `mercury_235_assembly.step`) plus all **17 installed M3 SHCS screw heads** (`Ø5.5 × 3.0 mm`):

| # | Review Finding (Rev 2) | Rev 3 Engineering Fix | Automated Verification (`sim/report.json`) |
| :---: | :--- | :--- | :--- |
| **1** | **P3 Duct Sidewall Openings** — Tilted inner cut + flange-trim cut opened gaps in both sidewalls 1 mm below the 5015 blower inlet | Rebuilt [`build_p3()`](cad/mercury_toolhead.py) as two strictly monotonic non-folding lofts: a horizontal-ring vertical plenum starting with a **`2.0 mm` straight vertical neck** matching the `15.4 × 20.4 mm` 5015 discharge (`Z = -13.5 .. -31.25`), unioned with a monotonic X-ring converging nozzle (`X = 28.5 → 18.5`, `16.0 × 4.5 mm`); moved flange-trim cut to `Y ≥ -49.0` | **`22 / 22` horizontal Z-slices** (`Z = -13.7 .. -24.2`, every `0.5 mm`) + **`5 / 5` nozzle X-slices** (`X = 24.0 .. 18.7`) = **0 leaks**, watertight, **`+2.65 mm`** above nozzle, **`+7.00 mm`** from heater block |
| **2** | **Rear Y Stop Contact Order** — Arch bumper at `Y = 190.50` overlapped the MGN12H Y-carriage (`Y = 191.95`) before the X-joint rear face touched | Replaced with mirror-pair **[`y_homing_bumper_left.stl`](stl/toolhead/y_homing_bumper_left.stl)** & **[`y_homing_bumper_right.stl`](stl/toolhead/y_homing_bumper_right.stl)**: mounts into the **inboard Y-2020 side T-slot** (`M5×10 + M5 T-nut`, strictly below carriage), rises **beside** (`x_inboard = +14.5 .. +23.0`, `+1.0 mm` clear of `±13.5` carriage) and **above** (`Z = +14.5 .. +26.5`, `+1.5 mm` clear) the MGN12H block, braced against the Rear Stepper Tower (`Y = +195.0`) with strike pad at **`Y = +187.85 mm`** (`7.15 mm` thick) | Real-STL final-3 mm sweep: stock `XJoint_Bottom` strikes bumper first at **`Y_beam = +173.85 mm`**; MGN12H carriage contact = **`None` (`0.000 mm³` even `+1.0 mm` past stop)**; **`+2.00 mm`** of `350 mm` Y-rail remaining (`192.50` vs `194.50`); **`0.0 mm²` support** |
| **3** | **Bed Centering & Probe Reach** — Frame-centered `300 × 300 mm` bed loses rear Y travel and lacked an explicit nozzle + M12 probe reach overlay | Computed exact frame-referenced nozzle & M12 probe envelopes and plotted both **frame-centered** vs. **front-shifted** `300 × 300 mm` bed overlays on [`mercury_gantry_overview.png`](docs/img/mercury_gantry_overview.png) | See **Bed Centering & M12 Probe Reach** table below (`15.65 mm` rear loss if frame-centered; **100% nozzle coverage** with `1.05 mm` spare if bed center is shifted to **`Y = -16.18 mm`**) |
| **4** | **`+X` Bumper vs. 5015 SHCS Heads** — Installed `3.0 mm`-tall M3 SHCS heads on the 5015 outer face (`X = +39.3`) reached `X = +42.3 mm`, exceeding the old `X = +41.0` bumper by `1.3 mm` | Extended `P1` `+X` rigid saddle bumper to **`X = +44.0 mm`** and aligned both `-X` (`-39.5`) & `+X` (`+44.0`) bumpers to `Y = [-15.5, -7.0], Z = [+21.0, +38.0]` squarely opposing the stock `XJoint_Top` flat inboard wall (`X = ±205.50`) | Real-STL `+X` & `-X` sweeps with all 17 SHCS heads: **`+X` bumper strikes first at `X = +161.75 mm`** (`+1.70 mm` plane margin over 5015 SHCS heads at `X = +42.3`, `+4.96 mm` local clearance to tapered `XJoint_R_Bottom`); **`-X` bumper strikes first at `X = -166.25 mm`** (`+2.00 mm` over M12 probe ring) |

![rev3 fixes proof](docs/img/mercury_rev3_fixes_proof.png)

> **Recommended First Fit Check:** Before printing the full gantry, print one [`y_homing_bumper_left.stl`](stl/toolhead/y_homing_bumper_left.stl) and one [`XJoint_left_bottom.stl`](stl/zerog_m1_1/XJoint_left_bottom.stl), mount them on a 2020 extrusion with an MGN12H rail & carriage, and slide the carriage to the stop by hand to physically verify the `XJoint_Bottom` strikes first while the MGN12H carriage clears by `≥1 mm` on every face.

---

## Core Datum Verification (STEP Ground Truth)

Every datum was extracted from ZeroG's official STEP assembly (`ZeroGDesign/docs`, branch `gh-pages`, `docs/assets/stl/m1_1/mercury_235_assembly.step`, cross-checked against `mercury_370_assembly.step`) and verified with an automated **90-pair 3D interference matrix (incl. all 17 SHCS heads)**, **17-fastener hex-driver access audit**, **27-slice P3 airtightness test**, **real-STL sensorless contact-order sweeps**, and **25-pose CoreXY workspace simulator**:

- **Belt Y-Plane (`Y_BELT`):** **`Y = -20.890 mm`** (`-21.58 .. -20.20`, all 4 ends teeth facing `-Y`), `Z_BELT_A = +5.0 mm`, `Z_BELT_B = +15.0 mm`. `P1` has carved GT2 2 mm-pitch comb teeth, center alignment boss, and `P1b` press-fit (`5.55 mm AF`) nut traps at `X = ±17.2, Z = +10.0`.
- **2020 X-Beam Cut Length:** **`440 mm`** (`= X_in`, NOT `430 mm`, so the top M5 X-Joint T-nut engages fully).
- **Linear Rails (Top-Mounted `MGN12H`):** **`1× 400 mm` X-rail** (`411 mm` clear between X-Joints) + **`2× 350 mm` Y-rails** placed at **`Y = -155.5 .. +194.5 mm`** (`+19.5 mm` from Front Tower `-175`, `+0.5 mm` from Rear Stepper Tower `+195`).
- **Toolhead Serviceability & Access:** All `17 / 17` fasteners use captive M3 hex nuts (zero heat-sets on toolhead) with unobstructed hex-key access, open side-entry 4010 nut slots on `P2`, open-air rear mounting tab on `P3`, and a rear umbilical strain-relief ear on `P1` paired with ZeroG's bundled [`RearSplitloomArm_V1-1-0.stl`](stl/zerog_m1_1/RearSplitloomArm_V1-1-0.stl).

![belt clamp cross section](docs/img/mercury_belt_clamp_section.png)

---

## Verified Frame, Travel, Bed Centering & M12 Probe Reach (`HyperCube 300 V2`)

All frame-referenced coordinates use **`(0, 0)` at the center of the `440 × 400 mm` internal 2020 frame** (`X = [-220, +220]`, `Y = [-200, +200]`, `+Y` = rear stepper towers, `-Y` = front tension towers):

| Parameter | Value | Notes |
| :--- | :--- | :--- |
| **Frame 2020 Internal / Outer (X × Y)** | **`440 × 400 mm`** / **`480 × 440 mm`** | Existing HyperCube 300 V2 frame (`500 mm` Z verticals) |
| **2020 X-Gantry Beam** | **`440 mm`** × 1 | `X = [-220, +220]`, bottom face `19.85 mm` above top of frame 2020s |
| **Linear Rails (`MGN12H`)** | **`1× 400 mm` X + `2× 350 mm` Y** | Y-rails at `Y = [-155.5, +194.5] mm` |
| **Collision-Free Nozzle Reach (Frame Coords)** | **`X = [-165.0, +160.5]`**, **`Y = [-166.7, +134.35]`** | **`325.5 × 301.05 mm`** verified travel (`0 / 25` poses colliding) |
| **Nozzle Local Datum** | `X = 0.0, Y = -39.0, Z = -35.5 mm` | Nozzle tip sits `15.65 mm` below top face of frame 2020s |
| **M12 Probe Offset (Klipper)** | **`x_offset: -28.0, y_offset: 0.0`** | Probe reach in frame coords: **`X = [-193.0, +132.5]`**, **`Y = [-166.7, +134.35]`** |
| **Part-Cooling Duct Clearances** | **`+2.65 mm`** above nozzle / **`+7.00 mm`** from heater block | `1.6 mm` airtight hollow walls (`22/22` Z + `5/5` X slices closed) |
| **CoreXY Belt Constancy** | **`±0.0030 mm`** | Verified across 25 poses (`+10/+10` & `-10/+10` per `10 mm` move) |
| **Verification Audits** | **`0 / 90` pairs · `0 / 17` screws · `27 / 27` duct slices · `3 / 3` contact orders · `0 / 25` poses** | Full JSON in [`sim/report.json`](sim/report.json) |

### Bed Centering & M12 Probe Reach Comparison (`300 × 300 mm` Bed)

Because the nozzle sits `39.0 mm` forward of the X-beam center (`Y_nozzle = Y_beam - 39.0`), measure your actual bed corners relative to the `440 × 400 mm` internal frame before locking Klipper limits:

| Bed Placement Option | Bed Corners (Frame Coords) | Nozzle Coverage | M12 Probe Reach on Bed | Trade-off |
| :--- | :--- | :--- | :--- | :--- |
| **Option A — Existing Frame-Centered Bed** | `X = [-150.0, +150.0]`<br>`Y = [-150.0, +150.0]` | **`300.0 × 284.35 mm`**<br>(`15.65 mm` rear shortfall at `Y = +134.35 .. +150.0`) | `X = [-150.0, +132.5]` (`17.50 mm` right edge inset)<br>`Y = [-150.0, +134.35]` | Zero Z-bed frame rework; set Klipper `position_max` on Y to `284` (or keep `300` with `15.65 mm` front margin) |
| **Option B — Front-Shifted Bed (Recommended)** | `X = [-150.0, +150.0]`<br>`Y = [-166.18, +133.82]`<br>*(bed center shifted `16.18 mm` toward front)* | **`300.0 × 300.0 mm` (100%)**<br>(`1.05 mm` total Y spare: `0.52 mm` front & rear) | `X = [-150.0, +132.5]` (`17.50 mm` right edge inset)<br>`Y = [-166.18, +133.82]` (100% of bed Y) | Full `300 × 300 mm` print area; shift Z-bed carriage/mounts forward by **`~16.2 mm`** |

---

## Printable Parts (`stl/`)

All toolhead & stop STLs in [`stl/toolhead/`](stl/toolhead/) are exported **in their verified print orientations** (`*_installed.stl` are in installed coordinates for CAD assembly inspection and are excluded from the print zip). Official stock ZeroG Mercury One.1 gantry STLs are bundled in [`stl/zerog_m1_1/`](stl/zerog_m1_1/).

![print orientations](docs/img/mercury_print_orientations.png)

### 1. Custom Toolhead & Sensorless Homing Parts (`stl/toolhead/`)

| File | Qty | Volume | Print Orientation | Supports (`cad/printcheck.py`) |
| :--- | :---: | :---: | :--- | :--- |
| [`p1_unified_top_front_body.stl`](stl/toolhead/p1_unified_top_front_body.stl) | 1 | 43.2 cm³ | **Upside-down** (saddle, bumpers, umbilical ear & flange top flat on bed, `2637 mm²` contact) | Minimal tree support under M12 probe ring (`2.8 cm²`) |
| [`p1b_2screw_belt_clamp.stl`](stl/toolhead/p1b_2screw_belt_clamp.stl) | 1 | 4.7 cm³ | **Flat on clamping face** (press-fit M3 nut traps facing up) | **None** (`0.0 mm²`) |
| [`p2_merged_v6_4010_shroud.stl`](stl/toolhead/p2_merged_v6_4010_shroud.stl) | 1 | 6.2 cm³ | **Front 4010 face flat on bed** (all M3 bolt holes vertical) | Single pop-out column **from bed** inside front V6 groove collar (`2.8 cm²`) |
| [`p3_uniflow_5015_hollow_duct.stl`](stl/toolhead/p3_uniflow_5015_hollow_duct.stl) | 1 | 3.0 cm³ | **Inlet-down** (flat straight-neck top inlet & rear tab on bed, `215 mm²` contact) | None needed on X1C (never internal; `30 mm²` minor transition overhang) |
| [`y_homing_bumper_left.stl`](stl/toolhead/y_homing_bumper_left.stl) | **1** | 3.7 cm³ | **Flat on inboard side face** (`328 mm²` bed contact) | **None** (`0.0 mm²`) |
| [`y_homing_bumper_right.stl`](stl/toolhead/y_homing_bumper_right.stl) | **1** | 3.7 cm³ | **Flat on inboard side face** (`328 mm²` bed contact) | **None** (`0.0 mm²`) |
| [`idler_bushing_5to3_30mm_x8.stl`](stl/toolhead/idler_bushing_5to3_30mm_x8.stl) | 0 or 8 | 0.3 cm³ | Upright (optional — **only** if reusing HyperCube `3 mm`-bore idlers) | **None** (`0.0 mm²`) |

### 2. Stock ZeroG Mercury One.1 Gantry (`stl/zerog_m1_1/`)

- **Motor Mounts (Rear Stepper Towers):** `a_stepper_mount_bottom_left.stl`, `a_stepper_mount_bottom_right.stl`, `a_stepper_mount_top_left.stl`, `a_stepper_mount_top_right.stl`
- **Front Tension Towers:** `a_front_tower_left.stl`, `a_front_tower_right.stl`, `front_tension_plate_t-nut_1.stl`, `front_tension_plate_t-nut_2.stl` (or `*_tapped_1/2.stl`)
- **XY Joiners & Spacers:** `XJoint_left_bottom.stl`, `XJoint_left_top.stl`, `XJoint_right_bottom.stl`, `XJoint_right_top.stl`, `a_FlangeSpacer_pair.stl`, `a_Xjoint_8mm/9mm/10mm_Idler_Spacers.stl`
- **Cable Routing & Alignment Tools:** `RearSplitloomArm_V1-1-0.stl`, `rail_alignment_tool.stl`, `left_pulley_alignment_tool.stl`, `right_pulley_alignment_tool.stl`, `front_tower_tool.stl` (optional `y_endstop.stl` also included)

### Recommended Print Settings (Bambu Lab X1 Carbon)
- **Material:** PETG-HS / ABS / ASA (ABS or ASA recommended for `P2` & `P3` near hotend)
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

### Toolhead Fasteners (100% Captive M3 Hex Nuts — Zero Heat-Sets on Toolhead)
| Location | Fasteners | Notes |
| :--- | :--- | :--- |
| **MGN12H Top Mount (`P1`)** | `4× M3×8 SHCS` | `20 × 20 mm` pattern (`X=±10, Y=±10`), 100% unobstructed from top |
| **2-Screw Belt Clamp (`P1` ↔ `P1b`)** | `2× M3×12 SHCS` + `2× M3 hex nuts` | `X = ±17.2, Z = +10.0`; press-fit nuts in `P1b`, center alignment boss |
| **E3D V6 Groove Clamp (`P2` ↔ `P1`)** | `2× M3×20 SHCS` + `2× M3 hex nuts` | `X = ±12.0, Z = +16.25`; drop-in side nut slots in `P1` (`+6.1 mm` ahead of Belt B) |
| **4010 Heatsink Fan (`P2`)** | `4× M3×14 SHCS` + `4× M3 hex nuts` | `32 × 32 mm` pattern; open side-entry captive nut slots on all 4 corners |
| **Mirrored 5015 Blower (`P1` Flange)** | `2× M3×20 SHCS` + `2× M3 hex nuts` | Ears at `(Y=-67.5, Z=+32.0)` & `(Y=-27.5, Z=-7.0)`; intake faces `+X`; `3 mm` SHCS heads at `X=+42.3` sit `1.7 mm` inside `+X` bumper (`+44.0`) |
| **Uniflow 5015 Duct (`P3` ↔ `P1`)** | `2× M3×8 SHCS` + `2× M3 hex nuts` | Open-air rear tab `(Y=-33.0 / -25.5, Z=-15.5)`; full `+X` hex-key access |
| **M12 Probe Pinch (`P1`)** | `1× M3×12 SHCS` + `1× M3 hex nut` | Front pinch ears (`Y=-51.0, Z=0.0`); bolt enters from open `-X` side |

---

## Klipper Reference Config (Sensorless X/Y Homing + M12 Probe)

> **Measure your actual bed corners from the frame first** before finalizing `position_min` / `position_max` and `mesh_min` / `mesh_max`. The example below assumes **Option B (bed shifted `16.2 mm` forward to `Y = [-166.18, +133.82]`)**, where nozzle `(0, 0)` is the front-left corner of the `300 × 300 mm` bed (frame `X = -150, Y = -166.18`). If keeping a **frame-centered bed (Option A)**, limit Y prints to `0 .. 284` mm (`15.65 mm` rear shortfall).

```ini
[stepper_x]
position_min: -15            # Homing to -X strikes P1's X=-39.5 bumper (frame X=-165.0; 15 mm left of bed X=0)
position_endstop: -15
position_max: 310            # Frame X=+160.5 (10.5 mm right of bed X=300; +1.7 mm clear of 5015 SHCS heads)
homing_retract_dist: 0       # Required for TMC2209 StallGuard sensorless homing

[stepper_y]
position_min: 0              # Frame Y_nozzle=-166.2 (Option B front-shifted 300 mm bed; 0.5 mm front margin)
position_endstop: 300        # Homing to +Y squares XJoint_Bottom on y_homing_bumper_left/right (+2.0 mm on rail)
position_max: 300            # Verified total Y travel: 301.05 mm (reduce to 284 if bed stays frame-centered!)
homing_retract_dist: 0

[probe]
x_offset: -28.0
y_offset: 0.0
# Calibrate z_offset with PROBE_CALIBRATE (set M12 tip ~1.5-2.0 mm above nozzle tip)

[bed_mesh]
mesh_min: 10, 10
mesh_max: 278, 290           # Max probe X = 310 + (-28) = 282 mm on bed (18 mm inset from right bed edge)
probe_count: 5, 5
```

---

## Rebuilding & Verifying Locally

```bash
pip install manifold3d trimesh numpy scipy pillow matplotlib shapely networkx rtree
python3 cad/mercury_toolhead.py   # generates stl/toolhead/*.stl + build_info.json
python3 cad/mercury_simulate.py   # runs 90-pair + 17-screw + 27-slice P3 + real-STL contact-order + 25-pose audit
python3 cad/printcheck.py stl/toolhead/*.stl
```
