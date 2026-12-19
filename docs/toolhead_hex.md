# Hex-clamp toolhead (build toolhead)

omar's 4-part redesign (2026-12-12) replacing the box toolhead (`cad/toolhead_box.py`, STLs now in `stl/legacy/box_toolhead/`). Zero E34M1 printed parts are required on this toolhead.

![hex-clamp toolhead](img/toolhead_hex.png)

Generator: [`cad/toolhead_hex.py`](../cad/toolhead_hex.py) -> [`stl/toolhead_hex/`](../stl/toolhead_hex/) (`*_installed.stl` in assembly coordinates; the other `.stl` files are print-oriented).
Verification: [`cad/toolhead_hex_gantry.py`](../cad/toolhead_hex_gantry.py) (run with `DARDEXY_VARIANT=200` for the 200 mm build).

| Part | What it is | Vol | Print orientation & supports |
|---|---|---:|---|
| `hex_plate` | MGN12H top deck (`4× M3×8`, raised `Z=38.0` `Ø7.4` washer-friendly counterbores = `3.0 mm` into `3.5 mm` blind holes) + front belt-backing wall (`Y -20.20`) with belt tracks, X-stop faces (`X ±22`), and **5 inserts** (4 corners + 1 center) | 26.28 cm³ | On its `+X` side (`[0, 90, 0]`), **0.0 mm²** support |
| `hex_clamp` | Hexagonal clamp over the belts (`X ±19.8`), interlocking GT2 teeth + `0.18 mm` squeeze per end, recessed center `M3×8` (`0, 10`), and **2 inserts** for the CR-10 heatsink (`±7, 19.5`) | 8.90 cm³ | Flat on its front face (`[90, 0, 0]`), **0.0 mm²** support |
| `hex_cover` | Plain `40 × 50 mm` 3-sided box (`X -20..20, Z -2..48, Y_F -49.5`), **open top & bottom**, no internal heatsink shroud/funnel. Rear flanges share the 4 clamp corner screws. Front `4010` (**2 inserts**), left vents + flush `M12` probe block (`-27.0, -35.64`), right `5015` intake (**1 upper-rear ear insert**) + duct mount (**2 lower-front inserts**) | 13.01 cm³ | Flat on its `4010` front face (`[90, 0, 0]`), **2.8 mm²** bed / **8.6 mm²** model |
| `hex_duct` | **Rev B** (see below). Bambu-style hollow U-duct screwed to the cover's right face (`2× M3×8`), top collar seals the `5015` outlet, self-supporting 45° riser & gabled U-plenum wrapping left/rear/right around the Volcano + sock (`0.96 mm` above the real nozzle tip, `Z -34.5`) | 8.97 cm³ | Upright on flat bottom (`[0, 0, 0]`), **0.0 mm²** bed / **0.0 mm²** model |

Total printed volume: **57.16 cm³** across 4 parts (down from 83.17 cm³ on the box toolhead + belt grabbers).

## hex_duct rev B (2026-12-19)

The fitted hotend sits **4.0 mm lower** than the CAD datum: the whole Volcano block (with sock) and the nozzle moved down, so the tip is at `Z -34.5` instead of `-30.5`. Rev A left the duct about 5 mm above the tip, blowing at the block. Rev B keeps the mount and the blower, so nothing else changes. In CAD, `HEX_TIP_Z` in `cad/toolhead_hex.py` holds the real height (the shared `P.NOZZLE_TIP_Z` stays `-30.5` for the legacy toolheads).

