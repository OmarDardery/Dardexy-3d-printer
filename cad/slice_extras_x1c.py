"""Slice plates with the exact same X1C / PETG-HS settings as cad/slice_x1c.py, using Bambu Studio
from Flathub (com.bambulab.BambuStudio).

Usage: python3 cad/slice_extras_x1c.py [plate ids...]   (default: 4; e.g. `2 4 5` re-slices Prints 2, 4 and 5)
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slice_x1c as S

FP = os.path.expanduser("~/.local/share/flatpak/app/com.bambulab.BambuStudio/current/active/files")
prof = glob.glob(os.path.join(FP, "**", "profiles", "BBL"), recursive=True)
assert prof, "Bambu Studio flatpak profiles not found"
S.PROF_ROOT = prof[0]
WRAP = "/tmp/claude_bambu_run.sh"
with open(WRAP, "w") as f:
    f.write('#!/bin/sh\nmkdir -p /tmp/claude-0/xdg; chmod 700 /tmp/claude-0/xdg; export XDG_RUNTIME_DIR=/tmp/claude-0/xdg\nexec dbus-run-session -- flatpak run --filesystem=/home --filesystem=/tmp --user --command=bambu-studio com.bambulab.BambuStudio "$@"\n')
os.chmod(WRAP, 0o755)
S.BAMBU_RUN = WRAP

PLATE = {
    "id": 4,
    "name": "print4_spare_rail_tool_extra_shims_petg_hs.gcode.3mf",
    "title": "Print 4: 2nd Rail Alignment Tool + 4 Extra M5 Shims (0 Sup, 0 Brim)",
    "process": "nosup_nobrim",
    "stls": ["stl/zerog_m1_1/rail_alignment_tool.stl", "stl/toolhead/m5_idler_shims_x4_extra.stl"],
}
PLATE5 = {
    "id": 5,
    "name": "print5_nozzle_brush_mount_petg_hs.gcode.3mf",
    "title": "Print 5: Bed-Mounted Nozzle Brush Base + Holder (0 Sup, 0 Brim)",
    "process": "nosup_nobrim",
    "stls": ["stl/toolhead/nozzle_brush_base.stl", "stl/toolhead/nozzle_brush_holder.stl"],
}

if __name__ == "__main__":
    ids = [int(a) for a in sys.argv[1:]] or [4]
    plates = {p["id"]: p for p in S.PLATES + [PLATE, PLATE5]}
    cfg = S.write_x1c_profiles()
    for i in ids:
        print(S.slice_plate(plates[i], cfg))
