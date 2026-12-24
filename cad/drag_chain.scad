// Dardexy drag chain, 2 printed parts for the Open Drag Chain 22.5 (omar, 2026-12-24).
//
// The links and both end pieces are a123qwertz567's "Open drag chain optimized for printing" (Printables 220142,
// CC BY-NC-SA 4.0). Download the 22.5 files from https://www.printables.com/model/220142 and print them unchanged:
// chain_link_225 x 28, chain_link_225_end_female x 1 (start), chain_link_225_end_male x 1 (toolhead).
// Their files are not in this repo. These two parts are new designs that hold those end pieces by their two
// floor holes (10 mm apart); nothing of the chain's own geometry is copied.
//
//   PART = "start_print" : L START on the rear face of the rear top X 2020 (2x M5x10 + T-nuts in the rear slot).
//                          Rises to the top run, holds the female end piece under its arm (2x M3x8 + nuts), and
//                          takes the cables out of the end piece's tail through the leg into a chute down the back.
//                          Printed upside down (arm top on the bed), no supports.
//   PART = "mount_print" : TOOLHEAD MOUNT on the hex_plate deck under the two rear MGN12H screws (2x M3x16
//                          instead of the M3x8 there). A side arm holds the male end piece beside the hotend
//                          (2x M3x8 + nuts). Printed upside down (pad top on the bed); the carriage screw holes
//                          start with a 0.3 mm sacrificial layer (push the screw or a 3 mm drill through).
//   PART = "start" / "mount" : installed copies for checks (frame / beam-relative coordinates).
//
// Layout, all inside the enclosure (rear panel at Y 256, lid at Z 130):
//   the toolhead end is the BOTTOM run (Z 47..60) and leaves the toolhead toward the FRONT; the loop turns UP in
//   front of the toolhead; the TOP run (Z 96..109) comes back to the L on the rear 2020. The cables leave the top
//   run's end piece toward the back and drop down the chute behind the rear 2020.
//   The chain runs at X = XC (40 mm right of the carriage centre), clear of the hotend, its PTFE tube and the
//   enclosure's centre standoff on the rear 2020.
// Installed frame = cad/toolhead_hex.py: X0 = carriage centre, Y = frame Y with the X beam at BEAM (+Y = rear),
// Z0 = bottom of the X beam (frame top = -19.85).

PART = "start_print";
ODC  = "";          // folder with the downloaded chain STLs, for scenes only

$fn = 48;

// ---------------- Open Drag Chain 22.5, measured from its STLs (file axes: x across, y up from the floor, z along)
ODC_W     = 22.5;   // outer width
ODC_PIV_Y = 6.6;    // hinge axis height above the floor (floor 2.5 thick)
// end_female: tab pivot at file z -19.35, floor holes at z -4.3 and 5.7, tail at z 12.7
// end_male  : socket pivot at file z -3.5, floor holes at z -21.7 and -31.7, tail at z -38.7
// pitch 15.85; a joint bends 0..44 deg, toward the open side only

// ---------------- placement
XC = 40.0;                                       // chain plane
DECK_TOP = 43.0;  CB_SEAT = 38.0;  CB_D = 7.4;   // hex_plate deck, M3 counterbore seat and diameter
CARR = [[-10, 10], [10, 10]];                    // the two rear MGN12H holes (beam-relative)
DECK_X = 22.0;  DECK_REAR = 16.6;

YM   = -55.2;                // toolhead end piece socket pivot (beam-relative)
ZMF  = 47.0;                 // toolhead end piece floor underside = mount pad top
ZB   = ZMF + ODC_PIV_Y;      // bottom run hinge line 53.6
ZT   = ZB + 48.78;           // top run hinge line 102.38 (loop of 5 joints x 36 deg)
M_HOLES = [YM + 18.2, YM + 28.2];               // -37.0, -27.0

