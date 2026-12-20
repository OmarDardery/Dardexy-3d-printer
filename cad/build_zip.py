"""Rebuild dist/hypercube_300v2_mercury_one1_stls.zip: docs, Klipper, sim reports, DXFs and only the STLs the build prints
(plus the optional shims / bushing / Y endstop). Superseded parts (stl/legacy/), the non-Flux X-joint and tower variants,
the tapped tension plates, the *_installed viewer copies and the steel carriage plate models (z_bed_carriage*) are left out.
Usage: python3 cad/build_zip.py"""
import os, zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "dist", "hypercube_300v2_mercury_one1_stls.zip")
DOCS = ["README.md", "BUILD_KIT.md", "PARTS_LIST.md", "PARTS_LIST_200.md", "BOM.md", "BOM.csv",
        "docs/toolhead_hex.md",
        "klipper/printer.cfg", "klipper/printer_200.cfg", "klipper/macros.cfg", "klipper/clean_nozzle.cfg",
        "klipper/test/run_klippy_check.sh", "klipper/test/smoke.gcode",
        "sim/report.json", "sim/report_200.json", "sim/variants.json", "sim/flux425_prep_report.json",
        "sim/z_fit.json", "sim/z_fit_200.json"]
ZG = ["rail_alignment_tool", "left_pulley_alignment_tool", "right_pulley_alignment_tool", "front_tower_tool",
      "a_stepper_mount_bottom_left", "a_stepper_mount_bottom_right", "a_stepper_mount_top_left", "a_stepper_mount_top_right",
      "a_front_tower_left_flux425", "a_front_tower_right_flux425", "front_tension_plate_t-nut_1", "front_tension_plate_t-nut_2",
      "XJoint_left_bottom_flux425", "XJoint_right_bottom_flux425", "XJoint_left_top", "XJoint_right_top",
      "a_Xjoint_8mm_Idler_Spacers", "a_Xjoint_9mm_Idler_Spacers", "a_Xjoint_10mm_Idler_Spacers", "a_FlangeSpacer_pair",
      "RearSplitloomArm_V1-1-0", "y_endstop"]
STL = ([f"stl/zerog_m1_1/{n}.stl" for n in ZG] +
       [f"stl/toolhead_hex/{n}.stl" for n in ("hex_plate", "hex_clamp", "hex_cover", "hex_duct")] +
       ["stl/toolhead_hex/build_info.json"] +
       [f"stl/toolhead/{n}.stl" for n in ("y_homing_bumper_left", "y_homing_bumper_right", "x_stop_block_left",
                                          "x_stop_block_right", "m5_idler_shims_x32", "idler_bushing_5to3_30mm_x8")] +
       [f"stl/drag_chain/{n}.stl" for n in ("drag_chain_end_holder", "drag_chain_link", "drag_chain_start")] +
       ["cad/drag_chain.scad", "docs/drag_chain.md"] +
       [f"stl/z_axis/{n}.stl" for n in ("z_bed_holder", "z_bed_holder_200", "z_bottom_holder",
                                         "z_bottom_holder_200", "z_top_holder", "z_top_holder_200", "z_rod_spacers", "frame_foot")] +
       sorted(f"stl/enclosure/{f}" for f in os.listdir(os.path.join(ROOT, "stl", "enclosure")) if f.endswith(".stl")))
DXF = sorted(f"dxf/{d}/{f}" for d in ("enclosure", "enclosure_200") for f in os.listdir(os.path.join(ROOT, "dxf", d)))

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for rel in DOCS + STL + DXF:
        z.write(os.path.join(ROOT, rel), "dardexy/" + rel)
print(f"{OUT}: {len(DOCS + STL + DXF)} files, {os.path.getsize(OUT) / 1e6:.1f} MB")
