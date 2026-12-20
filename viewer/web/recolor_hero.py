"""Recolour the flat background of the hero renders to the brand surface colours.

The renders have a flat studio background. Pixels close to it are shifted to
the brand colour in proportion to how close they are, so anti-aliased edges
blend in. Run once after a new render:  python3 web/recolor_hero.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
SOFT = 40.0  # colour distance over which a pixel goes from "background" to "model"
TARGETS = {
    "hero-light.webp": (0xFF, 0xFC, 0xF6),  # surface, light theme (#FFFCF6)
    "hero-dark.webp": (0x11, 0x29, 0x40),   # surface, dark theme (#112940)
}

for name, new in TARGETS.items():
    path = HERE / name
    img = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    old = img[0, 0].copy()  # corner pixel is pure background
    dist = np.linalg.norm(img - old, axis=2)
    keep = np.clip(dist / SOFT, 0, 1)[..., None]
    out = img + (1 - keep) * (np.array(new, np.float32) - old)
    Image.fromarray(np.clip(out, 0, 255).round().astype(np.uint8)).save(path, "WEBP", quality=88, method=6)
    print(f"{name}: background {tuple(int(c) for c in old)} -> {new}")
