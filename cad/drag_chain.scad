// Dardexy drag chain (omar, 2026-12-20): 3 small parts, one Y chain from the toolhead out through the back.
//   PART = "link_print"   : the link. Print as many as the cable length needs (22 mm each; at least 18 for the full
//                           Y travel). Bottom bar on the bed, no supports.
//   PART = "holder_print" : END, on the hex_plate deck under the two rear MGN12H screws (2x M3x12 instead of the
//                           M3x8 there). Print flat top down; the screw holes start with a 0.3 mm sacrificial layer
//                           (push the screw or a 3 mm drill through).
//   PART = "start_print"  : START, a small bracket on the top face of the rear top X 2020 (2x M5x10 + T-nuts).
//                           Foot on the bed, no supports.
//   PART = "holder" / "start" / "link" : installed or chain-local copies for checks.
//
// Layout: the toolhead end is the TOP run (Z 50..64) and leaves toward the back; the loop turns DOWN behind the
// printer; the bottom run (Z 6..20) comes back forward to the start bracket over the rear 2020. Both runs are held
// straight by the one-way stops, so nothing has to lie on a tray.
// Installed frame = cad/toolhead_hex.py: X0 = carriage centre (chain plane), Y = frame Y with the X beam at BEAM
// (+Y = rear), Z0 = bottom of the X beam (frame top = -19.85).
// Chain-local frame: wide-end pin at (0,0), narrow-end pin at (P,0); +y runs from the start toward the toolhead;
// +z is the inside of the loop. A link bends only toward +z (stop near THETA_STOP), never back.

PART  = "link_print";
ANGLE = 30;        // overlap checks only

$fn = 48;

// ---------------- chain section (defaults chosen for a 15 x 10 mm cable bundle)
P      = 22.0;     // pitch
H2     = 7.0;      // half outer height (outer 14)
CIN    = 15.0;     // inner width (cables)
CH2    = 5.0;      // half inner height (inner 10)
T      = 2.0;      // plate thickness
G      = 0.3;      // gap between a link's inner plate and the next link's outer plate
XI0 = CIN / 2;  XI1 = XI0 + T;            // inner layer  7.5 .. 9.5
XO0 = XI1 + G;  XO1 = XO0 + T;            // outer layer  9.8 .. 11.8 (outer width 23.6)
WE     = 7.5;      // wide end reaches +-7.5 around its pin
NR     = 6.8;      // narrow end radius around its pin
PIN_D  = 4.0;  HOLE_D = 4.3;
THETA_STOP = 64;   // bend stop per joint (60 deg makes a 22 mm pin radius; 4 deg margin)
STOP_GAP   = 0.15;
BAR_Y  = [8.0, P - 8.0];

// ---------------- placement (cad/toolhead_hex.py, README key numbers)
DECK_TOP = 43.0;  CB_SEAT = 38.0;  CB_D = 7.4;       // hex_plate deck top, M3 counterbore seat and diameter
CARR = [[-10, 10], [10, 10]];                        // the two rear MGN12H holes (beam-relative)
DECK_REAR = 16.6;
YH  = 24.0;                                           // end holder wide-end pin, beam-relative
ZT  = 57.0;                                           // top run pin line (chain 50..64, deck + 7 mm base)
ZB  = ZT - 44.0;                                      // bottom run pin line (2 x 22 mm loop): 13
Y_F = 212.0;                                          // start pin (frame Y), over the rear top 2020
RAIL_Y0 = 200; RAIL_Y1 = 220; RAIL_Z1 = -19.85;       // rear top X 2020 (top face)
TIP_LEN = 16.0;                                       // start body ahead of its pin
FOOT_X  = 26.0;  FOOT_T = 6.0;  M5_X = 18.5;

// ---------------- 2D profiles (u = chain y, v = chain z)
module rect(u0, u1, v0, v1) { translate([u0, v0]) square([u1 - u0, v1 - v0]); }