Y_F  = 187.9;                // start end piece tab pivot (frame Y)
ZFT  = ZT + ODC_PIV_Y;       // start end piece floor top = arm underside 108.98
F_HOLES = [Y_F + 15.05, Y_F + 25.05];           // 202.95, 212.95 (tail at 219.95)

RAIL_Y1 = 220.0;  RAIL_Z0 = -39.85;  RAIL_ZS = -29.85;   // rear top X 2020: rear face, bottom, rear slot centre

// ---------------- hardware
M3 = 3.4;  M3_AF = 5.7;  M3_NUT_T = 2.5;
M5 = 5.5;

module zcyl(x, y, z0, z1, d) { translate([x, y, z0]) cylinder(h = z1 - z0, d = d); }
module hexpocket(x, y, z0, z1) { translate([x, y, z0]) rotate([0, 0, 30]) cylinder(h = z1 - z0, d = M3_AF / cos(30), $fn = 6); }
module box(x0, x1, y0, y1, z0, z1) { translate([x0, y0, z0]) cube([x1 - x0, y1 - y0, z1 - z0]); }
module ycyl_tear(x, z, y0, y1, d) {   // hole along y with a 45 deg roof toward -z (printed upside down: roof up)
    hull() {
        translate([x, y0, z]) rotate([-90, 0, 0]) cylinder(h = y1 - y0, d = d);
        translate([x - 0.01, y0, z - d / 2 * sqrt(2)]) cube([0.02, y1 - y0, 0.01]);
    }
}

// ---------------- TOOLHEAD MOUNT (beam-relative)
PAD_X0 = XC - ODC_W / 2 - 1.5;  PAD_X1 = XC + ODC_W / 2 + 1.5;   // 27.25 .. 52.75
PAD_Y0 = M_HOLES[0] - 8.0;                                        // -45
RIB_Z0 = 35.0;
module mount() {
    difference() {
        union() {
            box(-16, PAD_X1, -4, DECK_REAR, DECK_TOP, ZMF);                          // base across the deck rear
            box(PAD_X0, PAD_X1, PAD_Y0, DECK_REAR, DECK_TOP, ZMF);                   // side arm under the end piece
            hull() {                                                                  // rib under the arm, off the deck
                box(PAD_X0, PAD_X1, PAD_Y0, DECK_REAR, DECK_TOP - 0.01, DECK_TOP);
                box(PAD_X0 + (DECK_TOP - RIB_Z0), PAD_X1, PAD_Y0, DECK_REAR, RIB_Z0, RIB_Z0 + 0.01);
            }
            for (c = CARR) zcyl(c[0], c[1], CB_SEAT, DECK_TOP + 0.1, CB_D - 0.4);     // bosses fill the counterbores
        }
        for (c = CARR) {
            // M3x16: 13 mm plastic under the head (5 mm deck + 5 mm boss + 3 mm base), 3 mm thread in the carriage
            zcyl(c[0], c[1], CB_SEAT - 1, CB_SEAT + 8.0 - 0.3, M3);
            zcyl(c[0], c[1], CB_SEAT + 8.0, ZMF + 1, 6.5);                             // head seat at Z 46
        }
        for (y = M_HOLES) {                                                            // end piece: M3x8 down into nuts
            zcyl(XC, y, RIB_Z0 - 1, ZMF + 1, M3);
            hexpocket(XC, y, RIB_Z0 - 1, ZMF - 3.0);                                   // nut seat 3 mm under the pad top
        }
    }
}

