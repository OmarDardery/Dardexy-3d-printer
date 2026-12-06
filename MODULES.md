# Toolhead Modules — Interface Spec (Rev 16)

**Screw rule (Rev 15.1):** every blind M3 hole gets a Ø3.2 tip-clearance bore beyond its insert; a module's screw must leave ≥ 3 mm thread engagement and must not bottom. `mercury_simulate.py` checks every toolhead screw's full length (`screw_length_audit`).

The toolhead has 6 modular parts. Everything mounts to the **top mount**.

| Part | STL | Mounts to |
|---|---|---|
| **Top mount** (2-piece belt clamp: carriage block + core) | `top_mount_carriage_block`, `top_mount_core` | MGN12H |
| **Heatsink mount** | `heatsink_mount` | Core: centre slot |
| **Heatsink fan mount** (4010) | `heatsink_fan_mount` | The 2 heatsink screws |
| **Probe mount** (M12) | `probe_mount` | Heatsink mount: left tab |
| **Blower mount** (5015) | `blower_mount` | Carriage-block leg |
| **Part-cooling duct** | `part_cooling_duct` | Blower mount |

The core is a flat spine with no top plate: every module bolts to its front face. A part that keeps to the envelope and fixings below fits without touching the top mount. Source: [`cad/mercury_toolhead.py`](cad/mercury_toolhead.py) (`build_p1`, `build_p2`, `build_p3`, `build_p4`).

## Frame

Local toolhead frame, mm:
- Origin is the X-beam centre: X along the beam, +Y to the rear, Z = 0 at the beam's bottom face.
- Beam: Y ±10, Z 0..20.
- Nozzle: X 0, Y −39; Volcano tip at Z −44.
- Volcano block: X ±11.5, Y −47..−31, Z −39..−19.

## Core datums

| Datum | Value |
|---|---|
| Spine front (module bearing face) | **Y −26.6**, X ±22 up to Z 33, X ±21 from Z 33 to 38; bottom Z −8.5 |
| Module insert | M3 heat-set, Ø4.0 × 4.6 deep (Flux 25583), in the spine front |
| Clearance hole | M3, teardrop when horizontal |

## Slots

