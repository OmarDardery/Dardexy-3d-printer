# Drag chain (3 small parts, optional, 300 build)

omar's ask (2026-12-20): "3 small stls, start, end, and the chain which will be printed as much as it takes to get the length of the wires". The end sits on the toolhead's top deck under the two rear carriage screws. The start is a small bracket on the rear top X 2020. It replaces the rear split-loom arm (batch 7) as the toolhead cable path. Generator: [`cad/drag_chain.scad`](../cad/drag_chain.scad) (OpenSCAD 2026, Manifold backend). Scene builder for checks: [`cad/drag_chain_scene.py`](../cad/drag_chain_scene.py). STLs are in [`stl/drag_chain/`](../stl/drag_chain/): print files, plus `*_installed.stl` in printer coordinates.

![drag chain on the toolhead](img/drag_chain.png)

## The 3 STLs

| Part | File | Size | Print | Hardware |
|---|---|---|---|---|
| Start | `drag_chain_start.stl` | 52 × 24 × 40 mm, 24.0 cm³ | foot on the bed, no supports | **2× M5×10** + 2 M5 T-nuts into the top slot of the rear top X 2020, at X 0 (the centre) |
| End | `drag_chain_end_holder.stl` | 32 × 36 × 26 mm, 8.0 cm³ | flat top on the bed, no supports. The two screw holes start with a 0.3 mm layer: push the screw or a 3 mm drill through it | **2× M3×12** replace the two rear carriage `M3×8` (same 3.0 mm thread in the MGN12H) |
| Link | `drag_chain_link.stl` | 24 × 36 × 14 mm, 2.6 cm³ | bottom bar on the bed, no supports | none (snap pins) |

## How many links

Each link adds **22 mm** of chain. Print as many as your cables need. The chain has to reach from the start to the end with the toolhead at the front stop, plus the loop:

- **Minimum 18 links** (396 mm of chain) for the full Y travel. I suggest 19 for a little slack.
- Each extra link moves the loop 11 mm further back.

The cables inside should be about 100 mm longer than the chain, so they can bend around the loop and reach the hotend and the board.

## Layout

Z is the toolhead frame (Z 0 = bottom of the X beam, frame top = −19.85). Y is the frame Y (+Y = rear).

- **End (top run):** the chain leaves the end holder toward the back at Z 50–64, just above the toolhead.
- **Loop:** it turns down behind the printer, 44 mm from run to run.
- **Start (bottom run):** it comes forward at Z 6–20 to the start bracket's pin at Y 212, over the rear 2020, and never reaches the X beam (rear face at most Y 171).
- **Both runs stay straight on their own:** each joint bends only toward the loop and stops about 1° short of straight the other way, so neither run needs a tray.
- **The loop sticks out behind the frame:** with 18 links its back edge goes from about 25 mm (toolhead at the front) to about 170 mm (toolhead at the back) behind the rear 2020. It passes between the two rear motors, at the centre.

Chain section: 15 × 10 mm inside, 23.6 × 14 mm outside, Ø4 pins in Ø4.3 holes, up to about 65° per joint (22 mm pin radius). Check your bundle (heater, thermistor, 4010, 5015, probe) fits 15 × 10 mm.

## Fitting

1. Snap the links together: push a link's narrow end (pins) into the next link's wide end from its open side. A ramp on the inside of each wide plate guides the pins in.
2. Swap the two rear carriage screws for `M3×12`, through the end's bosses into the counterbores, before you snap on the last link.
3. Bolt the start to the top of the rear top X 2020 at the centre (its foot reaches 4 mm in over the rail's inner edge).
4. Snap the chain onto the start's pins and the end's holes so the loop is behind the printer and the chain bends down at the back. Thread the cables through.

## Checks done (CAD only)

- Joints: two links, the end with a link and the start with a link, each bent 0–64°: no overlap. Overlap starts at about 65° and below −1° (the stops).
- End vs `hex_plate`, `hex_clamp`, `hex_cover`, `hex_duct` (installed STLs): 0 mm³.
- Full 18-link chain in 4 positions (X beam at Y −98 to +122): no overlap between any two links, or with the toolhead, the X beam, the rear 2020, the end or the start.
- Overhang scan of the 3 print files: no part starts in the air. The only flat down-facing areas are bridges (link top bar 15 mm, end tunnel 15 mm, the 6.5 mm screw-hole layers) and the pins.

## Not checked, and what to watch

- **Not sliced in OrcaSlicer or printed.** Weights from volume: start about 30 g, end about 10 g, link about 3.3 g each (18 links ≈ 60 g).
- **X travel:** the chain bends only front to back, in the plane X 0. When the toolhead moves to X ±155 mm, the chain has to bend sideways. Expect it to twist and rub at the sides.
- **PTFE:** the Bowden tube comes up out of the heatsink in front of the end holder. Route it forward or to the side.
- **Enclosure:** the loop sticks out up to 170 mm behind the rear 2020, so it doesn't fit inside the enclosure's rear panel.
- **200 build:** these positions are for the 300 build only.
- Snap fit, pin clearance and stops are not test-fitted.
