# Side-fan toolhead (experiment, not the build toolhead)

omar's request (2026-12-12): heatsink fan and part-cooling blower on the **sides**, nothing at the rear, part-cooling at the nozzle the same as today. Look: hex-grille front like the reference photo. The rev 3 toolhead (`toolhead_own.py`) stays the build toolhead; this is a separate design for a test print.

![side-fan toolhead](img/toolhead_side.png)

Generator `cad/toolhead_side.py` -> `stl/toolhead_side/` (`*_installed.stl` = installed frame, the others print orientation). Reach check: `cad/toolhead_side_gantry.py` (run with `DARDEXY_VARIANT=200` for the 200 build).

| Part | What it is |
|---|---|
| `side_plate` | rev 3 plate without the rear duct inserts; + 2 inserts for the shroud's top tabs (X ±17, Z 39) and 2 bottom inserts for the duct (X ±4, Y -17) |
| `side_shroud` | heatsink box + **left** plenum with the 4010 face + **right** plenum that the 5015 breathes from + hex-grille front + M12 probe clamp outboard of the 4010 |
| `side_duct` | E34M1 Dual Horns **unchanged from Y -20 forward** (the outlets that aim at the nozzle) + a front chamber behind them, a crossover under the beam that feeds the chamber at its centre, and the blower channel that drops outboard of the right horn |

Reused: CR-10 heatsink, Volcano, 4010, 5015, M12 probe, E34M1 belt grabbers, carriage screws as rev 3.

## Air path
4010 (left, X -37..-27, blows +X) -> plenum -> across the heatsink fins -> right plenum -> 5015 intake (faces in, so the 4010 helps it) -> blower outlet (bottom-rear corner) -> outboard channel (X 34.6..44, below Z -11) -> crossover under the beam -> centre window -> front chamber -> both horns. The right plenum's hex grille lets the blower take extra room air or spill surplus fin air, so the two fans never fight. Note: the blower breathes air that has crossed the heatsink, a few °C warmer than room air.

## Fasteners
- Heatsink: 2x **M3x20** (was M3x16) through the shroud front wall into the plate; the heads now clamp the shroud.
- Shroud top tabs: 2x M3x8 into the plate front face (driver bores through the grille).
- Duct: 2x **M3x30** from below through sealed columns into the plate bottom.
- 4010: 4x M3 self-tapping (2.9 mm pilot holes) into the plenum face.
- 5015: sits against the right plenum and on the duct channel; **no screw bosses yet**, hold it with its ear screws into the plenum rim or a zip tie for the test fit.
- Probe: M3 pinch screw + nut across the clamp lugs.

## Klipper changes (only if you build this one)
Probe at X -44.0, Y -51.0 (nozzle X 0, Y -34.64):

| | 300 | 200 |
|---|---|---|
| `x_offset` / `y_offset` | -44.0 / -16.36 | -44.0 / -16.36 |
| probe reach (bed X max / Y max) | 261.0 / 278.1 | 161.0 / 178.1 |
| `mesh_max` | 258, 276 | 158, 176 |

The probe can't reach the last ~44 mm of the bed's right side (mesh extrapolates there; the adaptive mesh only probes the printed area). Homing at bed centre still works.

## Checks
- Part vs part and part vs hardware (heatsink, Volcano, 4010, 5015, probe, carriage, rail, beam, belts, grabbers, PTFE): **0 mm³**.
- X stops (real X-joints, our stop blocks, Y carriages / rails / frame top), both builds: first contact is the plate at nozzle **X ±156.5 (300) / ±106.5 (200)**, as today; nothing else touches within 1 mm more travel.
- Front: no contact with the front towers at the rail-limited front end, both builds (probe clamp 1 mm clear at the front-left corner).
- Rear: nothing behind the beam above Z 0, so at the X ends the toolhead clears the rear motors up to beam Y 186.5 (300); the Y rail end now sets the limit: about **+8.5 mm** of rear travel is available (161.35 -> 169.85 on the 300, 111.35 -> 119.85 on the 200) if the Y bumpers are moved back. Not changed here.
- Envelope X -53..44, Y -75.7..16.6, Z -29.5..51.1 (rev 3: X -39.3..33.4, Y -58.2..39.1, Z -29.5..44.7). Front 17.5 mm further forward, top 6.4 mm higher.

## CFD (OpenFOAM kOmegaSST, ~0.8 M cells, 1000 its, same assumed fans as before: 5015 1.4 L/s, 4010 1.5 L/s; ±10 %, no heat transfer)
Same mesh settings for both; "today" = rev 3 on main.

| Metric (m/s) | Today (rev 3) | Side-fan (this) | Change |
|---|---|---|---|
| Bed, r 1-5 mm round the nozzle | 6.56 | 7.30 | +11 % |
| Bed, r 5-10 mm | 6.71 | 7.17 | +7 % |
| Front quadrant | 7.48 | 7.72 | +3 % |
| Back quadrant | 5.61 | 6.02 | +7 % |
| Left quadrant | 7.45 | 8.25 | +11 % |
| Right quadrant | 6.20 | 6.81 | +10 % |
| Air between the heatsink fins | 3.10 | 5.40 | +74 % |
| Heatsink 3 mm shell | 2.85 | 3.43 | +20 % |
| Heater block 2 mm shell | 3.96 | 3.58 | -10 % (within error) |

Horn split (left / right): 56 / 44 (today 47 / 53). Velocity slices: `img/toolhead_side_cfd.png`.

![CFD slices](img/toolhead_side_cfd.png)

Duct v1 (manifold fed from its right end) gave more air at the nozzle but the left horn took ~3x the right one's air, so the jet crossed the nozzle off-centre; the centre feed fixed that (50 / 50 in the run before the last small channel trim, 56 / 44 in the final run).

## Not done / risks
- Not printed, not sliced, not test-fitted.
- The CFD forces the blower's flow; it does not model the 5015's fan curve. The outboard channel is narrower than the blower outlet (about 86 vs 190 mm²), so the real blower may deliver somewhat less than in the CFD.
- 5015 screw mounting not designed yet (see Fasteners).
- The shroud is one large print with internal plenums: it prints standing on its flat grille front, with supports inside the plenums. The duct prints on its flat rear face (the horns need supports, as the stock Dual Horns do).
- The duct's bottom is at Z -28 behind the nozzle (2.5 mm above the tip; the horns themselves go to 1 mm above the tip as today).
