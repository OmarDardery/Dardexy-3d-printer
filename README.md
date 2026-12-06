# HyperCube 300 V2 → ZeroG Mercury One.1 Linear-Rail Conversion

Converts a **HyperCube 300 V2** (440 × 400 mm internal / 480 × 440 mm outer 2020 frame) from rods to a **ZeroG Mercury One.1 CoreXY** gantry:
- 3× MGN12H rails and the stock ZeroG printed towers and X-joints.
- Sensorless X/Y homing with auto-squaring hard stops.
- A 3-part enclosed toolhead for the existing **CR-10 heatsink + bimetal + Volcano** hotend, with a 4010, a 5015 and an M12 probe.
- A new two-sided Z axis and an acrylic enclosure.

| Doc | Use it for |
|---|---|
| [PARTS_LIST.md](PARTS_LIST.md) | Everything to print (14 sliced X1C plates, part orientations and supports) and to buy (priced Cairo list) |
| [BUILD_KIT.md](BUILD_KIT.md) | Assembly: gantry, toolhead, Z axis, enclosure |
| [CHANGELOG.md](CHANGELOG.md) | Design history (Rev 3 → Rev 17) |

**[Interactive CAD viewer](https://omardardery.github.io/hypercube-reimagined/)** · [Exploded motor mounts](https://omardardery.github.io/hypercube-reimagined/#motors) · [Exploded front tensioners](https://omardardery.github.io/hypercube-reimagined/#tensioners)

The viewer places all 12 stock ZeroG gantry STLs from the [ZeroG Mercury 235 STEP assembly](https://github.com/ZeroGDesign/docs/blob/gh-pages/docs/assets/stl/m1_1/mercury_235_assembly.zip). It simulates both CoreXY belts in 3D (belt A at Z +5, belt B at Z +15), with a `Play path` animation. Purchased hardware is schematic.

![gantry overview](docs/img/mercury_gantry_overview.png)

## Toolhead (Rev 17)

![toolhead renders](docs/img/toolhead_rev17_render.png)

Three printed parts. The hotend, fans, probe and duct sit inside one rounded shell, with no visible brackets:

| Part | Role |
|---|---|
| **Carriage block** | Saddle on the X MGN12H (4× M3×8), sensorless X bumpers, and the belt-clamp leg with 4× M4 inserts |
| **Body** | One piece: a toothed belt-clamp spine (4× M4×12 into the block), the top plate, the heatsink seat (2× M3×16), the M12 probe ring on the right (X +30), the upright 5015 seat on the left, and a sealed **two-sided U duct** round the nozzle |
| **Front cover** | R5 rounded front shell carrying the 4010 and its funnel onto the heatsink, with intake grilles for both fans. It slides on from the front, is located by the funnel cheeks and the top plate, and is held by **2 magnet pairs** (no screws) |

Check dimensions for assembly: [`docs/img/toolhead_check_dims.png`](docs/img/toolhead_check_dims.png).

- **Duct:** the 5015 blows down into the U, which splits round the hotend into a left jet (12 × 3 mm) and a right jet (14 × 3 mm). The jets fire at 25.7° / 24.4° and aim 2.6 / 2.0 mm below the tip. The lowest point is 1.85 mm above the tip; the duct is 2.75 mm from the heater block, with walls ≥ 1.55 mm.
- **Mass and balance:** moving mass is about 222 g (Rev 16: 202 g). CoM is (1.4, −32.3, 8.7) mm from the X-rail, about 10 mm further forward than Rev 16; that is the price of the enclosed shell.
- **Volcano only:** the duct is sized for the Volcano's 44 mm tip depth.
- **Material:** everything prints in **PETG-HS**. The duct is 2.75 mm from the heater block, near PETG's ≈ 80 °C softening point, so the **silicone sock is mandatory**. Run the sag check in BUILD_KIT 7a. If the duct softens, reprint the body in ASA.
- **Printing the body:** it prints upside down with Tree Slim supports on the outside. The slicer gets a support-blocker volume inside the duct (`stl/toolhead/slicer/`), so no support is trapped in the sealed air path.

## Key numbers

Frame coordinates: (0, 0) is the centre of the 440 × 400 mm internal frame, and +Y is the rear (stepper towers).

| Parameter | Value | Notes |
|---|---|---|
| X beam | 2020, **440 mm** (not 430: the X-joint T-nuts need full engagement) | Bottom face 19.85 mm above the frame top |
| Rails | 1× 400 mm X, 2× 350 mm Y (MGN12H) | Y rails at Y −155.5..+194.5 |
| Belt plane | Y −20.89, belt A at Z +5, belt B at Z +15 | GT2, 6 teeth per end clamped |
| Nozzle reach | X −162..+162, Y −167.75..+134.35 (**324 × 302.1 mm**) | Hard stops at X ±163.25 and Y_nozzle +134.85 |
| Nozzle datum (toolhead frame) | X 0, Y −39, Z −44 (Volcano tip) | 24.15 mm below the frame top |
| M12 probe offset | `x_offset: 30.0`, `y_offset: 0.0` | Probe reach X −132..+192 |
| Part cooling | Two-sided U duct, jets at 25.7° (left) / 24.4° (right), aimed 2.6 / 2.0 mm below the tip | Lowest point 1.85 mm above the tip, 2.75 mm from the block |
| Belt length change across the workspace | ±0.0031 mm | 25 poses |
| Sim audits | **0 / 299** collision pairs · **0 / 17** blocked fasteners · **17 / 17** screw lengths · insertion sweeps clear (incl. cover slide-on) · sealed duct · stop contact order OK · **0 / 25** gantry poses | [`sim/report.json`](sim/report.json) |

### Bed placement (300 × 300 bed)

The nozzle sits 39 mm forward of the beam centre, so a frame-centred bed loses some rear reach:

| Option | Bed corners (frame) | Nozzle coverage | Probe on bed | Notes |
|---|---|---|---|---|
| A — frame-centred | X ±150, Y ±150 | 300 × 284.35 (15.65 mm short at the rear) | X −132..+150 | No Z rework |
| **B — shifted 16.7 mm forward (recommended)** | X ±150, Y −166.7..+133.3 | **300 × 300** (2.1 mm spare) | X −132..+150 | Stops at bed X ≈ −13.25, Y ≈ 301.55 |

The probe can't reach the left 18 mm of the bed, so `bed_mesh` extrapolates there.

## Klipper reference config

> Measure your real −X and +Y stop positions against the bed's front-left corner before printing near the edges. The values below are for bed option B.

```ini
[stepper_x]
position_min: -13.25         # -X stop (frame X -163.25) is 13.25 mm left of bed X 0
position_endstop: -13.25
position_max: 312.0          # 1.25 mm shy of the +X stop
homing_retract_dist: 0       # sensorless (TMC2209 StallGuard)

[stepper_y]
position_min: -1.0
position_endstop: 301.5      # +Y stop (frame Y_nozzle +134.85); for option A measure ~284.8
position_max: 301.5
homing_retract_dist: 0

[probe]
x_offset: 30.0
y_offset: 0.0
# PROBE_CALIBRATE; set the M12 tip ~1.5-2.0 mm above the nozzle tip

[bed_mesh]
mesh_min: 20, 10             # min probe X = -13.25 + 30 = 16.75
mesh_max: 290, 290
probe_count: 5, 5
```

Nozzle wipe macro: [`klipper/clean_nozzle.cfg`](klipper/clean_nozzle.cfg) (setup in [BUILD_KIT](BUILD_KIT.md) step 10).

## Repository

| Path | Contents |
|---|---|
| [`stl/toolhead/`](stl/toolhead/) | Custom toolhead, stops and brush. Print-oriented `*.stl`, plus `*_installed.stl` in assembly coordinates |
| [`stl/zerog_m1_1/`](stl/zerog_m1_1/) | Stock ZeroG Mercury One.1 parts (front towers and X-joint bottoms in Flux-insert versions) |
| [`stl/z_axis/`](stl/z_axis/), [`stl/enclosure/`](stl/enclosure/), [`dxf/enclosure/`](dxf/enclosure/) | Z axis, enclosure prints, laser-cut panels |
| [`sliced/x1c_petg_hs/`](sliced/x1c_petg_hs/) | 14 sliced X1C plates (also zipped in [`dist/`](dist/)) |
| `cad/mercury_toolhead.py` / `cad/mercury_simulate.py` | Toolhead CAD / full verification (collisions, fastener access, duct airtightness and aim, stop contact order, gantry and belt sweeps) |
| `cad/z_axis.py`, `cad/enclosure.py`, `cad/nozzle_brush.py`, `cad/prep_flux_hardware.py` | Z axis, enclosure, brush, Flux-insert X-joints and shims |
| `cad/slice_x1c.py`, `cad/slice_extras_x1c.py`, `cad/printcheck.py` | Plate layout and slicing (adds the duct support blocker on plate 5), overhang/support check |
| `cad/render_toolhead.py`, `cad/toolhead_check_dims.py` | Toolhead renders (from the viewer, via Playwright) and the assembly check drawing |

![verification](docs/img/mercury_verification.png)
![belt clamp cross section](docs/img/mercury_belt_clamp_section.png)

### Rebuild and verify

```bash
pip install manifold3d trimesh numpy scipy pillow matplotlib shapely networkx rtree
python3 cad/mercury_toolhead.py   # stl/toolhead/*.stl + build_info.json
python3 cad/mercury_simulate.py   # must end "ALL CLEAR: True"; writes sim/report.json + docs/img renders
python3 cad/printcheck.py stl/toolhead/*.stl
```

### CAD viewer

GitHub Actions builds the viewer from the checked-in CAD. To publish it from `main`, set **Settings → Pages → Source** to **GitHub Actions** and run the **CAD viewer** workflow.

```bash
cd viewer && python3 -m pip install -r requirements.txt && npm ci && npm run build
python3 -m http.server --directory site 3000
```
