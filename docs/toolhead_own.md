# Own 5-part toolhead, rev 2 (draft, not printed yet)

Replaces the E34M1 Front / Top / Rear Inlet / Bowden cap. Generator: `cad/toolhead_own.py`, checks: `cad/toolhead_own_check.py` (overlaps) and `cad/toolhead_own_gantry.py` (X-stop contact, rear stepper gap), STLs in `stl/toolhead_own/` (`*_installed.stl` = installed frame, the others are print orientation).

Rev 2 changes: the 5015 lies flat **under the X beam** (Z -24.5 .. -9.5, inlet up, outlet toward -Y) and feeds the horns through a plenum; heater / thermistor / 4010 / probe leads run in **closed tunnels** in the shroud and leave at the top beside the PTFE tube; the plate has a rear heatsink vent and the shroud exhausts at the rear half of the fins.

| # | Part | Notes |
|---|---|---|
| 1 | `own_plate` | MGN12H deck (4x M3x8, 20 x 20), front plate for the CR-10 heatsink (2x M3x16 into inserts), notches for the stock E34M1 belt grabbers, X-stop faces at X ±22 as before, 3 rear vent slots, 2 inserts on the bottom for the duct |
| 2 | `own_shroud` | heatsink cradle, 4010 face + funnel, rear-half exhaust windows, left rib for the probe mount, two closed lead tunnels (right: heater, thermistor, 4010; left: probe) |
| 3 | `own_cover` | roof cover with the PTFE clamp boss (replaces the Bowden cap) |
| 4 | `own_probe_mount` | unchanged probe mount, screws into the shroud's left rib |
| 5 | `own_duct` | E34M1 Dual Horns (cut at Y -14) + manifold plenum + 5015 seat under the beam; 2x M3x12 up through the horns' posts into the plate |

Reused unchanged: E34M1 belt grabbers (print `stl/toolhead/e34m1/print/e34m1_belt_grabber.stl`).
Nozzle (X0, Y-34.64) and probe (-28.5, -49.3) keep their stock positions, so the Klipper offsets (probe -28.5 / -14.66) and the bed reach do not change.

## Lead tunnels
4 x 4 mm clear, 1.4 mm walls. Heater and thermistor leave the Volcano block front through a window into a tunnel that runs under the 4010, up its right edge, over the fan and out the top beside the PTFE (exit at X 16.3, Y -34.6, Z 54). The 4010 lead joins it at the fan. The probe lead enters a hood over the probe's top end (X -28.5, Y -49.3, Z 47), runs over the fan and exits at X -19.5, Z 58. Threading order: leads through the tunnels first, then the cover. Not wire-simulated (the repo's sim does not model the new routing); checked by geometry only, and 4 x 4 mm fits only thin leads and small connectors, so check your cartridge and thermistor connectors.

## Checks done
- Part-vs-part and part-vs-hardware (heatsink, Volcano block, 4010, 5015, probe body, carriage, rail, beam, belts, grabbers, PTFE): 0 mm3 overlap.
- X-stop (real stock X-joints and our stop blocks, `toolhead_own_gantry.py`): first contact at nozzle X ±156.5, only the plate touches, nothing else within 1 mm of further travel. Klipper probe and nozzle offsets unchanged (nozzle X0 / Y-34.64, probe -28.5 / -49.3 untouched).
- Rear reach: the blower reaches Y +45.6 (stock inlet 39.1, so about 6.5 mm less rear travel); at the +Y soft limit the gap to the rear stepper bodies is at least 5 mm at both X ends.
- CFD (OpenFOAM kOmegaSST, 0.74 M cells, 1000 its, same assumed fans and heatsink as `cfd_toolhead/airflow_report.md`, about ±10 %, no heat transfer; the fans are fixed-flow, so real plenum losses would lower the blower's flow further):

| Metric (m/s) | Rev 2 (shipped) | Rev 2 first try | Rev 1 | Main | Stock E34M1 |
|---|---|---|---|---|---|
| Bed r 1-5 mm | 4.06 | 3.78 | 6.56 | 6.77 | 5.19 |
| Bed r 5-10 mm | 4.41 | 3.66 | 6.42 | 6.18 | 5.37 |
| Front side | 5.45 | 5.09 | 6.22 | 5.68 | 6.32 |
| Back side | 3.08 | 2.28 | 5.98 | 6.26 | 3.96 |
| Left side | 4.75 | 4.31 | 7.33 | 7.05 | 4.86 |
| Right side | 4.09 | 3.13 | 6.29 | 6.28 | 6.18 |
| Air between fins | 5.99 | 5.98 | 4.35 | 6.23 | 4.31 |
| Heatsink 3 mm shell | 4.48 | 4.46 | 4.43 | 5.95 | 2.73 |
| Heater block 2 mm shell | 1.33 | 1.74 | 4.09 | 4.34 | 3.07 |

**Result: heatsink cooling matches the old toolhead (fin air 5.99 vs 6.23) and beats stock, but part cooling is still 20 to 35 % below stock** (bed 4.1 vs 5.2 m/s; right side 4.1 vs 6.2) and the heater block gets less air. Cause found with a flux-per-plane check: all 1.4 L/s reach the horns, but the two inner channels take too much and the air leaves the hooks early. The shipped duct has baffles that close the inboard 9.5 mm of the inner channels, which balanced left / right and lifted every part-cooling number by 7 to 35 % (rev 2 first try -> shipped). More tuning would need a longer diffuser or vanes, or a redesigned hook; a rear-mounted blower (rev 1) reaches 6.6 m/s.

## Not done / risks
- Not printed, not sliced (no Docker daemon in the cloud session). Not test-fitted. Belt-grabber retention is by the plate notch only (0.3 mm fit).
- Carriage screws M3x8: confirm the MGN12H thread depth.
- The leads' first 5 mm after the Volcano block and the probe's 3 mm into its hood are the only unenclosed stretches.
- The 5015's inlet faces the beam with about 9.5 mm gap; the underside faces the bed 5 mm away (use a single-inlet 5015 or accept reduced flow from that side). The blower seat holds it with 4 zip ties; the exact 5015 outlet position was taken from the old reference model.
- No fillets or chamfers yet; the design is still blocky.
