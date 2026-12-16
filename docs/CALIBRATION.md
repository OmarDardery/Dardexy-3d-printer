# Calibration checklist: 250 mm/s, 7000 mm/s²

Work through this in order. Each step says what to run, what a good result looks like, and where the number goes. Later steps build on earlier ones, so do not skip ahead.

Written for the printer as it runs today (HyperCube 300 V2 frame, X and Y homing at their + stops, probe 40 mm left of the nozzle, Volcano hotend with a Bowden tube). The config comments marked `REV20.6` give the values for the hex-clamp toolhead once it is fitted.

| Where | What it holds |
|---|---|
| `klipper/printer.cfg` | motion limits, steppers, probe, mesh, extruder, input shaper |
| `SAVE_CONFIG` block (bottom of the live printer.cfg) | PID, `z_offset`, bed mesh, `SHAPER_CALIBRATE` result |
| OrcaSlicer filament profile | temperature, flow ratio, max volumetric speed, pressure advance |
| OrcaSlicer machine profile | retraction |
| OrcaSlicer process profiles | speeds and accelerations per feature |

## 0. Load the new config

1. Copy `klipper/printer.cfg`, `klipper/macros.cfg` and `klipper/adxl_pico.cfg` to the printer's config folder (your usual `klipper-deploy.sh` from the homeserver repo, **without** `--fresh`, so PID and `z_offset` stay).
2. `[mcu] serial` is `/dev/klipper-mcu`. If that alias is not set up on the homeserver, put back the by-id path you used before: `/dev/serial/by-id/usb-Silicon_Labs_CP2102_USB_to_UART_Bridge_Controller_0001-if00-port0`.
3. `FIRMWARE_RESTART`. Mainsail should show no config error.
4. In OrcaSlicer: File > Import > Import Configs, pick `orca/bundle/Dardexy 300.orca_printer` (printer, every process and both filaments in one file). Replace the old ones when asked. Then open `orca/bundle/Dardexy 300 test cube.3mf`: it should come up on `Dardexy 300 0.4 nozzle`, `0.20mm Standard`, `Patron PETG HS`, High Temp Plate, with no "modified" mark.

What changed from the config you ran on 16 Dec:

- `max_velocity 250`, `max_accel 7000`, `minimum_cruise_ratio 0.5` (Klipper default: short moves stay slower, less ringing).
- X/Y: 32 microsteps, `interpolate: False`, `stealthchop_threshold: 0` (spreadCycle: more torque at speed, a bit louder), `homing_speed 20` (was 40).
- Homing back-off now always moves toward the bed centre, whichever end the axis homes at.
- Bed mesh 7 × 7 over `15,15 – 265,280` (probe coordinates), probed at 200 mm/s from 3 mm.
- OrcaSlicer no longer sends `ACCEL_TO_DECEL` or corner velocity; Klipper's config decides those.

## 1. Mechanical checks (power off, 20 min)

Speed and accel only help if the frame and belts are sound. These are the checks the ZeroG Mercury One.1 and CoreXY builders come back to most.

- [ ] **Frame square:** measure both top diagonals and both side diagonals. Within 1 mm of each other. If not, loosen the corner bolts, clamp the frame square, retighten.
- [ ] **Gantry square:** push the X gantry to the front against both Y stops (or both front idlers). Both ends should touch at the same time.
- [ ] **Belts the same tension:** pluck the free span of each belt at the same length. Same tone on both. On CoreXY, *equal* matters more than the exact number; unequal belts show up as diagonal ringing and as two different peaks in step 9.
- [ ] **Pulleys and idlers:** each spins freely by hand, grub screws on the motor flats, belts run centred on the idlers (not rubbing a flange).
- [ ] **Belt tensioners:** press on each tensioner while watching it. If it flexes, print a stiffer tensioner later (see Improvements).
- [ ] **Rails/rods:** clean, a light coat of oil or grease, no gritty spots when you push the head by hand with motors off.
- [ ] **Toolhead:** hotend, carrier and fan screws tight. Grab the nozzle and wiggle: no play.
- [ ] **Bowden:** both couplings clamp the tube with no up-down play (play there turns into under/over-extrusion at corners and shifts pressure advance).
- [ ] **Bed:** bed screws and the bed holder bolts tight, nothing rattles when you tap the bed.

## 2. Homing

1. `G28` a few times. X and Y should move toward the right and the rear, stop softly at the frame, then back off 5 mm toward the centre.
2. If an axis **stops early** (before the frame): lower its `driver_SGTHRS` by 5. If it **knocks hard** or grinds: raise it by 5. Try live with `SET_TMC_FIELD STEPPER=stepper_x FIELD=SGTHRS VALUE=80`, then `G28 X`.
3. To tune it properly (Klipper TMC docs): find the highest value that still homes fully (`max`) and the lowest that still stops cleanly at the frame (`min`). Use `min + (max - min) / 3`. Put it in `driver_SGTHRS` under `[tmc2209 stepper_x]` / `[tmc2209 stepper_y]`.
4. Repeatability: `G28 X Y`, `GET_POSITION`, five times. The `mcu: stepper_a / stepper_b` counts should stay within about 64 of each other (2 full steps at 32 microsteps).

