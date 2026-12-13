> **Superseded (2026-12-12):** the 4-part hex-clamp toolhead ([toolhead_hex.md](toolhead_hex.md), `cad/toolhead_hex.py`, `stl/toolhead_hex/`) is now the build toolhead. The box toolhead STLs moved to `stl/legacy/box_toolhead/`. Do not print these parts.

# Box toolhead (legacy)

omar's request (2026-12-12): three printed parts. A **plate** bolts onto the MGN12H from the top, the CR-10 heatsink bolts to its front, and a **cover** with three faces closes the box: the **front** is the 4010's mount (a round hole and 2 diagonal inserts), the **right** carries the 5015, which pulls from inside the box, and the **left** has a hex grille with the probe clamp at its bottom. A **duct** completes the set. This supersedes the side-fan experiment (PR 48), and since 2026-12-12 it is the build toolhead: it replaces rev 3 (`toolhead_own.py`, STLs in `stl/legacy/rev3_toolhead/`).

![box toolhead](img/toolhead_box.png)

Generator `cad/toolhead_box.py` -> `stl/toolhead_box/` (`*_installed.stl` = installed frame, the others print orientation). Reach check: `cad/toolhead_box_gantry.py` (run with `DARDEXY_VARIANT=200` for the 200 build).

| Part | What it is | Prints |
|---|---|---|
| `box_plate` | MGN12H top deck + front plate, belt-grabber notches (E34M1 grabbers reused). 6 inserts: 2 heatsink, 2 cover top, 2 cover bottom | on its side, as rev 3 |
| `box_cover` | Box X -20..25.3, Y -75.5..-28.9, Z -2..49. Front: 4010 hole (D 37) + 2 diagonal inserts. Inside: a funnel from the fan to the heatsink's front face. Right: 5015 intake hole (D 32) + 2 inserts for its ears. Left: hex grille + M12 clamp at the bottom. Top flange and bottom tabs screw to the plate; 2 inserts in the floor hold the duct | on its fan face, **no supports** |
| `box_duct` | E34M1 Dual Horns **unchanged from Y -20 forward** + a chamber behind them that feeds both horns, a crossover above it that brings the blower's air to the chamber's **centre**, and a channel from the blower outlet over the right horn. 2 posts screw up into the cover floor | on its flat rear face; about a quarter of the support today's duct needs |

## Air path
4010 (front, blows -> +Y) -> funnel -> heatsink fins -> out of the fins' rear half to both sides. Left: out through the hex grille. Right: into the 5015's intake. The space over and under the funnel joins the two sides, so the blower can also draw room air through the grille and the two fans never fight. The 5015 outlet (down, rear corner) -> channel over the right horn -> crossover under the beam -> centre window -> chamber -> both horns.

Why the right face sits 5.3 mm right of the 40 mm fan face: the belt grabbers reach X ±25 down to Y -21.4, and the blower must stay in front of the belts (Y -21.6). The right wall is therefore a 5.3 mm deep plenum.

## Fasteners (M3)
| Joint | Screws | Into |
|---|---|---|
| Plate -> carriage | 4x M3x8 | MGN12H (as rev 3) |
| Heatsink -> plate | 2x M3x16 from the front (through the fan hole, before the fan) | plate inserts |
| Cover -> plate | 2x M3x8 down through the top flange, 2x M3x8 up through the bottom tabs | plate inserts |
| 4010 -> cover | 2x M3x16, diagonal corners | cover inserts |
| 5015 -> cover | 2x M3x20 through its ears | cover inserts (right face) |
| Duct -> cover | 2x M3x25 up through the posts | cover-floor inserts |
| Probe clamp | 1x M3x16 + nut across the lugs | |

12 heat-set inserts in all (plate 6, cover 6). The 2 for the 5015 are extra to the 8 in the plan, so the blower is held by screws and not a zip tie.

Assembly: hotend + heatsink onto the plate -> cover on (4 screws) -> duct on (2 screws from below) -> 4010 and 5015 -> probe.

## Klipper (in `klipper/printer.cfg` and `printer_200.cfg`)
Probe at X -28.0, Y -55.0 (nozzle X 0, Y -34.64). Rev 3 is -26.5 / -12.36.

