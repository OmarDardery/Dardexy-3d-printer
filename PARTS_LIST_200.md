# Parts list — 200 mm bed variant (diff against [PARTS_LIST.md](PARTS_LIST.md))

Everything in the 300 list stays, except the lines below. Z axis: motors and feet are unchanged; the uprights, Z rods and lead screws are shorter (Z travel ≈ 223 mm, `position_max: 214`, first contact at 223).
Numbers come from [`cad/variants.py`](cad/variants.py) / [`sim/variants.json`](sim/variants.json); the sim audit is [`sim/report_200.json`](sim/report_200.json) (`all_clear: true`).
Select the variant with `DARDEXY_VARIANT=200` (CAD scripts and sim).

## Printed parts
| Change | Part |
|---|---|
| **New** (replaces `z_bed_holder.stl` in batch 8, both on one plate) | [`stl/z_axis/z_bed_holder_200.stl`](stl/z_axis/z_bed_holder_200.stl): flat bed holder v9 for the Flux 214×214 steel carriage plate: bearings 177 mm apart under the narrow ends of the plate's outer slots, M4 carriage bolts (no bed caps) |
| **New** (replace the 300 Z holders, print 2× each) | [`z_bottom_holder_200.stl`](stl/z_axis/z_bottom_holder_200.stl), [`z_top_holder_200.stl`](stl/z_axis/z_top_holder_200.stl): 197 mm long instead of 235, rods 177 mm apart; the top holder's inner corners are rounded (R12) to clear the 214 plate's corners (two fit one plate side by side, so batches 9 and 10 print once). Batch 8 (both flat bed holders): ≈ 3h 30m / ≈ 112 g; batch 9: 6h 09m / 199 g; batch 10 (12 mm top holders): ≈ 5h 17m / ≈ 173 g (batches 8 and 10 scaled from CAD volume, not re-sliced). Print total ~54.5 h, ~1.47 kg, 14 plates |
| **New** (purchased, not printed) | 1× **Flux steel Y-axis carriage plate** for 214×214 bed (`SKU 26813`, **200 EGP**; replaces `SKU 26737`, 300 EGP). Bolts to both bed holders through the narrow ends of its 4 outer slots (Ø5.4, so 4× M4×25 + M4 fender washers + M4 washers + M4 nuts, zero drilling). Slot positions are scaled from Flux's drawing (±0.5 mm): check they are 177 mm apart. Reference model (not printed, not in the zip): `stl/z_axis/z_bed_carriage_200.stl` |
| Unchanged | all other STLs: toolhead (`stl/toolhead_hex/`), X-joints, stops, bumpers, feet, 13 enclosure parts (`python3 cad/variant_check.py` proves it) |

The thumb nut bears directly on the steel carriage plate's underside: Ø18 mm max.

## Bed
| Qty | Item |
|---|---|
| 1 | 214 × 214 mm MK2a/MK2b-style heated plate, 12/24 V (use 24 V), **4-hole 209 × 209 mm pattern, Ø3.2 holes** (check the listing: some are 3-point only) |
| 1 | Flux steel Y-axis carriage plate for 214 × 214 bed (**SKU 26813**, 200 EGP; saves 100 EGP vs 300 mm SKU 26737) |
| 4 | **M3 × 35 FHCS** countersunk bed screws + springs + M3 thumb nuts Ø ≤ 18 mm (replace M4: the bed holes are Ø3.2) |

## Frame and motion (cuts from the same HyperCube 300 V2 stock)
| Part | 300 mm | 200 mm |
|---|---|---|
| Frame outer X × Y | 460 × 440 | **360 × 340** (internal 320 × 300) |
| Top 2020, Y through the corners (2×) | 440 | **340** |
| Top 2020, X between (2×) | 420 | **320** |
| Bottom 2020, X between the uprights (2×) | 420 | **320** |
| Bottom 2020, Y between (2×) | 400 | **300** |
| Uprights (4×, full height) | 400 | **320** (kit 400s cut by 80) |
| X beam 2020 (1×) | 420 | **320** |
| MGN12 X rail (1×) | 375 | **275** |
| MGN12 Y rails (2×) | 350 | **250** (a 500 mm rail can't give 2 × 250 after the cut-off disc kerf, so keep the 3 × 500 mm rails of the 300 list: X 275 + 225 spare, 250 + 250 spare, 250 + 250 spare) |
| Belt per loop | 1.90 m | **1.50 m** (path 1.383 m + clamp ends + trim) |
| Z rods / lead screws | 375 (368–384) / ≈ 350 (348–360) | **295 (288–304) / ≈ 270 (268–280)** |

## Quantity changes in the 300 list
| Item | 300 | 200 |
|---|---|---|
| MGN12 rail 500 mm (3 in both) | cut 375 + 350 + 350 | cut 275 + 250 + 250, one per rail |
| Steel Y-axis carriage plate | Flux SKU 26737 (300 EGP) | **Flux SKU 26813 (200 EGP)** |
| Rail holes: M3×8 + M3 T-nut | 43 | **31** (M3×8 total 52 with the 4 Z rod pinch screws, M3 T-nuts 31: 5 packs of M3×8) |
| Z rod pinch screws (top holders) | 4× M3×10 | **4× M3×8** |
| GT2 belt | 3.8 m used | **3.0 m** used; 5 m still fine |
| Bed screws | 4× M4×40 FHCS | **4× M3×40 FHCS** + springs + M3 thumb nuts Ø ≤ 18 mm (counter) |
| Bed insulation mat | 1 (310 × 310) | **1 (214 × 214)** |
| Acrylic | 1220 × 2440 sheet | same sheet (the 5 panels nest in a smaller area) |
| Bowden PTFE | ≈ 450 mm | measure; 400..450 mm |
| Extruder | CR-10S dual-gear Bowden, reused | same |

## Enclosure acrylic (DXFs in [`dxf/enclosure_200/`](dxf/enclosure_200/))
Sides 396 × 490, rear 378 × 490, door 377 × 488, lid 384 × 396 (300: 496 × 570, 478 × 570, 477 × 568, 484 × 496).

## Klipper
Use [`klipper/printer_200.cfg`](klipper/printer_200.cfg) with the same `macros.cfg`: X −6.25..205, Y 0..194.5, Z −2..214, mesh 10,10 .. 175,190, bed centre 100,100.
Gantry reach from the sim: nozzle X ±105.25, Y −117.89..76.21 (210.5 × 194.1 mm), so about 200 × 194 mm of printable area; the M12 probe (`-27.0 / -1.0`) reaches X ≤ 178.0, Y ≤ 193.5 in bed coordinates.

## Z clearance
`DARDEXY_VARIANT=200 python3 cad/z_clearance.py` (bed at the nozzle): verified >= 2.5 mm (`bed holder - top holder: 6.7 mm`, `steel carriage - top holder: 6.6 mm`, `brass nut - top holder: 9.3 mm`, longest rod 2.3 mm under the toolhead). `cad/z_fit_sim.py`: no contact from Z −2 to 214, first contact at 223. Passes.
