# HyperCube 300 V2 → ZeroG Mercury One.1 Linear-Rail Conversion (`3× MGN12H`)

Converts the existing **HyperCube 300 V2** (`440 × 400 mm` internal / `480 × 440 mm` outer 2020 V-slot frame) from linear rods to a **ZeroG Mercury One.1 CoreXY linear-rail gantry** using **3× MGN12H** linear rails, official stock ZeroG printed gantry towers & X-joints, and a finalized custom **E3D V6 + 4010 + Mirrored 5015 + M12 Probe** toolhead.

![gantry overview](docs/img/mercury_gantry_overview.png)
![toolhead views](docs/img/mercury_toolhead_views.png)

---

## Critical Engineering Findings Verified Against Official `mercury_235_assembly.step`

Before finalizing the toolhead and BOM, every datum was measured directly from ZeroG's official STEP assembly (`ZeroGDesign/docs`, branch `gh-pages`, `docs/assets/stl/m1_1/mercury_235_assembly.step`, cross-checked with `mercury_370_assembly.step`):

| Item | Initial Estimate | Verified Official Mercury One.1 Ground Truth | Action Taken |
| :--- | :--- | :--- | :--- |
| **Belt Y-Plane (`Y_BELT`)** | `Y = -15.0 mm` | **`Y = -20.890 mm`** (`-21.580 .. -20.200 mm`, teeth face `-Y`) | Shifted front toolhead stack (V6, 4010, 5015, M12, duct) by **`ΔY = -6.0 mm`** so belts pass with `+0.92 mm` clearance; carved **GT2 2 mm-pitch comb teeth** into `P1` rear spine |
| **Upper Belt B (`Z_BELT_B`)** | `Z = +16.0 mm` (`+13..+19`) | **`Z = +15.000 mm`** (`+12.000 .. +18.000 mm`) | Updated `Z_BELT_B = +15.0 mm`, `Z_BELT_A = +5.0 mm` (`+2..+8`), clamp screws centered at **`Z = +10.0 mm`** |
| **2020 X-Gantry Beam Cut** | `430 mm` (`X_in − 10 mm`) | **`440 mm`** (`= X_in`, matching `370 mm` on Ender 5 Pro & `500 mm` on Ender 5 Plus) | **Cut to `440 mm`**, NOT `430 mm` — the top M5 X-Joint T-nut sits `4.5 mm` inboard of `X_in` and would miss a `430 mm` beam |
| **MGN12H Rail Lengths** | `3× 400 mm` | **`1× 400 mm` X-rail + `2× 350 mm` Y-rails** | Clear span between stock Front Tension Tower (`Y=-175`) and Rear Stepper Tower (`Y=+195`) on a `440 mm` outer Y frame is **`370 mm`** — a `400 mm` Y-rail will not fit without cutting, whereas `350 mm` drops right in (`Y = -157 .. +193 mm`) and yields **`302.6 mm` Y-travel** |
| **Toolhead STL Cleanup** | Draft un-booleaned primitives, inverted `P3` normals, no screw holes | **100% watertight `manifold3d` solids** | Rebuilt `P1`, `P1b`, `P2`, `P3` parametrically with true cylindrical E3D V6 groove cradle, all M3 clearance holes & captive M3 hex nut traps, bolted `P3` 2-screw mount, `+2.51 mm` nozzle clearance & `+4.98 mm` heater-block clearance |

![belt clamp cross section](docs/img/mercury_belt_clamp_section.png)

---

## Verified Frame, Rail & Travel Dimensions (`HyperCube 300 V2`)

