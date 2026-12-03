"""Slice the build-stage batches in cad/slice_x1c.py (PLATES) with Bambu Studio from Flathub
(com.bambulab.BambuStudio), using the exact same X1C / PETG-HS / Textured PEI settings.

Usage:
  python3 cad/slice_extras_x1c.py          # slice all batches -> sliced/, summary, preview, dist zip
  python3 cad/slice_extras_x1c.py 3 6      # re-slice only batches 3 and 6 (no summary/zip rebuild)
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

if __name__ == "__main__":
    ids = [int(a) for a in sys.argv[1:]]
    if not ids:
        S.main()
    else:
        cfg = S.write_x1c_profiles()
        plates = {p["id"]: p for p in S.PLATES}
        for i in ids:
            print(S.slice_plate(plates[i], cfg))
