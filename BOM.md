# Bill of materials (single list)

Generated view of [BOM.csv](BOM.csv). Source of truth for quantities: [PARTS_LIST.md](PARTS_LIST.md), [PARTS_LIST_200.md](PARTS_LIST_200.md), [BUILD_KIT.md](BUILD_KIT.md). Toolhead = hex-clamp toolhead, 4 printed parts (no E34M1 parts printed). Prices EGP, Cairo, Dec 2026. **MISSING** = not in any earlier list.

## Frame

| Item | Qty 300 | Qty 200 | Spec | Source | Store / SKU | EGP | Notes |
|---|---:|---:|---|---|---|---:|---|
| 2020 profile 500 mm | 4 | 4 | HyperCube kit: 1x X beam, 2x bottom X (cut to 420), 1x spare | reuse | HyperCube kit |  | 200 mm: beam/bottom X cut to 320; 1x spare |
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
| M5 washer 5.4x10x0.9 mm | 40 | 40 | idler shims 32 + Z carriage nuts 4 = 36 used | buy | Uge-One B4-8-M5 | ~23 | BOUGHT |
| NEMA17 + 20T GT2 pulley 5 mm bore (A/B) | 2 | 2 | CoreXY | reuse | HyperCube |  |  |

## Z axis

| Item | Qty 300 | Qty 200 | Spec | Source | Store / SKU | EGP | Notes |
|---|---:|---:|---|---|---|---:|---|
| Steel Y-axis carriage plate | 1 | 1 | 300 mm: 310x310 bed (240x240 holes); 200 mm: 214x214 bed (209x209 holes); bolts through the narrow ends of its 4 outer slots (zero drilling) | buy | Flux Electronix 26737 (200 mm: 26813) | 300 | 200 mm: 200 EGP; replaces 2x 2020 bed X beams + 4x z_bed_cap |
| 8 mm rod | 4 | 4 | 375 mm (200 mm: 295); any 368–384 (200 mm: 288–304) fits the open top-holder holes, shorter with a `z_rod_spacers` disc | reuse (else buy) | Flux Electronix 22926 (2x 1 m) | 570 if bought | HyperCube rods; measure them |
| TR8x8 lead screw (pitch 8) | 2 | 2 | ≈ 350 mm (200 mm: ≈ 270); 348–360 (200 mm: 268–280) fits | reuse (else buy) | Flux Electronix 24562 (1.5 m) | 375 if bought | 608 cone runs out through the top holder so the screw never jams |
| LM8LUU linear bearing | 4 | 4 |  | reuse (else buy) | Uge-One M11-2-LM8LUU-LONG | 400 if bought |  |
| TR8x8 brass nut, pitch 8 | 2 | 2 |  | reuse (else buy) | Flux Electronix B02D67S1 | 60 if bought | not pitch-2 nuts |
| 608ZZ bearing | 2 | 2 | lead-screw top | buy | Flux Electronix B02D60S1 | 30 |  |
| Coupler 5x8 mm | 2 | 2 | + 5-6 mm steel ball in each coupler | reuse (else buy) | Flux Electronix B03D33 | 100 if bought |  |
| NEMA17 (Z) | 2 | 2 | max 48 mm long, wired in parallel on one driver | reuse | HyperCube |  | new: Flux 22942, 500 EGP each |

## Fasteners