| Parameter | Value | Notes |
| :--- | :--- | :--- |
| **Frame 2020 Internal Span (X × Y)** | **`440 × 400 mm`** | Existing HyperCube 300 V2 frame (`500 mm` Z verticals) |
| **Frame 2020 Outer Dimensions (X × Y)** | **`480 × 440 mm`** | Y-rail centers at `X = ±230 mm` (`460 mm` spacing) |
| **2020 X-Gantry Beam** | **`440 mm`** × 1 | `X = [-220, +220]`, bottom face `19.85 mm` above top of frame 2020s |
| **X Linear Rail (Top-Mounted)** | **`400 mm` MGN12H** × 1 | Centered on X-beam (`411 mm` clear between X-Joints → `+5.5 mm`/end) |
| **Y Linear Rails (Top-Mounted)** | **`350 mm` MGN12H** × 2 | Placed `Y = -157 .. +193 mm` (`+18 mm` clear of Front Tower, `+2 mm` clear of Rear Tower) |
| **Collision-Free Nozzle Travel (X × Y)** | **`322.6 × 302.6 mm`** | Full `300 × 300 mm` print area with margin (`0 / 25` poses colliding) |
| **Nozzle Centerline (Toolhead Local)** | `X = 0.0, Y = -39.0, Z = -35.5 mm` | Nozzle tip sits `15.65 mm` below top face of frame 2020s |
| **M12 Probe Offset (Klipper)** | **`x_offset: -28.0, y_offset: 0.0`** | Split C-ring on left side of `P1` (`X = -28.0, Y = -39.0`) |
| **CoreXY Belt Length Constancy** | **`±0.0029 mm`** | Verified across 25 workspace poses (`+10/+10` & `-10/+10` per `10 mm` move) |
| **Toolhead 3D Interference Check** | **`0 / 77 pairs`** | Zero collisions across all printed parts, fans, V6, M12 locknut, belts, carriage & 2020 |

---

## Printable Parts (`stl/`)

All toolhead STLs in [`stl/toolhead/`](stl/toolhead/) are exported **in their verified print orientations** (`*_installed.stl` are in installed toolhead coordinates for CAD reference). Official stock ZeroG Mercury One.1 gantry STLs are bundled in [`stl/zerog_m1_1/`](stl/zerog_m1_1/).

![print orientations](docs/img/mercury_print_orientations.png)

### 1. Custom Toolhead (`stl/toolhead/`)

| File | Qty | Volume | Print Orientation | Supports (`cad/printcheck.py`) |
| :--- | :---: | :---: | :--- | :--- |
| [`p1_unified_top_front_body.stl`](stl/toolhead/p1_unified_top_front_body.stl) | 1 | 37.0 cm³ | **Upside-down** (MGN12H saddle & flange top flat on bed, `2119 mm²` contact) | Minimal tree support **from bed** under M12 probe ring (`2.7 cm²`); main body, spine, V6 ramp & swept 5015 flange are support-free |
| [`p1b_2screw_belt_clamp.stl`](stl/toolhead/p1b_2screw_belt_clamp.stl) | 1 | 4.8 cm³ | **Flat on clamping face** (captive M3 nut traps facing up) | **None** (`0.0 mm²`) |
| [`p2_merged_v6_4010_shroud.stl`](stl/toolhead/p2_merged_v6_4010_shroud.stl) | 1 | 6.2 cm³ | **Front 4010 face flat on bed** (all M3 bolt holes vertical) | Single pop-out column **from bed** inside front V6 groove collar (`2.6 cm²`) |
| [`p3_uniflow_5015_hollow_duct.stl`](stl/toolhead/p3_uniflow_5015_hollow_duct.stl) | 1 | 2.6 cm³ | **Inlet-down** (flat top inlet & 2-screw tab on bed, `247 mm²` contact) | None needed on X1C (or touching-bed tree support only; never internal) |
| [`idler_bushing_5to3_30mm_x8.stl`](stl/toolhead/idler_bushing_5to3_30mm_x8.stl) | 0 or 8 | 0.3 cm³ | Upright (optional — **only** if reusing HyperCube `3 mm`-bore idlers) | **None** (`0.0 mm²`) |

### 2. Stock ZeroG Mercury One.1 Gantry (`stl/zerog_m1_1/`)