| Slot | Envelope (X / Y / Z) | Fixing (into spine inserts) | Default module |
|---|---|---|---|
| **Centre + right (heatsink mount)** | X −12..21 / Y −33..−26.6 / Z 0..38 | 4× M3×10 at (X ±7, Z 26 / 34) | `heatsink_mount` |
| **Left (probe)** | X −21..−13 / Y −34.5..−31.2 / Z 6..38 (in front of the heatsink mount's tab); below Z 6 down to the spine | 2× M3×10 at (X −16, Z 25 / 34) into inserts in the **heatsink mount's tab** (X −21..−12, Y −31.2..−26.6); tips pass into Ø3.2 holes in the spine | `probe_mount` |

Rules:
- The **spine inserts belong to the core**; the module carries clearance holes. Exception (Rev 16): the probe mount's inserts are in the heatsink mount, so heatsink mount + hotend + fan mount + probe mount come off as one unit (4 screws) for belt service and the probe stays registered to the nozzle.
- The module bears flat on the spine front. Keep the heatsink mount wide (to X 21): without the old top plate it carries the sideways stiffness (1.33× Rev 10; 0.73× if only X ±12).
- Keep out of the heatsink-mount spine screw heads (X ±7, Z 26/34, Ø5.5 forward of Y −33) and the 4 M4 heads (X 0 Z 5/15, X ±15 Z −2.5); these are driven before the modules go on, and reached with only the front unit off (`M4_core_*` access check).
- Forward of the envelope (Y < −34.5), a module may grow as far as it needs, as long as it stays clear of:
  - The duct: X 14.5..37 on the right of the block, Y −49.8..−24.6, Z −42.2..−13.5.
  - The 4010/fan mount: Y −64.5..−51.
  - The X-bumper strike faces at X ±39.5.
- Re-run `cad/mercury_simulate.py` after any change: it must stay ALL CLEAR.

## Heatsink mount interface

- Heatsink face (Y −33): 2× M3 inserts at (X ±7, Z 6) for the 2× M3×25 through the fan mount + heatsink. The core has Ø3.4 clearance behind them, to Y −24.5.
- Coupler: Ø14 clearance at the nozzle axis (nothing above the heatsink now).
- A different hotend needs:
  - a new heatsink mount with the same 4 spine fixings;
  - a new fan mount;
  - **a new duct too, unless the new nozzle tip is also at Z −44.** The duct's jet is aimed at Z −46.95 for the Volcano, so a different tip height means a new duct. A V6 (tip Z −35.5) leaves only 7 mm under the blower, which is too little for any duct, so V6 is not supported.

## Probe slot (left) — making another probe module

- M12 inductive probe (default probe mount): the probe is at X −28 (`x_offset: -28.0`, `y_offset: 0.0`), clamped by a pinch, 1× M3×10 + nut.
- **BLTouch / CR-Touch module:**
  - Same left envelope and 2 fixings; mounting ears 18 mm apart, M3.
  - Place the stowed pin 2.3–4.3 mm above the nozzle tip (Z −41.7..−39.7). Check the datasheet body length for your unit.
  - Keep the body at X ≤ −13 and clear of the block sock (X −11.5).
  - Update Klipper `x_offset` / `y_offset`; for sensorless −X homing, keep the module inside the X bumper margin, X ≥ −37.5.
- Klicky/Tap-style or other probes: same rules.

## Heatsink fan mount interface

- Held by the 2 heatsink M3×25 through its bosses; its cheeks hug the heatsink.
- The probe mount can be changed with the fan mount on.
- 4010: 4× M3×18 + nuts.

## Blower mount interface

- A flat shelf (Z −13.5..−0.5, 0.5 mm under the beam) bolted under the carriage block's leg: 2× M3×10 at (X ±7, Y −15.5), from below. Shelf section I ≈ 1,900 mm⁴; first mode ≥ 500 Hz with the blower and duct.
- 5015: flat, intake down, at Z −28.5..−13.5, centre (X 9.5, Y 0.4). Ears: 2× M3×18 up into 2 inserts in its underside:
  - Ear 1 at (29.5, 20.9).
  - Ear 2 at (−10.5, −18.1).
- Outlet window: X 14.5..34.5, Y −24.6, Z −28.5..−13.5.
- Keep the intake (below the blower) open, ≥ 10 mm.
- Rear limit: nothing behind **Y 25.4** below Z 26.65 (rear stepper mounts at the +Y stop).

## Part-cooling duct interface

- Inlet: 16.5 × 11.5 mm at (X 24.5, Y −24.6, Z −21), sealed with foam tape against the blower outlet.
- Path: forward along the right of the heater block, down to the block's bottom at the nozzle line (Y −39), then left.
- Fixings: 2× M3×10 down through the blower mount's front-right arm at (X 33, Y −31) and (X 33, Y −41) into inserts in the duct's 2 bosses.
- Jet:
  - One, from the right: 18 × 3 mm exit centred 16 mm right of the nozzle, 26.2°, aimed at Z −46.95 (2.95 mm below the tip); it passes 2.3 mm under the block.
  - Lowest point 1.82 mm above the tip.
  - ≥ 3.12 mm from the block.
- A replacement duct must keep the inlet, both fixings and the 1.8 mm tip clearance; check it with `check_p3_airtightness` in the sim.

- Nothing mounts on top of the blower mount. A toolhead board, if wanted, needs its own bracket.

## Checklist for a new module

1. Model it in `cad/mercury_toolhead.py`, using the slot constants (`H_*`, `SLOT_*`, `MOD_INSERT_*`).
2. Add it to `build_all()` (installed + print orientation) and to the collision list in `cad/mercury_simulate.py`.
3. Run `python3 cad/mercury_toolhead.py && python3 cad/mercury_simulate.py`; it must report **ALL CLEAR** (collisions, fastener access, contact order, gantry poses).
4. Run `python3 cad/printcheck.py` on the STL and add it to a batch in `cad/slice_x1c.py`.
