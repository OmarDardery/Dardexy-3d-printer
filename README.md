# HyperCube 300 V2 → ZeroG Mercury One.1 Linear-Rail Conversion

Converts a **HyperCube 300 V2** (Rev 20.6 frame: 420 × 400 mm internal / 460 × 440 × 420 mm outer, Y through the top corners, 400 mm uprights running to the floor) from rods to a **ZeroG Mercury One.1 CoreXY** gantry:
- 3× MGN12H rails and the stock ZeroG printed towers and X-joints.
- Sensorless X/Y homing with auto-squaring hard stops.
- The **E34M1** toolhead (EVA 3 for Mercury One.1), remixed for hardware sold in Egypt, with this repo's own mounts for the existing **CR-10 heatsink + bimetal + Volcano** hotend (4010 on its face) and an M12 probe; single 5015, Bowden.
- A new two-sided Z axis and an acrylic enclosure.

| Doc | Use it for |
|---|---|
| [PARTS_LIST.md](PARTS_LIST.md) | Everything to print (14 sliced X1C plates, part orientations and supports) and to buy (priced Cairo list) |
| [BUILD_KIT.md](BUILD_KIT.md) | Assembly: gantry, toolhead, Z axis, enclosure |
| [CHANGELOG.md](CHANGELOG.md) | Design history (Rev 3 → Rev 20.6) |

