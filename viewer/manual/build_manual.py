"""Build site/manual/index.html for the 3D scroll manual. Standalone: does not touch the site pages.

From viewer/:  python3 manual/build_manual.py site && npx esbuild manual/manual.js --bundle --minify --format=esm --outfile=site/manual/manual.js
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = ["frame", "gantry", "z", "toolhead", "board"]          # parts present in data/ are included in this order


# leader step -> steps that repeat it elsewhere (same action and fasteners, other place). Shown once, then "Repeat x N".
REPEATS = {
    "F4.1": ["F4.3", "F4.5", "F4.7"], "F4.2": ["F4.4", "F4.6", "F4.8"],
    "F5.1": ["F5.2", "F5.3", "F5.4"], "F6.1": ["F6.2"], "F6.3": ["F6.4"],
    "Z3.1": ["Z3.2", "Z3.3", "Z3.4"],
    "Z4.L": ["Z4.R"], "Z5.L": ["Z5.R"], "Z6.L": ["Z6.R"], "Z7.L": ["Z7.R"], "Z9.L": ["Z9.R"],
}


def collapse(scenes, objects):
    """Drop follower steps, point their actions at the leader (flag g = ghost while the leader plays)."""
    by = {s["id"]: s for s in scenes}
    lead = {}
    for L, fs in REPEATS.items():
        for f in fs:
            assert by[f]["counts"] == by[L]["counts"], f"repeat group {L}: {f} has different fasteners"
            lead[f] = L
        by[L]["repeat"] = [by[f]["title"] for f in fs]
    for o in objects:
        for a in o["acts"]:
            if a["scene"] in lead:
                a["scene"] = lead[a["scene"]]; a["g"] = 1
    return [s for s in scenes if s["id"] not in lead]


def main(dest):
    parts, scenes, objects = [], [], []
    for pid in ORDER:
        f = HERE / "data" / f"{pid}.json"
        if f.exists():
            d = json.loads(f.read_text())
            parts.append(d["part"]); scenes += d["scenes"]; objects += d["objects"]
            for lift in d.get("lifts", []):          # e.g. the frame rises 65 mm when the feet go on
                ids = {s["id"] for s in scenes if s["part"] == lift["part"]}
                for o in objects:
                    if o["acts"][0]["scene"] in ids:
                        o["acts"].append(dict(scene=lift["scene"], order=lift["order"], type="shift", to=[0, 0, lift["dz"]]))
    scenes = collapse(scenes, objects)
    out = Path(dest) / "manual"
    out.mkdir(parents=True, exist_ok=True)
    blob = json.dumps(dict(parts=parts, scenes=scenes, objects=objects), separators=(",", ":")).replace("</", "<\\/")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark"><meta name="description" content="Animated assembly steps for the Dardexy printer: frame, Z axis, and drafts of the toolhead and electronics.">
<title>Dardexy animated manual</title><link rel="icon" href="../assets/favicon.svg" type="image/svg+xml"><style>{(HERE / 'manual.css').read_text()}</style></head><body>
<canvas id="c" aria-hidden="true"></canvas>
<header id="top"><a class="brand" href="../">Dardexy<i>.</i></a><a href="../guide/">Build guide</a></header>
<nav id="toc" aria-label="Steps"><h1>Animated manual</h1><p>The frame and Z axis are finished. Toolhead and mainboard are drafts, and the gantry is still missing.</p></nav>
<section id="card" aria-label="Current step"><div id="text" aria-live="polite"></div><div id="ctl"></div></section><main id="scenes"></main>
<noscript><p id="nojs">This page needs JavaScript. The <a href="../guide/">build guide</a> works without it.</p></noscript>
<script id="manual-data" type="application/json">{blob}</script><script type="module" src="./manual.js"></script></body></html>"""
    assets = HERE / "_assets"
    if assets.exists():
        shutil.copytree(assets, out / "assets", dirs_exist_ok=True)
    (out / "index.html").write_text(html, encoding="utf-8")
    print("wrote", out / "index.html", len(scenes), "scenes")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "site")
