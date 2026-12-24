# Changelog — toolhead and build

Current state: [README](README.md). Verification numbers for the current revision: [`docs/toolhead_hex.md`](docs/toolhead_hex.md), [`sim/z_fit.json`](sim/z_fit.json), [`sim/z_fit_200.json`](sim/z_fit_200.json).

## Build site redesigned (2026-12-23)
- **omar's ask:** "Redesign the website."
- **Home:** the real CAD machine on navy, what you reuse / buy / print, a build sequence that adds each stage to the picture as you scroll, front and top views to scale (drawn from the variant numbers), a list of what is proven on the printer and what is only checked in CAD, and the downloads.
- **Guide:** one phase at a time with its own picture, one action per line, large tick boxes, finished steps fold away, previous / next bar at the bottom on phones, "Keep screen on", links to the matching animated step. Old links (`#z-3`) and saved ticks still work.
- **Parts (`/bom/`):** a picture of every printed part, printed parts grouped by plate, optional grouping by store. Fixed on the 200 mm size: bed holders and feet pointed at plates 15 and 16, which do not exist, and the 214 mm bed was listed as reused.
- **3D model and manual:** larger view, keyboard control, brand colours; the manual now links back to the site and its controls no longer cover the text on phones.
- **Pictures:** `viewer/web/render/` draws them from `assembly.json` (`npm run pictures`). The three.js scene moved from `viewer.js` to `model.js` so the 3D page and the pictures share it.
- **Fixed links:** the README's exploded views pointed at the old root page.
## Drag chain: L start for the Open Drag Chain (2026-12-24)
- **omar's ask:** "Nah cancel, we use the toolhead i created first. Redesign the start of the chain to be an l shape that works for routing cables thru the back of a dardexy", with the Open Drag Chain (Printables 220142, a123qwertz567, CC BY-NC-SA 4.0). Toolhead read as the repo's hex toolhead.
- **Chain:** the repo's own link is gone. Use the downloaded 22.5 links (28) and both end pieces, unchanged and not copied into the repo. Measured from its STLs: pitch 15.85 mm, one-way bend 0–44° per joint, floor holes Ø4 10 mm apart.
- **`cad/drag_chain.scad`:** L start (38 × 40 × 154 mm) on the rear face of the rear top X 2020 at X 40, 2× `M5×10` + T-nuts; the female end piece hangs under its arm and the cables leave through the leg into a chute down the back. Toolhead mount (69 × 62 × 12 mm) on the `hex_plate` deck: side arm beside the hotend for the male end piece. Both end pieces: 2× `M3×8` + nuts.
- **Screw fix:** the old end holder's `M3×12` was too short (14 mm of plastic under the head, so no thread in the carriage). The mount's head seat is at Z 46 with `M3×16`: 13 mm of plastic, 3 mm of thread.
- **Layout:** bottom run from the toolhead toward the front at Z 47–60, loop up in front, top run back at Z 96–110; everything inside the enclosure (the old loop behind the frame would hit the rear panel).
- **Checks ([docs/drag_chain.md](docs/drag_chain.md)):** 28-link chain in 6 positions clear of itself, the toolhead, the X beam, the rear 2020 and the enclosure's centre standoff; both parts 0 mm³ against everything; overhang scan clean. Not sliced, printed or test-fitted; the chain twists at X ±155.
- **Docs:** PARTS_LIST batch 7b and toolhead hardware, BUILD_KIT, BOM (`M3×12` 12, `M3×16` 21, `M3×8` 64, M3 nuts 111), README, dist zip.

## Drag chain, 3 small parts (2026-12-20)
- **omar's ask:** a drag chain "thru the back, where the motors are", with an end on the toolhead's top holder ("the two screws facing the back should be used to hold the end over the top of the toolhead holder"). After the first version (a long L start): "i want 3 small stls, start, end, and the chain which will be printed as much as it takes to get the length of the wires". Optional; it replaces the split-loom arm (batch 7b).
- **`cad/drag_chain.scad` (OpenSCAD):** end (32 × 36 × 26 mm) on the `hex_plate` deck under the two rear carriage screws (`M3×12`, same 3.0 mm thread as the `M3×8`), top run at Z 50–64 leaving toward the back; snap-pin link (15 × 10 mm inside, 22 mm pitch, one-way bend up to about 65° per joint, stop about 1° short of straight the other way), print 18 or more; start bracket (52 × 24 × 40 mm) on top of the rear top X 2020 at the centre (`2× M5×10` + T-nuts), bottom run at Z 6–20. The loop hangs behind the printer. All three print without supports; the end's screw holes start with a 0.3 mm sacrificial layer (the first version had a ring printed in the air there).
- **Checks ([docs/drag_chain.md](docs/drag_chain.md)):** joints clear from 0 to 64°; end 0 mm³ against the hex toolhead parts; an 18-link chain in 4 positions clear of itself, the toolhead, the X beam and the rear 2020; overhang scan of the print files. Not sliced in OrcaSlicer, printed or test-fitted. Not solved: the chain only follows Y, so it has to bend sideways at X ±155; the loop sticks out up to 170 mm behind the rear 2020.
- **Docs:** PARTS_LIST batch 7b and toolhead hardware, BUILD_KIT cable path, BOM (`M3×12` 14, `M5×10` 33, M5 T-nuts 112; packs and prices unchanged), dist zip.

