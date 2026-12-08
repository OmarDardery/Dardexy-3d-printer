# Parts list — 200 mm bed variant (diff against [PARTS_LIST.md](PARTS_LIST.md))

Everything in the 300 list stays, except the lines below. Z axis: motors and feet are unchanged; the uprights, Z rods and lead screws are shorter (Z travel ≈ 206 mm).
Numbers come from [`cad/variants.py`](cad/variants.py) / [`sim/variants.json`](sim/variants.json); the sim audit is [`sim/report_200.json`](sim/report_200.json) (`all_clear: true`).
Select the variant with `DARDEXY_VARIANT=200` (CAD scripts and sim).

## Printed parts
| Change | Part |
|---|---|
| **New** (replaces `z_bed_holder.stl`, print 1×) | [`stl/z_axis/z_bed_holder_200.stl`](stl/z_axis/z_bed_holder_200.stl): rods 209 mm apart instead of 240 |
| **New** (replaces `z_bed_arm.stl`, print 4×) | [`stl/z_axis/z_bed_arm_200.stl`](stl/z_axis/z_bed_arm_200.stl): the bed screw is at u = 55.5 (was 90), so the pad cantilevers outward from a neck at u 66..78 |
| Unchanged | all other STLs: toolhead, X-joints, stops, bumpers, Z parts, 13 enclosure parts (`python3 cad/variant_check.py` proves it) |

The arm leaves 10.5 mm between the bed screw and the neck: use **low-profile knobs / wing nuts up to Ø20 mm** under the pad.

Slicer plates (X1C, PETG-HS): batches 15 and 16 in `cad/slice_x1c.py` replace batches 8 and 11 for this variant. They are **not sliced yet**: run `python3 cad/slice_extras_x1c.py 15 16` on a machine with Bambu Studio.

## Bed
| Qty | Item |
|---|---|
| 1 | 214 × 214 mm MK2a/MK2b-style heated plate, 12/24 V (use 24 V), **4-hole 209 × 209 mm pattern, Ø3.2 holes** (check the listing: some are 3-point only) |
| 4 | **M3 × 40** bed screws + springs + low-profile knobs (replace M4: the bed holes are Ø3.2) |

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
| Z rods / lead screws | 426 / ≈ 372 | **346 / ≈ 292** |

## Quantity changes in the 300 list
| Item | 300 | 200 |
|---|---|---|
| MGN12 rail 500 mm (3 in both) | cut 375 + 350 + 350 | cut 275 + 250 + 250, one per rail |
| Rail holes: M3×8 + M3 T-nut | 43 | **31** (M3×8 total 61, M3 T-nuts 33: the 300 packs are plenty) |
| GT2 belt | 3.8 m used | **3.0 m** used; 5 m still fine |
| M3×40 | 4 (E34M1 core) | **8** (core 4 + bed screws 4); check the pack holds ≥ 8, else buy 2 packs |
| Bed M4 screws | 4× M4×40 reused with the bed | replaced by the 4× M3×40 above |
| Acrylic | 1220 × 2440 sheet | same sheet (the 5 panels nest in a smaller area) |
| Bowden PTFE | ≈ 450 mm | measure; 400..450 mm |
| Extruder | CR-10S dual-gear Bowden, reused | same |

## Enclosure acrylic (DXFs in [`dxf/enclosure_200/`](dxf/enclosure_200/))
Sides 396 × 490, rear 378 × 490, door 377 × 488, lid 384 × 396 (300: 496 × 570, 478 × 570, 477 × 568, 484 × 496).

## Klipper
Use [`klipper/printer_200.cfg`](klipper/printer_200.cfg) with the same `macros.cfg`: X −6.25..205, Y 0..194.5, Z unchanged, mesh 10,10 .. 174,176, bed centre 100,100.
Gantry reach from the sim: nozzle X ±105.25, Y −117.89..76.21 (210.5 × 194.1 mm), so about 200 × 194 mm of printable area; the M12 probe reaches X ≤ 176.8, Y ≤ 179.4 in bed coordinates.

## Z clearance
`DARDEXY_VARIANT=200 python3 cad/z_clearance.py` (bed at the nozzle): the arm pad clears the top screw holder by 3.5 mm and the top rod clamp by 4.5 mm (300 build: 3.0 / 4.0 mm). Passes.
