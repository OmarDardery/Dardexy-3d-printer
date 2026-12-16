# Slicing the print plates

These scripts make the sliced plates for both builds (Bambu X1C, 0.4 nozzle, Generic PETG HF with the nozzle at 240 °C (stock 220), Textured PEI at 70 °C) with the OrcaSlicer 2.3.1 command line.

- `slice_all.sh [OUT_DIR]`: slices the Z holder plates (batches 8–10) into `OUT_DIR/300` and `OUT_DIR/200` (default `build/plates`). Set `ORCA` to the OrcaSlicer binary; needs `xvfb-run` and Python with `trimesh` and `numpy`.
- `slice_plate.py OUT INFILL SUPPORT STL[@rotZ][@flip] ...`: one plate. `SUPPORT` is `none`, `snug` or `tree`; `BRIM=0` turns the brim off, `BRIM=8` gives an 8 mm outer brim, unset is Orca's auto brim; `ARR=0` centres a single part instead of auto-arranging.
- `check_plate.py PLATE.gcode.3mf ...`: prints time, grams, part and support height, brim, whether anything is off the plate, and slicer warnings.
- `check_widths.py PLATE.gcode.3mf ...`: fails if any line width is a percentage; Bambu Studio reads `100%` as 100 mm and refuses the file.
- `sup_map.py`: lists the support trunks of a plate by height, to find tall thin supports.
- `profiles/`: the stock Orca X1C machine, process and filament presets these scripts start from.

Settings added on top of the stock presets: 4 walls, 5 top/bottom layers, acceleration 5000 mm/s², supports at 80 mm/s (interface 60), avoid crossing walls, organic tree supports at 25° with 5 mm branches for the bed holder. The `bed_temperature_too_high_than_filament` warning on every plate is expected (70 °C bed, PETG).
