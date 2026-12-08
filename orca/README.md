# OrcaSlicer profiles (Dardexy 300 and 200)

Printers: `Dardexy 300 0.4 nozzle` (300x300 bed) and `Dardexy 200 0.4 nozzle` (214x214 bed). Filament: `Dardexy PETG HS`. Process: `0.20mm Standard`, `0.28mm Draft`.

Import: Orca > File > Import > Import Configs, select every JSON in `machine/`, `filament/`, `process/`. (Written for Orca 1.9/2.x; if a key is rejected, import and re-save.)

- Start gcode is `START_PRINT BED_TEMP=… EXTRUDER_TEMP=…`, end is `END_PRINT`, pause is `PAUSE`, filament change is `M600`. These macros live in `klipper/macros.cfg`; use `klipper/printer.cfg` (300) or `klipper/printer_200.cfg` (200).
- "Exclude objects" and gcode labels are enabled, so the adaptive mesh and `PURGE_LINE` see the parts.
- Pressure advance is left to Klipper (`printer.cfg`, currently 0.65, carried over from the Bowden build).
- Every value marked GUESS in each file's `notes` is untested: filament temps/flow/fan, speeds/accels, retraction (3.5 mm Bowden), printable height.
