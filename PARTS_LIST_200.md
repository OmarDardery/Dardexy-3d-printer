# Parts list — 200 mm bed variant (diff against [PARTS_LIST.md](PARTS_LIST.md))

Everything in the 300 list stays, except the lines below. Z axis: motors and feet are unchanged; the uprights, Z rods and lead screws are shorter (Z travel ≈ 221 mm, `position_max: 218`).
Numbers come from [`cad/variants.py`](cad/variants.py) / [`sim/variants.json`](sim/variants.json); the sim audit is [`sim/report_200.json`](sim/report_200.json) (`all_clear: true`).
Select the variant with `DARDEXY_VARIANT=200` (CAD scripts and sim).

## Printed parts
| Change | Part |
|---|---|
| **New** (replaces `z_bed_holder.stl` in batch 8, print 2×) | [`stl/z_axis/z_bed_holder_200.stl`](stl/z_axis/z_bed_holder_200.stl): rods 209 mm apart instead of 240 |
| **New** (replace the 300 Z holders, print 2× each) | [`z_bottom_holder_200.stl`](stl/z_axis/z_bottom_holder_200.stl), [`z_top_holder_200.stl`](stl/z_axis/z_top_holder_200.stl): 235 mm long instead of 266 (two fit one plate side by side, so batches 9 and 10 print once: bottom pair 8h 48m / 225 g, top pair 10h 56m / 278 g; batch 8 with the 200 bed holder 4h 38m / 97 g ×2). Print total 70.7 h, 1.71 kg, 15 plates; sliced plates in the project's `final_plates/200/` |
| **New** (not printed) | 2× 2020 X beam, **224 mm** (was 324), both from the spare 500; drill 2× Ø4.5 vertically on the centre line **7.5 mm from each end** (209 mm apart). Reference model (not printed, not in the zip): `stl/z_axis/z_bed_rail_200.stl` |
| Unchanged | all other STLs: toolhead, X-joints, stops, bumpers, bed caps, feet, 13 enclosure parts (`python3 cad/variant_check.py` proves it) |

The thumb nut bears on the beam's underside: Ø18 mm max.

## Bed
| Qty | Item |
|---|---|
| 1 | 214 × 214 mm MK2a/MK2b-style heated plate, 12/24 V (use 24 V), **4-hole 209 × 209 mm pattern, Ø3.2 holes** (check the listing: some are 3-point only) |
| 4 | **M3 × 40** bed screws + springs + M3 thumb nuts Ø ≤ 18 mm (replace M4: the bed holes are Ø3.2) |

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
| Belt per loop | 1.90 m | **1.50 m** (path 1.383 m + grabbers + trim) |
| Z rods / lead screws | 370 / ≈ 351 | **290 / ≈ 271** |

## Quantity changes in the 300 list
| Item | 300 | 200 |
|---|---|---|
| MGN12 rail 500 mm (3 in both) | cut 375 + 350 + 350 | cut 275 + 250 + 250, one per rail |
| Rail holes: M3×8 + M3 T-nut | 43 | **31** (M3×8 total 56, M3 T-nuts 33: the 300 packs are plenty) |
| GT2 belt | 3.8 m used | **3.0 m** used; 5 m still fine |
| M3×40 | 0 | **4** bed screws (Flux 25236, 1 pack) |
| Bed screws | 4× M4×40 | replaced by the 4× M3×40 above |
| Acrylic | 1220 × 2440 sheet | same sheet (the 5 panels nest in a smaller area) |
| Bowden PTFE | ≈ 450 mm | measure; 400..450 mm |
| Extruder | CR-10S dual-gear Bowden, reused | same |

## Enclosure acrylic (DXFs in [`dxf/enclosure_200/`](dxf/enclosure_200/))
Sides 396 × 490, rear 378 × 490, door 377 × 488, lid 384 × 396 (300: 496 × 570, 478 × 570, 477 × 568, 484 × 496).

## Klipper
Use [`klipper/printer_200.cfg`](klipper/printer_200.cfg) with the same `macros.cfg`: X −6.25..205, Y 0..194.5, Z 0..218, mesh 10,10 .. 174,176, bed centre 100,100.
Gantry reach from the sim: nozzle X ±105.25, Y −117.89..76.21 (210.5 × 194.1 mm), so about 200 × 194 mm of printable area; the M12 probe reaches X ≤ 178.8, Y ≤ 181.7 in bed coordinates.

## Z clearance
`DARDEXY_VARIANT=200 python3 cad/z_clearance.py` (bed at the nozzle): the bed holder clears the top holder by 4.2 mm and the X beams by 4.0 mm (300 build: 3.5 / 4.0). `cad/z_fit_sim.py`: no contact from Z 0 to 218, first contact at 221. Passes.
