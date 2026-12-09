# Own 5-part toolhead (draft, not printed yet)

Replaces the E34M1 Front / Top / Rear Inlet / Bowden cap. Generator: `cad/toolhead_own.py`, interference check: `cad/toolhead_own_check.py`, STLs in `stl/toolhead_own/` (`*_installed.stl` = installed frame, the others are print orientation).

| # | Part | Notes |
|---|---|---|
| 1 | `own_plate` | MGN12H deck (4x M3x8, 20 x 20), front plate for the CR-10 heatsink (2x M3x16 into inserts), notches for the stock E34M1 belt grabbers, X-stop faces at X ±22 as before, zip-tie slots on the right, rear inserts for the duct |
| 2 | `own_shroud` | heatsink cradle, 4010 face + funnel, side exhaust windows, left rib for the probe mount, right rib for cable ties |
| 3 | `own_cover` | roof cover with the PTFE clamp boss (replaces the Bowden cap) and the open-top wire channel to the right |
| 4 | `own_probe_mount` | unchanged probe mount, screws into the shroud's left rib |
| 5 | `own_duct` | E34M1 Dual Horns + Rear Inlet merged; the 5015 mounts straight on it; 2x M3x30 from the rear into the plate |

Reused unchanged: E34M1 belt grabbers (print `stl/toolhead/e34m1/print/e34m1_belt_grabber.stl`).
Nozzle (X0, Y-34.64) and probe (-28.5, -49.3) keep their stock positions, so the Klipper offsets (probe -28.5 / -14.66) and the bed reach do not change.

## Checks done
- Part-vs-part and part-vs-hardware (heatsink, Volcano block, 4010, carriage, rail, beam, belts, grabbers, PTFE): 0 mm3 overlap.
- X-stop: deck sides are the Top's flat sides (X ±22, Z 33..43, Y covers the stop's -16..-10), so the stop blocks are unchanged.
- CFD (OpenFOAM kOmegaSST, 0.89 M cells, 1000 its, same assumed fans and heatsink as `cfd_toolhead/airflow_report.md`, not fully converged, about ±10 %):

| Metric (m/s) | Own | Main | Stock E34M1 |
|---|---|---|---|
| Bed r 1-5 mm | 6.56 | 6.77 | 5.19 |
| Bed r 5-10 mm | 6.42 | 6.18 | 5.37 |
| Front side | 6.22 | 5.68 | 6.32 |
| Back side | 5.98 | 6.26 | 3.96 |
| Left side | 7.33 | 7.05 | 4.86 |
| Right side | 6.29 | 6.28 | 6.18 |
| Air between fins | 4.35 | 6.23 | 4.31 |
| Heatsink 3 mm shell | 4.43 | 5.95 | 2.73 |
| Heater block 2 mm shell | 4.09 | 4.34 | 3.07 |

Part cooling matches or beats stock everywhere. Heatsink airflow equals stock but is about 30 % under the current main toolhead: the shroud's rear is the plate, so the 4010 air leaves sideways instead of through the Front's rear vent.

## Not done / risks
- Not printed or test-fitted. Belt-grabber retention is by the plate notch only (0.3 mm fit); check on the first print.
- Carriage screws M3x8: confirm the MGN12H thread depth.
- Duct screws M3x30 (22 mm through the Rear Inlet + 4.6 mm insert): not a stocked length yet.
- Merged duct is 67 x 82 x 73 mm and needs supports; print orientation is flat as installed. Not sliced for the X1C (no Docker daemon in this session).
- No heat transfer in the CFD; wire path checked by geometry only (harness leaves the cover channel at X 14..22, enters the plate tie slots at Y -27.8..-20.8).