Print directly from [`stl/zerog_m1_1/`](stl/zerog_m1_1/) (sourced from `ZeroGDesign/docs` `gh-pages` `docs/assets/stl/m1_1/`):
- **Rear Stepper Towers:** `a_stepper_mount_bottom_left.stl`, `a_stepper_mount_bottom_right.stl`, `a_stepper_mount_top_left.stl`, `a_stepper_mount_top_right.stl`
- **Front Tension Towers:** `a_front_tower_left.stl`, `a_front_tower_right.stl`, `front_tension_plate_t-nut_1.stl`, `front_tension_plate_t-nut_2.stl` (or `*_tapped_1/2.stl` if your Y-extrusion ends are M5-tapped)
- **X-Joints & Spacers:** `XJoint_left_bottom.stl`, `XJoint_left_top.stl`, `XJoint_right_bottom.stl`, `XJoint_right_top.stl`, `a_FlangeSpacer_pair.stl`, and the matching idler spacer set (`a_Xjoint_9mm_Idler_Spacers.stl` for standard 9 mm-tall 20T idlers; 8 mm & 10 mm also included)
- **Endstop & Alignment Tools:** `y_endstop.stl`, `rail_alignment_tool.stl`, `left_pulley_alignment_tool.stl`, `right_pulley_alignment_tool.stl`, `front_tower_tool.stl`

### Recommended Print Settings (Bambu Lab X1 Carbon)
- **Material:** PETG-HS / ABS / ASA (ABS or ASA recommended for `P2` & `P3` near hotend)
- **Layer height:** `0.20 mm` | **Line width:** `0.40 mm` (forced — gives exact 4-perimeter `1.6 mm` hollow walls on `P3`)
- **Walls:** `4` | **Top / Bottom:** `5 layers` | **Infill:** `40% Cubic` (or Gyroid)

---

## Hardware & Fastener BOM

### Motion & Frame Hardware
| Qty | Item |
| :---: | :--- |
| 1 | 2020 V-slot aluminum extrusion, **`440 mm`** (X-gantry beam) |
| 1 | MGN12 rail **`400 mm`** + MGN12H carriage (top-mounted on X-beam) |
| 2 | MGN12 rail **`350 mm`** + MGN12H carriages (top-mounted on left/right Y 2020s) |
| ~50 | M3×8 SHCS + M3 roll-in T-nuts (mounting MGN12 rails to 2020s) |
| 2 | GT2 6 mm belt (fiberglass/steel core), ~`2.0 m` per belt (`4.0 m` total; simulated loop ≈ `1.77 m` each) |

### Gantry Pulleys & Bearings (Stock Mercury One.1 — Recommended)
| Qty | Item |
| :---: | :--- |
| 20 | `F695-2RS` flanged bearings (10× double stacks across towers & X-joints) |
| 2 | 20T GT2 toothed idlers, `5 mm` bore, 6 mm belt (for Left & Right X-Joints) |
| 2 | 20T GT2 motor pulleys, `5 mm` bore (on existing NEMA 17 steppers) |
| 10 | `5 × 30 mm` steel dowel pins + `5×10×1 mm` M5 shims |
| ~12 | M3×5×4 heat-set inserts + M3×30 / M3×8 / M5×12 / M5×20 SHCS + M5 T-nuts (per stock Mercury One.1 manual) |

> **Reusing HyperCube 300 V2 `3 mm`-bore idlers?** Print `8×` [`idler_bushing_5to3_30mm_x8.stl`](stl/toolhead/idler_bushing_5to3_30mm_x8.stl) (`4.95 mm OD × 3.25 mm ID × 30 mm`) and run `M3×35` SHCS + locknuts in place of the `5 × 30 mm` dowel pins. (Stock `F695-2RS` + `5 mm` pins remain recommended for maximum stiffness and zero belt drift.)

