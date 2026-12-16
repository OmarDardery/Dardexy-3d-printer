# OrcaSlicer profiles (Dardexy 300 and 200)

Tuned 2026-12-16 for 250 mm/s and 7000 mm/s². Calibrate in the order of [docs/CALIBRATION.md](../docs/CALIBRATION.md) before trusting the GUESS values.

| Kind | Profiles |
|---|---|
| Printers | `Dardexy 300 0.4 nozzle` (300x300 bed), `Dardexy 200 0.4 nozzle` (214x214 bed) |
| Filaments | `Dardexy PLA`, `Dardexy PETG HS` |
| Processes | `Dardexy 0.16mm Fine` (best surface), `Dardexy 0.20mm Standard` (everyday), `Dardexy 0.28mm Draft` (fast), `Dardexy Ringing Tower` (input shaper test only) |

Import: Orca > File > Import > Import Configs, select every JSON in `machine/`, `filament/`, `process/`. Key names were checked against OrcaSlicer's source (2.x); if a key is rejected, import and re-save.

- Start G-code is `START_PRINT BED_TEMP=… EXTRUDER_TEMP=…`, end is `END_PRINT`, pause is `PAUSE`, filament change is `M600`. These macros live in `klipper/macros.cfg`; use `klipper/printer.cfg` (300) or `klipper/printer_200.cfg` (200).
- "Exclude objects" and G-code labels are on, so the adaptive mesh and `PURGE_LINE` see the parts.
- **Speeds:** walls and infill are set up to 250 mm/s, but Orca slows any feature that would need more plastic than the filament's *Max volumetric speed*. That one number (PETG 14, PLA 18 mm³/s, both GUESS until the Orca max-flow test) is what really sets print time on the Volcano hotend.
- **Accelerations:** travel and infill 7000; outer walls 2500 (Fine), 3000 (Standard), 4000 (Draft) until input shaper is tuned. Afterwards raise outer and top surfaces to about half of the new `max_accel`.
- **Klipper owns the motion limits:** `emit_machine_limits_to_gcode` is off, *Accel to decel* is off and jerk is 0, so Orca sends only `SET_VELOCITY_LIMIT ACCEL=` per feature. `macros.cfg` clamps that to `max_accel` and drops `ACCEL_TO_DECEL`, which current Klipper no longer supports.
- **Pressure advance comes from the filament profile** (`enable_pressure_advance` on): PETG 0.65 measured on 28 Nov, PLA 0.5 GUESS. The `printer.cfg` value is only a fallback. During `RINGING_TEST` Klipper ignores it and keeps PA at 0.