## 3. Skipped-step check

1. `TEST_SPEED SPEED=50 ACCEL=1000 ITERATIONS=5`. Compare the BEFORE and AFTER `mcu:` counts. This difference is your homing scatter.
2. `TEST_SPEED SPEED=250 ACCEL=7000 ITERATIONS=10`, twice.
3. **Pass:** the difference is within the scatter plus 32 counts (one full step). A skip shows as a jump of a whole multiple of 128 counts (4 full steps) or a grinding noise.
4. If it fails, try `SPEED=250 ACCEL=5000`, then `SPEED=220 ACCEL=7000`. Keep `max_velocity` / `max_accel` about 15 % below the highest pass. Motors after a long run should be warm, not too hot to touch (under about 80 °C).

## 4. PID

1. `PID_HOTEND TEMP=245` (PETG temperature, part fan at 50 %). Then `SAVE_CONFIG`.
2. `PID_BED TEMP=80`. Then `SAVE_CONFIG`.

## 5. Extruder rotation distance

1. Heat to 245 (the Bowden tube stays in place). Mark the filament 120 mm above the extruder inlet.
2. `M83`, then `G1 E100 F60` (slow, so nothing slips).
3. Measure from the inlet to the mark. Extruded = 120 − remaining.
4. `new rotation_distance = 22.956522 × extruded / 100`. Put it in `[extruder] rotation_distance` and `FIRMWARE_RESTART`. Repeat until within 1 mm.

## 6. Probe

1. `PROBE_ACCURACY` near the bed centre. Range under 0.02 mm is good, under 0.01 mm is great. Above 0.03: check the probe is tight and its tip is 1.5–2 mm above the nozzle.
2. **X/Y offset (`x_offset: -40`, `y_offset: 0`):** put a strip of tape on the bed, home, lower the nozzle onto it and press a small dent, `GET_POSITION` (write down X, Y). Raise, jog until the probe's centre sits right over the dent. `x_offset = nozzle X − probe-over-dent X`, same for Y. Put them in `[probe]`.
3. `PROBE_CALIBRATE`, paper test, `ACCEPT`, `SAVE_CONFIG`.

## 7. Bed level and mesh

1. Jog the **probe** over each bed screw once and correct `[screws_tilt_adjust]` (the values in printer.cfg assume screws at 30 / 270 mm, marked CHECK).
2. Heat the bed to 80 and wait 10 minutes.
3. `SCREWS_TILT_CALCULATE`. Turn each screw as shown until all are within `00:02`.
4. `BED_MESH_CALIBRATE`, then `SAVE_CONFIG`. Look at the mesh in Mainsail: more than 0.3 mm total range means the bed or the holder is warped. `START_PRINT` makes a fresh adaptive mesh over the parts every print anyway.

## 8. First layer

Slice a single-layer 100 × 100 mm square with `Dardexy 0.20mm Standard`. While it prints, adjust Z in Mainsail until lines just touch with no gaps and no ridges. Then `Z_OFFSET_APPLY_PROBE` and `SAVE_CONFIG`.

## 9. Input shaper and the real max acceleration

This step decides how much of the 7000 mm/s² is usable without ringing. Until it is done the profiles keep outer walls at 2500–3000 mm/s².

**With an accelerometer (recommended, see Improvements):**

1. Wire the ADXL345 to a Pi Pico and flash it as in `klipper/adxl_pico.cfg`, put your Pico's serial path in that file, add `[include adxl_pico.cfg]` near the top of printer.cfg, `FIRMWARE_RESTART`.
2. Fix the sensor to the toolhead with a screw. `ACCELEROMETER_QUERY` prints numbers; `MEASURE_AXES_NOISE` is under 100.
3. `G28`, then `SHAPER_CALIBRATE`. Klipper prints the recommended shaper and frequency per axis and a `max_accel <= N` for each. `SAVE_CONFIG`.
4. Set `max_accel` in `[printer]` to the **lower** of the two suggested values, capped at 7000 (SAVE_CONFIG does not change it).
5. Belt check: `TEST_RESONANCES AXIS=1,1 OUTPUT=raw_data` and `TEST_RESONANCES AXIS=1,-1 OUTPUT=raw_data`, then copy `/tmp/raw_data_axis*.csv` off and run
   `uv run --with numpy --with matplotlib python klipper/scripts/graph_accelerometer.py -c raw_data_axis*.csv -o belts.png`
   (from a clone of the Klipper repo). The two curves should overlap. Two separate peaks mean the belts need evening out (step 1).

**Without an accelerometer (ringing tower):**

