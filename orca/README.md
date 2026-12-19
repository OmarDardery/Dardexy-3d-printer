# OrcaSlicer profiles (Dardexy 300 and 200)

Tuned 2026-12-16 for 250 mm/s and 7000 mm/s². Calibrate in the order of [docs/CALIBRATION.md](../docs/CALIBRATION.md) before trusting the GUESS values.

| Kind | Profiles |
|---|---|
| Printers | `Dardexy 300 0.4 nozzle` (300x300 bed), `Dardexy 200 0.4 nozzle` (214x214 bed) |
| Filaments | `Dardexy Patron PETG HS` (default), `Dardexy PLA` |
| Processes | `Dardexy 0.16mm Fine` (best surface), `Dardexy 0.20mm Standard` (everyday), `Dardexy 0.28mm Draft` (fast), `Dardexy Ringing Tower` (input shaper test only) |

## Import

Ready-made files are in [`bundle/`](bundle/), built from the JSONs here by [`build_bundle.py`](build_bundle.py):

| File | What it is | How to load it |
|---|---|---|
| `Dardexy 300.orca_printer`, `Dardexy 200.orca_printer` | Preset bundle: that printer plus every filament and process, the same bytes as the JSONs in `machine/`, `filament/`, `process/` | Orca > File > Import > Import Configs, pick the file. Say yes when it asks to replace existing presets. |
| `Dardexy 300 test cube.3mf`, `Dardexy 200 test cube.3mf` | Project with a 20 mm cube, set to that printer, `0.20mm Standard`, `Patron PETG HS`, High Temp Plate | Open it (File > Open, or double-click). |

Import the `.orca_printer` first, then open the `.3mf`. The project names its presets, so with the bundle imported Orca selects `Dardexy 300 0.4 nozzle`, `Dardexy 0.20mm Standard` and `Dardexy Patron PETG HS` directly. Opened without the bundle, the project still carries every setting: going by Orca's source, it shows them as presets named after the project (for example `Dardexy 300 0.4 nozzle(Dardexy 300 test cube.3mf)`), which you can save as normal presets. Neither path has been tried in the Orca GUI yet.

Why it is done this way:

- A 3mf cannot add these presets by itself in current Orca: it only keeps a project's embedded presets when they inherit from a preset Orca already has, and these are stand-alone ("custom root") profiles. So the bundle carries the presets and the 3mf points at them by name.
- The bundle has no `bundle_structure.json`. With one, Orca 2.5 files the presets as a managed bundle under `local/<id>/` and renames them, and the 3mf no longer matches them. Without it, importing the bundle is the same as importing the loose JSONs.
- The JSONs here stay the source. After editing one, rebuild: `nix-shell orca/shell.nix --run "python3 orca/build_bundle.py --check"`. `--check` slices a cube with every printer × process × filament from the bundles and the two projects with OrcaSlicer's command line, and fails if the G-code has the wrong temperatures or pressure advance, misses object labels, or contains arcs. `--no-3mf` builds only the bundles and needs no OrcaSlicer.

You can still import the loose JSONs (Import Configs, select every JSON in `machine/`, `filament/`, `process/`). Key names were checked against OrcaSlicer's source; if a key is rejected, import and re-save.

## Notes

- **Bed type:** both printers set `default_bed_type` to High Temp Plate, so Orca uses each filament's High Temp Plate bed temperatures (Patron PETG HS 80 °C, PLA 60 °C) for the PEI sheet. Before this, Orca picked Cool Plate and sent 70 / 40 °C. In a project, the bed type at the top of the plate panel is what counts.