| | Rev A | Rev B |
|---|---|---|
| Mount, `2× M3×8` at `(Y, Z)` `(-46.5, -9.0)`, `(-39.5, -14.5)` | yes | **same** |
| 5015 collar (`X 20–35.3`, `Y -44.3…-23.7`, `Z 0`) | yes | **same** |
| Plenum floor / roof | `-29.54` / `-20.50` | `-33.54` / `-21.50` (0.96 mm above the real tip, 3 mm below the cover's duct boss) |
| Plenum height / arm cross-section | 9.0 mm / ~33 mm² | 12.0 mm / ~51 mm² |
| Outlets | 3 slots, 2.2 mm tall, ~114 mm² total (more than the arms feed, so the far slot starves) | 3 slots, 1.6 mm tall: sides `17 × 1.6`, rear `16 × 1.6`, ~80 mm² total (below each arm's feed, so the plenum pressurises and the slots blow evenly) |
| Aim | ~38° down, at ~5 mm below the tip | ~20° down, at ~1.5 mm below the tip, passing under the block bottom (`Z -30.5`) |
| Volume | 7.75 cm³ | 8.97 cm³ |

The front of the U stays open, so the nozzle stays visible. Clearances: block `3.75 mm` each side, M12 probe body `1.2 mm`, belts `0.62 mm` (all as in rev A). The airtightness check now reads the port positions from `duct_ports()` in `cad/toolhead_hex.py`.

The probe tip still goes 1.5–2.0 mm above the real nozzle tip: if it was set against the old height, set it again and run `PROBE_CALIBRATE`. Rev B has not been printed yet.

## Heat-set inserts (12 toolhead / 20 build total)

All inserts are Flux `M3 × 4.25 OD × 4 mm` (SKU `25583`):
- `hex_plate`: **5** (4 clamp/cover corners `(±14.0, 23.5)` & `(±14.0, -2.0)`, 1 center clamp `(0.0, 10.0)`)
- `hex_clamp`: **2** (CR-10 heatsink `(±7.0, 19.5)`)
- `hex_cover`: **5** (2× `4010` diagonal corners `(-16, 6)` & `(16, 38)`, 2× duct mount `(-46.5, -9.0)` & `(-39.5, -14.5)`, 1× `5015` upper-rear ear `(-28.5, 45.4)`)
- Rest of build: **8** (X-joints `6` + front towers `2`) -> **20 inserts total**.

## Fasteners (M3)

| Joint | Screws | Into |
|---|---|---|
| Plate -> MGN12H carriage | `4× M3×8` | MGN12H (`3.0 mm` engagement) |
| Hex clamp center -> plate | `1× M3×8` | plate center insert (recessed behind heatsink) |
| Cover flanges + hex clamp -> plate corners | `4× M3×16` | plate corner inserts |
| Heatsink -> hex clamp | `2× M3×16` | clamp inserts (fits 10 mm and 12 mm heatsinks) |
| `4010` -> cover front | `2× M3×16` | cover front diagonal inserts |
| `5015` -> cover right face | `1× M3×20` | cover upper-rear ear insert |
| Duct -> cover right face | `2× M3×8` | cover lower-front duct inserts |
| `M12` probe pinch clamp | `1× M3×16` + 1 M3 nut | pinch lugs (`-27.0, -45.5, -9.0`) |

Assembly order: press all 12 inserts -> bolt plate onto MGN12H (`4× M3×8`) -> seat belts in tracks & lock hex clamp with center `M3×8` -> bolt heatsink onto clamp (`2× M3×16`, heater block clocked `-Y`, silicone sock fitted) -> slide cover rear flanges over clamp & tighten `4× M3×16` corners -> attach duct on right (`2× M3×8`) -> fit `4010` (`2× M3×16`) & `5015` (`1× M3×20` into ear, snout into duct collar) -> clamp bare M12 probe (remove jam nuts first; `1× M3×16 + nut`) -> insert PTFE down into heatsink push-fit coupler.

## Klipper (`klipper/printer.cfg` and `printer_200.cfg`)

Probe center `(-27.0, -35.64)`, nozzle `(0.0, -34.64, -34.5)` -> offsets **`x_offset: -27.0`**, **`y_offset: -1.0`**:

| Parameter | 300 build | 200 build |
|---|---|---|
| `x_offset` / `y_offset` | `-27.0` / `-1.0` | `-27.0` / `-1.0` |
| `safe_z_home` / `_HOME_Z` | `177, 151` | `127, 101` |
| Probe reach (bed X max / Y max) | `278.0` / `293.5` | `178.0` / `193.5` |
| `mesh_max` | `275, 290` | `175, 190` |

## Checks (`cad/toolhead_hex_gantry.py`, 300 & 200)

- **Part vs part (6 pairs):** `0.000 mm³`.
- **Part vs hardware (44 pairs, incl. Volcano + 1 mm sock, `4010`, `5015`, `M12` probe, belts, carriage, rail, beam, PTFE):** `0.000 mm³`.
- **Driver access corridors (`Ø5.8 mm` swept to head seat):** `17 / 17` clear.
- **X-stop contact:** `hex_plate` makes sole first contact at nozzle **`X ±156.50`** (`300`) / **`±106.50`** (`200`); `0` other parts touch within `+1.0 mm` overtravel.
- **Front / rear gantry clearance:** `0.00 mm³` overlap with front towers at rail end; rear clears stepper mounts/motors up to beam `Y 186.5` (`300`) / `136.5` (`200`) well past bumper stop (`161.35` / `111.35`).
- **Envelope:** `X -35.2..36.8`, `Y -75.3..16.6`, `Z -33.5..51.1` (`10.2 mm` shorter in front than the box toolhead).

## Not done / test-fit notes

- Sliced in Batch 5 (2h 37m / 54 g, no supports), but not yet printed or test-fitted.
- Remove both hex jam nuts from the M12 probe (`19.6 mm` across corners) before inserting into the flush `-27.0` clamp block.
- The open-top/open-bottom 40×50 box relies on the `4010` air crossing the CR-10 fins directly without an internal shroud/funnel; check cold-end temperature during long high-temp prints and add an internal baffle if needed.
