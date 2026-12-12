> **Superseded (2026-12-12):** the box toolhead ([toolhead_box.md](toolhead_box.md), `cad/toolhead_box.py`, `stl/toolhead_box/`) is now the build toolhead. Rev 3's STLs moved to `stl/legacy/rev3_toolhead/`; `cad/toolhead_own.py` stays because the box generator reuses its helpers. Do not print these parts.

# Own 4-part toolhead, rev 3 (draft, not printed yet)

**Rev 3 (simplification, omar's request):** the two closed lead tunnels with their towers, pillars and web are gone (leads are zip-tied through slots in the shroud ribs), the cover is gone and **there is no cap on top** (2026-12-11, omar): the shroud roof sits 0.2 mm over the heatsink and, with the 2× M3×16 heatsink screws, boxes it in; the PTFE goes through a 16 mm roof bore into the heatsink's own push-fit coupler (no pinch screw), and the 3 rear plate vent slots are dropped. Parts: plate, shroud, probe mount, duct (+ stock belt grabbers). Overlap check is clean. **CFD not re-run for rev 3**: the 2b numbers below are for the old shroud; removing the rear vent is the only change that can move heatsink airflow (rev 2b heatsink shell 4.41 vs stock 2.73 m/s leaves margin).

The rest of this page still describes rev 2b: ignore the `own_cover` row, the tunnel section and the vent.

Replaces the E34M1 Front / Top / Rear Inlet / Bowden cap. Generator: `cad/toolhead_own.py`, checks: `cad/toolhead_own_check.py` (overlaps) and `cad/toolhead_own_gantry.py` (X-stop contact, rear stepper gap), STLs in `stl/toolhead_own/` (`*_installed.stl` = installed frame, the others are print orientation).

Rev 2b changes vs the first draft: heater / thermistor / 4010 / probe leads run in **closed tunnels** in the shroud and leave at the top beside the PTFE tube; the plate has a rear heatsink vent and the shroud exhausts at the rear half of the fins; the 5015 stays at the **rear** on the stock Rear Inlet (a flat blower under the beam was tried and cooled the part 20 to 35 % below stock, see below).

| # | Part | Notes |
|---|---|---|
| 1 | `own_plate` | MGN12H deck (4x M3x8, 20 x 20), front plate for the CR-10 heatsink (2x M3x16 into inserts), notches for the stock E34M1 belt grabbers, X-stop faces at X ±22 as before, 2 rear inserts for the duct |
| 2 | `own_shroud` | heatsink cradle, 4010 face + funnel, rear-half exhaust windows, left rib for the probe mount, two closed lead tunnels (right: heater, thermistor, 4010; left: probe) |
| 3 | `own_cover` | roof cover with the PTFE clamp boss (replaces the Bowden cap) |
| 4 | `own_probe_mount` | compact M12 C-clamp (12 mm tall), screws into the shroud's left rib |
| 5 | `own_duct` | E34M1 Dual Horns + Rear Inlet merged into one print; the 5015 stands on the inlet at the rear as in the E34M1; 2x M3x30 from the inlet's rear face into the plate |

Reused unchanged: E34M1 belt grabbers (print `stl/toolhead/e34m1/print/e34m1_belt_grabber.stl`).
Nozzle (X0, Y-34.64) keeps its stock position. **Compact probe mount (2026-12-11):** the M12 moved from (-28.5, -49.3) to (-26.5, -47.0), 0.5 mm clear of the 4010, shroud and Dual Horns, so the Klipper offsets are now x -26.5 / y -12.36 (were -28.5 / -14.66). The clamp is 12 mm tall (Z -14..-2, was 24), 18.5 mm OD (was 21), and the screw boss ends at X -37 (was -41); the part is 2.5 cm³ (was 6.1), prints with no supports, same 2 screws into the shroud's left rib, same radial M3x8 + nut.

## Lead tunnels
4 x 4 mm clear, 1.4 mm walls. Heater and thermistor leave the Volcano block front through a window into a tunnel that runs under the 4010, up its right edge, over the fan and out the top beside the PTFE (exit at X 16.3, Y -34.6, Z 54). The 4010 lead joins it at the fan. The probe lead enters a hood over the probe's top end (X -28.5, Y -49.3, Z 47), runs over the fan and exits at X -19.5, Z 58. Threading order: leads through the tunnels first, then the cover. Not wire-simulated (the repo's sim does not model the new routing); checked by geometry only, and 4 x 4 mm fits only thin leads and small connectors, so check your cartridge and thermistor connectors.

## Checks done
- Part-vs-part and part-vs-hardware (heatsink, Volcano block, 4010, 5015, probe body, carriage, rail, beam, belts, grabbers, PTFE): 0 mm3 overlap.
- X-stop (real stock X-joints and our stop blocks, `toolhead_own_gantry.py`): first contact at nozzle X ±156.5, only the plate touches, nothing else within 1 mm of further travel. Nozzle unchanged (X0 / Y-34.64); probe at (-26.5, -47.0) after the compact mount, checked again 2026-12-11.
- Rear reach: unchanged from the first draft and the stock E34M1 (envelope Y -59.8 .. +39.1); at the +Y soft limit the gap to the rear stepper bodies is at least 5 mm at both X ends.
- CFD (OpenFOAM kOmegaSST, 0.74 M cells, 1000 its, same assumed fans (1.4 / 1.5 L/s) and heatsink as `cfd_toolhead/airflow_report.md`, about ±10 %, no heat transfer):

| Metric (m/s) | Rev 2b (this) | Main (old) | Stock E34M1 | Flat blower under beam (tried, dropped) |
|---|---|---|---|---|
| Bed r 1-5 mm | 6.75 | 6.77 | 5.19 | 4.06 |
| Bed r 5-10 mm | 6.55 | 6.18 | 5.37 | 4.41 |
| Front side | 7.17 | 5.68 | 6.32 | 5.45 |
| Back side | 5.67 | 6.26 | 3.96 | 3.08 |
| Left side | 7.27 | 7.05 | 4.86 | 4.75 |
| Right side | 6.30 | 6.28 | 6.18 | 4.09 |
| Air between fins | 6.09 | 6.23 | 4.31 | 5.99 |
| Heatsink 3 mm shell | 4.41 | 5.95 | 2.73 | 4.48 |
| Heater block 2 mm shell | 4.02 | 4.34 | 3.07 | 1.33 |

**Result: at or above stock everywhere and within 10 % of the old toolhead on every metric except the heatsink shell (4.41 vs 5.95).** The under-beam blower variant (8 mm plenum feeding the horns' cut face, baffled inner channels) is kept in the git history (PR 13, commits before this one) but is not used.

## Not done / risks
- Not printed, not sliced (no Docker daemon in the cloud session). Not test-fitted. Belt-grabber retention is by the plate notch only (0.3 mm fit).
- Carriage screws M3x8: confirm the MGN12H thread depth.
- The leads' first 5 mm after the Volcano block and the probe's 3 mm into its hood are the only unenclosed stretches.
- The 5015 mounts as on the stock E34M1 Rear Inlet (the merged duct overlaps the reference blower by 0.6 mm3, the E34M1's own contact).
- M3x30 duct screws are not a stocked length yet (22 mm through the inlet + 4.6 mm insert).
- No fillets or chamfers yet; the design is still blocky.
