# HyperCube 300 V2 → ZeroG Mercury One.1 Linear-Rail Conversion (`3× MGN12H`, Sensorless Homing + M12 Probe)

Converts the existing **HyperCube 300 V2** (`440 × 400 mm` internal / `480 × 440 mm` outer 2020 V-slot frame) from linear rods to a **ZeroG Mercury One.1 CoreXY linear-rail gantry** using **3× MGN12H** linear rails, official stock ZeroG printed gantry towers & X-joints, **sensorless X/Y homing** with integrated auto-squaring hard-stops, and a finalized custom **E3D V6 + 4010 + Mirrored 5015 + M12 Probe** toolhead.

![gantry overview](docs/img/mercury_gantry_overview.png)
![toolhead views](docs/img/mercury_toolhead_views.png)

---

## Critical Engineering Findings & Rev 2 Design Critique Fixes

Every datum was measured directly from ZeroG's official STEP assembly (`ZeroGDesign/docs`, branch `gh-pages`, `docs/assets/stl/m1_1/mercury_235_assembly.step`, cross-checked against `mercury_370_assembly.step`) and audited with an automated **77-pair 3D interference matrix**, **17-fastener hex-driver access checker**, and **25-pose CoreXY workspace simulator**:

| Issue Caught | Root Cause | Verified Fix Applied |
| :--- | :--- | :--- |
| **Belt Y-Plane (`Y_BELT`)** | Initial estimate `-15.0 mm` vs. official STEP **`Y = -20.890 mm`** (`-21.58 .. -20.20`, teeth face `-Y`) | Shifted front toolhead stack **`ΔY = -6.0 mm`** (`+0.92 mm` clear of belts) & carved **GT2 2 mm-pitch comb teeth** into `P1` rear spine |
| **Upper Belt B (`Z_BELT_B`)** | Initial estimate `+16.0 mm` vs. official STEP **`Z = +15.000 mm`** (`+12..+18`) | Updated `Z_BELT_B = +15.0 mm`, `Z_BELT_A = +5.0 mm`, clamp screws centered at **`Z = +10.0 mm`** |
| **2020 X-Beam Cut Length** | `430 mm` (`X_in − 10`) misses the top M5 X-Joint T-nut (`4.5 mm` inside `X_in`) | **Cut X-beam to `440 mm`** (`= X_in`, matching `370 mm` on Ender 5 Pro & `500 mm` on Ender 5 Plus) |
| **Y MGN12H Rail Length** | Clear span between stock Front Tower (`-175`) & Rear Tower (`+195`) on `440 mm` Y frame is `370 mm` (`400 mm` rail collides!) | Use **`2× 350 mm` Y-rails** (`Y = -156 .. +194 mm`) + **`1× 400 mm` X-rail** (`411 mm` clear between X-Joints) |
| **Sensorless Homing Impact Protection** | Without bumpers, `-X` homing would slam the **M12 probe clamp** and `+X` would slam the **5015 blower** into the X-Joints; `+Y` would overrun the Y-rail ends | Rotated M12 pinch ears to front (`X = -37.5`); integrated rigid **`-X` (`X=-39.5`)** & **`+X` (`X=+41.0`)** saddle bumpers (`+2.0 mm` / `+1.7 mm` safety margin); added **`y_homing_bumper_x2.stl`** (`4.5 mm` auto-squaring rear stops keeping Y carriages **`+2.05 mm`** safely on the `350 mm` rails) |
| **Belt Clamp Screw Access & Nut Retention** | At `X = ±16`, M3 screw heads overlapped the lower corner of `P1`'s V6 cradle; `P1b` had no alignment key | Moved belt clamp screws to **`X = ±17.2, Z = +10.0`** with 45° V6-cradle corner bevels; added center registration boss on `P1` + matching pocket & press-fit (`5.55 mm AF`) nut traps on `P1b` |
| **4010 & Duct Screw Access** | Upper 4010 nut pockets were boxed in behind `P2` side baffles; `P3` front duct screw was blocked by the duct sweep | Cut **open side-entry M3 nut slots** on all 4 corners of `P2`; moved `P3` mounting bolts to open-air rear tab (`Y = -33.0 / -25.5, Z = -15.5`) → **`17 / 17` fasteners unobstructed** |
| **Umbilical Cable Strain Relief** | No cable tie-off on toolhead or rear frame | Added support-free **rear umbilical ear** on `P1` (2× zip-tie slots + M3 guide hole) + bundled ZeroG **`RearSplitloomArm_V1-1-0.stl`** |

