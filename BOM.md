# Bill of materials (single list)

Generated view of [BOM.csv](BOM.csv). Source of truth for quantities: [PARTS_LIST.md](PARTS_LIST.md), [PARTS_LIST_200.md](PARTS_LIST_200.md), [BUILD_KIT.md](BUILD_KIT.md). Toolhead = own 5-part toolhead (final build). Prices EGP, Cairo, Dec 2026. **MISSING** = not in any earlier list.

## Frame

| Item | Qty 300 | Qty 200 | Spec | Source | Store / SKU | EGP | Notes |
|---|---:|---:|---|---|---|---:|---|
| 2020 profile 500 mm | 4 | 4 | HyperCube kit: 1x X beam, 2x bottom X (cut to 420), 1x Z bed X beam (324) | reuse | HyperCube kit |  | 200 mm: beam/bottom X cut to 320; both 224 mm bed X beams come from the spare 500 |
| 2020 profile 500 mm, extra | 1 | 0 | 2nd Z bed X beam (324; any 2020 of 324 mm or more) | buy | counter / Flux |  | not needed on 200 mm; drill 2x 4.5 mm per beam, 42 mm from each end (200: 7.5 mm) |
| 2020 profile 440 mm | 4 | 4 | 2x top Y (uncut), 2x top X (cut to 420) | reuse | HyperCube kit |  | 200 mm: Y 340, X 320 |
| 2020 profile 400 mm | 6 | 6 | 4x uprights, 2x bottom Y | reuse | HyperCube kit |  | 200 mm: uprights cut to 320, bottom Y 300 |
| 2020 corner joints + screws | 1 set | 1 set | kit set; top-rear corners must be tapped-end blind joints | reuse | HyperCube kit |  |  |

## Motion

| Item | Qty 300 | Qty 200 | Spec | Source | Store / SKU | EGP | Notes |
|---|---:|---:|---|---|---|---:|---|
| MGN12 rail 500 mm | 3 | 3 | cut 1x375 + 2x350 (200 mm: 275 + 2x250) | buy | Flux Electronix 26319 | 1950 |  |
| MGN12H block (long) | 3 | 3 |  | buy | Flux Electronix B02D14 | 1650 |  |
| F695ZZ flanged bearing 5x13x4 | 22 | 22 | 20 + 2 spare | buy | Al Hutaib (omar buying; Flux had none) |  | Flux SKU B02D36 was out of stock |
| GT2 idler 20T, 6 mm, 5 mm bore | 2 | 2 | confirm 20 teeth + internal bearing | buy | Flux Electronix B01D32S1 | 70 | listing says teeth: 0 |
| GT2 belt 6 mm rubber | 5 m | 5 m | 2 loops x 1.90 m (200 mm: 2 x 1.50 m); not PU/steel core | buy | 3duino.com | 225 |  |
| M5 washer 5.4x10x0.9 mm | 40 | 40 | idler shims, 32 used | buy | Uge-One B4-8-M5 | ~23 | BOUGHT |
| NEMA17 + 20T GT2 pulley 5 mm bore (A/B) | 2 | 2 | CoreXY | reuse | HyperCube |  |  |

## Z axis

| Item | Qty 300 | Qty 200 | Spec | Source | Store / SKU | EGP | Notes |
|---|---:|---:|---|---|---|---:|---|
| 8 mm rod | 4 | 4 | 370 mm (200 mm: 290), captured between the Z holders' pockets | reuse (else buy) | Flux Electronix 22926 (2x 1 m) | 570 if bought | HyperCube rods; confirm length |
| TR8x8 lead screw (pitch 8) | 2 | 2 | ≈ 351 mm (200 mm: 271) | reuse (else buy) | Flux Electronix 24562 (1.5 m) | 375 if bought |  |
| LM8LUU linear bearing | 4 | 4 |  | reuse (else buy) | Uge-One M11-2-LM8LUU-LONG | 400 if bought |  |
| TR8x8 brass nut, pitch 8 | 2 | 2 |  | reuse (else buy) | Flux Electronix B02D67S1 | 60 if bought | not pitch-2 nuts |
| 608ZZ bearing | 2 | 2 | lead-screw top | buy | Flux Electronix B02D60S1 | 30 |  |
| Coupler 5x8 mm | 2 | 2 |  | reuse (else buy) | Flux Electronix B03D33 | 100 if bought |  |
| NEMA17 (Z) | 2 | 2 | max 48 mm long, wired in parallel on one driver | reuse | HyperCube |  | new: Flux 22942, 500 EGP each |

## Fasteners

