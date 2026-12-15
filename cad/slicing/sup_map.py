"""Support trunks above a height: per cluster, the XY size at each 5 mm step. usage: sup_map.py PLATE.3mf [ZMIN]"""
import zipfile, re, sys, collections
import numpy as np
from scipy import ndimage
z = zipfile.ZipFile(sys.argv[1]); zmin = float(sys.argv[2]) if len(sys.argv) > 2 else 20
zn = 0; typ = ''; X = Y = 0; pts = collections.defaultdict(list)
g = next(n for n in z.namelist() if re.match(r"Metadata/plate_\d+\.gcode$", n))
for l in z.read(g).decode(errors='ignore').splitlines():
    if l.startswith('; Z_HEIGHT:'): zn = float(l.split(':')[1])
    elif l.startswith('; FEATURE:'): typ = l.split(':', 1)[1].strip()
    elif l.startswith('G1'):
        m = re.search(r' X([\d.]+)', l); n = re.search(r' Y([\d.]+)', l)
        if m: X = float(m.group(1))
        if n: Y = float(n.group(1))
        if 'Support' in typ and ' E' in l and zn >= zmin: pts[zn].append((X, Y))
for zz in sorted(pts):
    if abs(zz / 5 - round(zz / 5)) > 0.02: continue
    a = np.array(pts[zz]); img = np.zeros((260, 260), bool)
    for x, y in a: img[int(y), int(x)] = True
    lab, k = ndimage.label(ndimage.binary_dilation(img, iterations=2))
    sizes = []
    for i in range(1, k + 1):
        ys, xs = np.nonzero(lab == i); sizes.append(f"({xs.mean():.0f},{ys.mean():.0f}) {np.ptp(xs)-3}x{np.ptp(ys)-3}mm")
    print(f"z {zz:5.1f}: {k} trunks: " + "; ".join(sizes))