module swept(pin_u) {   // where the next link's outer layer goes while it bends 0..THETA_STOP about pin_u
    for (a = [0 : 2 : THETA_STOP])
        translate([pin_u, 0]) rotate(a) offset(delta = STOP_GAP) rect(-WE, 14, -H2, H2);
}
module outer_profile(u0 = -WE) { difference() { rect(u0, P, -H2, H2); swept(P); } }
module narrow_end(u) {
    translate([u, 0]) { rect(-0.01, NR, -H2, 0); intersection() { circle(r = NR); rect(-0.01, NR, 0, NR); } }
}
module inner_profile() { union() { rect(WE, P, -H2, H2); narrow_end(P); } }

// 2D (u, v) extruded across x0..x1: u -> y, v -> z, extrusion -> x
module layer(x0, x1) { translate([x0, 0, 0]) rotate([90, 0, 90]) linear_extrude(x1 - x0) children(); }
module both_sides(x0, x1) { layer(x0, x1) children(); layer(-x1, -x0) children(); }

module xcyl(u, v, x0, x1, d) { translate([x0, u, v]) rotate([0, 90, 0]) cylinder(h = x1 - x0, d = d); }
module tear_x(u, v, x0, x1, d, up = 1) {      // hole along x with a 45 deg apex toward +up*z (prints without support)
    hull() { xcyl(u, v, x0, x1, d); translate([x0, u - 0.01, v + up * d / 2 * sqrt(2) - (up > 0 ? 0.01 : -0.01)]) cube([x1 - x0, 0.02, 0.01]); }
}
module pins(u) {      // narrow-end pins on both inner-plate faces, 0.5 mm tip chamfer
    for (s = [-1, 1]) translate([s * (XI1 - 0.1), u, 0]) rotate([0, s * 90, 0]) {
        cylinder(h = 1.6, d = PIN_D);
        translate([0, 0, 1.6]) cylinder(h = 0.4, d1 = PIN_D, d2 = PIN_D - 0.8);
    }
}
module wide_holes(up = 1) {   // pin holes + snap ramps on the inner faces of the outer plates
    for (s = [-1, 1]) {
        tear_x(0, 0, s > 0 ? XO0 - 0.5 : -XO1 - 0.5, s > 0 ? XO1 + 0.5 : -XO0 + 0.5, HOLE_D, up);
        hull() {   // ramp: 1.2 mm deep at the rear edge, 0.5 mm just before the hole
            translate([s > 0 ? XO0 - 0.1 : -XO0 - 1.2, -WE - 0.1, -HOLE_D / 2]) cube([1.3, 0.1, HOLE_D]);
            translate([s > 0 ? XO0 - 0.1 : -XO0 - 0.5, -2.6, -HOLE_D / 2]) cube([0.6, 0.1, HOLE_D]);
        }
    }
}

// ---------------- 1. link
module link() {
    difference() {
        union() {
            both_sides(XI0, XI1) inner_profile();
            both_sides(XO0, XO1) outer_profile();
            both_sides(XI1 - 0.1, XO0 + 0.1) intersection() { outer_profile(); inner_profile(); }
            for (v = [-H2, CH2]) translate([-XI1 + 0.1, BAR_Y[0], v]) cube([2 * XI1 - 0.2, BAR_Y[1] - BAR_Y[0], H2 - CH2]);
            pins(P);
        }
        wide_holes(1);
    }
}

