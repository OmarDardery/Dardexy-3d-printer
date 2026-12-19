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
| `hex_duct` | **Rev C** (see below). U-duct designed from scratch, screwed to the cover's right face (`2× M3×8`); top collar seals the `5015` outlet; lofted riser; tapered U-plenum with a 45° roof wrapping left/rear/right around the Volcano + sock (`0.96 mm` above the real nozzle tip, `Z -34.5`); 3 CFD-tuned slots at 25° | 8.16 cm³ | Upright on flat bottom (`[0, 0, 0]`), **0.0 mm²** bed / **0.0 mm²** model |

Total printed volume: **56.35 cm³** across 4 parts (down from 83.17 cm³ on the box toolhead + belt grabbers).

## hex_duct rev C (2026-12-19, designed from scratch)

The fitted hotend sits **4.0 mm lower** than the CAD datum: the whole Volcano block (with sock) and the nozzle moved down, so the tip is at `Z -34.5`. In CAD, `HEX_TIP_Z` in `cad/toolhead_hex.py` holds the real height (the shared `P.NOZZLE_TIP_Z` stays `-30.5` for the legacy toolheads). Rev C keeps only the `2× M3×8` mount and the 5015 collar; the rest is new:

- **Riser:** a loft through rounded-rectangle stations from the blower outlet down into a lobe over the U's right-rear corner. Every face is at 45° or less, and it stays clear of the belts, the plate and both duct-screw driver corridors.
- **U-plenum:** one outline with rounded corners. The arms taper from 9.3 mm to 6.5 mm wide toward their front ends, so the air speed stays even along each slot. The floor is `0.96 mm` above the real tip, and the walls go up to `Z -25` and then close in a 45° pitched roof. The front of the U stays open, so the nozzle stays visible.
- **Outlets:** three slots in the U's inner faces, angled **25° down**: left `1.7 mm`, right `1.1 mm`, rear `1.3 mm` tall (sides `16.5 mm` long, rear `16 mm`). The heights were tuned with CFD: the blower enters on the right, so the right slot is the smallest.
- **Print:** upright on its floor, **0 mm²** support, `8.16 cm³`. Clearances: block `3.75 mm` each side, M12 probe body `1.2 mm`.

### CFD: rev B against rev C

The CFD script is [`cad/cfd_duct.py`](../cad/cfd_duct.py), and every run's numbers are in [`sim/hex_duct_cfd.json`](../sim/hex_duct_cfd.json).

**Setup:** OpenFOAM v1912, `simpleFoam` kOmegaSST, steady, about 1.6 M cells (0.25 mm round the slots and the nozzle), 800 iterations. The model includes the duct, the Volcano block, the nozzle, the M12 probe and a stand-in for the 5015 body. The 5015 is forced at 1.4 L/s, the same assumption as the earlier toolhead CFD, and its fan curve is not modelled. The bed is a wall 0.5 mm below the tip. The cover and the 4010 are not modelled, and there is no heat transfer.

| Metric (m/s, air layer 0.25–1.25 mm above the bed) | Rev B | Rev C | Change |
|---|---:|---:|---:|
| r 1–5 mm round the nozzle | 16.1 | 18.1 | +12 % |
| r 5–10 mm | 15.0 | 20.2 | +35 % |
| Front quadrant | 11.7 | 19.8 | +70 % |
| Back quadrant | 20.7 | 18.1 | −13 % |
| Left quadrant | 12.0 | 19.4 | +62 % |
| Right quadrant | 16.3 | 22.1 | +35 % |
| Weakest / strongest quadrant | 0.56 | 0.82 | more even |
| Heater block, 1 mm shell | 4.2 | 5.3 | +28 % |
| Slot flow share left / right / rear | 19 / 64 / 17 % | 36 / 40 / 24 % | |

**Intermediate runs:** C1 had slots 1.8 / 1.5 / 1.6 at 20° and shares of 21 / 47 / 32 %, with r 1–5 at 13.9. C2 had slots 2.0 / 1.0 / 1.2 at 20° and shares of 45 / 35 / 21 %, with r 1–5 at 13.8. Moving to 25° (C3, this rev C) put the jets into the area under the nozzle.

**Limits:**
- The final residuals are p `2e-5` and k `2e-2`. The jets are not fully steady, so treat differences under about 10 % as noise.
- The model compares duct designs. The absolute speeds depend on the assumed fan flow and the 0.5 mm bed gap.
- More air now reaches the heater block (+28 %). Keep the silicone sock on, and check that the heater holds temperature at 100 % fan.

![CFD: rev B against rev C](img/hex_duct_cfd.png)

**Fit check against a photo of the printed toolhead (old duct fitted, 2026-12-19):** a camera model fitted to 5 known points (fan screws, cover notches, probe pinch screw; 4 px RMS) overlays the CAD on the photo. The sock bottom measures `Z -30.6` (CAD `-30.5`), which confirms the 4 mm lower block. The old duct's arm bottoms measure `-30.0` / `-29.9` (CAD `-29.54`), so the mount puts the duct where the CAD says. Rev C uses the same mount.

![Fit check](img/hex_duct_fit_check.jpg)

**Probe:** the probe tip still goes 1.5–2.0 mm above the real nozzle tip. If it was set against the old height, set it again and run `PROBE_CALIBRATE`. Rev C has not been printed yet.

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