- Start G-code is `START_PRINT BED_TEMP=… EXTRUDER_TEMP=…`, end is `END_PRINT`, pause is `PAUSE`, filament change is `M600`. These macros live in `klipper/macros.cfg`; use `klipper/printer.cfg` (300) or `klipper/printer_200.cfg` (200).
- "Exclude objects" (`exclude_object`, off by default in Orca) and G-code labels (`gcode_label_objects`) are on, so `START_PRINT`'s adaptive mesh, `PURGE_LINE` and Mainsail's cancel-object see the parts.
- **Speeds:** walls and infill are set up to 250 mm/s, but Orca slows any feature that would need more plastic than the filament's *Max volumetric speed*. That one number (Patron PETG HS 16, PLA 18 mm³/s, both GUESS until the Orca max-flow test) is what really sets print time on the Volcano hotend.
- **Accelerations:** travel and infill 7000; outer walls 2500 (Fine), 3000 (Standard), 4000 (Draft) until input shaper is tuned. Afterwards raise outer and top surfaces to about half of the new `max_accel`.
- **Klipper owns the motion limits:** `emit_machine_limits_to_gcode` is off, *Accel to decel* is off and jerk is 0, so Orca sends only `SET_VELOCITY_LIMIT ACCEL=` per feature. `macros.cfg` clamps that to `max_accel` and drops `ACCEL_TO_DECEL`, which current Klipper no longer supports.
- **Pressure advance comes from the filament profile** (`enable_pressure_advance` on): Patron PETG HS 0.65 measured on 28 Nov, PLA 0.5 GUESS. The `printer.cfg` value is only a fallback. During `RINGING_TEST` Klipper ignores it and keeps PA at 0.
- **Quality settings in every process:** arc fitting off (Klipper turns arcs back into short lines anyway), precise outer wall, one wall on top surfaces, avoid crossing walls on travel, wipe on loops, elephant-foot compensation 0.15 mm, slow down for curled perimeters, overhang speeds 50 / 30 / 10 mm/s for 25–50 / 50–75 / 75–100 % overhang. The Ringing Tower process keeps plain constant-speed walls.
- **Machines:** wipe 1.5 mm on retraction (70 % of the retraction happens during the wipe), default filament Patron PETG HS.

## Patron PETG HS: what is published and what is a guess

Patron (Egypt) has no datasheet online that I could find. The only published numbers come from the [Makers Electronics product page](https://makerselectronics.com/product/patron-petg-hs-filament-1-75mm-1kg), read 2026-12-16:

| Setting | Published | In the profile |
|---|---|---|
| Nozzle | 220–260 °C | 245 °C, GUESS (Volcano at high flow needs the top half). Temperature tower, step 10. |
| Bed | 75–90 °C | 80 °C, GUESS |
| Print speed | 40–300 mm/s | capped by max volumetric speed |
| Max volumetric speed | not published | 16 mm³/s, GUESS. Max-flow test, step 11. |
| Density | 1.26 g/cm³ | 1.26 |
| Drying | 60 °C for 8 h | dry before calibrating; wet PETG strings and bubbles |
| Heat deflection | 69 °C | – |
| Flow ratio | not published | 0.96, GUESS. Step 13. |
| Fan | not published | 30–50 %, 90 % on overhangs over 25 %, first 3 layers off, GUESS |
| Pressure advance | not published | 0.65, **measured** on this printer (28 Nov) |

For comparison, "high speed" PETG from other brands (Bambu PETG HF) is printed around 240–250 °C, and on a stock Bambu hotend reaches roughly 20–25 mm³/s; the Volcano is lower, which is why 16 is the starting point.


## Printing parts on a Bambu Lab X1C

`orca/slice_x1c.py` slices repo STLs for a stock X1 Carbon (0.4 nozzle, 0.20 mm Standard) using OrcaSlicer's own BBL presets (real X1C start G-code), with 4 walls, 5 top / 5 bottom, 40 % gyroid, no supports, Textured PEI, and Patron PETG HS temperatures (245 / 80 °C) on the Generic PETG HF base:

    nix-shell -p orca-slicer python3 --run "python3 orca/slice_x1c.py dist/x1c/NAME.gcode.3mf stl/.../part.stl"

Sliced files are in `dist/x1c/`. Send them from Bambu Studio or OrcaSlicer (Print plate / Send).