| Item | Qty 300 | Qty 200 | Spec | Source | Store / SKU | EGP | Notes |
|---|---:|---:|---|---|---|---:|---|
| M3x8 SHCS | 64 | 52 | rails 43 (200: 31), X-joints 8, own toolhead 11 (carriage 4, shroud tabs 4, probe 2, probe clamp 1), door catches 2 | buy | Flux Electronix 25340 (12/pack: 6 packs, 200 mm: 5) | 72 | 200 mm: 60 |
| M3x12 SHCS | 4 | 4 | handles 4 | buy | Flux Electronix 25683 (1 pack) | 12 |  |
| M3x10 SHCS | 8 | 8 | Z motors 8 (from the top of the bottom holder) | buy | counter |  |  |
| M3x16 SHCS | 12 | 12 | 4010 4, lid corners 4, heatsink 2, tension towers 2 | buy | Ampere / LampaTronics counter |  | pack size unconfirmed; need 12 |
| M3x20 SHCS | 15 | 15 | Z brass nuts 8, stepper towers 6, 5015 1 | buy | Flux Electronix 25151 (2 packs) | 28 |  |
| M3x30 SHCS | 8 | 8 | X-joint tops 6, own duct to plate 2 (doc: 22 mm through duct + 4.6 mm insert) | buy | Flux Electronix 24966 | 18 |  |
| M3x40 SHCS | 0 | 4 | own toolhead needs none; 200 mm bed screws only | buy | Flux Electronix 25236 | 25 | 300 mm: skip. 200 mm: 1 pack, check >=4 |
| M3x50 SHCS | 3 | 3 | hinge pins | buy | counter |  |  |
| M3x10 button head | 72 | 72 | enclosure panels (door magnet strikes use M3x8) | buy | counter |  |  |
| M3 hex nut | 99 | 99 | enclosure 85, Z 8 (brass nuts), gantry/toolhead 6 | buy | Flux Electronix 24566 (15 packs) | 75 |  |
| M3 flat washer | 21 | 21 | toolhead, X-joint bottoms 8-16, optional Z motors 8 | buy | Flux Electronix 25386 (4 packs) | 12 | 21-37 depending on options |
| M3 spring T-nut | 43 | 31 | rails | buy | Flux Electronix 27186 (50) | 250 |  |
| M3 insert 4.25 OD x 4 | 22 | 22 | X-joints 6, front towers 2, own toolhead 14 (plate 8: heatsink 2, shroud tabs 4, duct 2; shroud 6: 4010 4, probe 2); buy 30 | buy | Flux Electronix 25583 | 120 |  |
| M5x8 SHCS | 48 | 48 | enclosure 42, tension plates 4, X stops 2 | buy | Flux Electronix 24164 (5 packs) | 60 |  |
| M5x10 SHCS | 31 | 31 | enclosure 28, Y bumpers 2, cable arm 1 | buy | Flux Electronix 24482 (3 packs) | 36 |  |
| M5x12 SHCS | 37 | 37 | feet 8, X-joints 4, cable arm 1, Z holders 12, Z bed beam cradles 8, bed-holder pinch 4 | buy | Flux Electronix 24721 (4 packs) | 48 |  |
| M5 hex nut | 4 | 4 | Z bed-holder bearing pinch, 1 per tower | buy | counter |  |  |
| M5x20 SHCS | 2 | 2 | tension towers 2 | buy | Flux Electronix 23588 (1 pack) | 16 |  |
| M5x50 SHCS | 4 | 4 | stepper towers | buy | Flux Electronix 24973 | 27 |  |
| Idler pins, option B (default): M5x60 SHCS, partially threaded | 12 | 12 | cut to 30 mm pins from the smooth shank; 10 pins + 2 spare | buy | Flux Electronix 24956 (2 packs) | 56 | options A/C below |
| M5 spring T-nut | 118 | 118 | enclosure 70, Z 28, gantry 20 (buy 140) | buy | Flux Electronix B03D71 | 700 |  |
| M5 steel washer | 2 | 2 | door catch | buy | counter |  |  |
| M4x40 SHCS + M4 thumb nut (bed screws; springs reused) | 4 | - | bed levelling through the caps and X beams; thumb nut Ø30 mm max | buy | counter |  |  |
| M3x40 + spring + thumb nut (200 mm bed) | - | 4 | thumb nuts up to 18 mm dia | buy | counter |  |  |

### Idler pins: pick one option

The gantry has **10 idler pins**, each 5 mm x 30 mm: front towers 2, stepper mounts 4 (single + double stack), X-joints 4 (F695 + 20T idler). Buy 12 (2 spare).

**How the printed parts hold a pin (all options):** the pin drops into its bore from the top and sits on a ledge at the bottom, where the hole narrows. There is no nut and nothing to tighten; the bearing stack floats in its pocket. The 4 stepper-mount pins are capped by the motor, which sits on top of them, so they **must not be longer than 30.3 mm**. The 6 front-tower and X-joint pins end about 2 mm below an open top face and are held by the snug bore and the belt load; if one slides out freely, put a drop of CA glue or medium threadlocker at its top.

