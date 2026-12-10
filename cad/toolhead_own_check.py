"""Interference check of the 5 own parts against each other and the fixed hardware (installed frame)."""
import itertools, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toolhead_own as O
from toolhead_own import *
from mercury_toolhead import from_trimesh


def build_parts():
    return {"plate": O.build_plate(), "shroud": O.build_shroud(), "cover": O.build_cover(),
            "probe": T.build_probe_mount(P), "duct": O.build_duct()}


def hardware():
    hz0 = P.hs_z0
    hw = {
        "heatsink": box(-10, 10, HS_FRONT, HS_BACK, hz0, P.hs_z1),
        "volcano_block": box(-10, 10, NY - 10, NY + 10, -23.0, -5.5),
        "fan4010": box(-20, 20, P.FRONT_Y0 - 10.0, P.FRONT_Y0, P.FAN_Z_CTR - 20, P.FAN_Z_CTR + 20),
        "carriage": box(-22.7, 22.7, -13.5, 13.5, 23.0, 33.0),
        "rail": box(-200, 200, -6, 6, 20.0, 28.0),
        "beam": box(-200, 200, -10, 10, 0.0, 20.0),
        "belts": union([box(min(s * 25.0, s * 200), max(s * 25.0, s * 200), -21.58, -20.2, z, z + 6.0) for s in (-1, 1) for z in (2.0, 12.0)]),
        "grabbers": load_e34m1("e34m1_belt_grabbers"),
        "ptfe": zcyl(NX, NY, ROOF_Z[0], 60.0, 4.0),
        "blower5015": from_trimesh(trimesh.load(os.path.join(T.E34M1_DIR, "installed", "ref_5015_blower.stl"))),
        "probe_body": zcyl(P.PROBE_X, P.PROBE_Y, P.NOZZLE_TIP_Z + P.PROBE_TIP_ABOVE_NOZZLE, P.NOZZLE_TIP_Z + P.PROBE_TIP_ABOVE_NOZZLE + 72.0, 12.0),
    }
    return {k: v for k, v in hw.items() if v is not None}


if __name__ == "__main__":
    parts, hw = build_parts(), hardware()
    print("-- part vs part (mm3)")
    for (a, A), (b, B) in itertools.combinations(parts.items(), 2):
        v = (A ^ B).volume()
        if v > 0.5: print(f"  {a:7s} x {b:7s} {v:8.1f}")
    print("-- part vs hardware (mm3)")
    for a, A in parts.items():
        for b, B in hw.items():
            v = (A ^ B).volume()
            if v > 0.5: print(f"  {a:7s} x {b:14s} {v:8.1f}")
