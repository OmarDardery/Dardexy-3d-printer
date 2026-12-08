# Parts list — 200 mm bed variant (diff against [PARTS_LIST.md](PARTS_LIST.md))

Everything in the 300 list stays, except the lines below. Z axis (uprights, Z rods, lead screws, motors, feet) is unchanged.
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
| Bottom 2020, X through the corners (2×) | 460 | **360** |
| Bottom 2020, Y between (2×) | 400 | **300** |
| Uprights (4×) | 400 | 400 |
| X beam 2020 (1×) | 420 | **320** |
| MGN12 X rail (1×) | 375 | **275** |
| MGN12 Y rails (2×) | 350 | **250** (a 500 mm rail can't give 2 × 250 after the cut-off disc kerf, so keep the 3 × 500 mm rails of the 300 list: X 275 + 225 spare, 250 + 250 spare, 250 + 250 spare) |
| Belt per loop | 1.90 m | **1.50 m** (path 1.383 m + grabbers + trim) |
| Z rods / lead screws | 446 / ≈ 392 | unchanged |

## Enclosure acrylic (DXFs in [`dxf/enclosure_200/`](dxf/enclosure_200/))
Sides 396 × 590, rear 378 × 590, door 377 × 588, lid 384 × 396 (300: 496 × 590, 478 × 590, 477 × 588, 484 × 496).

## Klipper
Use [`klipper/printer_200.cfg`](klipper/printer_200.cfg) with the same `macros.cfg`: X −6.25..205, Y 0..194.5, Z unchanged, mesh 10,10 .. 174,176, bed centre 100,100.
Gantry reach from the sim: nozzle X ±105.25, Y −117.89..76.21 (210.5 × 194.1 mm), so about 200 × 194 mm of printable area; the M12 probe reaches X ≤ 176.8, Y ≤ 179.4 in bed coordinates.

## Not checked
No Z-axis clearance simulation exists for the 200 arm. By hand: the pad stays 3.5 mm clear of the top screw holder (u ≤ 45) and 4.5 mm clear of the top rod clamp (u ≤ 44). Verify when assembling.
