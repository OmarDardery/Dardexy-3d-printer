# HyperCube 300 V2 → ZeroG Mercury One.1 Linear-Rail Conversion

Converts a **HyperCube 300 V2** (Rev 20.6 frame: 420 × 400 mm internal / 460 × 440 × 420 mm outer, Y through the top corners, 400 mm uprights running to the floor) from rods to a **ZeroG Mercury One.1 CoreXY** gantry:
- 3× MGN12H rails and the stock ZeroG printed towers and X-joints.
- Sensorless X/Y homing with auto-squaring hard stops.
- An own 4-part hex-clamp toolhead (below) for the existing **CR-10 heatsink + bimetal + Volcano** hotend: 4010 on the front, 5015 on the right feeding a Bambu-style U-duct, flush M12 probe clamp on the left; Bowden.
- A new two-sided Z axis (flat 12 mm bed holder on the Flux steel plate, top holder with open rod holes so rod length is forgiving) and an acrylic enclosure.

| Doc | Use it for |
|---|---|
| [PARTS_LIST.md](PARTS_LIST.md) | Everything to print (14 print batches, part orientations and supports) and to buy (priced Cairo list) |
| [BUILD_KIT.md](BUILD_KIT.md) | Assembly: gantry, toolhead, Z axis, enclosure |
| [Before first power-up](BUILD_KIT.md#before-first-power-up) | Fresh Klipper deploy, [M12 probe wiring](BUILD_KIT.md#m12-probe-wiring) (BAT85 diode), bed resistance, PROBE_CALIBRATE |
| [docs/drag_chain.md](docs/drag_chain.md) | Optional drag chain (Open Drag Chain 22.5 + an L start and a toolhead mount), cables out through the back (replaces the split-loom arm) |
| [CHANGELOG.md](CHANGELOG.md) | Design history (Rev 3 → Rev 20.6) |

**[Build site](https://omardardery.github.io/Dardexy-3d-printer/)** · [3D model](https://omardardery.github.io/Dardexy-3d-printer/viewer/) · [Guide](https://omardardery.github.io/Dardexy-3d-printer/guide/) · [Parts](https://omardardery.github.io/Dardexy-3d-printer/bom/) · [Exploded motor mounts](https://omardardery.github.io/Dardexy-3d-printer/viewer/#motors) · [Exploded front tensioners](https://omardardery.github.io/Dardexy-3d-printer/viewer/#tensioners)

The viewer places all 12 stock ZeroG gantry STLs from the [ZeroG Mercury 235 STEP assembly](https://github.com/ZeroGDesign/docs/blob/gh-pages/docs/assets/stl/m1_1/mercury_235_assembly.zip). The **Printer** tab shows the whole Rev 20.6 machine: frame, both Z sides (real printed STLs, motors under the bottom holders), 65 mm feet and the 310 mm bed on its Flux steel Y-axis carriage plate, with a **Bed Z** slider (0–294 mm). It simulates both CoreXY belts in 3D (belt A at Z +5, belt B at Z +15), with a `Play path` animation. Purchased hardware is schematic.

![gantry overview](docs/img/mercury_gantry_overview.png)

## Toolhead (hex-clamp, 4 printed parts)

The build toolhead (it replaces the box toolhead, now in `stl/legacy/box_toolhead/`, and rev 3 in `stl/legacy/rev3_toolhead/`). Details and CAD checks: [`docs/toolhead_hex.md`](docs/toolhead_hex.md), generator [`cad/toolhead_hex.py`](cad/toolhead_hex.py), gantry check [`cad/toolhead_hex_gantry.py`](cad/toolhead_hex_gantry.py), STLs [`stl/toolhead_hex/`](stl/toolhead_hex/). **Zero E34M1 printed parts required; not yet printed or test-fitted.** The nozzle stays at `(0, -34.64, -30.5)`; the probe moves to `(-27.0, -35.64)`, so Klipper offsets are `x_offset: -27.0`, `y_offset: -1.0`.

![hex-clamp toolhead](docs/img/toolhead_hex.png)

| Part | Role |
|---|---|
| `hex_plate` | MGN12H deck (`4× M3×8` in raised `Z=38.0` Ø7.4 bores), belt tracks on front wall (`Y -20.20`), X-stop faces (`X ±22`), **5 inserts** (4 corners + center); `26.28 cm³`, **0 mm²** support |
| `hex_clamp` | Hexagonal clamp over the belts (`X ±19.8`) with interlocking GT2 teeth, recessed center `M3×8`, **2 heatsink inserts** (`±7, 19.5`); `8.90 cm³`, **0 mm²** support |
| `hex_cover` | Plain `40×50` 3-sided box (open top & bottom, no internal shroud): `4010` front (`2× M3×16` diagonal), `5015` right (`1× M3×20`), flush `M12` probe left (`1× M3×16 + nut`), `hex_duct` mount (`2× M3×8`), shares 4 clamp corner `M3×16`s; **5 inserts**; `13.01 cm³`, `2.8 / 8.6 mm²` support |
| `hex_duct` | Bambu-style hollow U-duct (`2× M3×8` right face) with top 5015 collar and gabled U-plenum around the Volcano + sock (`0.96 mm` above nozzle); `7.75 cm³`, **0 mm²** support |

- **Checks:** `0 / 6` part-part collisions (`0.000 mm³`), `0 / 44` part-hardware collisions (`0.000 mm³`), `17 / 17` driver access corridors (`Ø5.8 mm`) clear, airtight duct shells, `hex_plate` solely hits X stops at `X ±156.50` (`300`) / `±106.50` (`200`).
- **Material:** PETG-HS; total `55.94 cm³` across 4 parts (down from `83.17 cm³` on the box toolhead + grabbers); reprint duct in ASA if needed.
- **Open test-fit risks:** remove both M12 jam nuts before fitting in the `-27.0` clamp; open top/bottom cover has no internal heatsink shroud (watch cold-end temp on long high-temp prints); `M3×8` engagement in `MGN12H` is `3.0 mm` into `3.5 mm` blind holes.

## Key numbers

Frame coordinates: (0, 0) is the centre of the 420 × 400 mm internal frame, and +Y is the rear (stepper towers).

| Parameter | Value | Notes |
|---|---|---|
| Frame (Rev 20.6) | 2020, top: **2× 440 Y running through the corners** + 2× 420 X between; bottom: 2× 420 X + 2× 400 Y between the uprights; **4× 400 mm** full-height uprights; outer 460 × 440 × 420 (X sized so the nozzle spans the 310 mm bed plate) | Z motors hang 25 mm below the frame (65 mm feet): **Z travel ≈ 304 mm** |
| X beam | 2020, **420 mm** (internal width; shorter and the X-joint T-nuts lose engagement) | Bottom face 19.85 mm above the frame top |
| Rails | 1× 375 mm X (15 holes), 2× 350 mm Y (MGN12H) | Y rails at Y **−160..+190** (Rev 19: 4.5 mm forward so the toolhead clears the rear stepper mounts) |
| Belt plane | Y −20.89, belt A at Z +5, belt B at Z +15 | GT2, captured directly between `hex_plate` & `hex_clamp` |
| Nozzle reach | X −155.25..+155.27, Y −167.89..+126.21 (**310.5 × 294.1 mm**) | Hard stops at X ±156.50 (X stop blocks, 8.3 mm of X rail left) and Y_nozzle +126.71 |
| Nozzle datum (toolhead frame) | X 0, Y −34.64, Z −30.5 (Volcano tip) | 10.65 mm below the frame top |
| M12 probe offset | `x_offset: -27.0`, `y_offset: -1.0` | Probe reach X −182.25..+128.27, Y −168.89..+125.21 (bed X ≤ 278.0, Y ≤ 293.5) |
| Part cooling | Hex-clamp Bambu-style U-duct (`hex_duct`) fed by 5015 on the right | Nozzle tip 0.96 mm below the duct's lower faces |
| Belt length change across the workspace | ±0.0039 mm | 25 poses |
| Sim audits | **0 / 6** part pairs · **0 / 44** hardware pairs · **17 / 17** fastener corridors · X/Y stop contact order OK | Hex-clamp audit ([`docs/toolhead_hex.md`](docs/toolhead_hex.md)); legacy gantry sweep in [`sim/report.json`](sim/report.json) |

### Bed placement (300 × 300 bed)

The nozzle sits 34.64 mm forward of the beam centre and the +Y stop sits forward (rear stepper mounts), so Y reach is 294.1 mm:

| Option | Bed corners (frame) | Nozzle coverage | Notes |
|---|---|---|---|
| A — frame-centred | X ±150, Y ±150 | 300 × 276.2 (23.8 mm short at the rear) | |
| **B — shifted 17.8 mm forward (recommended)** | X ±150, Y −167.8..+132.2 | **300 × 294** (rear ≈ 6 mm strip unreachable) | Z axis is built for this (`Y_BED_CENTER = -17.8`) |

The probe can't reach the right ≈ 22 mm or the rear ≈ 6.5 mm of the bed, so `bed_mesh` extrapolates slightly there (`mesh_max: 275, 290`).

## Klipper reference config

> The running config is [`klipper/printer.cfg`](klipper/printer.cfg): it follows the printer as it is today (HyperCube frame and carrier, X/Y homing at the + stops, probe −40/0) and is tuned for 250 mm/s and 7000 mm/s². Calibrate it with [docs/CALIBRATION.md](docs/CALIBRATION.md). The block below is the Rev 20.6 geometry target for the finished build.
>
> Measure your real −X and +Y stop positions against the bed's front-left corner before printing near the edges. The values below are for bed option B (Rev 20.6 frame).

```ini
[stepper_x]
position_min: -6.25          # -X stop (frame X -156.5) is 6.25 mm left of bed X 0
position_endstop: -6.25
position_max: 305.0          # ~1.5 mm shy of the +X stop (frame X +156.5)
homing_retract_dist: 0       # sensorless (TMC2209 StallGuard)

[stepper_y]
position_min: 0
position_endstop: 294.5      # +Y stop (frame Y_nozzle +126.71)
position_max: 294.5
homing_retract_dist: 0

[stepper_z]
endstop_pin: probe:z_virtual_endstop
position_min: -2.0           # allows PROBE_CALIBRATE / TESTZ
position_max: 294            # ~304 mm of bed travel (top holder v7 + flat bed holder v9, cad/z_fit_sim.py)

[safe_z_home]
home_xy_position: 177, 151   # puts the M12 probe (-27.0, -1.0) near the bed centre (150, 150); klipper/printer.cfg does the same move in _HOME_Z
speed: 100
z_hop: 10
z_hop_speed: 10

[probe]
x_offset: -27.0
y_offset: -1.0
# PROBE_CALIBRATE; set the M12 tip ~1.5-2.0 mm above the nozzle tip (remove jam nuts before clamping)

[bed_mesh]
mesh_min: 10, 10
mesh_max: 275, 290           # probe reach: bed X <= 278.0, Y <= 293.5
probe_count: 5, 5

[screws_tilt_adjust]
screw1: 57, 31               # bed screw corners (30,30 / 270,30 / 270,270 / 30,270) + probe offset
screw2: 297, 31
screw3: 297, 271
screw4: 57, 271
screw_thread: CW-M4
```

Nozzle wipe macro: [`klipper/clean_nozzle.cfg`](klipper/clean_nozzle.cfg) (setup in [BUILD_KIT](BUILD_KIT.md) step 10; Rev 20.6: the narrower frame leaves no reachable strip left of the bed, so the brush is unsupported).

## Optional upgrades

The base build is complete without them. Accelerometer + input shaper, bed thermal cutoff, filament runout sensor, separate Z drivers with `Z_TILT_ADJUST`, direct drive: see [BUILD_KIT § Optional upgrades](BUILD_KIT.md#optional-upgrades-not-part-of-the-base-build).

## 200 mm bed variant
A smaller build (214 mm MK2b-style bed, 360 × 340 frame) shares every printed part except `z_bed_holder_200.stl`, `z_bottom_holder_200.stl`, and `z_top_holder_200.stl` (verified by `cad/variant_check.py`). Cut lengths and BOM diff: [PARTS_LIST_200.md](PARTS_LIST_200.md). Klipper: `klipper/printer_200.cfg`. CAD/sim: `DARDEXY_VARIANT=200 python3 cad/toolhead_hex_gantry.py`.

## Repository

| Path | Contents |
|---|---|
| [`stl/toolhead_hex/`](stl/toolhead_hex/) | Build toolhead (hex-clamp): print-oriented `hex_*.stl`, plus `*_installed.stl` in assembly coordinates |
| [`stl/toolhead/`](stl/toolhead/) | X/Y stops, optional shims and bushings |
| [`stl/legacy/`](stl/legacy/) | Superseded toolheads: E34M1-based parts, rev 3 (`rev3_toolhead/`), and box (`box_toolhead/`); reference only, do not print |
| [`stl/zerog_m1_1/`](stl/zerog_m1_1/) | Stock ZeroG Mercury One.1 parts (front towers and X-joint bottoms in Flux-insert versions) |
| [`stl/z_axis/`](stl/z_axis/), [`stl/enclosure/`](stl/enclosure/), [`dxf/enclosure/`](dxf/enclosure/) | Z axis, enclosure prints, laser-cut panels |
| `cad/toolhead_hex.py` / `cad/toolhead_hex_gantry.py` | Hex-clamp toolhead CAD / full verification (collisions, fastener access and screw lengths, duct airtightness, X/Y stop contact) |
| `cad/z_axis.py`, `cad/enclosure.py`, `cad/z_fit_sim.py`, `cad/z_clearance.py` | Z axis CAD & travel verification, enclosure, clearance checks |
| `cad/printcheck.py` | Overhang/support check |
| `cad/render_toolhead_hex.py` | Hex-clamp assembly render (`docs/img/toolhead_hex.png`) |

![verification](docs/img/mercury_verification.png)
![toolhead sections](docs/img/mercury_toolhead_sections.png)

### Rebuild and verify

```bash
pip install manifold3d trimesh numpy scipy pillow matplotlib shapely networkx rtree
python3 cad/toolhead_hex.py       # stl/toolhead_hex/*.stl + build_info.json
python3 cad/toolhead_hex_gantry.py # collisions, duct airtightness, fastener corridors, X/Y stops
python3 cad/printcheck.py stl/toolhead_hex/hex_*.stl
python3 cad/z_fit_sim.py && python3 cad/z_clearance.py
```

### Build site and CAD viewer

GitHub Actions builds the site from the checked-in CAD: home page, `/guide/`, `/bom/` (parts), `/viewer/` (3D model) and `/manual/` (animated steps), plus the same pages for the 200 mm size under `/200/`. Text, parts, steps, downloads and the "what is proven" list are data in [`viewer/web/data.py`](viewer/web/data.py). To publish it from `main`, set **Settings → Pages → Source** to **GitHub Actions** and run the **CAD viewer** workflow.

```bash
cd viewer && python3 -m pip install -r requirements.txt && npm ci && npm run build
python3 -m http.server --directory site 3000
```

The pictures in `viewer/web/img/` are drawn from the same CAD and checked in, so the build does not need a browser. After a part changes, redraw them (needs Playwright with Chromium) and commit the result:

```bash
npm run build && npm run pictures                      # everything, a few minutes
npm run pictures -- hero toolhead stage-toolhead parts/hex_cover   # only what a toolhead change touches
```

To swap the toolhead on the site: its parts in `viewer/build.py`, the `toolhead` phase, `PHASE_PIC` and `STEP_SCENE` in `viewer/web/data.py`, then the pictures. The build stops if a named picture or manual step is missing.
