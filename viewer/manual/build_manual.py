"""Build site/manual/index.html for the 3D scroll manual. Standalone: does not touch the site pages.

From viewer/:  python3 manual/build_manual.py site && npx esbuild manual/manual.js --bundle --minify --format=esm --outfile=site/manual/manual.js
"""
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = ["frame", "gantry", "z", "toolhead", "board"]          # parts present in data/ are included in this order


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
    out = Path(dest) / "manual"
    out.mkdir(parents=True, exist_ok=True)
    blob = json.dumps(dict(parts=parts, scenes=scenes, objects=objects), separators=(",", ":")).replace("</", "<\\/")
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dardexy 3D build manual</title><style>{(HERE / 'manual.css').read_text()}</style></head><body>
<canvas id="c"></canvas><div id="barwrap"><div id="bar"></div></div>
<div id="wip">Work in progress: Frame and Z axis are done; the toolhead and the mainboard (a schematic draft) are drafts. The XY gantry is still to come.</div><nav id="toc"><h1>Dardexy build manual</h1></nav><div id="card"></div><main id="scenes"></main>
<script id="manual-data" type="application/json">{blob}</script><script type="module" src="./manual.js"></script></body></html>"""
    assets = HERE / "_assets"
    if assets.exists():
        shutil.copytree(assets, out / "assets", dirs_exist_ok=True)
    (out / "index.html").write_text(html, encoding="utf-8")
    print("wrote", out / "index.html", len(scenes), "scenes")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "site")
