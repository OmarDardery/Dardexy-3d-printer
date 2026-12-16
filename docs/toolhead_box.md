# Box toolhead v2 (build toolhead)

omar's v2 request (2026-12-12/16): the carriage plate's front face stops just behind the belts and the belts clamp onto it; a **hex belt clamp** goes over the belts and carries the heatsink; the **cover** is a plain 3-wall box (40 wide, 50 deep, no top, no bottom, no shroud); the **duct** is Bambu-style and screws sideways onto the cover's right face. The E34M1 belt grabbers are no longer used. v1 (plate, 3-face cover with funnel, duct with posts from below; PR 49/50) is in git history. Rev 3 (`toolhead_own.py`) STLs are in `stl/legacy/rev3_toolhead/`.

![box toolhead v2](img/toolhead_box.png)

Generator `cad/toolhead_box.py` -> `stl/toolhead_box/` (`*_installed.stl` = installed frame, the others print orientation). Reach check: `cad/toolhead_box_gantry.py` (run with `DARDEXY_VARIANT=200` for the 200 build).

| Part | What it is | Vol | Prints |
|---|---|---|---|
| `box_plate` | MGN12H deck + front face (Y -20.2..-13.5, Z -7..43) just behind the belts; X-stop faces as before. 5 inserts for the clamp | 26.7 cm³ | on its side, as before |
| `box_clamp` | Hex plate (64 × 34, 8.4 thick) over the belts. Toothed channels (GT2, 2 mm pitch) for belt A (Z 2..8) and B (Z 12..18). 5 screws: left Z -1 / 10 / 21, right Z -1 / 21. 2 inserts for the heatsink | 12.8 cm³ | flat, **no supports** |
| `box_cover` | Walls X -20..20 (+ right flange to 25.5), Y -78.64..-28.64, Z -22..39. Front: 4010 hole + 2 inserts. Right: 5015 (1 insert + peg) + 2 duct inserts. Left: hex grille + M12 probe block at the bottom (X -38.5..-20, Z -19..-12). 4 rear tabs share the clamp's top and bottom screws | 15.2 cm³ | on its front face |
| `box_duct` | Plenum under the 5015 outlet (X 20..37) + two legs, in front of (Y -62..-54.2) and behind (Y -28.3..-21.5) the Volcano block, outlets facing the nozzle. 2 screws go sideways (-X) through tubes in the plenum into the right face | 6.7 cm³ | upright, 14 mm² support |

## Air path
4010 (front, blows -> +Y) -> straight into the open box -> heatsink fins -> out through the left grille, the open top and the open bottom. The 5015 on the right face breathes from inside the box (warm air past the fins) -> outlet down into the duct plenum -> both legs -> nozzle.

## Fasteners (M3)
| Joint | Screws | Into |
|---|---|---|
| Plate -> carriage | 4x M3x8 | MGN12H |
| Clamp -> plate | 4x M3x16 (corners, also through the cover tabs) + 1x M3x12 (left middle, between the belts) | plate inserts |
| Heatsink -> clamp | 2x M3x16 from the front | clamp inserts |
| 4010 -> cover | 2x M3x16, diagonal | cover inserts |
| 5015 -> cover | 1x M3x20 through the lower ear + the upper ear on a peg | cover insert |
| Duct -> cover | 2x M3x8 sideways | cover inserts (right face) |
| Probe | its own 2 M12 nuts, one either side of the block | |

**12 heat-set inserts** on the toolhead (plate 5, clamp 2, cover 5); 20 for the whole build (the parts list buys 30).

Assembly: plate on carriage -> belt ends into the clamp channels -> clamp + cover tabs onto the plate (5 screws) -> hotend + heatsink onto the clamp -> 5015 -> duct -> 4010 -> probe.

## Klipper (in `klipper/printer.cfg` and `printer_200.cfg`)
Probe at X -30.5, Y -36.0 (nozzle X 0, Y -34.64): it sits beside the nozzle, not in front.