1. Get `ringing_tower.stl` from the Klipper repo (`docs/prints/ringing_tower.stl`).
2. Console: `RINGING_TEST`. This turns the shaper off and sets PA to 0 for the next print only.
3. Slice the tower with process `Dardexy Ringing Tower` and `Dardexy PLA`, with the filament's layer time set to 3 s for this print. Print it. Acceleration climbs 1500, 2000 … 7000 every 5 mm.
4. On the X-marked and Y-marked walls, count `N` ripples over `D` mm just after the notch. `frequency = 100 × N / D`. Put the two values in `shaper_freq_x` / `shaper_freq_y` under `[input_shaper]` and `FIRMWARE_RESTART`.
5. `RINGING_TEST SHAPER=mzv`, print again. Then `RINGING_TEST SHAPER=ei`, print again. Keep `mzv` unless `ei` is clearly cleaner (`ei` smooths more).
6. `max_accel` = height band (1500 + 500 per 5 mm) where ringing first shows on the better print, minus one band. Put it in `[printer]`.

**Then, either way:** raise `outer_wall_acceleration` and `top_surface_acceleration` in the Orca process profiles to about half of the new `max_accel`, and inner walls to about 70 %.

## 10. Temperature (OrcaSlicer: Calibration > Temperature)

Patron PETG HS 260 → 225 (published range 220–260 °C), PLA 230 → 200. Dry the PETG first (60 °C, 8 h). Pick the coolest band with good layer bonding, clean bridges and no stringing. Filament profile: Nozzle temperature.

## 11. Max volumetric speed (Calibration > Max flowrate)

Watch where the walls turn rough or thin. Set `Max volumetric speed` in the filament profile **10–20 % below** that value. This one number sets how fast inner walls and infill really go: Orca slows any feature that would need more plastic than this. Currently a guess: Patron PETG HS 16 (no published figure), PLA 18 mm³/s.

## 12. Pressure advance (Calibration > Pressure advance > Pattern)

Bowden range: start 0, end 1.0, step 0.05; then a second pass ±0.1 around the best. Put the result in the filament profile's Pressure advance (the profiles send it to Klipper at the start of each print). PETG was 0.65 on 28 Nov. Values above about 0.8 can make the extruder skip at high accel; if that happens, shorten or replace the Bowden tube before raising PA further.

## 13. Flow ratio (Calibration > Flow rate, pass 1 then pass 2)

Pick the smoothest top surface. Filament profile: Flow ratio.

## 14. Retraction (Calibration > Retraction test)

Bowden: 1 to 5 mm, step 0.5, at 40 mm/s. Pick the shortest length with no strings. Machine profile: Retraction length. Keep `END_PRINT` / `PAUSE` at 3.5 mm.

## 15. Size and skew (optional, after everything else)

Print a 20 mm cube with `0.20mm Standard`. X and Y within ±0.1 mm is good. If holes come out small, use Orca's X-Y hole compensation. If the diagonals of a big square part differ, calibrate `[skew_correction]` (Klipper docs/Skew_Correction.md); `START_PRINT` loads the `default` profile when it exists.

## Not checked

Everything here was written without access to the printer:

- `driver_SGTHRS 85` was tuned at homing speed 40; at 20 it may need a new value (step 2).
- Probe offset −40/0 and the screw positions came from your 15 Dec measurement and the bed drawing, not measured on the printer.
- Print area in Orca assumes the bed's left edge is at Klipper X 0.
- Patron PETG HS: temperature 245, bed 80, flow ratio 0.96, max flow 16 and fan are guesses; only the 220–260 °C and 75–90 °C ranges, density and drying are published (retailer page, see `orca/README.md`). All PLA numbers are starting guesses.
- Wipe 1.5 mm, overhang speeds and elephant-foot 0.15 mm are common starting values, not measured on this printer.
- The Orca JSON keys were checked against OrcaSlicer's current source, and the Klipper config passes the offline `klipper/test/run_klippy_check.sh`, but neither was loaded on your machine.

## Improvements, in order of value

1. **ADXL345 on a Pi Pico** (about $10, `BUILD_KIT.md`, `klipper/adxl_pico.cfg`). Measured input shaping is what makes 7000 mm/s² usable on walls; it also shows uneven belts at a glance.
2. **Square frame and equal belts** (step 1). The most common cause of ringing and diagonal artefacts on Mercury One.1 builds.
3. **Stiffer belt tensioners.** The stock printed Mercury tensioners flex under high accel; the community posts thicker versions on Printables. Worth it once you run above 5000 mm/s².
4. **Strong part cooling.** PLA at 150+ mm/s walls needs a 5015 blower or a dual-fan duct; the hex toolhead already has the 5015.
5. **Direct drive extruder** (for example an Orbiter or Sherpa Mini on the hex toolhead). A Bowden needs PA around 0.5–0.7 and still rounds corners at high accel; direct drive runs PA around 0.03–0.06 with sharper corners and cleaner retraction.
6. **High-flow hotend.** The Volcano tops out around 20 mm³/s; a CHT nozzle or a Rapido-class hotend roughly doubles that, so infill can actually run at 250 mm/s.
7. **Separate Z motors with Z_TILT_ADJUST.** Both Z motors share one driver today; a board or expansion with a fifth driver lets Klipper level the bed gantry by itself every print.