| | 300 | 200 |
|---|---|---|
| `x_offset` / `y_offset` | -28.0 / -20.36 | -28.0 / -20.36 |
| `safe_z_home` | 178, 170.36 | 128, 120.36 |
| probe reach (bed X max / Y max) | 277.0 / 274.1 (rev 3: 278.5 / 282.1) | 177.0 / 174.1 (rev 3: 178.5 / 182.1) |
| `mesh_max` | 274, 271 | 174, 171 |

The probe has to sit in front of the horns' tips (Y -42.5) and clear of the duct posts, so the probe can't reach the rearmost ~8 mm of the bed (the mesh extrapolates there).

## Checks
- Part vs part and part vs hardware (heatsink, Volcano, 4010, 5015, probe, carriage, rail, beam, belts, grabbers, PTFE): **0 mm³**.
- X stops (real X-joints, our stop blocks, Y carriages, rails, frame top), both builds: the plate makes first contact at nozzle **X ±156.5 (300) / ±106.5 (200)**, the same as today. Nothing else touches within 1 mm of extra travel. Margins: duct 2.0 mm, 5015 2.0 mm.
- Front: no contact with the front towers at the rail-limited front end on either build. At the front limit the fan's front face is 15 mm from the 300's door, and the probe clamp's lugs (lowest Z -18, they run forward to the fan face so they print on the bed) pass 1.85 mm above the front frame's top (Z -19.85).
- Rear: the duct ends at Y +6 (rev 3: +16.7), so at the X ends the toolhead clears the rear motors up to beam Y 186.5 (300) / 136.5 (200). The Y bumpers still set the limit, so rear travel is unchanged.
- Envelope X -37.2..40.6, Y -85.5..16.6, Z -29.5..51.1 (rev 3: X -39.3..33.4, Y -58.2..39.1, Z -29.5..44.7). The front face with its fan is 27 mm further forward, the top 6.4 mm higher.
- Print check (`cad/printcheck.py`): cover 0 mm² of support from the bed (43 mm² of small spots that bridge); plate as rev 3; duct 374 mm² (today's duct 1691 mm²).
- Sliced (OrcaSlicer 2.3.1, X1C, PETG HS, Textured PEI, tree supports, 40 % infill): batch 5 (the 3 parts + 2 belt grabbers) **4 h 34 m, 92 g**.

## CFD
OpenFOAM kOmegaSST, about 0.9 M cells, 1000 iterations. The assumed fans are the same as before (5015 1.4 L/s, 4010 1.5 L/s), there is no heat transfer, and the results carry about ±10 %. Mesh settings match the rev 3 run. Scripts are in the project files (`box_toolhead/scripts/`).

| Metric (m/s) | Today (rev 3) | Box (this) | Change |
|---|---|---|---|
| Bed, r 1-5 mm round the nozzle | 6.56 | 6.02 | -8 % |
| Bed, r 5-10 mm | 6.71 | 7.18 | +7 % |
| Front quadrant | 7.48 | 6.88 | -8 % |
| Back quadrant | 5.61 | 5.51 | -2 % |
| Left quadrant | 7.45 | 7.65 | +3 % |
| Right quadrant | 6.20 | 7.58 | +22 % |
| Air between the heatsink fins | 3.10 | 5.37 | +73 % |
| Heatsink 3 mm shell | 2.85 | 3.79 | +33 % |
| Heater block 2 mm shell | 3.96 | 3.67 | -7 % |

Horn split (left / right) at Y -30: 48 / 52 (rev 3: 47 / 53). Part cooling comes out about equal to today, within the CFD's error, and is more even left to right. The heatsink gets much more air because the 4010 now blows straight into the fins through a closed funnel.

![CFD slices](img/toolhead_box_cfd.png)

Two leaks the CFD caught were fixed before this run. The blower channel was open to the air behind the blower, and its throat cut through the channel's outer wall. Before those fixes, the air speed at the nozzle was about a quarter of today's.

## Not done / risks
- Not printed or test-fitted.
- The CFD forces both fans' flow (5015 1.4 L/s, 4010 1.5 L/s); it does not model the fans' curves. The 5015 breathes air that has crossed the heatsink, a few °C above room air.
- The toolhead is 27 mm longer at the front, which adds mass ahead of the carriage and makes it more front-heavy than rev 3.
- The duct posts stand 14.5 mm either side of the nozzle, 14 mm in front of it, and end 4.5 mm above the tip.
