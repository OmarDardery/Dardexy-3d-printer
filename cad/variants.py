"""Printer size variants: 300 (default, Rev 20.6) and 200 (214 mm MK2b-style bed, 209 mm holes).

One table drives the CAD scripts, the sim audit, the Klipper limits and the website export.
Pick a variant with the environment variable DARDEXY_VARIANT=200 (default 300); all 300 outputs stay as before.

The 200 variant shrinks the frame 100 mm in X and Y and the Z height (uprights 320, Z travel ~218).
Both variants use full-height uprights: they run from the floor to the underside of the top 2020 and the bottom X / Y members fit between them.
H (underside of the top 2020 to the top of the bottom 2020) = upright - 20. Printed parts that change:
  z_bed_holder_200.stl, z_bottom_holder_200.stl, z_top_holder_200.stl  (ROD_DY 120 -> 104.5: rods follow the bed's 209 mm
  hole spacing, so the holders are 31 mm shorter)
  (the heated bed sits on the Flux steel Y-axis carriage plate: SKU 26737 for 300, SKU 26813 for 200; z_bed_carriage[_200].stl is a reference model, not printed)
Every other printed STL (feet, gantry, toolhead, enclosure) is identical to the 300 one (checked by `python3 cad/variant_check.py`).

Usage:
  python3 cad/variants.py            # writes sim/variants.json
  python3 cad/variant_check.py       # asserts the 200 build prints identically except z_bed_holder, z_bottom_holder and z_top_holder
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---- numbers per variant (mm). "dx"/"dy" = frame shrink vs the 300 build.
VARIANTS = {
    "300": {
        "label": "300 mm bed (Rev 20.6)",
        "dx": 0.0, "dy": 0.0,
        "bed_plate_mm": [310, 310], "bed_hole_spacing_mm": 240.0, "print_area_mm": [300, 300], "car_bolt_mm": 104.7,
        "bed_holder_stl": "stl/z_axis/z_bed_holder.stl", "bed_carriage_stl": "stl/z_axis/z_bed_carriage.stl",
        "klipper_cfg": "klipper/printer.cfg",
        "upright_mm": 400.0,     # full-height uprights (floor to the underside of the top 2020): H = 380, Z travel ~299 (position_max 294)
    },
    "200": {
        "label": "200 mm bed (214 mm MK2b-style plate, 209 mm holes)",
        "dx": 100.0, "dy": 100.0,
        "bed_plate_mm": [214, 214], "bed_hole_spacing_mm": 209.0, "print_area_mm": [200, 200], "car_bolt_mm": 88.5,
        "bed_holder_stl": "stl/z_axis/z_bed_holder_200.stl", "bed_carriage_stl": "stl/z_axis/z_bed_carriage_200.stl",
        "klipper_cfg": "klipper/printer_200.cfg",
        "upright_mm": 320.0,     # H = 300, Z travel ~219 (position_max 214)
    },
}
BASE = {"frame_x_out": 460.0, "frame_y_out": 440.0, "x_rail": 375.0, "y_rail": 350.0, "x_beam": 420.0,
        "belt_cut_m": 1.90, "belt_path_m": 1.783}


def name():
    n = os.environ.get("DARDEXY_VARIANT", "300")
    if n not in VARIANTS:
        raise SystemExit(f"DARDEXY_VARIANT must be one of {sorted(VARIANTS)}, got {n!r}")
    return n


def active():
    return VARIANTS[name()]


def suffix():
    return "" if name() == "300" else "_" + name()


def derived(n):
    v = VARIANTS[n]
    dx, dy = v["dx"], v["dy"]
    fx, fy = BASE["frame_x_out"] - dx, BASE["frame_y_out"] - dy
    up = v["upright_mm"]
    h = up - 20.0
    belt_path = BASE["belt_path_m"] - 2 * (dx + dy) / 1000.0     # each CoreXY loop is ~2 (X + Y)
    return {
        "frame_outer_mm": [fx, fy, up + 20.0],
        "x_inner_mm": (fx - 40.0) / 2.0,                       # = X_INNER in z_axis.py
        "z_rod_half_spacing_mm": v["car_bolt_mm"],          # rods line up with the steel plate's carriage bolts (= CAR_BOLT)
        "extrusion_2020_cuts_mm": {
            "top_Y_through_corners": fy, "top_X_between": fx - 40.0,
            "bottom_X_between_uprights": fx - 40.0, "bottom_Y_between_uprights": fy - 40.0,
            "uprights_full_height": up, "x_beam": fx - 40.0},
        "mgn12_rail_cuts_mm": {"x_rail": BASE["x_rail"] - dx, "y_rail_each": BASE["y_rail"] - dy},
        "z_rod_cut_mm": h - 5.0, "z_rod_cut_range_mm": [h - 12.0, h + 4.0], "z_leadscrew_cut_mm": h - 30.0, "z_leadscrew_cut_range_mm": [h - 32.0, h - 20.0], "z_h_frame_mm": h,
        "belt_path_m": round(belt_path, 3), "belt_cut_per_loop_m": round(BASE["belt_cut_m"] - 2 * (dx + dy) / 1000.0, 2),
    }


# Klipper limits per variant (printer.cfg / printer_200.cfg); 200 numbers come from sim/report_200.json
KLIPPER = {
    "300": {"x_position": [-6.25, 305.0], "y_position": [0.0, 294.5], "z_position": [-2.0, 294.0],
            "mesh_min": [10, 10], "mesh_max": [275, 290], "bed_center": [150, 150]},
    "200": {"x_position": [-6.25, 205.0], "y_position": [0.0, 194.5], "z_position": [-2.0, 214.0],
            "mesh_min": [10, 10], "mesh_max": [175, 190], "bed_center": [100, 100]},
}
# Printed parts that differ from the 300 build (everything else prints identically)
CHANGED_STLS = {"300": [], "200": ["stl/z_axis/z_bed_holder_200.stl", "stl/z_axis/z_bottom_holder_200.stl", "stl/z_axis/z_top_holder_200.stl"]}
# Enclosure acrylic panels (W x H mm), from cad/enclosure.py
PANELS = {
    "300": {"side_left": [496, 570], "side_right": [496, 570], "rear": [478, 570], "door": [477, 568], "lid": [484, 496]},
    "200": {"side_left": [396, 490], "side_right": [396, 490], "rear": [378, 490], "door": [377, 488], "lid": [384, 396]},
}


def export():
    out = {}
    for n, v in VARIANTS.items():
        d = {**v, **derived(n), "klipper": KLIPPER[n], "changed_stls": CHANGED_STLS[n], "enclosure_panels_mm": PANELS[n],
             "enclosure_dxf_dir": "dxf/enclosure" + ("" if n == "300" else "_" + n),
             "sim_report": "sim/report.json" if n == "300" else f"sim/report_{n}.json"}
        out[n] = d
    return out


if __name__ == "__main__":
    import sys
    os.makedirs(os.path.join(ROOT, "sim"), exist_ok=True)
    p = os.path.join(ROOT, "sim", "variants.json")
    with open(p, "w") as f:
        json.dump(export(), f, indent=2)
    print("wrote", p)