![belt clamp cross section](docs/img/mercury_belt_clamp_section.png)

---

## Verified Frame, Rail, Homing & Travel Dimensions (`HyperCube 300 V2`)

| Parameter | Value | Notes |
| :--- | :--- | :--- |
| **Frame 2020 Internal / Outer (X × Y)** | **`440 × 400 mm`** / **`480 × 440 mm`** | Existing HyperCube 300 V2 frame (`500 mm` Z verticals) |
| **2020 X-Gantry Beam** | **`440 mm`** × 1 | `X = [-220, +220]`, bottom face `19.85 mm` above top of frame 2020s |
| **Linear Rails (Top-Mounted)** | **`1× 400 mm` X + `2× 350 mm` Y** (`MGN12H`) | Y-rails mounted at `Y = -156 .. +194 mm` (`+19 mm` from Front Tower, `+1 mm` from Rear Tower) |
| **Collision-Free Nozzle Travel (X × Y)** | **`328.5 × 301.1 mm`** | Full `300 × 300 mm` bed with margin (`0 / 25` poses colliding) |
| **Nozzle Local Datum** | `X = 0.0, Y = -39.0, Z = -35.5 mm` | Nozzle tip sits `15.65 mm` below top face of frame 2020s |
| **M12 Probe Offset (Klipper)** | **`x_offset: -28.0, y_offset: 0.0`** | Front-pinch split C-ring on left side of `P1` (`+2.0 mm` behind `-X` bumper) |
| **Part-Cooling Duct Clearances** | **`+2.51 mm`** above nozzle / **`+4.98 mm`** from heater block | `1.6 mm` watertight hollow walls (4 perimeters @ `0.40 mm`) |
| **CoreXY Belt Constancy** | **`±0.0030 mm`** | Verified across 25 poses (`+10/+10` & `-10/+10` per `10 mm` move) |
| **Verification Audits** | **`0 / 77` collisions · `0 / 17` blocked screws · `0 / 25` pose hits** | See [`sim/report.json`](sim/report.json) |

---

## Printable Parts (`stl/`)

All toolhead STLs in [`stl/toolhead/`](stl/toolhead/) are exported **in their verified print orientations** (`*_installed.stl` are in installed coordinates). Official stock ZeroG Mercury One.1 gantry STLs are bundled in [`stl/zerog_m1_1/`](stl/zerog_m1_1/).

![print orientations](docs/img/mercury_print_orientations.png)

### 1. Custom Toolhead & Sensorless Homing Parts (`stl/toolhead/`)

| File | Qty | Volume | Print Orientation | Supports (`cad/printcheck.py`) |
| :--- | :---: | :---: | :--- | :--- |
| [`p1_unified_top_front_body.stl`](stl/toolhead/p1_unified_top_front_body.stl) | 1 | 42.7 cm³ | **Upside-down** (saddle, bumpers, umbilical ear & flange top flat on bed, `2585 mm²` contact) | Minimal tree support **from bed** under M12 probe ring (`2.8 cm²`) |
| [`p1b_2screw_belt_clamp.stl`](stl/toolhead/p1b_2screw_belt_clamp.stl) | 1 | 4.7 cm³ | **Flat on clamping face** (press-fit M3 nut traps facing up) | **None** (`0.0 mm²`) |
| [`p2_merged_v6_4010_shroud.stl`](stl/toolhead/p2_merged_v6_4010_shroud.stl) | 1 | 6.2 cm³ | **Front 4010 face flat on bed** (all M3 bolt holes vertical) | Single pop-out column **from bed** inside front V6 groove collar (`2.6 cm²`) |
| [`p3_uniflow_5015_hollow_duct.stl`](stl/toolhead/p3_uniflow_5015_hollow_duct.stl) | 1 | 2.6 cm³ | **Inlet-down** (flat top inlet & rear tab on bed, `247 mm²` contact) | None needed on X1C (never internal) |
| [`y_homing_bumper_x2.stl`](stl/toolhead/y_homing_bumper_x2.stl) | **2** | 3.1 cm³ | **Flat on rear face** (auto-squaring `+Y` sensorless hard-stops) | **None** (`0.2 cm²` tiny chamfer) |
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
| ~50 | M3×8 SHCS + M3 roll-in T-nuts (rails + 2× `y_homing_bumper_x2` side-slot mounts) |
| 2 | GT2 6 mm belt (~`2.0 m` per belt; simulated loop ≈ `1.77 m` each) |
| 20 + 2 + 2 | `20× F695-2RS` bearings + `2× 20T` 5 mm-bore toothed idlers + `2× 20T` 5 mm-bore motor pulleys + `10×` `5×30 mm` pins + M5 shims *(or reuse HyperCube 3 mm-bore idlers with `8× idler_bushing_5to3_30mm_x8.stl` + `M3×35` SHCS)* |