// ---------------- END: holder on the toolhead deck (installed frame, beam-relative)
module holder_local() {     // chain-local: wide end at the origin, body toward +u (forward on the printer)
    BODY1 = YH + 4.0;       // to beam-relative Y -4
    difference() {
        union() {
            both_sides(XO0, XO1) rect(-WE, WE + 0.1, -H2, H2);
            difference() {
                translate([-XO1, WE, -H2]) cube([2 * XO1, BODY1 - WE, 2 * H2]);
                translate([-XI0, WE - 0.1, -CH2]) cube([2 * XI0, BODY1 - WE + 0.2, 2 * CH2]);     // cable tunnel
            }
        }
        wide_holes(1);      // installed upside down (+z = down), printed flat top down: +z is up on the plate
    }
}
module holder() {
    difference() {
        union() {
            translate([0, YH, ZT]) rotate([180, 0, 0]) holder_local();
            hull() {   // base on the deck, 45 deg flanks under the outer plates (prints upside down without support)
                translate([-16, -4, DECK_TOP]) cube([32, DECK_REAR + 4, ZT - H2 - DECK_TOP - (16 - XO1)]);
                translate([-XO1, -4, DECK_TOP]) cube([2 * XO1, DECK_REAR + 4, ZT - H2 - DECK_TOP]);
            }
            for (c = CARR) translate([c[0], c[1], CB_SEAT]) cylinder(h = DECK_TOP - CB_SEAT + 0.1, d = CB_D - 0.4);
        }
        for (c = CARR) translate([c[0], c[1], 0]) {
            translate([0, 0, CB_SEAT - 1]) cylinder(h = 9.0 + 1 - 0.3, d = 3.4);      // M3x12: 9 mm plastic, 3 mm thread
            translate([0, 0, CB_SEAT + 9.0]) cylinder(h = 40, d = 6.5);              // head seat + driver access
            // 0.3 mm left between the two: sacrificial layer so the head seat prints over a bridge, not in the air
        }
    }
}

// ---------------- START: bracket on the rear top 2020 (installed frame, frame Y)
module tip_local() {         // chain-local narrow end at (P, 0), body toward -u (forward on the printer)
    U0 = P - TIP_LEN;
    ZR = RAIL_Z1 + FOOT_T - ZB;                                       // foot top, chain-local
    union() {
        layer(-XI1, XI1) union() { rect(U0, P, ZR, H2); narrow_end(P); rect(P - 0.01, P + NR, ZR, 0); }
        both_sides(XI1 - 0.1, XO1) difference() { rect(U0, P, ZR, H2); swept(P); }
        pins(P);
    }
}
module start() {
    difference() {
        union() {
            translate([0, Y_F - P, ZB]) tip_local();
            translate([-FOOT_X, Y_F - TIP_LEN, RAIL_Z1]) cube([2 * FOOT_X, RAIL_Y1 - Y_F + TIP_LEN, FOOT_T]);    // foot on the rail top (4 mm over its inner edge)
            for (m = [0, 1]) mirror([m, 0, 0]) hull() {                                                // side gussets
                translate([XO1 - 0.1, Y_F - TIP_LEN, RAIL_Z1]) cube([2.4, TIP_LEN - 10.8, FOOT_T + 18]);
                translate([XO1 - 0.1, Y_F - TIP_LEN, RAIL_Z1]) cube([M5_X - 4.6 - XO1, TIP_LEN - 10.8, FOOT_T]);
            }
        }
        for (x = [-M5_X, M5_X]) translate([x, (RAIL_Y0 + RAIL_Y1) / 2, RAIL_Z1 - 1]) cylinder(h = FOOT_T + 2, d = 5.4);
    }
}

if (PART == "link") link();
if (PART == "link_print") translate([0, 0, H2]) link();
if (PART == "holder") holder();
if (PART == "start") start();
if (PART == "holder_print") rotate([180, 0, 0]) translate([0, 0, -(ZT + H2)]) holder();
if (PART == "start_print") translate([0, -(Y_F - TIP_LEN), -RAIL_Z1]) start();
if (PART == "pair_overlap") intersection() { link(); translate([0, P, 0]) rotate([ANGLE, 0, 0]) link(); }
if (PART == "holder_overlap") intersection() {     // last link bent ANGLE into the holder (holder is "n+1")
    holder_local();
    rotate([-ANGLE, 0, 0]) translate([0, -P, 0]) link();
}
if (PART == "tip_overlap") intersection() {        // link 1 bent ANGLE on the start (start is "n")
    tip_local();
    translate([0, P, 0]) rotate([ANGLE, 0, 0]) link();
}