| Option | What to buy | Fit | Cost | Notes |
|---|---|---|---|---|
| **A** | 12x 5 x 30 mm dowel pin (ISO 8734 / DIN 6325, hardened) | exact: ground 5 mm, what the Mercury One.1 kit uses | not priced (bearing / tool shop) | no cutting; check the length is 30 mm, not 30.5 |
| **B (default)** | 2 packs M5x60 SHCS, partially threaded (Flux 24956) | good: bearings ride on the smooth shank | 56 (in totals) | needs >= 30 mm smooth shank; omar's bolts are smooth for 30 mm under the head. Cut steps below |
| **C** | M5 fully threaded, 30 mm, headless: 30 mm pieces of M5 threaded rod (or M5x30 set screws) | slight play: the bearings sit on the threads (about 4.2-4.9 mm), so they rock a little and wear faster | cheapest, not priced | an M5x30 **bolt** does not fit: its head has no recess and would sit under the motor; cut the rod to 30 mm (lock 2 nuts past the mark, cut, back the nuts off to clean the thread) |

**Cutting option B (M5x60 to 30 mm pins):**
1. Mark 30 mm on the smooth shank, starting just below the rounded neck under the head.
2. Clamp the shank in a vise between soft jaws (wood or aluminium). If the mark lands on the first threads, spin two nuts on past the mark and lock them against each other first.
3. Cut the head off at the neck, then cut at the mark, with a hacksaw or a Dremel cut-off wheel (dip it in water between passes, it gets hot).
4. File both ends square and chamfer them about 0.5 mm so the bearings and shims slide on; back off the nuts if you fitted them, which cleans the cut thread.
5. Check each pin: 29.7-30.3 mm long, and an F695 slides on without catching.

## Toolhead

| Item | Qty 300 | Qty 200 | Spec | Source | Store / SKU | EGP | Notes |
|---|---:|---:|---|---|---|---:|---|
| Own 4-part toolhead: plate, shroud, probe mount, duct | 4 | 4 | stl/toolhead_own/ (draft, not yet printed) | print |  |  | Rev 3; not yet printed or test-fitted |
| E34M1 belt grabber (print) | 2 | 2 | stl/toolhead/e34m1/print/e34m1_belt_grabber.stl, CC BY-NC-SA 4.0 | print |  |  | held by plate notches, no screws |
| M3x20 + washer (5015 to duct) | 1 | 1 | 5015 mounts on the stock Rear Inlet part of the duct | buy | counted in M3x20 above |  |  |
| CR-10 heatsink + coupler, bimetal heatbreak, Volcano block + 0.4 CHT nozzle, silicone sock | 1 | 1 |  | reuse | stock |  |  |
| Heater cartridge 50 W 24 V | 1 | 1 |  | reuse | stock |  |  |
| NTC 100K thermistor, metal-cased | 1 | 1 | Generic 3950 | reuse | stock |  |  |
| M12 inductive probe | 1 | 1 | must be 6-36 V NPN NO, powered from 24 V; PC14 is 3.3 V logic, so use a divider or the probe port supply: check before powering | reuse | stock |  | UNVERIFIED wiring |
| 4010 fan (heatsink) | 1 | 1 | must be 24 V (board fan outputs are 24 V) | reuse | stock |  |  |
| 5015 blower | 1 | 1 | must be 24 V (board fan outputs are 24 V) | reuse | stock |  |  |
| CR-10S dual-gear Bowden extruder + NEMA17 | 1 | 1 | outside enclosure, rear; no printed mount in repo | reuse | stock |  | needs a bracket |
| PTFE tube 4 mm OD / 2 mm ID | ~450 mm | 400-450 mm | + extruder PC4 fitting | reuse | stock |  |  |

## Electronics

| Item | Qty 300 | Qty 200 | Spec | Source | Store / SKU | EGP | Notes |
|---|---:|---:|---|---|---|---:|---|
| Mainboard BTT SKR Mini E3 V3 | 1 | 1 | 24 V, TMC2209 UART, DIAG X/Y | reuse (confirm) | stock |  |  |
| PSU 24 V | 1 | 1 | 300 mm: Mean Well LRS-600-24 (25 A, 600 W); 200 mm: LRS-350-24 (14.6 A, 350 W). See sizing below | buy | Ampere: LRS-350-24 1,750 EGP in stock; ask Ampere/Flux for LRS-600-24 (price not found) | 1750 (200 mm only) | external, not in enclosure; totals exclude the 300 mm PSU |
| Heated bed 310x310 24 V (200 mm: 214 MK2b 24 V) | 1 | 1 | 300: 240x240 M4 holes; 200: 209x209 M3 holes | reuse / buy | stock |  |  |
| External bed MOSFET module 25 A | 1 | 1 | 12-50 V, 70x45x29 mm; board bed output (PC9) drives its input, PSU feeds the bed through it | buy | Flux Electronix B04D09 | 200 | in stock 9 Dec 2026; confirm bed current < 25 A |
| Heavy wire 14 AWG (PSU to MOSFET to bed), red + black | ~2 m each | ~2 m each | bed leads carry the full bed current | buy | counter |  |  |
| Mains cord, switch/inlet, fuse, wire, ferrules, sleeving, zip ties | 1 set | 1 set |  | MISSING |  |  | not documented anywhere |
| USB cable board to host | 1 | 1 | host = NixOS homeserver | MISSING |  |  |  |