## Flat bed holder v9, open top holder v7, rod spacers (2026-12-19)
- **omar's asks:** "Make the top holder's rod holes open, not capped, so that it's forgiving for inaccurate rod lengths and easier to get the rods installed. Make spacers and helper tools as well." Helper tools became measurements ("just some measurements to guide the user on where to put the stuff"). Then: "make [the bed holder] just flat, all on the same level … The LM8LUU holder shouldn't encapsulate it fully, it should just hold its upper part. So the holder all in all is the same thickness all around." The springs lift the bed "about an inch" over the carriage plate, and the top holder stays where it is.
- **`z_top_holder` v7 (`cad/z_axis.py`):** rod holes go straight through (0.8 mm lead-in chamfers both ends), so rods drop in from above after both holders are bolted. Any rod from **368 to 384 mm** fits (200 build **288–304**): its top ends between 8 mm inside and 8 mm above the holder. One M3 pinch screw per rod from the holder's end (`M3×10`, 200 build `M3×8`) into an M3 nut dropped into a slot from the top. Thickness **18 → 12 mm**: the 608 pocket's 45° cone now runs out through the top. Without that, the flat bed holder would stop the bed 4 mm short of the nozzle with a 25 mm spring gap.
- **`z_bed_holder` v9 (both builds):** one flat **12 mm** plate, the same thickness everywhere, top face against the steel plate's underside. Each LM8LUU is pushed up from below against a 1.5 mm lip and held over its top 10.5 mm only; the rest hangs 34.5 mm under the plate. `M3×16` + nut pinch ear per bearing (was `M5×12` + nut). Brass nut under the plate with 4× `M3×12` into 6 mm nut traps. Arms follow the v8 path around the thumb nuts to pads under the carriage bolts (`±1.5 mm` slot). Prints flat, no supports, both on one plate. `75.8 cm³` (was `114.8`); 200 build `56.2 cm³` (was `87.4`).
- **`z_rod_spacers` (new):** 1, 2 and 3 mm Ø7.6 discs (4 of each, rim notches = thickness) for the bottom pockets under a rod cut short, down to 365 mm (200: 285). Batch 6.
- **Measurements instead of jigs ([BUILD_KIT § Where each Z part goes](BUILD_KIT.md#where-each-z-part-goes-measure-no-jigs)):** adds rod/screw plumb (30 mm from the side face at top and bottom), carriage-bolt and bed-screw positions, rod-top and screw-top windows above the top holder, LM8LUU hang, bed-over-plate height (≥ 20.9 mm, design 25) and a side-to-side level check.
- **Geometry and hardware:** `BED_ABOVE_ARM` `13 → 25` mm (springs, measure yours). Bed screws `M4×35 → M4×40` FHCS (200: `M3×40`). Carriage bolts `M5×20 → M5×25` (200: `M4×25`): the pad is now 12 mm. Nominal cuts: rods `370 → 375` (200: `290 → 295`), lead screws `≈ 344 → 350` (348–360; 200: `≈ 270`, 268–280). Hardware: `+4 M3×16`, `+4 M3×10` (200: `M3×8`), `+8 M3` nuts, `−4 M5×12`, `−4 M5` nuts.
- **Checks:** `z_clearance.py` PASS on both builds. 300: bed holder–top holder `6.2 mm`, steel plate `34.5`, brass nut `8.9`. 200: `6.7 / 6.6 / 9.3`. New check: the longest allowed rod stays **2.3 mm** under the toolhead's lowest point over the rods at the X stops. `z_fit_sim.py` PASS with the hanging LM8LUUs added: no contact `−2..294` / `−2..214`, first contact **304** / **223** (was 299 / 219). `variant_check.py` OK.
- **Print estimates (not re-sliced):** B6 `≈ 1h 09m / 21 g`, B8 both holders `≈ 4h 40m / 150 g` (200: `≈ 3h 30m / 112 g`), B10 `≈ 3h 15m / 101 g ×2` (200: `≈ 5h 17m / 173 g`). Total `≈ 58.2 h, 1.57 kg, 16 plates` (200: `≈ 54.5 h, 1.47 kg, 14 plates`). Not printed or test-fitted.

## OrcaSlicer bundle and test project (2026-12-16)
- **omar's ask:** "Make the orca profile a 3mf which imports the printer, process, and filament profiles as a bundle."
- **`orca/bundle/`:** `Dardexy 300.orca_printer` and `Dardexy 200.orca_printer` (File > Import > Import Configs: one printer, all four processes, both filaments), and `Dardexy 300 test cube.3mf` / `Dardexy 200 test cube.3mf` (20 mm cube on `0.20mm Standard` + `Patron PETG HS`, High Temp Plate). Import the bundle, then open the project; it selects the imported presets by name. Current Orca drops embedded presets that inherit from nothing, so the 3mf alone shows the settings as project presets you can save.
- **`orca/build_bundle.py`** builds all four from the JSONs (standard-library Python; the 3mf is exported by the OrcaSlicer CLI so it holds Orca's own full settings) and with `--check` slices every printer × process × filament and both projects. `orca/shell.nix` gives Python and OrcaSlicer.
- **Fixes found by slicing with OrcaSlicer 2.5.3:** `gcode_label_objects` was `"firmware"`, which Orca does not accept and replaced with off; now `"1"` in every process, so object labels really are on. Both printers now set `default_bed_type` High Temp Plate; Orca was defaulting to Cool Plate and sending bed 70 °C (PETG) and 40 °C (PLA) instead of 80 / 60 °C.
- **Checks:** `build_bundle.py --check` passes: 16 combinations plus 2 projects slice with no warnings, right nozzle temperature and PA, object labels present, no arcs; projects send `BED_TEMP=80`. Rebuilding gives byte-identical files. Not tried in the Orca GUI.

## Klipper and OrcaSlicer tuned for 250 mm/s and 7000 mm/s² (2026-12-16)
- **omar's ask:** best, repeatable quality at 250 mm/s and 7000 mm/s², as fast as possible without losing quality, ready for 17 Dec.
- **`klipper/printer.cfg` follows the running printer:** live X/Y pins, X and Y home at their + stops (`310` / `290`), probe `−40 / 0` on the current carrier (`REV20.6` notes keep the hex-toolhead values), `max_velocity 250`, `max_accel 7000`, `minimum_cruise_ratio 0.5`, `square_corner_velocity 5`. X/Y drivers: 32 microsteps, `interpolate: False`, spreadCycle, `run_current 0.98`, `homing_speed 20`. Bed mesh 7 × 7 over `15,15 – 265,280`; screws-tilt points moved for the −40 probe; `max_extrude_only_distance 120`. `printer_200.cfg` gets the same motion and driver settings.
- **`klipper/macros.cfg`:** homing back-off now moves toward the bed centre for either homing end (the fixed +5/−5 caused "Move out of range" at +X). `SET_VELOCITY_LIMIT` drops `ACCEL_TO_DECEL` (removed from Klipper 2025-08-11) and, during `RINGING_TEST`, the slicer's accel, cruise ratio and corner speed. New `SET_PRESSURE_ADVANCE` wrapper keeps PA at 0 during the ringing test. New `TEST_SPEED`, `PID_HOTEND`, `PID_BED`.
- **`klipper/adxl_pico.cfg`:** ADXL345 on a Pi Pico over USB for `SHAPER_CALIBRATE` (include it when the sensor is fitted).
- **OrcaSlicer:** machines at 250 mm/s and 7000 mm/s², machine limits no longer emitted, accel-to-decel and jerk off. New `Dardexy PLA` filament; PETG HS sends its own PA (0.65). Processes `0.16mm Fine`, `0.20mm Standard`, `0.28mm Draft`, `Ringing Tower`; speeds up to 250 mm/s, capped by each filament's max volumetric speed; outer walls 2500–4000 mm/s² until input shaper is tuned.
- **Patron PETG HS profile (omar: "i use petg hs from patron"):** `Dardexy PETG HS` renamed `Dardexy Patron PETG HS` and made the default filament. Published range 220–260 °C / bed 75–90 °C, density 1.26, dry 60 °C 8 h (Makers Electronics product page; no Patron datasheet found). Max flow 16 mm³/s, 245 °C, flow 0.96 and fan stay guesses until calibration; PA 0.65 is measured.
- **Further quality settings (omar: "optimize all settings"):** exclude-object labels on (the adaptive mesh in `START_PRINT` was falling back to a full mesh without them), arc fitting off, one top wall, avoid crossing walls, wipe on loops and 1.5 mm wipe, elephant-foot 0.15 mm, curled-perimeter and overhang slowdown.
- **[docs/CALIBRATION.md](docs/CALIBRATION.md):** ordered checklist (mechanical, homing, skipped steps, PID, rotation distance, probe, mesh, first layer, input shaper, temperature, flow, PA, flow ratio, retraction, size) with where each result goes, what was not checked, and improvement ideas.
- **Checks:** `klipper/test/run_klippy_check.sh` OK on both configs, with the smoke test extended to the new macros and an `ACCEL_TO_DECEL` command; every Orca JSON parses and every key exists in OrcaSlicer's source. Not tried on the printer.

## Bed holder v8 for the Flux 214 plate, 200 build (2026-12-13)
- **Same design on the 214 plate (omar: "do the 200 build"):** measured the Flux 214 Y-axis carriage plate (SKU `26813`) from Flux's drawing: `208 × 208` corner holes are dimensioned; the rest is scaled (±0.5 mm) and the thickness is assumed `3.0 mm`. Its carriage bolts go through the narrow ends (`Ø5.4`, so M4) of its 4 outer teardrop slots at `(±88.5, ±88.5)`; those are closer in than the bed's 209 × 209 screws, so the bearings follow them.
- **`z_bed_holder` v8 on the 200 build (`cad/z_axis.py`):** one `bed_holder()` now serves both builds (`BIG = BED_HOLE > 220`, `CAR_BOLT = 104.7 / 88.5`); v7 removed. 200: rods `177 mm` apart (were `209`), `14 mm` pads with a `±1.5 mm` M4 slot, `87.4 cm³` (support area `2,983 mm²`). Thumb nuts `Ø18` max on the 200 build.
- **Top and bottom holders (200):** `197 mm` long (were `235`); the top holder's inner corners are rounded `R12` to clear the 214 plate's corners (`5.4 mm` gap). Placement from the front inner face: holder front edge **`33.7 mm`**, rods `43.7 / 79.3 mm`. `z_bed_carriage_200.stl` is now the measured 214 plate.
- **Carriage bolts `M5×20` on the 300 build (were `M5×16`):** the plate + pad + washers + nut stack is `16.7 mm`, so an M5×16 did not fully engage the nut. 200 build: `M4×20` + M4 fender washers, washers and nuts. BOM, guide and manual updated.
- **`sim/variants.json`:** `z_rod_half_spacing_mm` now follows the plate bolts (`104.7 / 88.5`, new `car_bolt_mm` key) instead of half the bed hole spacing.
- **Checks:** `z_fit_sim.py` PASS on both builds (200: no contact `-2..214`, first contact `219`, bed hardware `6.6 mm` from the holder), `z_clearance.py` PASS (200: bed holder `4.2 mm`, steel plate `5.4 mm`, brass nut `7.5 mm`), `variant_check.py` OK, viewer, site and manual build. 300 printed STLs unchanged.
- **Batches 8–10 re-sliced (200):** B8 `3h 46m / 97 g` ×2, B9 `6h 09m / 199 g`, B10 `7h 29m / 246 g`. Total ≈ **60.5 h, 1.62 kg**, 15 plates (was 64.5 h, 1.76 kg).

## Bed holder v8 for the Flux 310 plate, 300 build (2026-12-13)
- **Holes from the plate (omar: "the holder should just mount to this"):** measured the Flux 310 Y-axis carriage plate (SKU `26737`) from Flux's own dimensioned drawing: `240 × 240` corner holes and `2.5 mm` thickness are dimensioned; the rest is scaled (±0.5 mm). The plate's carriage bolts go through the narrow ends (`Ø7.6`) of its 4 outer teardrop slots, at `(±104.7, ±104.7)` from the centre. Those are closer in than the bed's M4 screws (`±120`), so the bearings follow them.
- **`z_bed_holder` v8 (`cad/z_axis.py`, 300 build only):** `LM8LUU` towers at `Y ±104.7` (rods `209.4 mm` apart, were `240`), TR8×8 brass nut unchanged at `Y 0`, rods and screw still at `X ±180`. One arm per tower runs straight inward to a flat `8 mm` pad under the carriage bolt (`u = 105.3`), with a `±1.5 mm` M5 slot along X for the frame width and an open washer/nut pocket under it. The arm stays inboard of the corner thumb nut and bed screw. `114.8 cm³` (was `152.5`), support area `3,691 mm²` (was `5,017`).
- **Top and bottom holders (300):** rod pockets moved to `Y ±104.7`, 2020 screws to `Y 0, ±74.7`; both are now `235 mm` long and print straight. Placement from the front inner face: holder front edge **`64.5 mm`** (was `49.2`), rods `77.5 / 113.1 mm`.
- **Thumb nuts:** `Ø22 mm` max on the 300 build (was `Ø30`); a `Ø22` nut keeps `2.6 mm` from the pad. `PLATE_T` `3.0 → 2.5` (300). `z_bed_carriage.stl` is now the measured 310 plate (X-shape with V edges, R12 corners, 8 teardrop slots, hole grid).
- **200 build unchanged:** v7 holders, plate and every `*_200.stl` are byte-identical (`V8 = BED_HOLE > 220`).
- **Checks:** `z_fit_sim.py` PASS on both builds (no contact `-2..294` / `-2..214`, first contact `299` / `219`; thumb nuts `2.6 mm` from the holder), `z_clearance.py` PASS (300: bed holder `6.2 mm`, plate `34.2 mm`), `variant_check.py` OK, viewer and site build.
- **Batches 8–10 re-sliced (300):** B8 `4h 41m / 121 g` ×2, B9 `3h 47m / 116 g` ×2, B10 `4h 35m / 143 g` ×2. Total ≈ **65.5 h, 1.74 kg**, 17 plates (was 69.0 h, 1.88 kg).

## Rev 20.6 finish: checks rerun, plates sliced, probe wiring (2026-12-13)
- **Checks rerun on the 300 and 200 builds (manifold3d 3.5.5):** `toolhead_hex.py` (`55.94 cm³` total; `hex_cover` `13.01 cm³` after the vent merge, `2.8 / 8.6 mm²` support), `toolhead_hex_gantry.py` PASS (`0 / 6` part pairs, airtight duct with 4 ports, `17 / 17` corridors, X contact `±156.50` / `±106.50`), `z_fit_sim.py` and `z_clearance.py` PASS with no change to `sim/z_fit*.json`, `variant_check.py` OK. The Klipper smoke test was not rerun (it needs the ARM toolchain); the Klipper configs are unchanged since PR #51.
- **Duct airtightness check fixed (`cad/toolhead_hex_gantry.py`):** manifold3d 4.x `decompose()` keeps an enclosed void in the same piece, so the check reported `shells=1` and failed on a sound duct. It now counts surface shells with trimesh, which gives the same answer on manifold3d 3.5.5 and 4.x.
- **Batches 5 and 8–10 sliced** (OrcaSlicer 2.3.1 command line, stock X1C 0.4 / 0.20 mm Standard / Generic PETG HF presets, 4 walls, 5 top/bottom, 40 % gyroid). `300`: B5 2h 37m / 54 g, B8 6h 16m / 171 g ×2, B9 3h 53m / 126 g ×2, B10 4h 41m / 154 g ×2. `200`: B8 4h 52m / 134 g ×2, B9 6h 53m / 230 g, B10 8h 32m / 284 g. Totals: `300` ≈ 69.0 h, 1.88 kg, 17 plates; `200` ≈ 64.5 h, 1.76 kg, 15 plates. Weights match the older GUI-sliced plates within about 1 g; times can differ by up to about 20 %.
- **M12 probe wiring ([BUILD_KIT](BUILD_KIT.md#m12-probe-wiring)):** replaced the unverified voltage divider with a BAT85 Schottky diode in the signal line (band toward the probe) into `PC14` on the Z-PROBE header, with the header pinout, a wiring diagram and how to meter the probe before and after connecting it. `BAT85` added to the BOM; viewer guide and board manual scene updated. The probe's NPN/PNP type still has to be metered on the real probe. Klipper `pin: ^!PC14` unchanged.
- **Docs synced:** PARTS_LIST, PARTS_LIST_200, BOM, README, BUILD_KIT, `docs/toolhead_hex.md`, viewer plates and totals, and the dist zip.

## Steel Y-axis carriage plate & v7 bed holder from scratch (2026-12-13)
- **Z carriage (`cad/z_axis.py`, `cad/z_clearance.py`, `cad/z_fit_sim.py`):** replaced the two 2020 bed X beams (`z_bed_rail*`) and four printed `z_bed_cap`s with the off-the-shelf **Flux Electronix steel Y-axis carriage plate** (`300`: SKU `26737`, 300 EGP; `200`: SKU `26813`, 200 EGP; reference model `stl/z_axis/z_bed_carriage[_200].stl`). Zero cutting or drilling in aluminium/steel.
- **`z_bed_holder` v7 (redesigned from scratch):** two `LM8LUU` towers (`Ø23`, `z = -52..-7`) with outboard `M5×12` + nut pinch ears, one `10 mm` top spine (`z = -17..-7`) with the `TR8×8` brass nut bolted underneath (`4× M3×12` upward into deep spine hex nut traps), and two simple gusseted arms rising to flat `8 mm`-thick (`z = 2.5..10.5`), `24 mm`-wide 45° mounting pads directly under the steel plate's four existing diagonal arm slots (`20 / 18 mm` radial M5 adjustment slot + open underside washer/nut pocket; `4× M5×16` + M5 fender washers + M5 flat washers + M5 hex nuts). Fits Bambu X1C diagonally (`242.4 × 242.4 × 62.5 mm`, `152.5 cm³`; 200: `196.1 × 196.1 × 62.5 mm`, `116.6 cm³`).
- **Clearance & travel:** keeps `ZC0 = -57.0` (`PLATE_TOP = 13.5`, `BED_ABOVE_ARM = 13.0`), so `z_bottom_holder`, `z_top_holder`, `frame_foot`, rods, lead screws, and Klipper `position_max: 294 / 214` are unchanged. `z_clearance.py` PASS (`300`: bed holder `6.2 mm`, steel plate `35.0 mm`; `200`: bed holder `4.5 mm`, steel plate `3.0 mm`); `z_fit_sim.py` PASS (`NO CONTACT` `-2..294` / `-2..214`, first contact `299 / 219`).
- **Hardware & BOM:** dropped extra 500 mm 2020 stick, 4× `z_bed_cap`, 8× `M5×12` cradle bolts (`37 → 29`, 3 packs Flux `24721`, `−12 EGP`), and 8× `M5` T-nuts (`118 → 110`). Added Flux steel carriage plate (`+300 / +200 EGP`), 4× `M5×16` + 4× M5 fender washers + 4× M5 hex nuts (`4 → 8`), and shortened bed screws `M4×45 / M3×45` → **`M4×35 / M3×35 FHCS`** (stock HyperCube `M4×35/M4×40` fits). Totals: **300: Flux 7,440 EGP (Grand 8,088)**, **200: Flux 7,328 EGP (Grand 7,976)**.

## Hex-clamp 4-part toolhead and Z-axis audit fixes (2026-12-12)
- **Toolhead (`cad/toolhead_hex.py`, [docs/toolhead_hex.md](docs/toolhead_hex.md)):** 4-part redesign (`hex_plate`, `hex_clamp`, `hex_cover`, `hex_duct` in `stl/toolhead_hex/`, `56.41 cm³` total; box toolhead moved to `stl/legacy/box_toolhead/`). Zero E34M1 printed parts required; **12 toolhead inserts / 20 build total**. Raised `Z=38.0` `Ø7.4` MGN12H bores (`4× M3×8`, `3.0 mm` engagement), hexagonal GT2 belt clamp (`1× M3×8` center + `4× M3×16` corners + `2× M3×16` heatsink), open-top/open-bottom 40×50 box (`4010` `2× M3×16`, `5015` `1× M3×20`, flush bare `M12` clamp at `(-27.0, -35.64)` `1× M3×16 + nut`), and Bambu-style hollow U-duct (`2× M3×8` on right face, **0 mm²** support). Verified `0 / 6` part pairs, `0 / 44` hardware pairs, `17 / 17` driver corridors, airtight duct shells, `hex_plate` sole X-stop first contact at `X ±156.50` (`300`) / `±106.50` (`200`).
- **Klipper & Orca:** probe `x_offset: -27.0`, `y_offset: -1.0` (`safe_z_home` / `_HOME_Z`: `177, 151` / `127, 101`, `mesh_max`: `275, 290` / `175, 190`); uncommented `[screws_tilt_adjust]` (`CW-M4` / `CW-M3`); `[homing_override]` uses conditional relative `Z+2` lift when Z is unhomed; Z `position_max` `298/218` → **`294/214`** (Orca `printable_height`: `294`/`214`).
- **Z axis (`cad/z_axis.py`, `z_fit_sim.py`, `z_clearance.py`):** `ROD_FLOOR=4.0, ROD_ROOF=5.0` gives `1.0 mm` axial play (`370 / 290 mm` rods, `8 / 13 mm` pockets); lead screws through-bored with `45°` cone + `Ø10.5` hole above `608ZZ` (`≈ 344 / 264 mm`); `COUPLER_BOT..TOP = 15..40 mm` with `5–6 mm` steel coupler balls; `4× M3×10` Z motor holes adjusted for `4 mm` thread engagement with `Ø7.4` counterbores + `0.2 mm` print bridges; inward `45°` chamfer on `_clip_lip`; `HB_ZB=-52` (`3.5 / 6.2 mm` top clearance, `4 mm` margin above first contact at `299 / 219`); deep spine hex nut traps (`4× M3×12` upward); `M4×45` / `M3×45` FHCS bed screws (`BED_SCREW_L=45.0`).
- **Hardware / BOM totals:** `M3×8` 61→60 (`200`: 49→48), `M3×12` 4→12 (2 packs Flux `25683`: handles 4 + Z brass nuts 8), `M3×16` 11→15, `M3×20` 16→7 (1 pack Flux `25151`: stepper towers 6 + 5015 1), drop `M3×25` and `M3×40`, `200` bed insulation mat 0→1. Flux totals: **300: 7,152 EGP (Grand 7,800)**, **200: 7,140 EGP (Grand 7,788)**.

## Box toolhead is the build toolhead (2026-12-12)
- **Toolhead:** the 3-part box toolhead (`cad/toolhead_box.py`, [docs/toolhead_box.md](docs/toolhead_box.md); plate, 3-face cover, duct) replaces rev 3 in the guide, BOM, parts list, site, 3D viewer, manual, zip and print plates. Rev 3's STLs moved to `stl/legacy/rev3_toolhead/`; `docs/toolhead_own.md` is marked superseded.
- **Klipper (both configs):** probe `x_offset: -28.0`, `y_offset: -20.36` (were -26.5 / -12.36); `safe_z_home` 178, 170.36 (200: 128, 120.36); `mesh_max` 274, 271 (200: 174, 171).
- **Hardware:** M3×8 64 → 61 (200: 52 → 49), M3×16 12 → 11, M3×20 15 → 16 (5015 now 2 screws, no washer), duct screws 2× M3×30 → 2× M3×25, inserts 22 → 20 (toolhead 12).
- **Batch 5 re-sliced:** 4h 34m / 92 g (was 4h 52m / 82 g); overnight plate n1 8h 26m / 178 g.

## Final audit: every STL checked, all plates sliced (2026-12-12)
- **Z bottom + top holder lip (defect):** the zigzag openings ran under the clip lip, so the lip joined the block on only about 25 % of its length and its first layers bridged 30–40 mm over air. A solid strip under the lip now joins it along its full length. Bottom 125 → 143 cm³, top 152 → 180 (200: 116 → 131, 140 → 164). Z fit and clearance checks unchanged (PASS).
- **Shroud:** the side vents stopped 0.5 mm short of the plate face and left a loose 0.5 mm flap; they now cut through (9.46 → 9.40 cm³).
- **Orca profiles (Dardexy machine):** printable height 280 → 295 (300) and 280 → 215 (200 build, whose Z max is 218).
- **All 14 batches sliced** (OrcaSlicer 2.3.1, X1C 0.4 with Bambu's start G-code, PETG HS, Textured PEI 70 °C, 40 % infill; feet and enclosure 20 %): 300 build 73.5 h / 1.77 kg / 17 plates, 200 build 70.7 h / 1.71 kg / 15 plates. Batch 7 is only the split-loom arm (49m / 17 g). 200 build keeps the batch numbers (8 takes the 200 bed holder; 9 and 10 hold both 200 holders on one plate).
- **Cleanup:** superseded E34M1-era toolhead STLs moved to `stl/legacy/`; legacy nozzle-brush text removed from BUILD_KIT, BOM and the site; parts-list fixes (F695 at Al Hutaib, 4 M5 nuts for the bed-holder pinch, M3 nuts Z 8, 14 toolhead inserts, T-nut note); zip rebuilt by `cad/build_zip.py` without the unused X-joint/tower variants, tapped tension plates and aluminium beam models; Klipper smoke test now moves Z to each build's own limit (both configs pass).
- **Checked and OK:** every printable STL is watertight, one body and fits the X1C plate; overhangs only where supports are planned (bed holder spine, duct, shroud tabs); duct walls 0.5–0.9 mm are inherited from E34M1's Dual Horns.

## Z holders v6: two zigzag blocks per side, 370 mm rods, raised bed bearings
- **Two blocks per side (omar):** `z_bottom_holder` + `z_top_holder` replace the 4 rod holders, motor mount and lead-screw top holder on each side (3 printed Z parts per side with the bed holder). Each is a rectangle: the bottom one (12 mm) sits on **top** of the bottom side 2020 with 3× M5×12 + T-nut from the top, 2 blind rod pockets and the NEMA17 under it in a 3 mm recess (4× M3×10); the top one (18 mm) sits under the top side 2020 with the same layout and a 608ZZ pocket (3× M5×12 up from below, because the Y rail is on the 2020's top face). A 5 mm lip with a 5.6 mm key clips each block onto the 2020's inner face.
- **Rods 370 mm (200: 290) = H − 10:** each rod is captured between a pocket floor (bottom) and roof (top), 10 mm in each, so no pinch screws. Lead screws ≈ 351 (271). The motor now hangs inside the frame, 25 mm below it (feet unchanged).
- **Lighter (omar):** a zigzag (Warren) truss inside each rectangle: full-thickness rim, a pad round every hole, 6 mm diagonals. Bottom 125 cm³, top 152 (200: 116 / 140); a solid block was 254 / 325. Old 6 parts per side: 169 cm³.
- **Bed holder v6 (omar: bearings up toward the beams):** towers raised 13 mm (`HB_ZB` −63 → −50), as far as they go: at Z 0 they stop 3.5 mm under the top holder (they can't sit fully between the beams and the bed: the band is 34.5 mm, an LM8LUU is 45, and the top holder is there at Z 0). 200 build: the web top stays under the thumb nut. 101 cm³.
- **Z travel:** the bearings now stop on the bottom holder: `position_max` 320 → **298** (200: 240 → **218**), first contact 301 / 221 (`cad/z_fit_sim.py`, both PASS; `cad/z_clearance.py` 3.5 / 4.2 mm to the top holder).
- **Hardware:** M5×12 +12 (Z holders), M5×10 −24, M5 T-nuts −12, M3×20 −16 and M3 nuts −16 (no rod pinch), M3×12 −8 → M3×10 SHCS 8 (Z motors). Flux −64 EGP (7,154; grand total 7,802). Placement: both holders' front edge 49.2 mm (200: 14.7) from the front inner face.
- **Print (sliced, OrcaSlicer 2.3.1, X1C, PETG HS, 40 %):** batch 8 (bed holder + 2 caps) 4h 40m / 97 g ×2, batch 9 (one bottom holder, diagonal) 4h 30m / 112 g ×2, batch 10 (one top holder) 5h 25m / 135 g ×2. Batches 8–10 together: 29h 10m / 688 g (were 20h 43m / 500 g). Total ≈ 81.6 h, 1.90 kg.

## Z part placement measurements and optional upgrades
- **Placement without jigs (omar):** new `placement()` in `cad/z_axis.py` gives every Z part's position from the frame's inner faces (300 / 200): front rod holders' front edge 44.2 / 9.7 mm from the front face, motor mount 146.2 / 96.2, lead-screw top holder 164.2 / 114.2, rear rod holders' rear edge 79.8 / 45.3 mm from the rear face, plus checks (screw, rods, X beam ends, bed edges). Table in BUILD_KIT §3, a new "Mark where the Z parts go" guide step on the site, and the numbers in the manual's rod holder, motor mount and top holder steps.
- **Z travel unchanged (omar: keep the sizes):** 300 build ≈ 321 mm (`position_max: 320`), 200 build ≈ 241 mm (`240`). The bed can't go lower: the brass-nut M3 heads end 2.4 mm over the coupler and the bearings 5 mm over the bottom rod holders (`cad/z_fit_sim.py`). Fixed stale Z numbers on the site (guide tip said 306 / `position_max: 305`, reference and Klipper step said Z 285).
- **Optional upgrades (not part of the base build):** accelerometer + input shaper, bed thermal cutoff, filament runout sensor, separate Z drivers + `Z_TILT_ADJUST`, direct drive. BUILD_KIT section, README pointer and an optional site guide phase.

## CoreXY motors turned to match the stock mounts
- **Viewer fix (omar):** the stock Mercury stepper-mount top caps hold the NEMA17 at an angle: their 4 M3 holes (31 mm square) are turned **33.2°** (left counter-clockwise, right clockwise, seen from above; measured from the STLs). The viewer drew the motors square to the frame, so the motor holes missed the cap holes. The motors are now turned about the shaft to match, with chamfered corners (53.6 mm across). No printed part changes. Both sizes use the same code.
- **Clearances:** `mercury_simulate.py` and `toolhead_own_gantry.py` use the turned body (ALL CLEAR, 300 and 200; toolhead still at least 5 mm from the motors). The motor corners now come within about 1.2 mm of the enclosure rear panel (was 7 mm), kept as is (omar); manual and guide text updated.

## No top cap on the toolhead
- **Cap removed (omar):** the raised PTFE clamp block on the shroud roof is gone. The roof sits 0.2 mm over the heatsink and, with the 2× M3×16 heatsink screws (kept, omar's choice), the shroud boxes the heatsink in on the front, sides and top. The PTFE goes through a 16 mm roof bore into the CR-10 heatsink's own push-fit coupler.
- **Hardware:** M3×12 12 (was 13; still 2 packs), M3 nuts 122 (was 123). Shroud 11.9 → 9.5 cm³, top Z 44 → 38.5. Only the shroud changes. Overlap and gantry checks unchanged. Batch 5 re-sliced: 4h 58m / 83 g.

## Compact probe mount
- **Smaller clamp (omar):** the M12 clamp is 12 mm tall (Z -14..-2, was 24), 18.5 mm across (was 21), and the screw boss ends at X -37 (was -41). The part drops from 6.1 to 2.5 cm³ and still prints flat with no supports. Same 2× M3×8 into the shroud's left rib and the same radial M3×8 + nut, so only `own_probe_mount` needs reprinting.
- **Probe closer to the nozzle:** the old E34M1 side-screw key paths are gone, so the probe moves from (-28.5, -49.3) to **(-26.5, -47.0)**, 0.5 mm clear of the 4010, shroud and Dual Horns (`cad/toolhead_own_check.py` clean; X-stop and rear-gap check unchanged). Klipper `x_offset: -26.5`, `y_offset: -12.36` (were -28.5 / -14.66), `safe_z_home` 176.5, 162.36, `mesh_max` 276, 278 (200: 176, 178, home 126.5, 112.36).
- **Viewer and manual** now load `own_probe_mount` (the viewer was still showing the old E34M1-era clamp). Batch 5 re-sliced (OrcaSlicer 2.3.1, X1C, PETG HS, tree supports): 5h 08m / 86 g (was 5h 18m / 88 g).

## Idler pin options
- **BOM, parts list, build kit and site** now offer three idler pins (10 needed, 30 mm; buy 12): **A** 5×30 mm dowel pins (exact fit, what the Mercury One.1 kit uses), **B** M5×60 partially threaded cut to 30 mm from the smooth shank (default, priced, totals unchanged) with cutting steps, **C** M5 threaded rod cut to 30 mm (cheapest, slight play on the threads). Old count of 12 was 10 pins + 2 spare.
- **Retention (checked against the stock STLs):** each pin sits on a ledge where its bore narrows; nothing clamps it. The motor caps the 4 stepper-mount pins (pin ≤ 30.3 mm); the front-tower and X-joint bores are open at the top (CA or threadlocker if loose). An M5×30 bolt's head has no recess, so C must be headless. The old "tighten the pin" instruction is removed.

## Bed holder v5: spine on top, M4x40 bed screws (+35 mm Z)
- **Spine on top (omar):** the bar joining the two LM8LUU towers, with the TR8 brass nut under it, now sits at the top of the towers (z -28..-18) instead of the bottom. The nut against the coupler was the lowest stop, so the bed now travels **35 mm further**: Klipper `position_max` 285 -> **320** (200 build: 205 -> **240**). `z_fit_sim` sweeps to the new limits with no contact; first contact at 323 / 243. The spine spans 217 mm between the towers, so it prints on normal (snug) supports.
- **M4x40 bed screws (200: M3x40):** the cap is now 1.5 mm and each cradle sits beside the bed screw (300: inboard, u 47.5..73.5; 200: outboard, u 67..93), so the thumb nut bears straight on the beam's underside: bed 3 + spring 10 + cap 1.5 + beam 20 = 34.5 mm, 5.5 mm left for the nut. The knob recess is gone. Thumb nuts up to Ø30 (200: Ø18, 2.5 mm from the top rod clamp). `ARM_RISE` 12.0, `BED_ABOVE_ARM` 14.5: the beams stay where v4 put them (3.2 / 4.0 mm to the top rod clamps).
- **Numbers:** holder 106 cm³ (200: 112). Batch 8 (holder + 2 caps) 4h 40m / 113 g (200: 5h 07m / 114 g). Totals about 73.5 h and 1.71 kg.

## Bed holder v4: X beams, top caps, knob recess
- **Layout (omar's):** the two 2020 bed beams now run along **X** under the front and rear bed holes (Y ±120; 200 build ±104.5), each spanning both holders, so they ride with the bed. Each holder has a 45° web from each LM8LUU tower to a cradle: the beam drops in and is clamped by 1× M5×12 + T-nut per cheek into its side slots. The bed screw goes down through the beam and the cradle floor into a thumb nut in a **recess under the cradle**; side walls round the recess make its roof print as a bridge, so the holder still needs no supports. `z_bed_spacer` and the M5 washers are gone.
- **Top cap (`z_bed_cap`, new):** a 3 mm printed cap on the beam at each bed screw; its key drops into the open top slot and the spring sits on it. The bed top sits 16 mm above the beam top (`ARM_RISE` 10.5, `BED_ABOVE_ARM` 16), so Z travel is unchanged (286 / 206).
- **Aluminium cut list (final):** 2× 2020 X beam, **324 mm** (200 build: **224**), each drilled 2× Ø4.5 vertically on the centre line **42 mm** from each end (200: **7.5 mm**), no tapping. 300: one from the spare 500 + one extra stick; 200: both from the spare 500.
- **Screws:** bed M4×55 + M4 thumb nut Ø ≤ 30 (200: M3×55, Ø ≤ 20). M5×12 count unchanged (8 cradle + 4 pinch); 8 M5 washers removed. The 200 BOM no longer double-counts M3×40.
- **3D viewer:** the beams, caps, springs, screws and thumb nuts now move with the bed; the manual's Z8 is a shared "X beams" step after both holders.
- **Checks:** `z_clearance` 3.2 mm (holder) / 4.0 mm (beams) to the top rod clamps on both builds; `z_fit_sim` no contact 0..285 (200: 0..205), first contact at 288 / 208. Holder 140 cm³ (200 build 80).
- **Sliced (OrcaSlicer 2.3.1, X1C, PETG HS, 40 %):** batch 8 (holder + 2 caps) 5h 38m / 117 g (200: 3h 30m / 73 g); batch 5 toolhead 5h 18m / 88 g with tree supports. One-side Z plate (holder, 2 caps, 4 rod holders, motor mount, top holder, 2 feet) fits a 256 plate: 16h 56m / 380 g, print twice. Totals about 75.4 h and 1.72 kg.

## Bed holder v3: flat plate on the bearing towers (blank-sheet redesign)
- **Design (omar's layout):** `z_bed_holder` is now one flat 10 mm plate across the tops of the two LM8LUU towers. The 2020 bed rail sits on the plate's two pads (rail bottom = tower tops) and is bolted from below: 2× M5×12 + washer per pad, up into T-nuts in the rail's bottom slot. Each bearing is pinched by one M5×12 + nut from the side. The TR8 brass nut hangs under the plate (4× M3×20 upward). Printed upside down (plate on the bed), no supports.
- **Bed spacers:** the rail now sits 11.5 mm lower, so a printed `z_bed_spacer` (11.5 mm) goes under each bed spring and the bed screws become **M4×55** (200 build: M3×55). The bed reaches the nozzle exactly as before; `ARM_RISE` (rail top) is 2.0 and `BED_ABOVE_ARM` 24.5.
- **Numbers:** holder 101 cm³ (200 build 76); each batch 8 plate (1 holder + 2 spacers) slices to 3h 45m / 87 g (was 8h 01m / 186 g). Totals about 71.3 h and 1.66 kg. Per printer: 8 fewer M5 T-nuts, 8 fewer washers, 8 fewer M3×20 and 4 fewer M5×12; 4 M5 nuts added.
- **Fit simulation (new `cad/z_fit_sim.py`):** sweeps the bed every 2 mm through the whole travel on both builds against rods, lead screw, rod and screw holders, coupler, motor mount and frame (exact mesh booleans), plus the bed hardware against the holder. No contact on either build; 35 mm spare below `position_max`; 3.2 mm to the top rod clamps at Z = 0. Results in `sim/z_fit.json` and `sim/z_fit_200.json`.
- **Fix:** `klipper/printer_200.cfg` had `[stepper_z] position_max: 285` (the 300 value); it is now 205 as in `variants.py`. The simulation caught it: at 285 the 200 build would have driven the holder into the bottom rod clamps.

## Bed holder: review fixes (pinch ears, wider blocks)
- **Bug:** in the plain redesign the 28 mm bearing blocks buried the LM8LUU pinch screws and nut traps (the hole only spans 16 mm), so the screws could not go in. Each bearing now has a round housing with 14 mm pinch ears (hole runs right through), and the bar starts at u 21.5 so the screw head and nut have room. Checked against the mesh on both builds.
- **Rail blocks:** 30 mm wide (were 26), so the washer recess keeps 2.8 mm to the edge (was 0.8). Knob clearance still Ø69+ on both builds.
- **608ZZ top pocket:** 22.05 mm (was 22.1) so the bearing doesn't fall out during assembly.
- **Notes:** BUILD_KIT: use a flexible 5×8 coupler, turn the M3 nuts flat-side to the brass boss, check motor current with both Z motors on one driver.
- **Numbers:** holder 266 cm³ (200 build 236); sliced holder 8h 01m / 186 g, parts plate unchanged (11h 22m / 263 g). Totals about 79.8 h and 1.86 kg.

## Bed holder: plain redesign (option A)
- **Why:** the critique-fix holder (ribs, pocket, slots, teardrops, jig) was overkill. `z_bed_holder` is now one plain solid part: a 12 mm flat bar, a solid block per LM8LUU, and two blocks at y = ±70 with 8 mm walls that clamp the 2020 rail on both faces. No ribs, pockets, cable slots, teardrop holes or drill jig.
- **Kept fixes:** 20.5 mm rail opening (0.25 mm per side) and 5 mm of PETG under each bolt head (3 mm Ø10.4 washer counterbore; 16 M5 flat washers 10 × 0.9).
- **Removed:** `z_rail_drill_jig` (mark and drill the rails by hand, BUILD_KIT has the steps).
- **Hardware:** the brass nut now sits under the 12 mm bar, so its 4 screws are **M3×20** (were M3×16): M3×16 20 → 12, M3×20 31 → 39.
- **Numbers:** 280 cm³ per holder (200 build 249), 220 × 220 mm at 45°. Sliced (X1C, PETG HS, 40 % infill): holder alone 8h 45m / 195 g, Z plate 20h 02m / 457 g. Clearance check passes (3.2 mm to the top rod clamp). Batch 11 is back to feet only (about 11 h 07 m, 264 g); totals about 81.3 h and 1.88 kg.

## Bed holder: knob clearance and drilling fixes
- **200 build:** the rail blocks sat at y = ±70, only 21.5 mm from the bed-screw axis, so a Ø60 knob under each bed hole would have hit them (Ø43 max). They now sit at y = ±55 (36.5 mm clear, Ø73 max). The 300 build is unchanged (37 mm, Ø74 max).
- **Drilling:** a 2020 has a 6.2 mm slot opening in the middle of its top and bottom faces, so a Ø4.5 mm hole on the centre line only cuts the core ligament above and below the centre bore. BUILD_KIT, the site and the manual now say so; M4 washer under each spring.
- **Print:** the holder goes on its own plate (one per plate, two plates), the other Z parts (4 rod holders, motor mount, top holder, 2 feet) on two more plates: holder plate 8h 45m / 195 g, parts plate 11h 22m / 263 g.

## Aluminium Z bed rails
- **Z bed (`cad/z_axis.py`):** the 4 printed `z_bed_arm`s and the big holder blocks are gone. Each side now has a **2020 bed rail** (270 mm; 200 build: 240) along Y under the bed's M4 holes, held at y = ±70 by two rail blocks on `z_bed_holder` that clamp it on both faces (8× M5×12 + T-nut per rail). The bed bolts straight into the rail (drill 4× Ø4.5 mm), so no PETG sits under the heated bed. Z travel, rod/screw spacing, bed position and Klipper config are unchanged.
- **Cut list:** the spare 500 gives one rail; **one more 2020 stick is needed** for the second (200 build: both rails fit in the spare 500).
- **Hardware:** −8× M5×20 and 8 M5 nuts; +16× M5×12 and +16 M5 T-nuts (8 per rail).
- **Clearance:** `python3 cad/z_clearance.py` now checks mesh-to-mesh distance (3.2 mm min on 300 and 200; rail 5.5 mm on 200). `z_bed_rail*.stl` are reference models, not for printing.
- **Solid holder:** the holder is now a solid, chunky part (12 mm spine slab with a full rib, filled bearing towers, solid yoke blocks, 5 mm yoke walls): 262 cm³ (200 build: 209), up from 145 / 114 + 2 arms before. Only the nut tab stays 6 mm thick, in a shallow pocket. Print time is longer: 8 h 06 m and 184 g per holder (sliced in OrcaSlicer 2.3.1, X1C, 40 % infill; 4 h 05 m / 99 g for the old one); batch 8 and 11 times in PARTS_LIST are estimates until re-sliced.

## Final audit and consolidation
- **Docs:** README, BUILD_KIT, PARTS_LIST and PARTS_LIST_200 now describe the rev 2b own toolhead only (no E34M1 Front/Top/Dual Horns/Bowden cap, 18 inserts, no M3×40 on 300 mm, no belt-grabber screws, brush parts marked legacy). Fastener counts and totals now match BOM.md (Flux 7,218, grand total 7,866 EGP).
- **Added** "Before first power-up" (fresh Klipper deploy with `--fresh`, probe voltage divider, bed resistance and PSU/MOSFET check, PROBE_CALIBRATE) to BUILD_KIT and the build site.
- **Zip:** `dist/hypercube_300v2_mercury_one1_stls.zip` rebuilt: own toolhead STLs, stops, Z axis, enclosure, gantry, DXFs, Klipper and docs; superseded E34M1-based parts removed.
- **Final decisions recorded:** Mercury One.1 gantry with MGN12H rails (simplified gantry rejected), Bowden, F695ZZ bearings, PSU LRS-600-24 (300 mm) / LRS-350-24 (200 mm), all fans 24 V. Still open: toolhead not printed or test-fitted, bed wattage unmeasured.

## Own toolhead rev 3: simplified shroud (4 parts)
- Lead tunnels, towers and rear plate vent removed, cover folded into the shroud (own_cover.stl deleted); zip-tie slots on the ribs. CFD not re-run. Site guide, BOM counts and the generated viewer/index.html still describe rev 2b until omar approves.

## Own 5-part toolhead (rev 2b)
- Replaces the E34M1 Front/Top/hotend mount/Bowden cap with own `own_plate`, `own_shroud`, `own_cover`, `own_probe_mount` and `own_duct` (E34M1 Dual Horns + Rear Inlet merged); stock E34M1 belt grabbers kept. Internal lead tunnels, rear vent, 5015 at the rear. Nozzle and probe offsets unchanged. CFD part cooling at or above stock. Not yet printed; see [`docs/toolhead_own.md`](docs/toolhead_own.md). The wire-channel Bowden cap entry below is superseded.

## Sliced files removed
- Removed `sliced/`, the sliced-plates zip in `dist/`, its preview image and `cad/slice_x1c.py` / `cad/slice_extras_x1c.py`; history was scrubbed too. Slice the STLs with `orca/` profiles. Older entries below mention these files as history.

## Toolhead wire channels (Bowden cap only)
- **Bowden cap:** the two bare deck-edge ears are now open-top wire channels (X 14.7..20.8 clear, 6.1 mm wide, 5 mm deep walls, Y -39.5 .. -18.4, ending at the Top's flush face). +X carries the heater cartridge, thermistor and 4010 leads, -X the probe lead; each has 2 tie tunnels + rise slots (front and rear). Walls start at Y -35 so the pinch screw driver stays clear. Sim: ALL CLEAR (0/406, 0/18 blocked, 0/25 gantry poses), mass 179.2 g. Only `toolhead_bowden_cap.stl` changes (reprint just that part). The Top's own tunnels (about 3.6 mm round, X ±18) stay zip-tie only.

## Rev 21 — full-height uprights, shorter Z (both sizes)
- **Frame:** the 4 uprights now run from the floor to the underside of the top 2020s; the bottom X and Y members fit between them (no members run through the bottom corners). 300: uprights 400 (kit 400s, uncut), bottom X 460 → **420** (2× 500 cut by 80), outer height 440 → **420**. 200: uprights **320** (kit 400s cut by 80), bottom X 360 → **320**, outer height 340. Still no aluminium to buy. The bottom joints and the top (Y through) are otherwise unchanged; same joint count.
- **Z travel:** 300 `306 → 286 mm` (H 400 → 380; rods `446 → 426`, lead screws `≈ 392 → ≈ 372`, `position_max 305 → 285`). 200 `306 → 206 mm` to match its X / Y (H = 300; rods 346, screws ≈ 292, `position_max 205`).
- **Enclosure:** 300 panels 590 → 570 high (door 588 → 568, total 593 → 573 with the lid). 200 panels 490 (door 488). `dxf/enclosure*/` regenerated.
- **Printed parts:** no STL changes. `frame_foot` already screws into the bottom X / Y members 14 mm past the corner square, so it works with the upright standing on the floor level of the bottom 2020. `z_clearance.py` passes (arm clearances unchanged).
- **Code:** `variants.py` has a per-variant `upright_mm` (H = upright − 20); `z_axis.py` and `enclosure.py` read it.

## Build-readiness audit (both sizes)
- Cut lengths, acrylic DXFs, rods/screws, belts, plate quantities and Klipper limits cross-checked against the CAD scripts and sim: all consistent.
- BOM: added the **CR-10S dual-gear Bowden extruder** and the **PTFE tube** (4 mm OD, ≈ 450 mm) to the reused list (and the site BOM); Batch 7 brush parts marked unused on Rev 20.6.
- 200 mm: BUILD_KIT section with every changed number (rails, rail/stop/bumper positions, belt, bed screws, acrylic, Klipper); quantity changes in `PARTS_LIST_200.md` (31 rail holes, 3.0 m belt, 8× M3×40); 200 files added to the `dist/` zips; new `cad/z_clearance.py` (arm vs top Z parts, 300 and 200 both pass).
- Still open: plates 15 and 16 (200 mm bed holder and arms) are not sliced; it needs Bambu Studio.

## 200 mm bed variant (additive, Rev 20.6 stays the default)
- **One variant table** (`cad/variants.py`, export `sim/variants.json`; select with `DARDEXY_VARIANT=200`): bed 214 × 214 mm (MK2b-style, 209 mm holes), frame `460 × 440 → 360 × 340`, X rail `375 → 275`, Y rails `350 → 250`, belt `1.90 → 1.50 m` per loop, uprights and Z unchanged.
- **Only two printed STLs change** (`cad/z_axis.py`): `z_bed_holder_200.stl` (rod spacing `240 → 209`) and `z_bed_arm_200.stl` (bed screw at `u = 55.5`, pad on a cantilever). `cad/variant_check.py` asserts every other toolhead, Z and frame part is identical; enclosure STLs are too, only the 5 DXFs scale (`dxf/enclosure_200/`).
- **Sim audit at 200** (`sim/report_200.json`): `ALL CLEAR: True`, `0/25` gantry poses, nozzle reach `210.5 × 194.1 mm`. Fixed the X-contact scan start in `check_sensorless_contact_order` (was hard-coded to 130 mm). The 300 sim is unchanged but was not re-run.
- **Klipper:** `klipper/printer_200.cfg`; `macros.cfg` takes the bed centre from a new `_BED` macro (150,150 in `printer.cfg`, so 300 behaviour is unchanged). See [PARTS_LIST_200.md](PARTS_LIST_200.md).

## Rev 20.6 — 460 × 440 × 440 frame (X sized to 310 mm bed, zero Batch 1–6 reprints)
- **Frame & X rail (`cad/mercury_toolhead.py`, `cad/mercury_simulate.py`):** narrowed X by `20 mm` (`480 → 460 mm` outer, `440 → 420 mm` internal; still 0 aluminium bought, 5 cuts from HyperCube 300 V2 stock with `1× 500` spare: top `2× 440 Y + 2× 420 X (440−20)`, bottom `2× 460 X (500−40) + 2× 400 Y`, `4× 400` uprights, `420` X beam `(500−80)`), and shortened the X MGN12H rail (`400 → 375 mm`, 15 holes; total rail `M3×8` screws/T-nuts `44 → 43`).
- **Batch 1–6 reuse & X travel:** shifted `x_stop_block_left/right` `10 mm` inward on the X beam (`X ±180.45..192.0`, `3.5 mm` from the X-joints, `8.55 / 8.53 mm` X rail remaining at contact) without changing the printed block shape (`2.80 cm³`), so **Batches 1–6 need zero reprints**. Nozzle reach is `X −155.25..+155.27` (`310.52 × 294.1 mm`, covering the full `310 mm` bed plate), M12 probe reach `X −183.75..+126.77` (`mesh_max: 274, 276`), Klipper `stepper_x` `−6.25..305.0`, and belt path `1822.6 → 1782.6 mm` (cut `1.90 m` per loop). Left-side nozzle brush (Batch 7) is noted as legacy `480 mm` frame only.
- **Z axis (`cad/z_axis.py`):** updated `X_INNER = 210.0` (rods & lead screws at `X ±180`), and gave `z_bed_arm` (`u_hole = 90`) a stepped upper neck (`u = 48..57`) preserving `33 mm` radial clearance for `Ø40–60 mm` leveling knobs and `4.0 mm` gap to top `z_rod_holder` (`16.77 cm³`, `0.0 mm²` supports). Batch 11 re-sliced (`13h 07m`, `311 g`; 14-plate total with Batch 8 ×2: `73.9 h`, `1.74 kg`).
- **Enclosure (`cad/enclosure.py`, `dxf/enclosure/`, `docs/img/enclosure.png`):** narrowed outer box to `484 × 496 × 593 mm` and updated `panel_rear` (`478 × 590`), `panel_door` (`477 × 588`), and `panel_lid` (`484 × 496`) DXFs; all 13 printed enclosure STLs (Batches 12–14) remain unchanged.
- **Verification, viewer & bundles:** `sim/report.json` `ALL CLEAR: True` (`0/406` pairs, `0/18` fasteners, `27/27` screws, `0/25` gantry poses, `belt_3d_clear_ok: true`); updated 3D viewer, build site, and `dist/*.zip` bundles.

## Rev 20.5 — full-machine critique & engineering fixes
- **Hotend mount & Volcano wire routing (`cad/mercury_toolhead.py`, `cad/mercury_simulate.py`):** carved a 45°-sided bottom-front wire-exit relief arch (`7.3 mm` headroom above the heater block for vertical cartridge/thermistor leads) topped by a solid `1.6 mm` PETG-HS heat shield (replacing the `0.01 mm` funnel feather edge), redirected heatsink airflow out the E34M1 Front's rear honeycomb vents instead of blowing down onto the heater block, removed the dead-end rear wire slot, added a front-right vertical cable-routing rib with 2 Y-through zip-tie loops beside the 4010, added `M3×16` tip-clearance bores supporting both 10 mm and 12 mm CR-10 heatsinks, switched driver access bores to teardrops, and modeled the real asymmetric front-facing `20 × 11.5 × 20 mm` E3D Volcano block (`9.98 mm` to Dual Horns bare / `7.98 mm` with a 2 mm silicone sock). Moving mass `178.1 g`, CoM `(−7.67, −25.42, 17.13)`.
- **Bowden cap (`cad/mercury_toolhead.py`):** reduced clamp boss OD (`16.0 → 13.5 mm`), deepened the pinch slot, added a rear living-hinge relief groove (`2.55 mm` hinge) so the PTFE clamp flexes smoothly under `M3×12` tension, and added left/right bridged deck-edge zip-tie ears (`0.0 mm²` support) aligned with `e34m1_top`'s rear cable slots.
- **Z bed arms (`cad/z_axis.py`):** reshaped the arm root (`u = 68 mm`) and pad (`10 mm` thick) so standard **Ø40–60 mm leveling thumbwheels** fit flush underneath (previously blocked at Ø26 mm) and `M4×40` screws reach the knobs cleanly; increased `M5×20` tip margin in `z_bed_holder` (`0.5 → 2.0 mm`) and added 45° counterbore roofs (`0.0 mm²` support needed, down from `28.7 mm²`).
- **Enclosure (`cad/enclosure.py`):**
  - Moved rear `enc_corner_bracket` heights (`Z_BRACKET = 84.5, 107.0`, `H = 18 mm`) above 48 mm NEMA17 stepper motors (previously the lower bracket's `M3×10` tip had `0.0 mm` Y gap to the motor back face); `2.72 mm` clear of motors, `2.15 mm` below `lid_corner`.
  - Lowered door handle (`Z_HANDLE = -180.0`) so its upper `M3×12` bolt clears the upper `enc_magnet_catch` (`8.20 mm` gap).
  - Pulled frame gusset inner edges (`e = -0.3 → -1.5 mm`) for `≥ 1.50 mm` clearance against `Stepper_Bottom` / `FrontPlate` / `FrontTower`.
  - Chamfered hinge knuckles 45° on the bed-facing quadrant (`0.0 mm²` support needed, down from `23.9 / 10.5 mm²`).
- **Hardware, Klipper & site (`PARTS_LIST.md`, `README.md`, `viewer/web/data.py`, `viewer/web/site.js`):**
  - Fixed `RearSplitloomArm_V1-1-0.stl` mounting fasteners to **1× M5×10 + 1× M5×12 + 2× M5 T-nuts** (its bores are `Ø6.0 mm`) placed off-center from the top-rear `enc_standoff_rear`.
  - Added `[stepper_z] endstop_pin: probe:z_virtual_endstop`, `position_min: -2.0`, and `[safe_z_home]` (`178.5, 164.66` to center the M12 probe over the bed) to the Klipper reference config.
  - Fixed BOM progress bar math in `viewer/web/site.js`, updated schematic Z thumbwheel in `viewer/build.py`, cleaned `cad/slice_x1c.py`, and re-sliced batches 5 and 11–14.

## Rev 20.4 — pre-build audit fixes
- **M12 probe mount (`cad/mercury_toolhead.py`):** opened the `+X` C-clamp slot (8 mm wide) so it leaves genuine 1.78 mm lips instead of a 0.30 mm closed skin on the build-plate face; still 0 mm² supports (`cad/printcheck.py`). Mass 177.6 g, CoM (−7.74, −24.47, 17.15).
- **Z axis (`cad/z_axis.py`):**
  - Fixed `ARM_RISE` sign error (`10.5 → 13.5 mm`), restoring 3.15 mm clearance between the LM8LUU housings and top `z_rod_holder` at `Z = 0`.
  - Opened `z_bed_arm` Ø9.5 mm bolt counterbores out to `u = 95 mm` so both M5×20 bolts and hex keys pass freely instead of hitting solid arm material.
  - Widened `z_rod_holder` clamp block (`41 → 44 mm`, pinch at `u = 38.5`) with a `+y` counterbore so `M3×20` screws fully engage the nut traps.
  - Added 0.2 mm sacrificial bridge diaphragms to `z_screw_top_holder` and `frame_foot`.
  - Mount the TR8×8 brass nuts upward from below (`M3×16`, nuts on top) so screw tips never collide with the coupler; Z travel ≈ **306 mm** (`position_max: 305`).
- **Enclosure (`cad/enclosure.py`):**
  - Widened `enc_standoff_side` / `enc_standoff_rear` M3 nut slots past `x = -3.3 mm` (were cut only to `-1.0`), unified `zn = length - 5.0` for `M3×10`, and added 0.2 mm sacrificial M5 counterbore bridges.
  - Fixed `enc_gusset_side` (`M5×8` counterbore at `3.6 mm`, `M3×10` hex pocket depth `5.3 mm` + 0.2 mm bridge), `enc_gusset_rear` (side-entry M3 nut slots near the panel end for `M3×10`), and `enc_gusset_front` (`5.5 mm`, no counterbore, `M5×10`).
  - Set `enc_magnet_catch` depth to `8.8 mm` (`M5×8` + 0.2 mm bridge) so `M3×8` + steel M5 washer + nut on the door clears the magnet.
- **Docs, BOM, viewer & bundles:**
  - Fixed Y-rail measurement guide (`60 mm` from front / `30 mm` from rear on the `440 mm` top Y members, was `40 / 10 mm`).
  - Fixed BOM screw pack shortages (`M3×8` 7 → 8 packs, `M3×16` 2 → 3 packs, `M3` washers 2 → 4 packs for X-joint carriages & Z motors) and updated enclosure `M5×8` / `M5×10` / `M3×8` counts.
  - Fixed 3D viewer frame foot positions (`±220 mm` in Y instead of `±240 mm`) and Bed Z slider max (`305 mm`).
  - Re-sliced batches 5 and 9–14, regenerated outdated renders (`toolhead_rev19_render.png`, `toolhead_check_dims.png`, `enclosure.png`, `mercury_print_orientations.png`), and rebuilt `dist/hypercube_300v2_mercury_one1_stls.zip` alongside `dist/hypercube_300v2_x1c_petg_hs_sliced.zip`.

## Rev 20.3 — M12 probe mount redesign
- **Closer to the nozzle:** the probe moves from (−35.0, −14.86) to **(−28.5, −14.66)**, tight against the E34M1 Front's front-left corner: 0.5 mm off the Front's wall, 2.5 mm off the 4010, 3.5 mm off the Dual Horns, and just in front of the hotend mount's side-screw hex-key path (hotend service unchanged). A full sweep of every position around the toolhead found this to be the closest the Front and side screws allow (behind the nozzle is blocked by the belts and beam; in front of the 4010 blocks its intake).
- **Stiffer:** the long arm is gone. A plate on the same 2 ABL holes carries a **24 mm C-clamp** (was a 12 mm pinched ring at the probe's top) **low down at Z −18..+6, 10.5 mm above the probe tip** (was 53.5 mm), between the Dual Horns and the side screws' key paths; the mount's top drops from Z 43 to 19. The lower ABL screw head sits in a pocket in the web. The bore opens toward the Front; one **radial M3×8** from outside (nut pressed into a pocket at the bore) pushes the probe onto the clamp's lips. Prints on its inner face, no supports.
- **Mesh:** probe reach X −193.75..+136.77; the unprobed strip on the right shrinks from ≈ 20 mm to ≈ 13 mm. Klipper: `x_offset: -28.5`, `y_offset: -14.66`, `mesh_max: 284, 276`.
- **Hardware:** probe pinch M3×12 → clamp M3×8 (M3×8 76, M3×12 3). Plate 5 re-sliced (4h 58m, 89 g). Moving mass 175.9 → 177.7 g; CoM X −8.80 → −7.75, Z 17.43 → 17.13 (closer to the nozzle).

## Rev 20.2 — real frame corners
- **Frame cut list fixed:** the model had a 20 mm block at every corner, so the old list (X 440 + Y 400 + 400 uprights) would only have built 440 × 440. Now the top Y members (440) run through the corners as Mercury needs, the top X members (440) fit between them; at the bottom the X members (500s cut to 480) run through and the Y members (400) fit between. Same 480 × 440 × 440 frame, same printed parts, still all from the kit (one 500 spare).
- **Y reach stays 294.1:** checked at both ends: the rear stepper mounts (1 mm) and front tensioner towers (1.2 mm) limit it, not the rails; a full 300 would need a 446 mm deep frame (one more profile).
- **Belts:** cut 1.95 m per loop (1822.6 mm path + the ends in the grabbers + trim).
- **Viewer:** frame drawn with the real corner joints.

## Rev 20.1 — Y frame back to 440 outside
- **Frame:** Y members 440 → **400 mm**, so the frame is 480 × 440 × 440 outside (440 × 400 internal) and the Y rails start right behind the front tensioners (≈ 5 mm gap, was 65 mm). X members 440, uprights 400 (between the top and bottom members). All from the original kit (2 of the 500s cut to 400, a third cut to 440 for the X beam), so no 2020 to buy (−275 EGP).
- **Gantry back to Rev 19.1:** Y rails at Y −160..+190, +Y stop at Y_beam 161.35 (the rear stepper mounts limit Y again). Nozzle reach 330.5 × 294.1; the bed shifts 17.8 mm forward (`Y_BED_CENTER = -17.8`) and the rear ≈ 6 mm of a 300 bed is unreachable. Y bumpers back to the Rev 19.1 shape; plate 6 re-sliced (1h 00m, 21 g). Sim ALL CLEAR (0/406 pairs, 0/18 blocked, 27/27 screws, 0/25 gantry poses); belts 1.82 m per loop.
- **Kept from Rev 20:** Z motors below the frame, 65 mm feet, **Z travel ≈ 312 mm**.
- **Klipper:** `stepper_y` endstop/max 294.5, `bed_mesh` Y max 276, `stepper_z position_max: 310`.
- **Enclosure:** 504 × 496 × 593 mm (sides 496 × 590, rear 498 × 590, door 497 × 588, lid 504 × 496).

## Rev 20 — longer Y frame, 400 mm uprights
- **Frame:** every X/Y member **440 mm** (Y members were 400): outer 480 × 480 × 440 (was 480 × 440 × 540), internal 440 × 440; uprights 500 → **400 mm** between the top and bottom members (the kit's 400s, uncut). All from the original kit. The front towers move to Y −240 and the rear stepper towers' front face to +215.
- **Y travel:** the 350 mm Y rails now limit it, not the rear stepper mounts. Rails at Y **−155..+195**, +Y stop at Y_beam 174.85 with 1.5 mm of rail left (Y bumpers re-cut: strike face +188.85, braced at +215). Nozzle reach **330.5 × 302.6 mm**: the whole 300 × 300 bed is printable (bed centre Y −11.6, was −17.8 with a 6 mm rear strip unreachable).
- **Z redesign, motors below the frame:** the motor mount's shelf is now flush with the underside of the bottom 2020, so the NEMA17 hangs below the frame and the coupler top is 6 mm above the bottom 2020 (was 72). The bottom rod holders are fitted the same way up as the top ones (clamp block below the 2020). Frame feet 12 → **65 mm**. Only 88 mm of the 400 mm is unusable: **Z travel ≈ 312 mm** (rods 446 mm, lead screws ≈ 392 mm). `cad/z_axis.py` prints the travel. Plates 9 (5h 44m, 140 g) and 11 (14h 12m, 338 g) re-sliced.
- **Enclosure:** 504 × 536 × 593 mm on 65 mm feet; panels re-cut (sides 536 × 590, rear 498 × 590, door 497 × 588, lid 504 × 536); hinges, catches, handle and cable slot moved to fit the shorter frame. Printed enclosure parts unchanged.
- **Klipper:** `stepper_y` endstop/max 294.5 → 301.8, `bed_mesh` Y max 276 → 284, new `stepper_z position_max: 310`.
- **Buy:** nothing extra for the frame; belts ≈ 1.90 m per loop (5 m still enough).
- **Sim:** ALL CLEAR. 0/406 collision pairs, 0/18 blocked fasteners, 27/27 screw lengths, X/Y contact order OK, 0/25 gantry poses, belts clear. Plate 6 re-sliced: 1h 07m, 25 g.

## Rev 19.1 — remixed for hardware sold in Egypt
- **Inserts:** the E34M1 Front's 14 and Dual Horns' 1 insert holes are re-bored from Ø4.7 (5 mm Voron inserts, not sold locally) to Ø3.95 for Flux's M3 × 4.25 OD × 4 (SKU 25583), in `cad/e34m1_import.py` (fill + re-bore, nothing else changed). Our hotend mount's 10 insert holes match. All 33 inserts in the build are now the one Flux part.
- **Screws, all lengths Flux stocks:** E34M1's M3×6 (belt grabbers 4, horns 1) and our mount's side M3×6 become **M3×8**; the 4010's M3×14 become **M3×16**; E34M1's core M3×45 become **M3×40** (3.2 mm thread in the insert; the Rear Inlet's 2 mm flange has no room for a deeper head pocket). The X stops take an **M5×8 SHCS** (head 2 mm proud, 2.2 mm from the belts). The mount has 1.2 mm-walled tip bores past its side and fan inserts. The screw-length audit now also covers E34M1's own joints: 27/27.
- **Bowden cap:** no PC4-M10 fitting. The boss (now 11 mm tall) is split and clamps the 4 mm PTFE tube with an M3×12 + nut; it sits 2 mm higher so the hex key clears the deck screw heads.
- **Fix, Dual Horns placement:** they were 1.50 mm too low in Rev 19. Their 4 core-screw holes and their insert now line up with the Front and Rear Inlet. The hotend, 4010 and probe move up 1.5 mm with them (nozzle Z −32 → −30.5, still 0.96 mm below the horns), so the bed arms drop 1.5 mm (`ARM_RISE` 12 → 10.5). Klipper settings don't change.
- **Sim:** ALL CLEAR. 0/406 collision pairs, 0/18 blocked fasteners, 27/27 screw lengths, 0/25 gantry poses. Mass 175.5 g. Plate 5: 4h 52m, 88 g; plate 11: 5h 25m, 134 g.

## Rev 19 — E34M1 toolhead + own mounts
- **Toolhead is now [E34M1](https://github.com/jon-harper/E34M1)** (EVA 3 for Mercury One.1, © 2023 Jonathan Harper, CC BY-NC-SA 4.0), printed unchanged: Front (basic) + 2 belt grabbers, Top (sensorless, no endstop), Rear Inlet (single 5015), Dual Horns. `cad/e34m1_import.py` copies the print STLs and places them (ICP against E34M1's STEP assembly); licence in `stl/toolhead/e34m1/LICENSE`. The Rev 18 carriage block and body are retired (in git history).
- **Own parts (CC BY-NC-SA 4.0):** CR-10 **hotend mount** (heatsink 2× M3×16, 4010 on its face 4× M3×14, 4 side inserts for the Front's M3×6 side screws; goes up into the Front from below before the horns), **M12 probe mount** on the Front's ABL holes (2× M3×8, pinch M3×12 + nut), **Bowden cap** (PC4-M10, 4× M3×8 into the deck inserts). Toolhead inserts are now Voron-style M3 × 5 OD × 4 (14 Front + 10 mount); no more M4s.
- **Nozzle** (0, −34.64, −32) in the toolhead frame (was (0, −39, −44)): 12.15 mm below the frame top, 0.96 mm below the horns. **Probe offset** `x_offset: -35.0`, `y_offset: -14.86` (left-front; was +30, 0): the mesh now extrapolates the right ≈ 20 mm.
- **X stops:** the E34M1 Top is narrower than the old bumpers, so the MGN12H would run off the rail first. New **X stop blocks** (batch 6) bolt to the X beam's front face (M5×8 button head + T-nut); the Top's flat side hits them at nozzle X ±166.25 with 1 mm to the carriage and 11 mm of rail left. Klipper X is unchanged (−16.25 .. 315).
- **Y:** the Rear Inlet/5015 need more room at the rear: **Y rails moved 4.5 mm forward** (−160..+190) and the +Y stop moved to Y_beam 161.35 (1 mm off the rear stepper mounts). Nozzle Y reach −167.89..+126.21: **printable 300 × 294** (rear ≈ 6 mm strip of a 300 bed unreachable). Bed centred at Y −17.8; Klipper `position_endstop/max` 294.5, `position_min` 0, `mesh_max` 278, 276.
- **Z axis:** bed arms 12 mm taller (`ARM_RISE`), so the bed stays in the same place relative to the holders with the higher nozzle; only `z_bed_arm.stl` changed.
- **Mass 189.8 → 176.2 g**, CoM (−8.78, −24.37, 16.46).
- **Printing:** plate 5 = 9 parts, 4h 52m, 88 g, no supports; plate 6 = Y bumpers + X stop blocks, 59m, 21 g. 14 plates, 104 parts, 1487 g, 63h 07m.
- **Sim:** ALL CLEAR. 0/378 collision pairs, 0/17 blocked fasteners, 17/17 screw lengths, insertion sweeps clear (hotend mount up into the Front), X and Y stop contact order OK, 0/25 gantry poses, belt length variation 0.0039 mm. New checks: X stop-block contact order and clearances, X-joint to front tower gap at Y min (1.18 mm). The Manifold `min_gap` replaces trimesh closest-point queries.

## Rev 18 — compact 2-part toolhead (redrawn from scratch)
- **2 printed parts:** carriage block + one-piece body. The fan shroud and the 84 mm top plate are gone; the 4010 bolts to a **face plate on the body** (4× M3×16 into inserts) whose funnel feeds the fins. Cheeks to Y −36 (3 mm side exhaust slots) and a roof over the heatsink tie the funnel to the seat.
- **Hotend goes in from below** through the open heatsink bay (coupler through a Ø14 roof hole). Its 2× M3×16 and the belt-clamp M4s are driven through the 4010 bore with the fan off.
- **Belt clamp: 3× M4×12** at (0, +5) and (±5, −3), so every head passes the 4010 bore (was 4, two of them at X ±15). Carriage-block leg pockets moved outboard of the inserts.
- **Width 84 → 78 mm** (over the 5015 screw heads): 5015 1.2 mm inboard (X −36..−21) and 1 mm forward (YC −48.5), spine trimmed 0.3 mm clear of it; probe ring Ø19 → Ø18 with a 45° cone top (the pinch holds the probe). Bumpers ±42.5 → ±39.5, so **X travel ±162 → ±165** (stops ±166.25). Klipper `position_min/endstop` −16.25, `position_max` 315, `mesh_min` 15, 10; brush strip bed X −15..−1 (`brush_x` −8).
- **Printing:** every top face is on the spine-top plane or a 45° slope (seat ramp, face plate up to Z 38 with 45° shoulders, chamfered insert pads, roofed pinch ears), so the body needs only ≈ 68 mm² of support from the bed (the duct's front-left corner and small spots) plus tree supports on the model; still 0 support inside the duct. Plate 5: 2 parts, 3h 35m, 69 g (was 3h 53m, 82 g).
- **Lighter:** carriage block 27.7 → 21.5 cm³ (tapered bumper braces, hollow bumper pads, saddle underside pockets, thinner leg front wall), body + shroud 45.7 → 39.2 cm³. **Mass 202.5 → 189.8 g.** CoM (1.3, −29.4, 8.3) → (1.35, −29.4, 6.65): 1.7 mm lower; the ≤ 25 mm forward target was not met, because the nozzle stays at Y −39.
- **Stiffness** (body sections vs Rev 16 / Rev 17.1, nose-down): Y −24 1.41× / 0.86×, Y −28 0.95× / 0.74×, Y −31 1.77× / 0.78×. The heatsink seat ramp replaces the top plate.
- **Hardware:** −2× M3×8, −4× M3×18, −4 M3 nuts, −1 M4 insert, −1× M4×12; +4× M3×16, +2 M3 inserts (8 in the toolhead). 16 toolhead screws.
- **Sim:** ALL CLEAR. 0/230 collisions, 0/16 blocked fasteners, 16/16 screw lengths, all sweeps clear (new: hotend up from below, 4010 offer-up and M3×16, M4s through the fan bore, pinch nut drop-in), sealed duct (8.26 cm³), 0/25 gantry poses.

## Rev 17.1 — no cover
- **Front cover removed.** The 4010 now sits on a small **fan shroud** (the cover's funnel, faceplate and captive-nut pads, 5.5 cm³ instead of 22.2). Its cheeks locate it on the heatsink; 2 top tabs with M3 inserts take 2× M3×8 down through the top plate. The 4010 screws (4× M3×18) are reachable from the front at any time.
- **Body:** magnet bosses removed, 2 clearance holes added in the top plate, and the top plate's front edge trimmed from Y −74.6 to −67.5 (1 mm ahead of the 4010). 42.9 → 40.2 cm³. The 5015's lower ear boss now needs 4 mm² of tree support from the bed.
- **Hardware:** −4 magnets; +2× M3×8, +2 M3 inserts. 19 toolhead screws.
- **Belt service:** 2× M3×8 out from the top, slide the fan shroud forward, then the heatsink's 2× M3×16 and the 4 M4s as before.
- **Mass 222.3 → 202.5 g**, CoM (1.4, −32.3, 8.7) → (1.3, −29.4, 8.3). The hotend, 5015 intake and probe are now exposed.
- **Plate 5:** 3h 53m, 82 g (was 4h 51m, 106 g); still 0 support inside the duct.
- **Sim:** ALL CLEAR. 0/299 collisions, 0/19 blocked fasteners, 19/19 screw lengths, all sweeps clear (including the shroud slide-on and its M3×8).
- X travel, probe offset, the duct and the Klipper settings are unchanged.

## Rev 17 — sleek 3-part enclosed toolhead
- **3 printed parts instead of 6, no longer modular:** carriage block, one-piece **body** (toothed belt-clamp spine, top plate, heatsink seat, M12 probe ring, 5015 seat, U duct) and a **front cover**. Our own geometry, styled after enclosed production toolheads: an R5 rounded front shell with no visible brackets or screw heads on the sides. MODULES.md is gone.
- **Cover:** carries the 4010 and its funnel onto the heatsink, with intake grilles for the 4010 (front) and the 5015 (left). It slides on from the front, is located by the funnel cheeks and the top plate, and is held by 2 magnet pairs (4× 6×3 mm). The R5 edges are chamfered to 45° at the front face, so it prints face down.
- **5015 upright inside the cover** (left, intake facing −X), blowing down into a **two-sided U duct** in the body. The left jet is 12 × 3 mm and the right 14 × 3 mm, both 16.2 mm from the nozzle. They fire at 25.7° / 24.4° and aim 2.6 / 2.0 mm below the tip. Lowest point 1.85 mm above the tip (Rev 16: 1.82); 2.75 mm from the heater block (3.12). The duct is sealed (8.37 cm³ cavity, walls ≥ 1.55 mm, 0 leaks in 58 sections).
- **Probe moved to the right:** X +30 (`x_offset: 30.0`), clamped in a ring in the body. Probe reach is now X −132..+192, so `bed_mesh` extrapolates the left 18 mm instead of the right 17.5 mm. The probe no longer passes over the nozzle brush.
- **X travel ±165 → ±162** (wider shell; stops at ±163.25). Klipper `position_min/endstop` −13.25 and `position_max` 312; the brush strip is now bed X −12..−1 (`brush_x` −6.5).
- **Hardware:** heatsink 2× M3×16 into 2 body inserts (was 2× M3×25 through the fan mount); 4010 4× M3×18 + nuts in the cover; 5015 2× M3×18. Gone: 11× M3×10 (1 left, probe pinch), 2× M3×25, 10 M3 inserts (14 → 4). New: 4× 6×3 mm magnets. 17 toolhead screws (was 27).
- **Belt service:** cover off (magnets), hotend off (2× M3×16), then the 4 M4s are reachable through the body's channels.
- **Stiffness** (spine sections, Rev 17 vs Rev 16): Y −28: nose-down 1.29×, sideways 1.26×; Y −31: 2.28× / 1.38×; heatsink seat (Y −33.5): 7.5× / 21×, because the seat is now part of the body instead of a bolted plate.
- **Mass 222.3 g** (+20 g), CoM (1.4, −32.3, 8.7): about 10 mm further forward and 4.5 mm higher. That's the cost of the shell; the CoM is now on the nozzle's X line (was −1.4).
- **Printing:** plate 5 = 3 parts, 4h 51m, 106 g (was 3h 34m, 75 g). The body prints upside down with Tree Slim supports on the model. The slicer adds a **support blocker inside the duct** (`stl/toolhead/slicer/`; the G-code audit found 0 support moves in the cavity, versus thousands without it). `cad/slice_extras_x1c.py` can now re-slice single plates and rebuild the summary/zip (`0` = summary only).
- **Viewer:** creased normals (flat faces shade flat). The toolhead renders now come from the viewer (`cad/render_toolhead.py`, Playwright).
- **Sim:** ALL CLEAR. 0/299 collisions, 0/17 blocked fasteners, 17/17 screw lengths, all insertion sweeps (including cover slide-on) clear, 0/25 gantry poses. New checks: cover-to-hotend/blower/probe gaps, the U duct's sections, and the probe reach on both sides of the bed.

## Rev 16 — belt service without stripping the toolhead
- The **probe mount bolts to the heatsink mount** (2× M3×10 into a new left tab, X −21..−12, Y −31.2..−26.6, Z 6..38), not the spine. The probe post is in front of the tab.
- **Belt service:** undo the heatsink mount's 4× M3×10 → hotend, fan mount, 4010, probe mount and probe come off as one unit on their wires → all 4 M4 clear (sim: `M4_core_*` checked with the carriage block, core, blower mount, duct and 5015 still on). Was: 3 modules apart + `PROBE_CALIBRATE`.
- The probe stays registered to the nozzle, so no probe recalibration after belt work.
- Spine inserts 6 → 4 (the 2 moved into the heatsink mount; total unchanged). Heatsink mount 8.0 → 9.2 cm³, probe mount 4.8 → 3.8 cm³.
- Full M4 access with every module fitted was studied: below Z ≈ 20 the hotend, 4010 and fan mount block every line from the front, and above Z 20 the leg is only 5.85 mm deep (MGN12H behind), too thin for M4 inserts. A wedge clamp would avoid that but is unproven in PETG; not done.
- Mass 202.4 g, CoM (−1.4, −22.3, 4.2). **Sim:** ALL CLEAR. 0/250 collisions, 0/27 blocked fasteners, 27/27 screw lengths, 0/25 gantry poses.

## Rev 15.1 — print-ready fixes
- **Screw tips:** 3 joints bottomed out. The shelf M3×10 (into the carriage-block leg) and the duct M3×10 (into the blower-mount arm) now have Ø3.2 tip-clearance bores past the inserts. The 5015 ear screws are M3×18 (M3×20 bottomed); the 4010 screws are M3×18 (M3×16 engaged only 2 mm of the nut).
- **Sim:** new full-length screw audit (shank vs every printed part + thread engagement ≥ 3 mm insert / 5 mm M4 / full nut), 27/27 OK. Rev 15 failed 4 of them.
- **Harness tie-down:** 2 zip-tie slots + tunnel in the carriage block's top (X 11/19), 1.45 mm from the clamp face. Still 0 support.
- **All PETG-HS:** the whole build, including the fan mount, duct and blower mount, is PETG-HS on one plate 5. The trade-off near the heater block is covered by the mandatory silicone sock, a 1 h / 250 °C sag check (BUILD_KIT 7a) and a spare duct.
- **Check drawing** [`docs/img/toolhead_check_dims.png`](docs/img/toolhead_check_dims.png) and **acceptance tests** (BUILD_KIT 7a): prototype fit, cooling coupon, tip deflection, hotend stack.
- Hardware: M3×18 ×6 new; M3×20 8 → 6; M3×16 8 → 4.

## Rev 15 — no top plate
- The core's **top plate, right brace, key tab, windows and zip-tie slots are gone**. The core is a flat toothed spine: 18.2 → 11.8 cm³, prints on its front face, 10 mm tall, no supports.
- **Heatsink mount** bolts flat to the spine with 4× M3×10 (X ±7, Z 26/34) and is widened to the right (X −12..21) into the old brace space. It prints on its spine-side face, 6.4 mm tall, no supports (8.0 cm³).
- **Probe mount** bolts with 2× M3×10 into the spine (X −16, Z 25/34).
- The 3 vertical M3×8 are gone; M3×10 goes 8 → 11. Inserts unchanged in number (they moved into the spine).
- Stiffness vs Rev 10 (Y −28 / −31, bonded): nose-down 1.25× / 1.23×, sideways 1.33× / 1.31× (Rev 14: 1.27/1.14, 1.30/1.15). Without the widening, sideways would have been 0.73×.
- Mass 202.4 g, CoM (−1.3, −22.3, 4.2). Plate 5: 3h 52m → 3h 32m, 79 → 75 g.
- **Sim:** ALL CLEAR. 0/250 collisions, 0/27 blocked fasteners, 0/25 gantry poses.

## Rev 14 — one-way duct from the right
- The part-cooling duct is now a single path on the right of the hotend: forward from the 5015 outlet, down to the block's bottom at the nozzle line, then left into one 18 × 3 mm jet (54 mm², was 2 × 42 mm²). Measured: 26.2°, 2.95 mm below the tip, 2.3 mm under the block, 3.12 mm from it; lowest point 1.82 mm above the tip; sealed, wall ≥ 1.07 mm.
- Duct 6.6 → 3.6 cm³; support 458 → 32 mm², bed contact 72 → 134 mm². Plate 5: 4h 22m → 3h 52m, 85 → 79 g.
- Fixing: 2× M3×10 through the lengthened blower-mount arm (the ear-2 tab and the rear branch are gone).
- Trade-off: cooling comes from one side, so left-facing overhangs get less air than with the front + rear pair.
- Mass 205.7 g, CoM (−1.3, −22.7, 4.7).
- **Sim:** ALL CLEAR. 0/250 collisions, 0/27 blocked fasteners, 0/25 gantry poses.

## Rev 13 — simpler prints
- **Blower mount is a flat shelf.** The rear plate and carriage flange (left over from the Rev 10 rear blower) duplicated the 2 leg screws, so they were removed. 21.5 → 12.4 cm³, 51.5 → 13 mm tall, no supports. The carriage block's flange pocket is filled (no supports now). Shelf check: I ≈ 1,900 mm⁴, first mode ≥ 500 Hz, joint margin ~200×.
- **Probe mount prints ring-down** (as installed): support 220 → 5 mm², bed contact 50 → 275 mm².
- **Fan-mount towers removed:** the 2 heatsink screws hold it, as in Rev 11 (−2 M3×8, −2 inserts).
- Duct: a 15° orientation search found nothing better that still sits stably on the bed; unchanged.
- Toolhead support area 1,332 → 478 mm²; plate 5 5h 03m → 4h 22m, 99 → 85 g (most of it the duct). Mass 208.1 g, CoM (−1.4, −22.9, 4.1).
- **Sim:** ALL CLEAR. 0/250 collisions, 0/26 blocked fasteners, 0/25 gantry poses.

## Rev 12.1 — board upright removed
- The toolhead-board upright (ex-W plate) and the rear cap that carried it are gone. The blower mount is now 21.5 cm³ and 51.5 mm tall on the bed; 4 optional inserts dropped.
- Mass 217.4 g (−9.2 g), CoM (−1.1, −21.5, 4.8): 1.9 mm lower.
- **Sim:** ALL CLEAR. 0/250 collisions, 0/28 blocked fasteners, 0/25 gantry poses.

## Rev 12 — six modular parts
- The toolhead is now 6 modular parts, renamed for what they do:

  | Rev 11.1 | Rev 12 | STL |
  |---|---|---|
  | P1a + P1b core | **Top mount** (2-piece belt clamp kept) | `top_mount_carriage_block`, `top_mount_core` |
  | H | **Heatsink mount** | `heatsink_mount` |
  | P2 | **Heatsink fan mount** | `heatsink_fan_mount` |
  | PR | **Probe mount** | `probe_mount` |
  | P4 + W | **Blower mount** | `blower_mount` |
  | P3 | **Part-cooling duct** | `part_cooling_duct` |

- **W plate merged into the blower mount.** The board upright (NEMA17 31 mm pattern, cable window, zip-tie slots) is now printed on the blower mount. That drops 2 M3×8 and 2 cap inserts; the mount is 30.6 cm³ and 93.5 mm tall on the bed.
- **Fan mount fixed to the top mount.** Two towers (X −4..4 and 10.5..16.5) rise from the faceplate to 0.2 mm under the top plate; 2× M3×8 go down through the plate into inserts. The towers keep the tool paths to the heatsink-mount and probe-mount spine screws clear.
- Plate 5 holds all 7 toolhead STLs; plate 6 holds only the Y bumpers.
- Mass 226.6 g, CoM (−1.1, −19.9, 6.8). Section stiffness unchanged.
- **Sim:** ALL CLEAR. 0/250 collisions, 0/28 blocked fasteners, 0/25 gantry poses.

## Rev 11.1 — redundancy cleanup
- **RB merged into the core.** The right brace was a module only in name: 2 screws and 2 inserts for a 1.5 cm³ part that is never swapped. It is now part of P1b core.
- **H key.** A 1 mm tab under the top plate sits in a pocket in H's top face (0.2 mm clearance). The nozzle's side loads are carried by geometry, not screw friction. Section stiffness at Y −28 / −31, all parts bonded, vs Rev 10: nose-down 1.27× / 1.14×, sideways 1.30× / 1.15×.
- **P4 lighter.**
  - The left side rib was not attached to the plate, so it was removed. The sim passed with or without it.
  - The shelf is now an open ribbed frame; the 5015's top face is closed, and the blower hangs from its ears.
  - Two more rear-plate windows.
  - P4 went from 30.6 to 22.7 cm³. Moving mass went from 232.8 to 225.3 g; CoM is now (−1.1, −19.8, 6.6).
- **Screws.** PR's spine screw, the shelf, P3 and the probe pinch all use M3×10. The toolhead no longer uses M3×12. M3 inserts: 17 → 15 (plus 4 on W).
- **Repo.**
  - Removed the pre-Mercury toolchain (`cad/gantry.py`, `cad/build.py`, `cad/simulate.py`, `cad/source/`).
  - Removed the duplicate shim generator and STL.
  - Removed dead code and unused parameters.
  - History moved here.
- **Sim:** ALL CLEAR. 0/273 collisions, 0/28 blocked fasteners, 0/25 gantry poses.

## Rev 11 — modular toolhead, low flat blower, dual-jet duct
- P1b split into a **core** (spine, belt teeth, top plate) and bolt-on modules: H (hotend), PR (M12 probe) and RB (right brace). (The interface spec, MODULES.md, was removed in Rev 17.)
- The 5015 lies flat, intake down, on **P4 (blower shelf)** under the beam at Z −28.5..−13.5. Its bottom is 15.5 mm above the nozzle tip. Rear edge at Y 25.4, 5.0 mm clear of both stepper bodies.
- **P3 dual-jet:** front and rear jets at 26.2°, aimed 2.95 mm below the Volcano tip. Sealed, 6.8 cm³ air path, wall ≥ 1.04 mm. Lowest point 1.82 mm above the tip; 3.08 mm from the block.
- **W connector plate** on P4's rear cap, with a NEMA17 31 mm pattern.
- Mass about 233 g (+21 g). CoM 8.9 mm lower than Rev 10.
- V6 dropped: it would leave only 7 mm under the blower.
- Sim: 0/297 collisions, 0/30 blocked fasteners.

## Rev 10 — rear blower
- The 5015 moved from P1b's right-side flange to a rear bracket, P4. It hung upright behind the carriage, above the rear stepper mounts (1.25 / 1.5 mm corner margin).
- P3 ran behind and under the beam into a 25° chute, aimed 2.7 mm below the tip.
- The X bumpers became symmetric (±39.5), giving X travel of ±165 mm.
- CoM moved from Y −28.9 to −17.0; mass about 212 g.

## Rev 9 / 9.1 — two-part body
- The body was split at the belt plane:
  - **P1a** (carriage block) bolts to the MGN12H; the flat face of its leg clamps the belts.
  - **P1b** carries the GT2 tooth channels and the hotend, and fastens with 4× M4×12 into heat-set inserts (5.75 mm thread engagement). A top lip carries the weight.
- Belts can be re-seated without removing P1a.
- Rev 9.1: leg pockets (−3.9 cm³), and heatsink screws into M3 inserts instead of nuts.

## Rev 8 — stiffness
- Closed-box P1 with a 5 mm top plate tying the spine, heatsink mount, blower flange and probe column together.
- Bumpers braced into the body.
- Exhaust baffle behind the heatsink.
- Nose-down section stiffness ×4.2 / ×3.8 (at Y −28 / −31); sideways ×1.2–1.6.

## Rev 7 — CR-10 hotend
- Mounts the existing CR-10 heatsink, bimetal heatbreak and Volcano. The heatsink bolts flat with 2× M3×25, which also hold P2 (the 4010 funnel shroud).
- Nozzle tip kept at Z −44.

## Rev 6 and earlier
- **Rev 6:** P3 lowered 1.2 mm for the Volcano.
- **Rev 5:** P2's V6 screw heads separated from the 4010 nuts along Y; fixed the flat-top hex nut slots (`hex_prism_y`).
- **Rev 4:**
  - P3 elbow sealed; checked with a 3D plugged-cavity test.
  - 25° aiming chute.
- **Rev 3:**
  - Airtight P3.
  - Inboard Y homing bumpers, so the X-joint hits before the MGN12H carriage (checked by a real-STL contact sweep).
  - Bed-centering and probe-reach analysis.
  - +X bumper extended past the blower screw heads.
