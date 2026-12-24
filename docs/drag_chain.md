# Drag chain (Open Drag Chain 22.5 + 2 printed parts, optional, 300 build)

omar's ask (2026-12-24): "Redesign the start of the chain to be an L shape that works for routing cables thru the back of a dardexy", with a123qwertz567's [Open drag chain optimized for printing](https://www.printables.com/model/220142) (Printables 220142). It replaces the rear split-loom arm (batch 7) as the toolhead cable path, on the hex toolhead.

The chain itself (links and both end pieces) is **not in this repo**. It is licensed **CC BY-NC-SA 4.0** by a123qwertz567: download the **22.5** folder from Printables and print it unchanged. This repo adds two new parts that bolt to its end pieces through their two floor holes; none of the chain's geometry is copied into them.

Generator: [`cad/drag_chain.scad`](../cad/drag_chain.scad) (OpenSCAD 2026, Manifold backend). Scene builder for checks: [`cad/drag_chain_scene.py`](../cad/drag_chain_scene.py) (needs the downloaded STLs). STLs: [`stl/drag_chain/`](../stl/drag_chain/), print files plus `*_installed.stl` in printer coordinates.

![drag chain on the toolhead](img/drag_chain.png)

## What to print

| Part | From | Count | Size, volume | Print | Hardware |
|---|---|---|---|---|---|
| L start | `drag_chain_start.stl` (this repo) | 1 | 38 × 40 × 154 mm, 29.4 cm³ | arm top on the bed, no supports | **2× M5×10** + 2 M5 T-nuts in the **rear** slot of the rear top X 2020, 15 mm each side of X 40 |
| Toolhead mount | `drag_chain_toolhead_mount.stl` (this repo) | 1 | 69 × 62 × 12 mm, 20.1 cm³ | pad top on the bed, no supports. The two carriage screw holes start with a 0.3 mm layer: push the screw or a 3 mm drill through it | **2× M3×16** replace the two rear carriage `M3×8` (same 3.0 mm thread in the MGN12H) |
| Chain link | `chain_link_225.stl` (Printables) | **28** | 22.5 × 13.4 × 26 mm | as the designer says: no supports, 0.2 mm layers | 1.75 mm filament pieces close the chain |
| Start end piece | `chain_link_225_end_female.stl` (Printables) | 1 | | | 2× M3×8 up through the L's arm into M3 nuts |
| Toolhead end piece | `chain_link_225_end_male.stl` (Printables) | 1 | | | 2× M3×8 down through the mount into M3 nuts |

Section: 12.75 × 10.9 mm inside, 22.5 × 13.4 mm outside, open on one side. Check your bundle (heater, thermistor, 4010, 5015, probe) fits 12.75 × 10.9 mm.

## How it runs

Measured from the downloaded STLs: pitch 15.85 mm, and each joint bends from straight to 44°, toward the open side only. Z is the toolhead frame (Z 0 = bottom of the X beam, frame top = −19.85). Y is the frame Y (+Y = rear). The chain runs in the plane X 40, beside the hotend and its PTFE tube.

- **Toolhead end (bottom run):** the male end piece sits on the mount's side arm at Z 47–60, beside the hex toolhead, and the chain leaves it toward the **front**.
- **Loop:** it turns **up** in front of the toolhead, 5 joints at about 36°, 49 mm from run to run.
- **Start (top run):** it comes back at Z 96–110 to the female end piece under the L's arm, just in front of the rear 2020 (end piece tabs at Y 188).
- **Cables out the back:** the end piece's tail opens toward the rear. The cables go through a window in the L's leg into a chute on its back and drop down behind the rear top 2020, to the rear panel's cable slot. Three zip-tie slots on each side of the chute hold them.
- **Everything stays inside the enclosure:** nothing passes Y 236 (rear panel inner face at 256) or Z 115 (lid underside at 130). The loop's front edge goes from about Y −216 (X beam at the front stop) to about Y −67 (X beam at the rear stop); the door's inner face is at Y −234.

## Fitting

1. Print 28 links and the two end pieces from Printables. Snap the chain together and close each joint with a piece of 1.75 mm filament, as the designer describes.
2. Bolt the male end piece onto the mount: 2× M3×8 down through the end piece floor into M3 nuts in the hex pockets under the arm. Its open side faces down, its tabs face the front.
3. Swap the two rear carriage screws for `M3×16`, through the mount's bosses into the counterbores.
4. Bolt the L to the rear face of the rear top X 2020 with its leg at X 21–59 (centre 40 mm right of the frame centre), 2× M5×10 into T-nuts in the rear slot. This is beside the enclosure's centre standoff on that rail.
5. Bolt the female end piece under the L's arm: 2× M3×8 up through its floor into M3 nuts in the arm's top. Its open side faces down, tabs to the front.
6. Join the chain's ends to both end pieces so the loop is at the front and turns up. Lay the cables in from the open side, out of the start end piece's tail and through the L's window, then down the chute.

## Checks done (CAD only)

- Chain joints from the STLs: two links bent 0–44° don't overlap. Overlap starts at 45°, and below 0° (the chain doesn't bend the other way).
- Full 28-link chain in 6 positions (X beam at Y 148, 84, 21, −42, −106, −137), toolhead at X 0: no overlap between any two pieces, or between the chain and the hex toolhead, the X beam, the rear top 2020 or the enclosure's centre standoff.
- L start and toolhead mount against the chain, each other, the toolhead, the X beam, the rail and the standoff: 0 mm³ in all 6 positions. The end pieces only touch their part's face.
- Overhang scan of the 2 print files: nothing starts in the air. The flat down-facing areas are bridges (cable window 12.8 mm, nut pocket roofs, zip-tie slots 4 mm, the 6.5 mm screw-hole layers) and 45° faces.

## Not checked, and what to watch

- **X travel:** the chain bends only front to back, in the plane X 40. When the toolhead moves to X ±155 mm, the toolhead end moves sideways and the chain has to twist. Expect it to rub at the sides. Mounting the toolhead end on the X beam, with a short loose cable loop to the toolhead, would avoid this.
- **Not sliced in OrcaSlicer or printed.** Weights from volume in PETG: L start about 37 g, mount about 25 g, 28 links and 2 end pieces about 83 g.
- **The L is 154 mm tall** when printed upside down. It fits a 300 mm bed but stands tall and thin; it can lie on its side with supports instead.
- **Sag:** the designer notes the chain sags a little when it hangs in the air. The top run is up to 24 links long, held only by the one-way joints.
- **Fit of the end pieces:** their two floor holes (Ø4, 10 mm apart) are measured from the STLs; the M3 screws and nuts are not test-fitted.
- **200 build:** these positions are for the 300 build only.