### Toolhead Fasteners (All Captive M3 Hex Nuts — No Heat-Sets Needed on Toolhead!)
| Location | Fasteners | Notes |
| :--- | :--- | :--- |
| **MGN12H Top Mount (`P1`)** | `4× M3×8 SHCS` | `20 × 20 mm` pattern at `X = ±10, Y = ±10`; 100% unobstructed from above (`3.0 mm` thread in carriage) |
| **2-Screw Belt Clamp (`P1` ↔ `P1b`)** | `2× M3×10` (or `M3×12`) SHCS + `2× M3 hex nuts` | At `X = ±16.0, Z = +10.0`, squarely between Belt A (`Z=+5`) & Belt B (`Z=+15`); flush-counterbored in `P1`, captive nuts in `P1b` |
| **E3D V6 Groove Clamp (`P2` ↔ `P1`)** | `2× M3×20 SHCS` + `2× M3 hex nuts` | At `X = ±12.0, Z = +16.25`; drop-in side nut slots in `P1` (`+6.1 mm` safely ahead of Belt B) |
| **4010 Heatsink Fan (`P2`)** | `4× M3×14` (or `M3×16`) SHCS + `4× M3 hex nuts` | `32 × 32 mm` pattern (`X = ±16, Z = -19 / +13`); rear nut pockets in `P2` |
| **Mirrored 5015 Blower (`P1` Flange)** | `2× M3×20 SHCS` + `2× M3 hex nuts` | Diagonal ears at `(Y=-67.5, Z=+32.0)` & `(Y=-27.5, Z=-7.0)`; intake faces `+X`, captive nuts on `-X` bosses |
| **Uniflow 5015 Duct (`P3` ↔ `P1`)** | `2× M3×8 SHCS` + `2× M3 hex nuts` | At `Y = -44.0 / -31.0, Z = -15.5`; accessible from open `+X` side |
| **M12 Probe Pinch (`P1`)** | `1× M3×12 SHCS` + `1× M3 hex nut` | At `X = -39.5, Z = 0.0` through split C-ring ears |

---

## Assembly Order

1. **Frame & Y-Rails:** Mount the `2× 350 mm` MGN12H rails centered on top of the left and right Y 2020 extrusions using `rail_alignment_tool.stl`, positioned `27 mm` from the rear outer frame face (`Y = -157 .. +193 mm`, leaving `18 mm` to Front Towers and `2 mm` to Rear Stepper Towers).
2. **Stock ZeroG Towers & X-Joints:** Install Rear Stepper Towers, Front Tension Towers, and bolt the Left & Right X-Joints (`XJoint_*_bottom` + `XJoint_*_top`) onto the Y MGN12H carriages, clamping the **`440 mm`** 2020 X-gantry beam with `4× M5×12` + M5 T-nuts.
3. **X-Rail:** Center the `400 mm` MGN12H rail on top of the `440 mm` X-beam (`+5.5 mm` clearance to each X-Joint).
4. **Toolhead Base (`P1` + `P1b`) & Belts:**
   - Drop all captive M3 hex nuts into `P1` (2× V6 side slots, 2× 5015 bosses, 2× duct bosses, 1× M12 rear ear) and `P1b` (2× rear traps).
   - Bolt `P1` straight down onto the X MGN12H carriage with `4× M3×8 SHCS`.
   - Route Lower Belt A (`Z = +5 mm`) and Upper Belt B (`Z = +15 mm`) per standard Mercury One.1 routing (all 4 belt ends enter with **teeth facing forward `-Y`** into `P1`'s GT2 comb teeth). Clamp with `P1b` and `2× M3×10/12 SHCS`, then tension evenly using the Front Tension Towers.
5. **Hotend, Fans, Duct & Probe:**
   - Seat the E3D V6 into `P1`'s rear groove cradle, bolt `P2` on from the front with `2× M3×20 SHCS`, and mount the 4010 fan (`4× M3×14`).
   - Mount the mirrored 5015 blower on `P1`'s right flange (`2× M3×20`, intake facing `+X`), then bolt `P3` directly beneath its discharge (`2× M3×8`).
   - Insert the M12 inductive probe into the left C-ring, set tip ~`1.5–2.0 mm` above the nozzle tip, and tighten the `M3×12` pinch bolt.

---

## Rebuilding & Verifying Locally

```bash
pip install manifold3d trimesh numpy scipy pillow matplotlib shapely networkx rtree
python3 cad/mercury_toolhead.py   # regenerates stl/toolhead/*.stl + build_info.json
python3 cad/mercury_simulate.py   # runs 77-pair toolhead + 25-pose CoreXY sim + renders docs/img/*.png
python3 cad/printcheck.py stl/toolhead/*.stl
```
