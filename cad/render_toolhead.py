"""Product-style renders of the Rev 17 toolhead, taken from the three.js viewer (real z-buffer and creased normals)
with Playwright: cover on (front and rear), exploded, underside. Writes docs/img/toolhead_rev17_render.png.

Needs Node + Playwright/Chromium. Build the viewer first: (cd viewer && npm run build)."""
import os, subprocess, tempfile
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIEWS = [("iso", "Cover on: front (4010 grille, rounded R5 front edges)"),
         ("rear", "Rear: carriage block and belt clamp (probe on the toolhead's right)"),
         ("exploded", "Exploded: block, body with U duct, 5015, magnetic cover"),
         ("under", "Underside: two jets round the Volcano nozzle")]


def crop(im, pad=40):
    a = np.asarray(im.convert("RGB")).astype(int)
    bg = a[a.shape[0] - 60, a.shape[1] // 2]                    # stage background (inside the rounded border)
    mask = np.abs(a - bg).sum(axis=2) > 18
    mask[:90, :260] = False                                     # stage label ("Toolhead")
    mask[:16], mask[-16:], mask[:, :16], mask[:, -16:] = False, False, False, False   # stage border
    ys, xs = np.where(mask)
    return im.crop((max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, im.width), min(ys.max() + pad, im.height)))


with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ)
    if "NODE_PATH" not in env:
        env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", os.path.join(ROOT, "viewer", "render_toolhead.cjs"), tmp], check=True, env=env)
    shots = [crop(Image.open(os.path.join(tmp, f"{k}.png"))) for k, _ in VIEWS]

fig, axs = plt.subplots(2, 2, figsize=(14, 11), facecolor="white")
for ax, im, (_, title) in zip(axs.flat, shots, VIEWS):
    ax.imshow(im); ax.set_title(title, fontsize=12, fontweight="bold"); ax.axis("off")
fig.suptitle("Toolhead Rev 17: carriage block (purple) + one-piece body with U duct (blue) + magnetic front cover (teal)",
             fontsize=13, fontweight="bold")
fig.tight_layout()
out = os.path.join(ROOT, "docs", "img", "toolhead_rev17_render.png")
fig.savefig(out, dpi=110, facecolor="white"); print(out)