### Toolhead Fasteners (100% Captive M3 Hex Nuts — Zero Heat-Sets on Toolhead)
| Location | Fasteners | Notes |
| :--- | :--- | :--- |
| **MGN12H Top Mount (`P1`)** | `4× M3×8 SHCS` | `20 × 20 mm` pattern (`X=±10, Y=±10`), 100% unobstructed from top |
| **2-Screw Belt Clamp (`P1` ↔ `P1b`)** | `2× M3×12 SHCS` + `2× M3 hex nuts` | `X = ±17.2, Z = +10.0`; press-fit nuts in `P1b`, center alignment boss |
| **E3D V6 Groove Clamp (`P2` ↔ `P1`)** | `2× M3×20 SHCS` + `2× M3 hex nuts` | `X = ±12.0, Z = +16.25`; drop-in side nut slots in `P1` (`+6.1 mm` ahead of Belt B) |
| **4010 Heatsink Fan (`P2`)** | `4× M3×14 SHCS` + `4× M3 hex nuts` | `32 × 32 mm` pattern; open side-entry captive nut slots on all 4 corners |
| **Mirrored 5015 Blower (`P1` Flange)** | `2× M3×20 SHCS` + `2× M3 hex nuts` | Ears at `(Y=-67.5, Z=+32.0)` & `(Y=-27.5, Z=-7.0)`; intake faces `+X` |
| **Uniflow 5015 Duct (`P3` ↔ `P1`)** | `2× M3×8 SHCS` + `2× M3 hex nuts` | Open-air rear tab `(Y=-33.0 / -25.5, Z=-15.5)`; full `+X` hex-key access |
| **M12 Probe Pinch (`P1`)** | `1× M3×12 SHCS` + `1× M3 hex nut` | Front pinch ears (`Y=-51.0, Z=0.0`); bolt enters from open `-X` side |

---

## Klipper Reference Config (Sensorless X/Y Homing + M12 Probe)

```ini
[stepper_x]
position_min: 0
position_endstop: 0          # Homing to -X strikes P1's rigid X=-39.5 saddle bumper (+2 mm clear of M12!)
position_max: 320            # Verified collision-free X travel: 328.5 mm (safe 300 mm bed centered)
homing_retract_dist: 0       # Required for TMC2209 StallGuard sensorless homing

[stepper_y]
position_min: 0
position_endstop: 300        # Homing to +Y squares both X-Joints on y_homing_bumper_x2 (+2.05 mm inside Y-rails!)
position_max: 300            # Verified collision-free Y travel: 301.1 mm
homing_retract_dist: 0

[probe]
x_offset: -28.0
y_offset: 0.0
# Calibrate z_offset with PROBE_CALIBRATE (set M12 tip ~1.5-2.0 mm above nozzle tip)
```

---

## Rebuilding & Verifying Locally

```bash
pip install manifold3d trimesh numpy scipy pillow matplotlib shapely networkx rtree
python3 cad/mercury_toolhead.py   # generates stl/toolhead/*.stl + build_info.json
python3 cad/mercury_simulate.py   # runs 77-pair + 17-screw + 25-pose CoreXY audit + renders docs/img/*.png
python3 cad/printcheck.py stl/toolhead/*.stl
```
