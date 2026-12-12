# HyperCube 300 V2 → ZeroG Mercury One.1 Linear-Rail Conversion

Converts a **HyperCube 300 V2** (Rev 20.6 frame: 420 × 400 mm internal / 460 × 440 × 420 mm outer, Y through the top corners, 400 mm uprights running to the floor) from rods to a **ZeroG Mercury One.1 CoreXY** gantry:
- 3× MGN12H rails and the stock ZeroG printed towers and X-joints.
- Sensorless X/Y homing with auto-squaring hard stops.
- An own 4-part toolhead (rev 3, below) for the existing **CR-10 heatsink + bimetal + Volcano** hotend (4010 on the shroud), an M12 probe and a single 5015 at the rear; Bowden.
- A new two-sided Z axis and an acrylic enclosure.

| Doc | Use it for |
|---|---|
| [PARTS_LIST.md](PARTS_LIST.md) | Everything to print (14 print batches, part orientations and supports) and to buy (priced Cairo list) |
| [BUILD_KIT.md](BUILD_KIT.md) | Assembly: gantry, toolhead, Z axis, enclosure |
| [Before first power-up](BUILD_KIT.md#before-first-power-up) | Fresh Klipper deploy, probe voltage divider, bed resistance, PROBE_CALIBRATE |
| [CHANGELOG.md](CHANGELOG.md) | Design history (Rev 3 → Rev 20.6) |

**[Build site: 3D model, guide, BOM](https://omardardery.github.io/Dardexy-3d-printer/)** · [Guide](https://omardardery.github.io/Dardexy-3d-printer/guide/) · [BOM](https://omardardery.github.io/Dardexy-3d-printer/bom/) · [Exploded motor mounts](https://omardardery.github.io/Dardexy-3d-printer/#motors) · [Exploded front tensioners](https://omardardery.github.io/Dardexy-3d-printer/#tensioners)

The viewer places all 12 stock ZeroG gantry STLs from the [ZeroG Mercury 235 STEP assembly](https://github.com/ZeroGDesign/docs/blob/gh-pages/docs/assets/stl/m1_1/mercury_235_assembly.zip). The **Printer** tab shows the whole Rev 20.6 machine: frame, both Z sides (real printed STLs, motors under the bottom holders), 65 mm feet and the 310 mm bed on its two 2020 X beams, with a **Bed Z** slider (0–300 mm). It simulates both CoreXY belts in 3D (belt A at Z +5, belt B at Z +15), with a `Play path` animation. Purchased hardware is schematic.

![gantry overview](docs/img/mercury_gantry_overview.png)

## Toolhead (own design, rev 3)

The build toolhead (it replaces the earlier E34M1-based one); report with checks and CFD: [`docs/toolhead_own.md`](docs/toolhead_own.md), generator `cad/toolhead_own.py`, STLs `stl/toolhead_own/`. **Not yet printed or test-fitted.** Keeps the nozzle (X0, Y −34.64) and probe (−26.5, −12.36), so the Klipper offsets are unchanged. The duct and belt grabbers come from [E34M1](https://github.com/jon-harper/E34M1) by Jonathan Harper (CC BY-NC-SA 4.0, see [`stl/toolhead/e34m1/LICENSE`](stl/toolhead/e34m1/LICENSE)); the own parts use the same license.

Experiment (not the build toolhead): a 3-part box toolhead with the 4010 on the front, the 5015 on the right breathing from inside, and a hex-grille left face with the probe clamp. See [`docs/toolhead_box.md`](docs/toolhead_box.md), generator `cad/toolhead_box.py`, STLs `stl/toolhead_box/`.

| Part | Role |
|---|---|
| `own_plate` | MGN12H deck (4× M3×8), front plate for the CR-10 heatsink (2× M3×16), notches for the stock E34M1 belt grabbers (belts clamp from the front), X-stop faces, rear vent slots |
| `own_shroud` | Holds the heatsink to the plate, carries the 4010 (4× M3×16), roof over the heatsink with a bore for the heatsink's own PTFE coupler (no cap on top), zip-tie slots on both ribs for the leads |
| `own_probe_mount` | M12 probe C-clamp (radial M3×8 + nut) on the shroud's left rib |
| `own_duct` | E34M1 Dual Horns + Rear Inlet merged; 5015 at the rear; 2× M3×30 into the plate |
| E34M1 belt grabbers (2) | Stock parts, held by the plate notches (no screws) |

- **Checks:** 0 mm³ interference between parts and hardware; X-stop contact only on the plate; rear stepper gap ≥ 5 mm.
- **Part cooling (CFD, ±10 %):** bed 6.75 m/s vs 5.19 stock; heatsink fins 6.09 vs 4.31.
- **Material:** PETG-HS; duct needs supports.
- **Open test-fit risks:** MGN12H thread depth for M3×8, M3×30 is not a stocked length yet, belt grabbers are held by the plate notch only, lead routing is open zip-tie slots (no tunnels).

## Key numbers

Frame coordinates: (0, 0) is the centre of the 420 × 400 mm internal frame, and +Y is the rear (stepper towers).

| Parameter | Value | Notes |
|---|---|---|
| Frame (Rev 20.6) | 2020, top: **2× 440 Y running through the corners** + 2× 420 X between; bottom: 2× 420 X + 2× 400 Y between the uprights; **4× 400 mm** full-height uprights; outer 460 × 440 × 420 (X sized so the nozzle spans the 310 mm bed plate) | Z motors hang 25 mm below the frame (65 mm feet): **Z travel ≈ 301 mm** |
| X beam | 2020, **420 mm** (internal width; shorter and the X-joint T-nuts lose engagement) | Bottom face 19.85 mm above the frame top |
| Rails | 1× 375 mm X (15 holes), 2× 350 mm Y (MGN12H) | Y rails at Y **−160..+190** (Rev 19: 4.5 mm forward so the Rear Inlet clears the rear stepper mounts) |
| Belt plane | Y −20.89, belt A at Z +5, belt B at Z +15 | GT2, 6 teeth per end clamped |
| Nozzle reach | X −155.25..+155.27, Y −167.89..+126.21 (**310.5 × 294.1 mm**) | Hard stops at X ±156.25 (X stop blocks, 8.55 mm of X rail left) and Y_nozzle +126.71 |
| Nozzle datum (toolhead frame) | X 0, Y −34.64, Z −30.5 (Volcano tip) | 10.65 mm below the frame top |
| M12 probe offset | `x_offset: -26.5`, `y_offset: -12.36` | Probe reach X −181.75..+128.77, Y −180.25..+113.85 |
| Part cooling | Own duct (E34M1 Dual Horns + Rear Inlet merged, single 5015) | Nozzle tip 0.96 mm below the duct outlets |
| Belt length change across the workspace | ±0.0039 mm | 25 poses |
| Sim audits | **0 / 406** collision pairs · **0 / 18** blocked fasteners · **27 / 27** screw lengths · insertion sweeps clear · X/Y stop contact order OK · **0 / 25** gantry poses | Gantry audit of the earlier E34M1 toolhead ([`sim/report.json`](sim/report.json)); the own toolhead's checks are in [`docs/toolhead_own.md`](docs/toolhead_own.md) |

### Bed placement (300 × 300 bed)

The nozzle sits 34.64 mm forward of the beam centre and the +Y stop sits forward (rear inlet of the duct), so Y reach is 294.1 mm:

| Option | Bed corners (frame) | Nozzle coverage | Notes |
|---|---|---|---|
| A — frame-centred | X ±150, Y ±150 | 300 × 276.2 (23.8 mm short at the rear) | |
| **B — shifted 17.8 mm forward (recommended)** | X ±150, Y −167.8..+132.2 | **300 × 294** (rear ≈ 6 mm strip unreachable) | Z axis is built for this (`Y_BED_CENTER = -17.8`) |

The probe can't reach the right ≈ 23 mm or the rear ≈ 21 mm of the bed, so `bed_mesh` extrapolates there.

## Klipper reference config

> Measure your real −X and +Y stop positions against the bed's front-left corner before printing near the edges. The values below are for bed option B (Rev 20.6 frame).

```ini
[stepper_x]
position_min: -6.25          # -X stop (frame X -156.25) is 6.25 mm left of bed X 0
position_endstop: -6.25
position_max: 305.0          # 1.27 mm shy of the +X stop (frame X +156.27)
homing_retract_dist: 0       # sensorless (TMC2209 StallGuard)

[stepper_y]
position_min: 0
position_endstop: 294.5      # +Y stop (frame Y_nozzle +126.71)
position_max: 294.5
homing_retract_dist: 0

[stepper_z]
endstop_pin: probe:z_virtual_endstop
position_min: -2.0           # allows PROBE_CALIBRATE / TESTZ
position_max: 298            # ~301 mm of bed travel (Z holders + bed holder v6, cad/z_fit_sim.py)

[safe_z_home]
home_xy_position: 176.5, 162.36  # puts the M12 probe (-26.5, -12.36) at the bed centre (150, 150); klipper/printer.cfg does the same move in its _HOME_Z macro
speed: 100
z_hop: 10
z_hop_speed: 10

[probe]
x_offset: -26.5
y_offset: -12.36
# PROBE_CALIBRATE; set the M12 tip ~1.5-2.0 mm above the nozzle tip

[bed_mesh]
mesh_min: 10, 10
mesh_max: 276, 278           # probe reach: bed X <= 278.8, Y <= 281.7
probe_count: 5, 5
```

Nozzle wipe macro: [`klipper/clean_nozzle.cfg`](klipper/clean_nozzle.cfg) (setup in [BUILD_KIT](BUILD_KIT.md) step 10; Rev 20.6: the narrower frame leaves no reachable strip left of the bed, so the brush is unsupported).

## Optional upgrades

The base build is complete without them. Accelerometer + input shaper, bed thermal cutoff, filament runout sensor, separate Z drivers with `Z_TILT_ADJUST`, direct drive: see [BUILD_KIT § Optional upgrades](BUILD_KIT.md#optional-upgrades-not-part-of-the-base-build).

## 200 mm bed variant
A smaller build (214 mm MK2b-style bed, 360 × 340 frame) shares every printed part except `z_bed_holder_200.stl`. Cut lengths and BOM diff: [PARTS_LIST_200.md](PARTS_LIST_200.md). Klipper: `klipper/printer_200.cfg`. CAD/sim: `DARDEXY_VARIANT=200 python3 cad/mercury_simulate.py`.

## Repository

| Path | Contents |
|---|---|
| [`stl/toolhead_own/`](stl/toolhead_own/) | Build toolhead (rev 3): print-oriented `*.stl`, plus `*_installed.stl` in assembly coordinates |
| [`stl/toolhead/`](stl/toolhead/) | X/Y stops, optional shims and bushings, E34M1 belt grabbers |
| [`stl/legacy/`](stl/legacy/) | Superseded E34M1-based toolhead parts (reference only, do not print) |
| [`stl/toolhead/e34m1/`](stl/toolhead/e34m1/) | E34M1 parts (CC BY-NC-SA 4.0, © 2023 Jonathan Harper); only the belt grabber is used in the build. `LICENSE` |
| [`stl/zerog_m1_1/`](stl/zerog_m1_1/) | Stock ZeroG Mercury One.1 parts (front towers and X-joint bottoms in Flux-insert versions) |
| [`stl/z_axis/`](stl/z_axis/), [`stl/enclosure/`](stl/enclosure/), [`dxf/enclosure/`](dxf/enclosure/) | Z axis, enclosure prints, laser-cut panels |
| `cad/mercury_toolhead.py` / `cad/mercury_simulate.py` | Toolhead CAD / full verification (collisions, fastener access and screw lengths, insertion sweeps, stop contact order, gantry and belt sweeps) |
| `cad/z_axis.py`, `cad/enclosure.py`, `cad/nozzle_brush.py`, `cad/prep_flux_hardware.py` | Z axis, enclosure, brush, Flux-insert X-joints and shims |
| `cad/printcheck.py` | Overhang/support check |
| `cad/e34m1_import.py` | Copies and places the E34M1 parts from a clone of the E34M1 repo |
| `cad/render_toolhead.py`, `cad/toolhead_check_dims.py` | Toolhead renders (from the viewer, via Playwright) and the assembly check drawing |

![verification](docs/img/mercury_verification.png)
![toolhead sections](docs/img/mercury_toolhead_sections.png)

### Rebuild and verify

```bash
pip install manifold3d trimesh numpy scipy pillow matplotlib shapely networkx rtree
git clone --depth 1 https://github.com/jon-harper/E34M1.git /tmp/E34M1
pip install cadquery-ocp          # only for e34m1_import.py (5015 model)
python3 cad/e34m1_import.py /tmp/E34M1   # stl/toolhead/e34m1/
python3 cad/mercury_toolhead.py   # stl/toolhead/*.stl + build_info.json
python3 cad/mercury_simulate.py   # must end "ALL CLEAR: True"; writes sim/report.json + docs/img renders
python3 cad/printcheck.py stl/toolhead/*.stl
```

### Build site and CAD viewer

GitHub Actions builds the site from the checked-in CAD: the 3D model at the root, `/guide/` and `/bom/` (`viewer/web/`, data in `viewer/web/data.py`). To publish it from `main`, set **Settings → Pages → Source** to **GitHub Actions** and run the **CAD viewer** workflow.

```bash
cd viewer && python3 -m pip install -r requirements.txt && npm ci && npm run build
python3 -m http.server --directory site 3000
```