| Item | Qty 300 | Qty 200 | Spec | Source | Store / SKU | EGP | Notes |
|---|---:|---:|---|---|---|---:|---|
| M3x8 SHCS | 60 | 52 | rails 43 (200: 31), X-joints 8, hex toolhead 7 (carriage 4, clamp center 1, duct 2), door catches 2, drag chain end pieces 4 (optional), 200 mm: Z rod pinch 4 | buy | Flux Electronix 25340 (12/pack: 6 packs, 200 mm: 5) | 72 | 200 mm: 60 |
| M3x12 SHCS | 14 | 14 | handles 4, Z brass nuts 8 (upward into the flat bed holder's nut traps) | buy | Flux Electronix 25683 (2 packs) | 24 |  |
| M3x10 SHCS | 12 | 8 | Z motors 8 (from the top of the bottom holder; 4 mm thread engagement), Z rod pinch 4 (200 mm: M3x8, counted there) | buy | counter |  |  |
| M3x16 SHCS | 19 | 19 | hex toolhead 9 (cover/clamp corners 4, heatsink 2, 4010 2, probe clamp 1), lid corners 4, tension towers 2, Z bed-holder bearing pinch 4, drag chain mount 2 (optional) | buy | Ampere / LampaTronics counter |  | pack size unconfirmed; need 21 |
| M3x20 SHCS | 7 | 7 | stepper towers 6, 5015 1 | buy | Flux Electronix 25151 (1 pack) | 14 |  |
| M3x30 SHCS | 6 | 6 | X-joint tops 6 | buy | Flux Electronix 24966 | 18 |  |
| M3x50 SHCS | 3 | 3 | hinge pins | buy | counter |  |  |
| M3x10 button head | 72 | 72 | enclosure panels (door magnet strikes use M3x8) | buy | counter |  |  |
| M3 hex nut | 107 | 107 | enclosure 85, Z 16 (brass nuts 8, bearing pinch 4, rod pinch 4), gantry/toolhead 6, drag chain end pieces 4 (optional) | buy | Flux Electronix 24566 (15 packs) | 75 |  |
| M3 flat washer | 21 | 21 | toolhead, X-joint bottoms 8-16, optional Z motors 8 | buy | Flux Electronix 25386 (4 packs) | 12 | 21-37 depending on options |
| M3 spring T-nut | 43 | 31 | rails (+2 brush optional) | buy | Flux Electronix 27186 (50) | 250 |  |
| M3 insert 4.25 OD x 4 | 20 | 20 | X-joints 6, front towers 2, hex toolhead 12 (plate 5, clamp 2, cover 5: 4010 2, duct 2, 5015 1); buy 30 | buy | Flux Electronix 25583 | 120 |  |
| M5x8 SHCS | 48 | 48 | enclosure 42, tension plates 4, X stops 2 | buy | Flux Electronix 24164 (5 packs) | 60 |  |
| M5x10 SHCS | 33 | 33 | enclosure 28, Y bumpers 2, cable arm 1, drag chain start 2 (optional) | buy | Flux Electronix 24482 (3 packs) | 36 |  |
| M5x12 SHCS | 25 | 25 | feet 8, X-joints 4, cable arm 1, Z holders 12 | buy | Flux Electronix 24721 (3 packs) | 36 |  |
| M5x25 SHCS (200 mm: M4x25) | 4 | 4 | Z steel carriage plate to the flat bed-holder pads (4 slots; 12 mm pad) | buy | counter |  |  |
| M5 fender washer (~15 mm OD; 200 mm: M4, ~12 mm OD) | 4 | 4 | top of steel carriage plate slots under the carriage bolt heads | buy | counter |  |  |
| M5 hex nut | 4 | 4 | Z steel carriage plate 4 | buy | counter |  |  |
| M5x20 SHCS | 2 | 2 | tension towers 2 | buy | Flux Electronix 23588 (1 pack) | 16 |  |
| M5x50 SHCS | 4 | 4 | stepper towers | buy | Flux Electronix 24973 | 27 |  |
| Idler pins, option B (default): M5x60 SHCS, partially threaded | 12 | 12 | cut to 30 mm pins from the smooth shank (head and thread cut off); 10 pins + 2 spare | buy | Flux Electronix 24956 (2 packs) | 56 | options A/C below |
| M5 spring T-nut | 112 | 112 | enclosure 70, Z 20, gantry 20, drag chain start 2 (optional) (buy 140) | buy | Flux Electronix B03D71 | 700 |  |
| M5 steel washer | 2 | 2 | door catch | buy | counter |  |  |
| M4x40 FHCS + M4 thumb nut (bed screws; springs reused) | 4 | - | countersunk bed levelling through springs and steel carriage plate; thumb nut Ø22 mm max | buy | counter |  | stock HyperCube M4x40; M4x35 is too short with the bed ~25 mm over the plate |
| M3x40 FHCS + spring + thumb nut (200 mm bed) | - | 4 | countersunk bed levelling through springs and steel carriage plate; thumb nuts up to 18 mm dia | buy | counter |  |  |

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
| Hex-clamp toolhead: plate, clamp, cover, duct | 4 | 4 | stl/toolhead_hex/ | print |  |  | replaces box toolhead (stl/legacy/box_toolhead/) and rev 3; no E34M1 parts printed |
| M3x20 (5015 to cover) | 1 | 1 | upper-rear 5015 ear on the cover's right face | buy | counted in M3x20 above |  |  |
| CR-10 heatsink + coupler, bimetal heatbreak, Volcano block + 0.4 CHT nozzle, silicone sock | 1 | 1 |  | reuse | stock |  |  |
| Heater cartridge 50 W 24 V | 1 | 1 |  | reuse | stock |  |  |
| NTC 100K thermistor, metal-cased | 1 | 1 | Generic 3950 | reuse | stock |  |  |
| M12 inductive probe | 1 | 1 | must be 6-36 V NPN NO, powered from 24 V; signal into PC14 (3.3 V) through a BAT85 diode, band toward the probe ([BUILD_KIT: M12 probe wiring](BUILD_KIT.md#m12-probe-wiring)); remove jam nuts before clamping | reuse | stock |  | meter the probe's type and signal levels before wiring (NPN/PNP not yet checked on the real probe) |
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
| BAT85 Schottky diode (30 V, DO-35) | 1 | 1 | probe signal to PC14, band toward the probe ([BUILD_KIT](BUILD_KIT.md#m12-probe-wiring)); 1N4148 also works | buy | counter |  | buy 2 (1 spare) |
| Heavy wire 14 AWG (PSU to MOSFET to bed), red + black | ~2 m each | ~2 m each | bed leads carry the full bed current | buy | counter |  |  |
| Mains cord, switch/inlet, fuse, wire, ferrules, sleeving, zip ties | 1 set | 1 set |  | MISSING |  |  | not documented anywhere |
| USB cable board to host | 1 | 1 | host = NixOS homeserver | MISSING |  |  |  |

## Misc

| Item | Qty 300 | Qty 200 | Spec | Source | Store / SKU | EGP | Notes |
|---|---:|---:|---|---|---|---:|---|
| Bed insulation mat, 3 mm cork or silicone | 1 | 1 | under the heated bed (300 mm: 310 x 310; 200 mm: 214 x 214) | buy | counter |  | no SKU |
| Neodymium magnet 10x3 mm | 2 | 2 | door | buy | Ampere / Uge-One |  | enclosure optional |
| PETG-HS filament | 2 kg | 2 kg | 1.74 kg sliced (200 mm: 1.62 kg) | buy | any |  |  |
| Acrylic 3 mm clear 1220x2440 + laser cutting | 1 | 1 | 5 DXF panels in dxf/enclosure(_200) | buy | laser shop |  | enclosure optional |

## Print

| Item | Qty 300 | Qty 200 | Spec | Source | Store / SKU | EGP | Notes |
|---|---:|---:|---|---|---|---:|---|
| 14 print batches (~65.5 h, 17 plates, ~1.74 kg) | 14 | see PARTS_LIST_200 | STL lists in PARTS_LIST.md section 1 | print |  |  |  |

## Totals (EGP, priced items only)

| | 300 mm | 200 mm | Why |
|---|---:|---:|---|
| Flux | 7,440 | 7,328 | adds Flux steel Y-axis carriage plate (300: SKU 26737, 300 EGP; 200: SKU 26813, 200 EGP); drops 1 pack M5x12 (−12 EGP, 3 packs); hex toolhead 12 inserts (buy 30); M3x8 6 packs (200: 5); M3x12 2 packs; M3x20 1 pack; Z holders v6/v7, flat bed holder v9 |
| Other stores (belt 225, shims ~23, LM8LUU 400) | 648 | 648 | same |
| Grand total | 8,088 | 7,976 | 200 mm build saves 100 EGP on the steel carriage plate and 12 EGP on M3x8 |
| Not priced (200 mm only) | | | 214 MK2b 24 V bed, 4× M3x40 FHCS + springs + M3 thumb nuts (replace the reused 310 bed kit) |
| Not priced (both) | | | M3x16 (21), M3x10 SHCS (Z motors 8 + rod pinch 4), M3x10 button, M3x50, M4x40 FHCS, M5x25 (4; 200 mm: M4x25 + M4 washers/nuts), M5 fender washers (4), M5 nuts (4), M5 steel washers (2), 5-6 mm coupler balls, magnets, acrylic, filament, electronics marked MISSING |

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