## Misc

| Item | Qty 300 | Qty 200 | Spec | Source | Store / SKU | EGP | Notes |
|---|---:|---:|---|---|---|---:|---|
| Bed insulation mat, 3 mm cork or silicone, 310 x 310 | 1 | 0 | under the heated bed (200 mm: 214 x 214) | buy | counter |  | no SKU |
| Neodymium magnet 10x3 mm | 2 | 2 | door | buy | Ampere / Uge-One |  | enclosure optional |
| PETG-HS filament | 2 kg | 2 kg | 1.77 kg used (200 mm: 1.71 kg) | buy | any |  |  |
| Acrylic 3 mm clear 1220x2440 + laser cutting | 1 | 1 | 5 DXF panels in dxf/enclosure(_200) | buy | laser shop |  | enclosure optional |

## Print

| Item | Qty 300 | Qty 200 | Spec | Source | Store / SKU | EGP | Notes |
|---|---:|---:|---|---|---|---:|---|
| 14 print batches (17 plates, 73.5 h, 1.77 kg; sliced) | 14 | see PARTS_LIST_200 | STL lists in PARTS_LIST.md section 1 | print |  |  |  |

## Totals (EGP, priced items only)

| | 300 mm | 200 mm | Why |
|---|---:|---:|---|
| Flux | 7,154 | 7,167 | versus the old E34M1 list (7,107): MOSFET +200, own toolhead needs 14 inserts instead of 25 (buy 30: -40), M3x8 6 packs (200 mm: 5), no M3x40 on 300 mm (-25); Z holders v6 (-64: no rod pinch screws, M5x12 instead of M5x10); everything else identical (same 3 rails, 5 m belt, 2 m rod, 1.5 m screw) |
| Other stores (belt 225, shims ~23, LM8LUU 400) | 648 | 648 | same |
| Grand total | 7,802 | 7,815 | the 200 mm build is nearly the same price because the same stock is cut shorter |
| Not priced (200 mm only) | | | 214 MK2b 24 V bed, 4 springs + M3 thumb nuts (replace the reused 310 bed kit) |
| Not priced (both) | | | M3x16, M3x10 SHCS (Z motors), M3x10 button, M3x50, M5 nuts, M5 steel washers, magnets, acrylic, filament, electronics marked MISSING |

## Bed MOSFET wiring and Klipper

- Wire PSU 24 V (+/-) to the module's power input, and the module's output to the bed; connect the module's signal input to the SKR Mini E3 V3 bed output (heater_pin PC9). The board then only carries the signal.
- Klipper `[heater_bed]` is unchanged (`heater_pin: PC9`, watermark control). Check the module's input polarity and the board's bed output type before powering; set the bed's wattage against the 25 A limit.
- Fuse the PSU feed; keep the bed leads short and fully crimped or ferruled.

## PSU sizing (24 V)

Listings do not give a firm wattage for either bed, so these are assumptions:

- **300 mm, 310 x 310 mm 24 V aluminium bed:** assume up to 400 W (a [300 x 300 silicone heater is 350 W at 24 V](https://grobotronics.com/silicone-heatbed-300x300mm-24v-350w-black.html?sl=en); larger plates run higher). 400 W is 16.7 A. Add hotend 50 W (2.1 A), four steppers plus extruder about 60 W, fans and board about 15 W: about 22 A peak. **Mean Well LRS-600-24 (25 A)** leaves headroom, and the 25 A bed MOSFET is not the limit. The LRS-350-24 would be overloaded.
- **200 mm, 214 x 214 mm MK2b on 24 V:** [store listings](https://leeselectronic.com/en/product/15684-3d-printer-mk2b-heated-bed-12-24v-215x215mm.html) give no wattage; assume 200-250 W (about 10 A). With the rest about 5 A: **[LRS-350-24 (14.6 A)](https://ampere-electronics.com/?p=63608)**, 1,750 EGP at Ampere, in stock.
- Measure the real bed resistance (P = 24^2 / R) before buying: if the 300 mm bed is above 500 W, the MOSFET (25 A) and PSU both need to go up.
- Fan outputs on the SKR Mini E3 V3 are 24 V, so the 4010, 5015 and board fan must be 24 V parts.
