"""Asserts the 200 variant prints identically to the 300 build except z_bed_holder, z_bottom_holder and z_top_holder (the aluminium rail is cut to length, not printed).

Builds every frame/toolhead/Z-axis part in both variants (in memory / temp dirs, nothing in stl/ is touched) and
compares volume and extents. Enclosure printed parts are checked by cad/enclosure.py's own output (same lines).

Usage: python3 cad/variant_check.py
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
PROBE = r"""
import sys, json, tempfile
sys.path.insert(0, %r)
import z_axis, mercury_toolhead as T, toolhead_hex as H
out = {}
for n, (fn, rot) in z_axis.PRINT.items():
    t = z_axis.drop(z_axis.tm(fn().rotate(rot)))
    out["z_axis/" + n] = [round(t.volume, 1)] + t.extents.round(2).tolist()
P, installed, printed, info = T.build_all(tempfile.mkdtemp())
for n, M in printed.items():
    t = T.to_trimesh(M)
    out["toolhead/" + n] = [round(t.volume, 1)] + t.extents.round(2).tolist()
for n, M in H.build_all(write=False).items():
    t = H._tm(H.drop_to_bed(M.rotate(H.ROT[n])))
    out["toolhead_hex/" + n] = [round(t.volume, 1)] + t.extents.round(2).tolist()
print("JSON" + json.dumps(out))
"""


def probe(v):
    r = subprocess.run([sys.executable, "-c", PROBE % HERE], env=dict(os.environ, DARDEXY_VARIANT=v),
                       capture_output=True, text=True)
    line = [l for l in r.stdout.splitlines() if l.startswith("JSON")]
    if not line:
        raise SystemExit(r.stderr[-2000:])
    return json.loads(line[0][4:])


if __name__ == "__main__":
    a, b = probe("300"), probe("200")
    diff = sorted(k for k in a if a[k] != b[k])
    print("parts that differ in the 200 variant:", diff)
    assert diff == ["z_axis/z_bed_holder", "z_axis/z_bottom_holder", "z_axis/z_top_holder"], diff
    print("OK: only the bed holder and the two Z holders change.")
