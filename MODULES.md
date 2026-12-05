# Toolhead Modules — Interface Spec (Rev 11.1)

The toolhead is a fixed **core** (P1a carriage block + P1b core + P4 blower shelf) with 2 bolt-on **modules**: H (hotend) in the centre slot and PR (M12 probe) in the left slot. The right side is a fixed brace, part of the core (it was the RB module in Rev 11). A module that keeps to the envelope and fixings below fits without touching the core. Source: [`cad/mercury_toolhead.py`](cad/mercury_toolhead.py) (`build_p1`, `build_p3`, `build_p4`, `build_w`).

## Frame

Local toolhead frame, mm:
- Origin is the X-beam centre: X along the beam, +Y to the rear, Z = 0 at the beam's bottom face.
- Beam: Y ±10, Z 0..20.
- Nozzle: X 0, Y −39; Volcano tip at Z −44.
- Volcano block: X ±11.5, Y −47..−31, Z −39..−19.

## Core datums

| Datum | Value |
|---|---|
| Spine front (module bearing face) | **Y −26.6**, X ±22, Z −8.5..33 |
| Top plate | X ±21, Y −58..−26.6, **underside Z 33**, top Z 38 |
| Module insert | M3 heat-set, Ø4.0 × 4.6 deep (Flux 25583) |
| Clearance hole | M3, teardrop when horizontal |
| H key | A tab under the top plate (X −4..4, Y −31.2..−28.2, 1 mm tall) sits in a pocket in H's top face, with 0.2 mm clearance per side. It locates the hotend module in X and Y, so the nozzle's side loads don't rely on screw friction. H still prints flat on its top face. |

## Slots

| Slot | Envelope (X / Y / Z) | Horizontal fixing (into spine) | Vertical fixing (down through top plate) | Default module |
|---|---|---|---|---|
| **Centre (H)** | X ±12 / Y −33..−26.6 / Z 0..33 | 2× M3×10 at (X ±7, Z 26) | 2× M3×8 at (X ±8, Y −29.8), insert in the module | `h_hotend_module` |
| **Left** | X −21..−13 / Y −34.5..−26.6 / Z ≤ 33 | 1× M3×10 at (X −16, Z 25), head counterbored 2 mm | 1× M3×8 at (X −17, Y −30.5), insert in the module | `pr_m12_probe_module` |

The right side (X 13..21, Y −34.5..−26.6) is solid core: nothing bolts there.

Rules:
- The **spine inserts belong to the core**; the module carries a clearance hole. The vertical screw goes through the top plate into an insert in the module's top face.
- The module bears on the spine front and against the top-plate underside. Both screw directions together resist the hotend's nose-down moment.
- A replacement H needs the key pocket: X −4.2..4.2, Y −31.4..−28.0, 1.3 mm deep from its top face.
- Keep out of the H spine screw heads (X ±7, Z 26, Ø5.5 forward of Y −33) and the 4 M4 heads (X 0 Z 5/15, X ±15 Z −2.5); these are driven before the modules go on.
- Forward of the envelope (Y < −34.5), a module may grow as far as it needs, as long as it stays clear of:
  - P3: the front jet runs at X 8..22, Z −35..−25.
  - The 4010/P2: Y −64.5..−51.
  - The X-bumper strike faces at X ±39.5.
- Re-run `cad/mercury_simulate.py` after any change: it must stay ALL CLEAR.

## Hotend (H) interface

- Heatsink face (Y −33): 2× M3 inserts at (X ±7, Z 6) for the 2× M3×25 through P2 + heatsink. The core has Ø3.4 clearance behind them, to Y −24.5.
- Coupler: Ø14 hole through the top plate at the nozzle axis.
- A different hotend needs:
  - a new H with the same 4 fixings;
  - a new P2;
  - **a new P3 too, unless the new nozzle tip is also at Z −44.** P3's jets are aimed at Z −46.95 for the Volcano, so a different tip height means a new duct. A V6 (tip Z −35.5) leaves only 7 mm under the blower, which is too little for any duct, so V6 is not supported.

## Probe slot (left) — making another probe module

- M12 inductive probe (default PR): the probe is at X −28 (`x_offset: -28.0`, `y_offset: 0.0`), clamped by a pinch, 1× M3×10 + nut.
- **BLTouch / CR-Touch module:**
  - Same left envelope and 2 fixings; mounting ears 18 mm apart, M3.
  - Place the stowed pin 2.3–4.3 mm above the nozzle tip (Z −41.7..−39.7). Check the datasheet body length for your unit.
  - Keep the body at X ≤ −13 and clear of the block sock (X −11.5).
  - Update Klipper `x_offset` / `y_offset`; for sensorless −X homing, keep the module inside the X bumper margin, X ≥ −37.5.
- Klicky/Tap-style or other probes: same rules.

## Blower shelf (P4) interface

- P4 hangs from the carriage (flange under the 2 rear MGN12H M3×8) and from P1a's leg: 2× M3×10 at (X ±7, Y −15.5), from below.
- 5015: flat, intake down, at Z −28.5..−13.5, centre (X 9.5, Y 0.4). Ears go up into 2 inserts in P4's underside:
  - Ear 1 at (29.5, 20.9).
  - Ear 2 at (−10.5, −18.1); this screw also clamps P3's tab.
- Outlet window: X 14.5..34.5, Y −24.6, Z −28.5..−13.5.
- Keep the intake (below the blower) open, ≥ 10 mm.
- Rear limit: nothing behind **Y 25.4** below Z 26.65 (rear stepper mounts at the +Y stop).

## Duct (P3) interface

- Inlet: 16.5 × 11.5 mm at (X 24.5, Y −24.6, Z −21), sealed with foam tape against the blower outlet.
- Fixings:
  - Ear-2 tab.
  - 1× M3×10 down through P4's front-right arm at (X 33, Y −31) into an insert in P3's boss.
- Jets:
  - Front and rear, 26.2°, aimed at Z −46.95 (2.95 mm below the tip).
  - Lowest point 1.82 mm above the tip.
  - ≥ 3.08 mm from the block.
- A replacement duct must keep the inlet, both fixings and the 1.8 mm tip clearance; check it with `check_p3_airtightness` in the sim.

## W connector plate

- On P4's rear cap (Z 38) with 2× M3×8 into inserts at (X ±13, Y 22.5).
- Upright Y 14..19, Z 41..80, with a NEMA17 31 mm square pattern of 4× M3 inserts from the rear face. Use it for a toolhead board (e.g. EBB36-style), a connector or a cable-chain end.
- Cable window with a 45° roof, plus zip-tie slots.

## Checklist for a new module

1. Model it in `cad/mercury_toolhead.py`, using the slot constants (`H_*`, `SLOT_*`, `MOD_INSERT_*`).
2. Add it to `build_all()` (installed + print orientation) and to the collision list in `cad/mercury_simulate.py`.
3. Run `python3 cad/mercury_toolhead.py && python3 cad/mercury_simulate.py`; it must report **ALL CLEAR** (collisions, fastener access, contact order, gantry poses).
4. Run `python3 cad/printcheck.py` on the STL and add it to a batch in `cad/slice_x1c.py`.