| | 300 | 200 |
|---|---|---|
| `x_offset` / `y_offset` | -30.5 / -1.36 | -30.5 / -1.36 |
| `safe_z_home` | 180.5, 151.36 | 130.5, 101.36 |
| probe reach (bed X max / Y max) | 274.5 / 293.1 (v1: 277.0 / 274.1) | 174.5 / 193.1 (v1: 177.0 / 174.1) |
| `mesh_max` | 271, 290 | 171, 190 |

The mesh now reaches the bed's rear; it misses about 26 mm on the right (X).

## Checks
- Part vs part and part vs hardware (heatsink, real Volcano block, nozzle, 4010, 5015, probe + nuts, carriage, rail, beam, belts): **0 mm³**.
- X stops, both builds: first contact on the plate only at nozzle **X ±156.5 (300) / ±106.5 (200)**, unchanged. Nothing else touches within 1 mm of extra travel.
- Front: no contact with the front towers. Ahead of Y -64.75 the cover stops at Z -17.85, 2 mm above the front frame's top (Z -19.85).
- Rear: clear up to beam Y 186.5 (300) / 136.5 (200); the Y bumpers still set the limit.
- Envelope X -40.3..37.0, Y -88.6..16.6, Z -29.8..43.0 (v1: X -37.2..40.6, Y -85.5..16.6, Z -29.5..51.1).
- Belts: the clamp's middle screw passes between the belts with 0.5 mm to each.
- Nozzle tip 0.7 mm below the duct's lowest point.
- Print check (`cad/printcheck.py`): clamp 0; cover 42 mm² from the bed + 43 mm² on the part (probe-block step); duct 14 mm² upright.
- Sliced (OrcaSlicer 2.3.1, X1C, PETG HS, Textured PEI, 40 % infill): batch 5 (the 4 parts) **3 h 33 m, 68 g** (v1 with grabbers: 4 h 34 m, 92 g).

## CFD
OpenFOAM kOmegaSST, 1000 iterations, same fans (5015 1.4 L/s, 4010 1.5 L/s) and mesh settings as the v1 run; no heat transfer, about ±10 %.

| Metric (m/s) | v1 box | v2 (this) | Change |
|---|---|---|---|
| Bed, r 1-5 mm round the nozzle | 6.02 | 11.55 | +92 % |
| Bed, r 5-10 mm | 7.18 | 13.66 | +90 % |
| Front quadrant | 6.88 | 13.22 | +92 % |
| Back quadrant | 5.51 | 11.17 | +103 % |
| Left quadrant | 7.65 | 17.34 | +127 % |
| Right quadrant | 7.58 | 10.20 | +35 % |
| Air between the heatsink fins | 5.37 | 0.80 | -85 % |
| Heatsink 3 mm shell | 3.79 | 1.75 | -54 % |
| Heater block 2 mm shell | 3.67 | 4.41 | +20 % |

Part cooling about doubles: the legs' outlets sit low (2-5 mm above the bed) and aim straight at the tip, where v1 blew down from the horns. Left is stronger than right because the U is open on the probe side.

**Heatsink air drops by about 85 %.** With no shroud and an open top and bottom, most of the 4010's air goes round the heatsink instead of through the fins (v1 had a closed funnel). The CFD has no heat transfer, so it can't say whether that is enough to stop heat creep; with PETG and a CR-10 heatsink it is the main risk to check on the first print. A simple fix if needed: a thin printed baffle from the fan ring to the heatsink's front face (no inserts).

The CFD also caught a CAD defect before this run: the legs' inner cut ended 0.2 mm short of the plenum's, leaving a skin that sealed the plenum off from the legs. Fixed (leg cut now overlaps the plenum by 1 mm); batch 5 re-sliced, same time and weight.

![CFD slices](img/toolhead_box_cfd.png)

## Not done / risks
- Not printed or test-fitted.
- Belt-end grip in the clamp channels and the MGN12H thread depth for M3×8 need a test fit.
- The 5015 breathes air that has crossed the heatsink, a few °C above room air. The CFD forces both fans' flow; it does not model the fans' curves.
- The 5015 has one screw; the upper ear sits on a peg.
- Heatsink airflow is about 85 % lower than v1 (no funnel): watch for heat creep / clogs on the first long print.