**[Build site: 3D model, guide, BOM](https://omardardery.github.io/Dardexy-3d-printer/)** · [Guide](https://omardardery.github.io/Dardexy-3d-printer/guide/) · [BOM](https://omardardery.github.io/Dardexy-3d-printer/bom/) · [Exploded motor mounts](https://omardardery.github.io/Dardexy-3d-printer/#motors) · [Exploded front tensioners](https://omardardery.github.io/Dardexy-3d-printer/#tensioners)

The viewer places all 12 stock ZeroG gantry STLs from the [ZeroG Mercury 235 STEP assembly](https://github.com/ZeroGDesign/docs/blob/gh-pages/docs/assets/stl/m1_1/mercury_235_assembly.zip). The **Printer** tab shows the whole Rev 20.6 machine: frame, both Z sides (real printed STLs, motors below the frame), 65 mm feet and the 310 mm bed on its arms, with a **Bed Z** slider (0–305 mm). It simulates both CoreXY belts in 3D (belt A at Z +5, belt B at Z +15), with a `Play path` animation. Purchased hardware is schematic.

![gantry overview](docs/img/mercury_gantry_overview.png)

## Toolhead (Rev 20.5)

![toolhead renders](docs/img/toolhead_rev19_render.png)

**[E34M1](https://github.com/jon-harper/E34M1)** by Jonathan Harper (CC BY-NC-SA 4.0), remixed for hardware sold in Egypt: the Front's 14 and the Dual Horns' 1 insert holes are re-bored from Ø4.7 (5 mm Voron inserts) to Ø3.95 for Flux's M3 × 4.25 OD × 4 inserts, nothing else changed (`cad/e34m1_import.py`). Every screw is a length Flux stocks: E34M1's M3×6 become M3×8 and its M3×45 become M3×40 (3.2 mm thread engagement), all checked in the sim. Plus 3 own parts (also CC BY-NC-SA 4.0, see [`stl/toolhead/e34m1/LICENSE`](stl/toolhead/e34m1/LICENSE)):

| Part | Source | Role |
|---|---|---|
| Front (basic) + 2 belt grabbers | E34M1, insert holes remixed | Belt clamping (4× M3×8), hotend bay, ABL side holes, deck inserts |
| Top (sensorless, no endstop) | E34M1 | Saddle on the X MGN12H (4× M3×8); its flat sides hit the X stop blocks |
| Rear Inlet (single 5015) | E34M1 | 5015 blower |
| Dual Horns (stock bottom) | E34M1, insert hole remixed | Part-cooling outlets; 1× M3×8 from the Rear Inlet |
| **Hotend mount** | own | CR-10 heatsink seat (2× M3×16, fits both 10 mm and 12 mm CR-10 heatsinks), 4010 on its face (4× M3×16), 4 side inserts for the Front's M3×8 side screws, 7.3 mm bottom-front wire-exit headroom arch under a 1.6 mm heat shield, front-right vertical cable rib with 2 zip-tie loops, and rear honeycomb exhaust. Goes **up into the Front from below** before the horns |
| **Probe mount** | own | Rev 20.5: plate on the Front's ABL holes (2× M3×8) with an open 24 mm C-clamp low down (10.5 mm above the probe tip), tight against the Front's front-left corner, one radial M3×8 + nut; probe at X −28.5, Y −14.66 from the nozzle |
| **Bowden cap** | own | Split boss with rear flex groove that clamps the PTFE tube (M3×12 + nut, no PC4 fitting) on the Front's deck inserts (4× M3×8), with left/right deck-edge zip-tie ears aligned with the Top's cable slots |

Check dimensions for assembly: [`docs/img/toolhead_check_dims.png`](docs/img/toolhead_check_dims.png) (A: nozzle 0.96 mm below the horns; B: probe 2.0 mm above the nozzle). Sections: [`docs/img/mercury_toolhead_sections.png`](docs/img/mercury_toolhead_sections.png).

- **Mass and balance:** moving mass is about 178.1 g (Rev 18: 189.8 g). CoM is (−7.67, −25.42, 17.13) mm from the X-rail.
- **Clearances:** front-facing Volcano block to horns 9.98 mm bare (7.98 mm with 2 mm silicone sock), mount to Front 0.15 mm, probe to horns 3.55 mm (probe mount to horns 1.10 mm).
- **Material:** everything prints in **PETG-HS**; fit the silicone sock and do the heat check in BUILD_KIT 7a. If the horns droop, reprint them in ASA.
- **Printing:** E34M1 parts in their published orientation; plate 5 needs no supports.

## Key numbers

Frame coordinates: (0, 0) is the centre of the 420 × 400 mm internal frame, and +Y is the rear (stepper towers).

| Parameter | Value | Notes |
|---|---|---|
| Frame (Rev 20.6) | 2020, top: **2× 440 Y running through the corners** + 2× 420 X between; bottom: 2× 420 X + 2× 400 Y between the uprights; **4× 400 mm** full-height uprights; outer 460 × 440 × 420 (X sized so the nozzle spans the 310 mm bed plate) | Z motors hang below the frame on 65 mm feet: **Z travel ≈ 286 mm** |
| X beam | 2020, **420 mm** (internal width; shorter and the X-joint T-nuts lose engagement) | Bottom face 19.85 mm above the frame top |
| Rails | 1× 375 mm X (15 holes), 2× 350 mm Y (MGN12H) | Y rails at Y **−160..+190** (Rev 19: 4.5 mm forward so the Rear Inlet clears the rear stepper mounts) |
| Belt plane | Y −20.89, belt A at Z +5, belt B at Z +15 | GT2, 6 teeth per end clamped |
| Nozzle reach | X −155.25..+155.27, Y −167.89..+126.21 (**310.5 × 294.1 mm**) | Hard stops at X ±156.25 (X stop blocks, 8.55 mm of X rail left) and Y_nozzle +126.71 |
| Nozzle datum (toolhead frame) | X 0, Y −34.64, Z −30.5 (Volcano tip) | 10.65 mm below the frame top |
| M12 probe offset | `x_offset: -28.5`, `y_offset: -14.66` | Probe reach X −183.75..+126.77, Y −182.55..+111.55 |
| Part cooling | E34M1 Rear Inlet (single 5015) + Dual Horns | Nozzle tip 0.96 mm below the horns |
| Belt length change across the workspace | ±0.0039 mm | 25 poses |
| Sim audits | **0 / 406** collision pairs · **0 / 18** blocked fasteners · **27 / 27** screw lengths (E34M1's joints included) · insertion sweeps clear (incl. hotend mount up into the Front) · X/Y stop contact order OK · **0 / 25** gantry poses | [`sim/report.json`](sim/report.json) |

### Bed placement (300 × 300 bed)

The nozzle sits 34.64 mm forward of the beam centre and the +Y stop moved forward with the E34M1's Rear Inlet, so Y reach is 294.1 mm:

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
position_max: 285            # Rev 21: ~286 mm of bed travel (cad/z_axis.py)

[safe_z_home]
home_xy_position: 178.5, 164.66  # puts the M12 probe (-28.5, -14.66) at the bed centre (150, 150); klipper/printer.cfg does the same move in its _HOME_Z macro
speed: 100
z_hop: 10
z_hop_speed: 10

[probe]
x_offset: -28.5
y_offset: -14.66
# PROBE_CALIBRATE; set the M12 tip ~1.5-2.0 mm above the nozzle tip

[bed_mesh]
mesh_min: 10, 10
mesh_max: 274, 276           # probe reach: bed X <= 276.8, Y <= 279.4
probe_count: 5, 5
```

Nozzle wipe macro: [`klipper/clean_nozzle.cfg`](klipper/clean_nozzle.cfg) (setup in [BUILD_KIT](BUILD_KIT.md) step 10; Rev 20.6: the narrower frame leaves no reachable strip left of the bed, so the brush is unsupported).

## 200 mm bed variant
A smaller build (214 mm MK2b-style bed, 360 × 340 frame) shares every printed part except `z_bed_holder_200.stl` and `z_bed_arm_200.stl`. Cut lengths and BOM diff: [PARTS_LIST_200.md](PARTS_LIST_200.md). Klipper: `klipper/printer_200.cfg`. CAD/sim: `DARDEXY_VARIANT=200 python3 cad/mercury_simulate.py`.

## Repository

| Path | Contents |
|---|---|
| [`stl/toolhead/`](stl/toolhead/) | Own toolhead mounts, X/Y stops and brush. Print-oriented `*.stl`, plus `*_installed.stl` in assembly coordinates |
| [`stl/toolhead/e34m1/`](stl/toolhead/e34m1/) | E34M1 parts used (CC BY-NC-SA 4.0, © 2023 Jonathan Harper): `print/` unchanged, `installed/` placed, `placement.json`, `LICENSE` |
| [`stl/zerog_m1_1/`](stl/zerog_m1_1/) | Stock ZeroG Mercury One.1 parts (front towers and X-joint bottoms in Flux-insert versions) |
| [`stl/z_axis/`](stl/z_axis/), [`stl/enclosure/`](stl/enclosure/), [`dxf/enclosure/`](dxf/enclosure/) | Z axis, enclosure prints, laser-cut panels |
| [`sliced/x1c_petg_hs/`](sliced/x1c_petg_hs/) | 14 sliced X1C plates (also zipped in [`dist/`](dist/)) |
| `cad/mercury_toolhead.py` / `cad/mercury_simulate.py` | Toolhead CAD / full verification (collisions, fastener access and screw lengths, insertion sweeps, stop contact order, gantry and belt sweeps) |
| `cad/z_axis.py`, `cad/enclosure.py`, `cad/nozzle_brush.py`, `cad/prep_flux_hardware.py` | Z axis, enclosure, brush, Flux-insert X-joints and shims |
| `cad/slice_x1c.py`, `cad/slice_extras_x1c.py`, `cad/printcheck.py` | Plate layout and slicing, overhang/support check |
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
