"""Fail if any *line_width setting in a sliced 3mf is a percentage. Bambu Studio reads "100%" as 100 mm
and refuses the file ("too large line width"). usage: check_widths.py PLATE.gcode.3mf ..."""
import json, sys, zipfile
bad = 0
for p in sys.argv[1:]:
    d = json.loads(zipfile.ZipFile(p).read("Metadata/project_settings.config"))
    hits = {k: v for k, v in d.items() if k.endswith("line_width") and "%" in (v if isinstance(v, str) else " ".join(map(str, v)))}
    print(f"{p}: {'OK' if not hits else 'BAD ' + str(hits)}")
    bad += bool(hits)
sys.exit(1 if bad else 0)
