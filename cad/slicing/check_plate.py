"""Check sliced plates: on the plate, brim, tallest support, part height, time, grams, warnings.
usage: check_plate.py PLATE.gcode.3mf ..."""
import re, sys, zipfile
for p in sys.argv[1:]:
    z = zipfile.ZipFile(p)
    g = next(n for n in z.namelist() if re.match(r"Metadata/plate_\d+\.gcode$", n))
    s = z.read("Metadata/slice_info.config").decode()
    outside = re.findall(r'key="outside" value="([^"]+)"', s)
    warn = re.findall(r'<warning[^>]*msg="([^"]+)"', s)
    t = int(re.findall(r'key="prediction" value="([^"]+)"', s)[0]); w = float(re.findall(r'key="weight" value="([^"]+)"', s)[0])
    z_now, typ, maxz, supz, brim, sup_mm, first_layer_types = 0.0, "", 0.0, 0.0, 0, 0.0, set()
    sup_layers = set()
    for line in z.read(g).decode(errors="ignore").splitlines():
        if line.startswith("; Z_HEIGHT:"):
            z_now = float(line.split(":")[1])
        elif line.startswith("; FEATURE:"):
            typ = line.split(":", 1)[1].strip()
            if z_now <= 0.25: first_layer_types.add(typ)
        elif line.startswith(("G1", "G2", "G3")) and " E" in line and not line.startswith("G1 E"):
            e = re.search(r" E([\d.]+)", line)
            if e and float(e.group(1)) > 0:
                if "Support" in typ:
                    supz = max(supz, z_now); sup_layers.add(z_now)
                elif typ not in ("Prime tower", "Wipe tower"):
                    maxz = max(maxz, z_now)
                if typ == "Brim": brim += 1
    print(f"{p.split('/')[-2]}/{p.split('/')[-1]}: {t//3600}h {t%3600//60:02d}m {w:.0f} g | part top {maxz:.1f} mm | "
          f"support top {supz:.1f} mm | brim {'yes' if brim else 'NO'} | outside {set(outside)} | first layer {sorted(first_layer_types)} | warnings {warn}")
