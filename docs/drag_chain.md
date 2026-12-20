# Drag chain (3 parts, optional, 300 build)

omar's ask (2026-12-20): a drag chain from the toolhead to the back, made of an end holder on the two rear carriage screws of the toolhead's top deck, one link printed over and over, and an L-shaped start bolted to the 2020 at the back with a horizontal arm at the top. It replaces the rear split-loom arm (batch 7) as the toolhead cable path. Generator: [`cad/drag_chain.scad`](../cad/drag_chain.scad) (OpenSCAD 2026, Manifold backend). Scene builder for checks: [`cad/drag_chain_scene.py`](../cad/drag_chain_scene.py). STLs are in [`stl/drag_chain/`](../stl/drag_chain/): print files, plus `*_installed.stl` in printer coordinates.

![drag chain on the toolhead](img/drag_chain.png)

## Layout

- **Moving end (low):** the end holder sits on the `hex_plate` deck (top at Z 43) and carries the chain's bottom run at Z 50–64, just above the toolhead. The chain leaves the holder toward the back.
- **Loop at the back:** the chain turns up behind the toolhead and comes forward again 44 mm higher (top run at Z 94–108).
- **Fixed end (high):** the start's leg is bolted to the rear top X 2020 at the centre. Its arm runs forward 3.5 mm above the top run, and its tip holds the chain's last pin at frame Y 15, the middle of the travel.
- **Cables:** they run inside the chain. They leave it through the open joint just behind the start's tip and go along the top of the arm and down the back of the leg, with zip ties through the tunnels.

Z here is the toolhead frame (Z 0 = bottom of the X beam, frame top = −19.85). Y is the frame Y (+Y = rear).

| Position | Holder pin Y | Loop | Top run length | Bottom run length |
|---|---:|---|---:|---:|
| X beam at front stop (−133.25) | −109.25 | ≈ 39 | ≈ 24 | ≈ 149 |
| X beam at rear stop (160.85) | 184.85 | ≈ 186; rear edge ≈ 215, 5 mm in front of the leg (Y 220) | ≈ 171 | ≈ 2 |

## Parts

| Part | File | Qty | Volume | Print | Hardware |
|---|---|:---:|---:|---|---|
| End holder | `drag_chain_end_holder.stl` | 1 | 7.99 cm³ | upside down (flat top on the bed), no supports | **2× M3×12** replace the two rear `M3×8` of the carriage; same 3.0 mm thread in the MGN12H |
| Chain link | `drag_chain_link.stl` | **12** (11 + 1 spare) | 2.63 cm³ each | bottom bar on the bed, no supports | none (snap pins) |
| Start (L) | `drag_chain_start.stl` | 1 | 110.4 cm³ | on its side, 243 × 163 mm, with a **break-away pad** under the tip (snap it off) | **3× M5×10** + 3 M5 T-nuts: 2 into the rear face, 1 into the top face of the rear top X 2020 |

Chain section: 15 × 10 mm inside, 23.6 × 14 mm outside, 22 mm pitch, Ø4 pins in Ø4.3 holes. The chain bends up to about 65° per joint (22 mm pin radius at 60°) and only one way: it stops about 1° short of straight in the other direction, so both runs stay straight and the cable inside bends no tighter than 15 mm. These are defaults, not measured on your cables. Check your bundle (heater, thermistor, 4010, 5015, probe) fits 15 × 10 mm.

Material: PETG-HS (Patron), 0.20 mm layers, 4 walls. Not sliced: total about 122 cm³ of solid volume. Expect about 100 g of filament at 40 % infill.

## Fitting

1. Snap the 11 links together: push a link's narrow end (pins) into the next link's wide end from the open side. A ramp on the inside of each wide plate guides the pins into the holes.
2. Swap the two rear carriage screws (beam side) for `M3×12`, through the end holder's bosses into the counterbores. Tighten before you snap on the last link, which covers the screw heads.
3. Bolt the start to the rear top X 2020 at X 0 (centre): leg against the rear face, lip on the top face.
4. Snap the first link onto the start's tip, the last one into the end holder, and thread the cables through.

## Checks done (CAD only)

- Joints: two links, the holder with a link and the start's tip with a link, each bent 0–64° in steps: no overlap. Overlap starts at about 65° and below −1° (the stops).
- End holder vs `hex_plate`, `hex_clamp`, `hex_cover`, `hex_duct` (installed STLs): 0 mm³ (it sits on the deck and in the two counterbores).
- Full chain in 6 positions (X beam at Y −97 to +123, loop joints 30/60/60/30°): no overlap between any two links, links and toolhead, links and the X beam or rear 2020, holder and start. The first loop joint lifts the outer corners 2.8 mm, so the arm sits 3.5 mm above the top run.

## Not checked, and what to watch

- **X travel:** the chain bends only front to back, in the plane X 0. When the toolhead moves to X ±155 mm, the chain has to bend sideways about 155 mm over a 25–170 mm free length. Expect it to twist and rub at the sides, worst at the front corners. The usual fix is a second chain along the X beam.
- **Top run sag:** the top run hangs from the start's tip, with nothing under it. Expect it to sag toward the bottom run on long top runs (toolhead at the back). There is 30 mm between the runs.
- **PTFE:** the Bowden tube comes straight up out of the heatsink. It must bend forward or to the side under Z 94, or it hits the top run and arm when the toolhead is behind the middle.
- **Enclosure:** the arm top is at Z 123.5, 143 mm above the frame top. Check the lid and the rear standoffs before you fit the enclosure.
- **200 build:** these positions are for the 300 build only.
- Snap fit, pin clearance and stops are not printed or test-fitted.