// ---------------- L START (frame coordinates)
LEG_X = 19.0;   LEG_T = 5.0;   COL_X = 9.0;  LEG_Y1 = RAIL_Y1 + LEG_T;
ARM_T = 5.5;    ARM_Y0 = Y_F + 8.1;      // 196: ahead of the holes, behind the end piece's tabs
ZTOP  = ZFT + ARM_T;                     // 114.48
CH_IN = 7.0;    CH_WALL = 2.0;  CH_D = 11.0;
WIN_Z0 = ZT - 7.6;  WIN_Z1 = ZT + 4.2;   // the end piece's channel, open edge to floor
GUS_T = 2.4;    GUS_X = ODC_W / 2 + 0.6; // gussets just outside the end piece
M5_X = 15.0;
module start() {
    difference() {
        union() {
            hull() {                                                                       // foot on the rail's rear face (M5s),
                box(XC - LEG_X, XC + LEG_X, RAIL_Y1, LEG_Y1, RAIL_Z0, RAIL_Z0 + 15);       // 45 deg into the column
                box(XC - COL_X, XC + COL_X, RAIL_Y1, LEG_Y1, RAIL_Z0, RAIL_Z0 + 15 + LEG_X - COL_X);
            }
            hull() {                                                                       // column, widening under the arm
                box(XC - COL_X, XC + COL_X, RAIL_Y1, LEG_Y1, RAIL_Z0 + 5, RAIL_Z0 + 25);
                box(XC - COL_X, XC + COL_X, RAIL_Y1, LEG_Y1, ZFT - 30, ZFT - 30 + 0.01);
            }
            hull() {
                box(XC - COL_X, XC + COL_X, RAIL_Y1, LEG_Y1, ZFT - 30, ZFT - 29.99);
                box(XC - GUS_X - GUS_T, XC + GUS_X + GUS_T, RAIL_Y1, LEG_Y1, ZFT - 24, ZTOP);
            }
            box(XC - GUS_X - GUS_T, XC + GUS_X + GUS_T, ARM_Y0, LEG_Y1, ZFT, ZTOP);      // arm over the end piece
            for (s = [-1, 1]) translate([XC + s * (GUS_X + GUS_T / 2) - GUS_T / 2, 0, 0]) hull() {   // 45 deg gussets
                box(0, GUS_T, ARM_Y0, RAIL_Y1, ZFT - 0.01, ZFT + 0.01);
                box(0, GUS_T, RAIL_Y1 - 0.01, RAIL_Y1 + 0.01, ZFT - (RAIL_Y1 - ARM_Y0), ZFT);
            }
            for (s = [-1, 1]) translate([XC + s * (CH_IN + CH_WALL / 2) - CH_WALL / 2, 0, 0])
                box(0, CH_WALL, LEG_Y1 - 0.01, LEG_Y1 + CH_D, RAIL_Z0, ZTOP);              // chute walls
            box(XC - CH_IN, XC + CH_IN, LEG_Y1 - 0.01, LEG_Y1 + CH_D, WIN_Z1, ZTOP);       // chute cap above the window
        }
        box(XC - 6.4, XC + 6.4, RAIL_Y1 - 1, LEG_Y1 + 0.01, WIN_Z0, WIN_Z1);               // cable window through the leg
        for (y = F_HOLES) {                                                                // end piece: M3x8 up into nuts
            zcyl(XC, y, ZFT - 1, ZTOP + 1, M3);
            hexpocket(XC, y, ZTOP - M3_NUT_T, ZTOP + 1);
        }
        for (s = [-1, 1]) ycyl_tear(XC + s * M5_X, RAIL_ZS, RAIL_Y1 - 1, LEG_Y1 + 1, M5); // M5 into the rear slot
        for (z = [60, 10, -30]) for (s = [-1, 1])                                         // zip-tie slots, chute rear edge
            translate([XC + s * (CH_IN + CH_WALL / 2) - CH_WALL / 2 - 1, 0, 0])
                box(0, CH_WALL + 2, LEG_Y1 + CH_D - 5.0, LEG_Y1 + CH_D - 2.5, z, z + 4);
    }
}

// ---------------- chain pieces from the download (scenes only)
module odc(name) { import(str(ODC, "/chain_link_225", name, ".stl")); }

if (PART == "mount") mount();
if (PART == "start") start();
if (PART == "mount_print") rotate([180, 0, 0]) translate([0, 0, -ZMF]) mount();
if (PART == "start_print") rotate([180, 0, 0]) translate([0, -RAIL_Y1, -ZTOP]) start();
