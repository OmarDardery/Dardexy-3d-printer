# Simplified gantry: motors inside the frame, 12 bearings (draft, not printed yet)

Alternative to the Mercury One.1 gantry parts. Generator and checks: `cad/gantry_simple.py` (`DARDEXY_VARIANT=200` for the 200 mm printer), STLs in `stl/gantry_simple/` (`_200` for the small one, installed positions except the corner towers, which are rotated to print on their front face), report `sim/gantry_simple_report.json`, picture `docs/img/gantry_simple.png`. Nothing else in the repo changes; Mercury stays the default until this is printed and test-fitted.

## Why Mercury looks convoluted (and what can and cannot be simplified)
A CoreXY belt is clamped to the toolhead at both ends, so its clamp-to-clamp length must not change with Y. That needs one run to the **front** on one side and one run to the **rear** on the other. Mercury's belt therefore goes front, U-turns, runs back the whole side, wraps the motor in an S-bend and crosses the rear (7 pulleys per belt). A layout with both runs going the same way is simpler but invalid: the belt length changes by 2 x the Y move (my first attempt, caught by the sim). The shortest valid path has 5 pulley contacts per belt: the two gantry ends, one 90 degree corner and one 90 degree corner (one of them the motor), and one 180 degree U-turn. That is what this design uses. Teeth sit on the left of the travel direction for belt A and on the right for belt B (the belt grabbers fix this), so teeth-side contacts turn A counter-clockwise and B clockwise: that puts the motors on the **front** corners (a motor on the rear needs an S-bend plus an extra idler).

## Layout (top view: `docs/img/gantry_simple.png`)
- **Belt A** (z 5): clamp L, gantry-left low stack (the 20T toothed idler), motor A (front-left), along the front, idler (front-right), up the right side, 180 degree idler (rear-right), down the right side, gantry-right high stack, clamp R. **Belt B** (z 15) is the mirror image with motor B front-right and the U-turn at the rear-left.
- Motors: 42 mm bodies at X ±206.3, Y -198.0 (A) and -183.9 (B), flange face Z 29.65 (above the toolhead's carriage plane and under nothing), so the bodies stay inside the 460 x 440 outline (front face at Y -219). B sits 14 mm behind A because belt B's front run has to pass behind motor A's pulley hub.
- Every run is exactly parallel to X or Y (the stacks are placed so the tangents are axis-aligned).

## Parts
| Part | Qty | What it does |
|---|---|---|
| `gantry_end_left/right` | 2 | on the Y carriage (3 x M3), carries the beam end and 2 stacks (one 20T toothed idler + one F695 stack), rear face Y +14 is the Y-bumper strike as before; beam fixed by 1 x M5x16 along X into the tapped beam end + 1 x M5 up into the bottom slot |
| `corner_front_left/right` | 2 | base on the 2020 corner (4 x M5 + T-nuts), NEMA17 plate with a Y-slot (tension), 1 idler stack hanging under the plate |
| `rear_idler_left/right` | 2 | post on the rear end of the Y member, slotted base (belt tension), 1 idler stack |
| `idler_sleeve_10mm` | 1 | spacer under the front-right idler |

Bearings: **12 x F695ZZ** (6 stacks) + the 2 toothed 20T idlers already in the BOM (Mercury: 20 F695ZZ + 2 toothed). Set the toothed idlers at the two LOW gantry stacks (left z 5, right z 15); `LOW_TOOTHED = False` in the script uses F695 stacks there instead (16 bearings).
Pins: 6 x M5 SHCS (Mercury: 12 cut M5x60). Idler heads sit under the stacks at the corners (nut captured in a pocket on top of the motor plate, so mount pins before the motors); gantry pins thread into a nut pocket under the plate. Lengths: gantry high/low pins about M5x40 (head above the stack), corner pins M5x20 (left) and M5x30 (right), rear posts self-tap M5x40 into the post. Confirm lengths at the counter; bearings may ride on the thread on the shorter ones.

## What the sim checks (`python3 cad/gantry_simple.py`)
| Check | 300 mm | 200 mm |
|---|---|---|
| Belt length A / B, variation over 25 poses | 1661.5 / 1633.3 mm, **0.000 mm** | 1261.5 mm, 0.000 mm |
| Run angle vs X / Y | 0.000 deg | 0.000 deg |
| 3D belts vs printed parts, motors, frame (5 poses) | 0 overlaps | 0 |
| Gantry ends vs towers, motors, pulleys, frame, X-stop blocks (9 Y positions) | 0 overlaps | 0 |
| Y bumper first contact (new gantry end vs stock bumper) | beam Y 161.4 (expected 161.35) | |
| Toolhead (own rev 2b) vs everything at the travel corners, 0.5 mm clearance | OK | OK |

## Cost: travel lost
| | Mercury | This design |
|---|---|---|
| Nozzle X range | -155.25 .. +155.27 (310.5) | **-150.25 .. +154.52 (304.8)** |
| Beam Y range | -133.25 .. +160.85 (294.1) | **-130.5 .. +160.85 (291.4)** |
The front belt run of belt B (Y -190.3, z 12..18) blocks the probe and fan at the front limit (-2.8 mm), and the probe body hits motor A at the front-left corner (-5 mm of X on the left). The nozzle still reaches X -150.25, so a 300 mm bed is covered with 0.25 mm to spare on the left, but the rear 6 mm of Y that Mercury could not reach grows to about 9 mm. Moving the Y bumper strike back by about 5 mm (now possible, the rear stepper towers are gone) would win that back; not done here because it changes the bumper STLs and `printer.cfg`.

## Print and cost comparison (estimates from volume, calibrated on the Mercury batches; not sliced)
| | Mercury gantry (batches 2 to 4) | This design |
|---|---|---|
| Printed parts | 16 (4 stepper mount, 2 front tower, 4 tension plate, 4 X-joint, 2 spacer sets) | **7** |
| Volume / filament / time | 208 cm3 / 192 g / 9 h 08 | 115 cm3 / ~105 g / ~5 h |
| F695ZZ bearings | 20 | **12** |
| Pins | 12 | 6 |
| Belt (2 loops) | 2 x 1.90 m | 2 x ~1.75 m (path 1.66 / 1.63 m + tail) |
| Cost not bought yet (EGP) | | about 295 less (8 bearings 240, 1 pack M5x60 28, M5x50 27); the 22 bearings are already bought, so the real saving is only the unused spares |

## Not verified, decisions for omar
- Nothing is printed, sliced or test-fitted; towers are bulky cantilevers (motor plate 8 mm), print on the front face, check stiffness with a dry fit.
- The X beam is cut to **397 mm** (not 420) and its ends need an M5 tap, because the high gantry stack sits beside the beam end. The rail (375) still fits.
- Motors move from the rear to the front corners: Klipper `dir_pin` of both steppers probably inverts, and the wiring harness moves to the front. The enclosure brackets (Z 84.5 and up) clear the new motor tops (Z 77.65); the front door and hinges were not checked against the towers.
- Belt A touches its toothed side with smooth F695 at the corner stacks (as Mercury does at its front idlers); use the two 20T toothed idlers at the low gantry stacks.
- Belt tension: slot the motor plate and the rear posts; no jack screws are modelled.
