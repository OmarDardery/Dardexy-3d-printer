"""Part-cooling CFD for hex_duct (OpenFOAM v1912+, simpleFoam kOmegaSST, steady, incompressible, no heat transfer).

Usage:
  python3 cad/cfd_duct.py CASE_DIR DUCT_INSTALLED.stl [--np 4] [--iters 800]
  python3 cad/cfd_duct.py --metrics CASE_DIR
  python3 cad/cfd_duct.py --plot CASE_A CASE_B LABEL_A LABEL_B OUT.png
Needs OpenFOAM (Ubuntu: apt install openfoam) and mpirun; WM_PROJECT_DIR is set to /usr/share/openfoam.
Builds the case (duct + Volcano block + nozzle + M12 probe body + a blower stand-in that closes the collar),
meshes it (blockMesh + snappyHexMesh), runs simpleFoam and writes CASE_DIR/metrics.json.

Model:
  - Inlet: the 5015 outlet face inside the duct collar, fixed flow 1.4 L/s (same assumed 5015 flow as the
    earlier toolhead CFD in docs/toolhead_box.md; the fan curve is not modelled).
  - Bed: a no-slip wall 0.5 mm below the nozzle tip (Z -35.0). Other domain faces are open (p = 0).
  - Not modelled: the cover, 4010 airflow, heat. Results compare duct designs; absolute numbers carry about +-10 %.
Metrics (m/s): mean |U| in the air layer 0.25..1.25 mm above the bed, in rings round the nozzle axis and in
quadrants (r 1..10 mm); mean |U| in a shell 1 mm round the heater block; and the share of the flow leaving each
slot (flux through planes just outside the left, right and rear inner faces of the U).
"""
import json
import math
import os
import re
import shutil
import subprocess
import sys

import numpy as np
import trimesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toolhead_hex as H
from toolhead_hex import box, union
from mercury_toolhead import from_trimesh

BED_Z = H.HEX_TIP_Z - 0.5
NX, NY = H.NX, H.NY
DOM = (-55.0, 65.0, -85.0, 25.0, BED_Z, 15.0)
CELL = 2.0
Q_IN = 1.4e-3                       # m3/s
CAP_Z = 0.3                         # blower stand-in bottom (inlet plane) inside the collar
COLLAR_IN = (H.B_X0 - 0.1, H.B_X0 + 15.3, H.B_YMAX - 20.3, H.B_YMAX + 0.3)
HEADER = """FoamFile
{{
    version 2.0;
    format ascii;
    class {cls};
    object {obj};
}}
"""


def w(path, cls, obj, body):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(HEADER.format(cls=cls, obj=obj) + body)


def geometry(case, duct_stl):
    hw = H.hardware_hex()
    duct = from_trimesh(trimesh.load(duct_stl))
    cap = box(H.B_X0, H.B_X0 + 16.8, H.B_YMAX - 21.8, H.B_YMAX + 1.8, CAP_Z, 15.0)
    solid = union([duct, cap, hw["volcano_block"], hw["nozzle"], hw["probe_body"]])
    solid = solid ^ box(*DOM[:4], BED_Z + 0.3, DOM[5] - 0.5)       # keep clear of the domain faces
    m = trimesh.Trimesh(*[np.asarray(a) for a in (solid.to_mesh().vert_properties[:, :3], solid.to_mesh().tri_verts)])
    c, n = m.triangles_center, m.face_normals
    x0, x1, y0, y1 = COLLAR_IN
    inlet = (np.abs(c[:, 2] - CAP_Z) < 1e-4) & (n[:, 2] < -0.99) & (c[:, 0] > x0) & (c[:, 0] < x1) & \
            (c[:, 1] > y0) & (c[:, 1] < y1)
    os.makedirs(f"{case}/constant/triSurface", exist_ok=True)
    s = 1e-3                                                     # mm -> m
    for name, mask in (("walls", ~inlet), ("inlet", inlet)):
        sub = m.submesh([np.where(mask)[0]], append=True)
        sub.apply_scale(s)
        sub.export(f"{case}/constant/triSurface/{name}.stl")
    area = float(m.area_faces[inlet].sum())
    return area


def write_case(case, n_proc, iters):
    s = 1e-3
    x0, x1, y0, y1, z0, z1 = [v * s for v in DOM]
    nx, ny, nz = [int(round((b - a) / CELL)) for a, b in ((DOM[0], DOM[1]), (DOM[2], DOM[3]), (DOM[4], DOM[5]))]
    w(f"{case}/system/blockMeshDict", "dictionary", "blockMeshDict", f"""
convertToMeters 1;
vertices ( ({x0} {y0} {z0}) ({x1} {y0} {z0}) ({x1} {y1} {z0}) ({x0} {y1} {z0})
           ({x0} {y0} {z1}) ({x1} {y0} {z1}) ({x1} {y1} {z1}) ({x0} {y1} {z1}) );
blocks ( hex (0 1 2 3 4 5 6 7) ({nx} {ny} {nz}) simpleGrading (1 1 1) );
boundary
(
    bed {{ type wall; faces ((0 3 2 1)); }}
    atmosphere {{ type patch; faces ((4 5 6 7) (0 4 7 3) (1 2 6 5) (0 1 5 4) (3 7 6 2)); }}
);
""")
    tip = H.HEX_TIP_Z
    fine = [v * s for v in (-15.0, 15.0, -48.0, -19.0, BED_Z, tip + 4.5)]
    mid = [v * s for v in (-25.0, 40.0, -55.0, -8.0, BED_Z, 3.0)]
    loc = [v * s for v in (-40.0, 10.0, 5.0)]
    w(f"{case}/system/snappyHexMeshDict", "dictionary", "snappyHexMeshDict", f"""
castellatedMesh true; snap true; addLayers false;
geometry
{{
    walls.stl {{ type triSurfaceMesh; name walls; }}
    inlet.stl {{ type triSurfaceMesh; name inlet; }}
    fine {{ type searchableBox; min ({fine[0]} {fine[2]} {fine[4]}); max ({fine[1]} {fine[3]} {fine[5]}); }}
    mid {{ type searchableBox; min ({mid[0]} {mid[2]} {mid[4]}); max ({mid[1]} {mid[3]} {mid[5]}); }}
}};
castellatedMeshControls
{{
    maxLocalCells 4000000; maxGlobalCells 8000000; minRefinementCells 0; nCellsBetweenLevels 2;
    maxLoadUnbalance 0.1; resolveFeatureAngle 30; allowFreeStandingZoneFaces true;
    features ();
    refinementSurfaces
    {{
        walls {{ level (3 3); patchInfo {{ type wall; }} }}
        inlet {{ level (3 3); patchInfo {{ type patch; }} }}
    }}
    refinementRegions
    {{
        fine {{ mode inside; levels ((1E15 3)); }}
        mid {{ mode inside; levels ((1E15 2)); }}
    }}
    locationInMesh ({loc[0]} {loc[1]} {loc[2]});
}}
snapControls {{ nSmoothPatch 3; tolerance 2.0; nSolveIter 50; nRelaxIter 5; nFeatureSnapIter 10;
               implicitFeatureSnap true; explicitFeatureSnap false; multiRegionFeatureSnap false; }}
addLayersControls {{ relativeSizes true; layers {{}}; expansionRatio 1.2; finalLayerThickness 0.5; minThickness 0.1;
                    nGrow 0; featureAngle 60; nRelaxIter 3; nSmoothSurfaceNormals 1; nSmoothNormals 3;
                    nSmoothThickness 10; maxFaceThicknessRatio 0.5; maxThicknessToMedialRatio 0.3;
                    minMedialAxisAngle 90; nBufferCellsNoExtrude 0; nLayerIter 50; }}
meshQualityControls {{ maxNonOrtho 65; maxBoundarySkewness 20; maxInternalSkewness 4; maxConcave 80;
                      minVol 1e-16; minTetQuality 1e-15; minArea -1; minTwist 0.02; minDeterminant 0.001;
                      minFaceWeight 0.05; minVolRatio 0.01; minTriangleTwist -1; nSmoothScale 4;
                      errorReduction 0.75; relaxed {{ maxNonOrtho 75; }} }}
mergeTolerance 1e-6;
""")
    w(f"{case}/system/controlDict", "dictionary", "controlDict", f"""
application simpleFoam; startFrom latestTime; startTime 0; stopAt endTime; endTime {iters}; deltaT 1;
writeControl timeStep; writeInterval {iters}; purgeWrite 1; writeFormat ascii; writePrecision 12;
writeCompression off; timeFormat general; timePrecision 6; runTimeModifiable false;
""")
    w(f"{case}/system/fvSchemes", "dictionary", "fvSchemes", """
ddtSchemes { default steadyState; }
gradSchemes { default Gauss linear; grad(U) cellLimited Gauss linear 1; }
divSchemes { default none; div(phi,U) bounded Gauss linearUpwind grad(U); div(phi,k) bounded Gauss upwind;
             div(phi,omega) bounded Gauss upwind; div((nuEff*dev2(T(grad(U))))) Gauss linear; }
laplacianSchemes { default Gauss linear limited corrected 0.5; }
interpolationSchemes { default linear; }
snGradSchemes { default limited corrected 0.5; }
wallDist { method meshWave; }
""")
    w(f"{case}/system/fvSolution", "dictionary", "fvSolution", """
solvers
{
    p { solver GAMG; tolerance 1e-7; relTol 0.05; smoother GaussSeidel; }
    "(U|k|omega)" { solver smoothSolver; smoother symGaussSeidel; tolerance 1e-8; relTol 0.1; }
}
SIMPLE { nNonOrthogonalCorrectors 1; consistent yes;
         residualControl { p 1e-4; U 1e-5; "(k|omega)" 1e-5; } }
relaxationFactors { equations { U 0.7; ".*" 0.7; } fields { p 0.5; } }
""")
    w(f"{case}/system/decomposeParDict", "dictionary", "decomposeParDict",
      f"numberOfSubdomains {n_proc};\nmethod simple;\nsimpleCoeffs {{ n ({n_proc // 2 if n_proc > 1 else 1} {2 if n_proc > 1 else 1} 1); delta 0.001; }}\n")
    w(f"{case}/constant/transportProperties", "dictionary", "transportProperties",
      "transportModel Newtonian;\nnu 1.6e-05;\n")
    w(f"{case}/constant/turbulenceProperties", "dictionary", "turbulenceProperties",
      "simulationType RAS;\nRAS { RASModel kOmegaSST; turbulence on; printCoeffs off; }\n")
    k_in, om_in = 0.05, 300.0
    fields = {
        "U": ("volVectorField", "[0 1 -1 0 0 0 0]", "uniform (0 0 0)",
              f"inlet {{ type flowRateInletVelocity; volumetricFlowRate {Q_IN}; value uniform (0 0 0); }}",
              "{ type noSlip; }", "{ type pressureInletOutletVelocity; value uniform (0 0 0); }"),
        "p": ("volScalarField", "[0 2 -2 0 0 0 0]", "uniform 0", "inlet { type zeroGradient; }",
              "{ type zeroGradient; }", "{ type totalPressure; p0 uniform 0; value uniform 0; }"),
        "k": ("volScalarField", "[0 2 -2 0 0 0 0]", f"uniform {k_in}",
              f"inlet {{ type fixedValue; value uniform {k_in}; }}",
              "{ type kqRWallFunction; value uniform 0.05; }",
              f"{{ type inletOutlet; inletValue uniform 1e-4; value uniform 1e-4; }}"),
        "omega": ("volScalarField", "[0 0 -1 0 0 0 0]", f"uniform {om_in}",
                  f"inlet {{ type fixedValue; value uniform {om_in}; }}",
                  f"{{ type omegaWallFunction; value uniform {om_in}; }}",
                  f"{{ type inletOutlet; inletValue uniform 10; value uniform 10; }}"),
        "nut": ("volScalarField", "[0 2 -1 0 0 0 0]", "uniform 0", "inlet { type calculated; value uniform 0; }",
                "{ type nutkWallFunction; value uniform 0; }", "{ type calculated; value uniform 0; }"),
    }
    for name, (cls, dim, init, inlet, wall, atm) in fields.items():
        w(f"{case}/0.orig/{name}", cls, name, f"""
dimensions {dim};
internalField {init};
boundaryField
{{
    {inlet}
    walls {wall}
    bed {wall}
    atmosphere {atm}
}}
""")


def run(case, cmd, log):
    env = dict(os.environ, WM_PROJECT_DIR="/usr/share/openfoam", FOAM_SIGFPE="false")
    with open(f"{case}/log.{log}", "w") as f:
        r = subprocess.run(cmd, cwd=case, stdout=f, stderr=subprocess.STDOUT, env=env, shell=True)
    if r.returncode:
        raise SystemExit(f"{cmd} failed, see {case}/log.{log}")


def read_field(path):
    txt = open(path).read()
    m = re.search(r"internalField\s+nonuniform\s+List<(\w+)>\s*\n?(\d+)\s*\n?\(", txt)
    n = int(m.group(2))
    body = txt[m.end():]
    if m.group(1) == "vector":
        a = np.array(re.findall(r"\(([^()]+)\)", body[: body.index("\n)\n") + 3])[:n], dtype=object)
        return np.array([list(map(float, s.split())) for s in a])
    return np.array(body[: body.index("\n)\n")].split()[:n], dtype=float)


def _list(path):
    """Body of an ASCII OpenFOAM list file (points, faces, owner, neighbour)."""
    txt = open(path).read()
    m = re.search(r"\n(\d+)\s*\n\(", txt)
    return int(m.group(1)), txt[m.end(): txt.rindex(")")]


def cell_geometry(case):
    """Cell centres (mm) and volumes (mm3) from constant/polyMesh (pyramid decomposition about face centres)."""
    pm = f"{case}/constant/polyMesh"
    n, b = _list(f"{pm}/points")
    pts = np.array(re.findall(r"\(([^()]+)\)", b)[:n], dtype=object)
    pts = np.array([s.split() for s in pts], dtype=float) * 1e3
    n, b = _list(f"{pm}/faces")
    faces = [list(map(int, s.split())) for s in re.findall(r"\d+\(([^()]+)\)", b)[:n]]
    owner = np.array(_list(f"{pm}/owner")[1].split(), dtype=int)
    nb = np.array(_list(f"{pm}/neighbour")[1].split(), dtype=int)
    nc = int(max(owner.max(), nb.max())) + 1
    Sf, Cf = np.zeros((len(faces), 3)), np.zeros((len(faces), 3))
    by_n = {}
    for i, f in enumerate(faces):
        by_n.setdefault(len(f), []).append(i)
    for k, idx in by_n.items():
        idx = np.array(idx)
        F = np.array([faces[i] for i in idx])
        P = pts[F]                                           # (m, k, 3)
        c0 = P.mean(axis=1)
        a = np.zeros((len(idx), 3)); ac = np.zeros((len(idx), 3)); am = np.zeros(len(idx))
        for j in range(k):
            p1, p2 = P[:, j], P[:, (j + 1) % k]
            tri = 0.5 * np.cross(p1 - c0, p2 - c0)
            mag = np.linalg.norm(tri, axis=1)
            a += tri; ac += mag[:, None] * (c0 + p1 + p2) / 3.0; am += mag
        Sf[idx], Cf[idx] = a, ac / np.maximum(am, 1e-30)[:, None]
    # approximate cell centre = mean of its face centres, then pyramid volumes/centroids about it
    cnt = np.bincount(owner, minlength=nc) + np.bincount(nb, minlength=nc)
    cc = np.zeros((nc, 3))
    for d in range(3):
        cc[:, d] = (np.bincount(owner, Cf[:, d], nc) + np.bincount(nb, Cf[:nb.size, d], nc)) / cnt
    vo = np.einsum("ij,ij->i", Sf, Cf - cc[owner]) / 3.0
    vn = -np.einsum("ij,ij->i", Sf[:nb.size], Cf[:nb.size] - cc[nb]) / 3.0
    V = np.bincount(owner, vo, nc) + np.bincount(nb, vn, nc)
    C = np.zeros((nc, 3))
    for d in range(3):
        po = cc[owner, d] * 0.25 + Cf[:, d] * 0.75
        pn = cc[nb, d] * 0.25 + Cf[:nb.size, d] * 0.75
        C[:, d] = (np.bincount(owner, vo * po, nc) + np.bincount(nb, vn * pn, nc)) / V
    return C, V


def metrics(case):
    t = max((d for d in os.listdir(case) if re.fullmatch(r"\d+(\.\d+)?", d) and d != "0"), key=float)
    C, V = cell_geometry(case)
    U = read_field(f"{case}/{t}/U")
    mag = np.linalg.norm(U, axis=1)
    dx, dy, z = C[:, 0] - NX, C[:, 1] - NY, C[:, 2]
    r = np.hypot(dx, dy)
    layer = (z > BED_Z + 0.25) & (z < BED_Z + 1.25)
    mean = lambda m: round(float(np.average(mag[m], weights=V[m])), 2) if m.any() else None
    near = layer & (r > 1.0) & (r < 10.0)
    out = {
        "bed_r1_5": mean(layer & (r > 1.0) & (r < 5.0)),
        "bed_r5_10": mean(layer & (r >= 5.0) & (r < 10.0)),
        "front": mean(near & (dy < 0) & (np.abs(dy) >= np.abs(dx))),
        "back": mean(near & (dy > 0) & (np.abs(dy) >= np.abs(dx))),
        "left": mean(near & (dx < 0) & (np.abs(dx) > np.abs(dy))),
        "right": mean(near & (dx > 0) & (np.abs(dx) > np.abs(dy))),
    }
    blk = H.hardware_hex()["volcano_block"].bounding_box()
    inb = lambda g: (C[:, 0] > blk[0] - g) & (C[:, 0] < blk[3] + g) & (C[:, 1] > blk[1] - g) & \
                    (C[:, 1] < blk[4] + g) & (C[:, 2] > blk[2] - g) & (C[:, 2] < blk[5] + g)
    out["block_shell_1mm"] = mean(inb(1.0) & ~inb(0.0))
    # flux out of each side of the U, through slabs just inside the inner faces (X +-9.5..10.0, Y -23.0..-24.5)
    a = H.DUCT_ARM_IN if hasattr(H, "DUCT_ARM_IN") else 10.5
    zl = (z > BED_Z) & (z < H.HEX_TIP_Z + 6.0)
    fl = lambda m, comp, sgn, th: float(np.sum(sgn * U[m, comp] * V[m]) / th) * 1e-3     # m/s * mm2 = 1e-3 L/s
    yl = (C[:, 1] > -46.0) & (C[:, 1] < -24.5)
    xl = (np.abs(dx) < a - 1.5)
    left = fl(zl & yl & (C[:, 0] > -a + 1.0) & (C[:, 0] < -a + 2.0), 0, +1, 1.0)
    right = fl(zl & yl & (C[:, 0] < a - 1.0) & (C[:, 0] > a - 2.0), 0, -1, 1.0)
    rear = fl(zl & xl & (C[:, 1] < -24.5) & (C[:, 1] > -25.5), 1, -1, 1.0)
    tot = left + right + rear
    out["slot_flow_L_s"] = {"left": round(left, 3), "right": round(right, 3), "rear": round(rear, 3)}
    out["slot_share_pct"] = {k: round(100 * v / tot, 1) for k, v in (("left", left), ("right", right), ("rear", rear))}
    out["cells"] = int(len(V))
    out["iterations"] = float(t)
    return out


def plot(cases, labels, out):
    """|U| on the bed layer (top) and in the XZ plane through the nozzle (bottom), one column per case."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, len(cases), figsize=(5.2 * len(cases), 8.4), squeeze=False)
    vmax = 25.0
    for j, (case, lab) in enumerate(zip(cases, labels)):
        t = max((d for d in os.listdir(case) if re.fullmatch(r"\d+(\.\d+)?", d) and d != "0"), key=float)
        C, V = cell_geometry(case)
        mag = np.linalg.norm(read_field(f"{case}/{t}/U"), axis=1)
        m = json.load(open(f"{case}/metrics.json"))
        lay = (np.abs(C[:, 2] - (BED_Z + 0.75)) < 0.13) & (np.abs(C[:, 0]) < 22) & (C[:, 1] > -58) & (C[:, 1] < -10)
        a = ax[0, j]
        sc = a.scatter(C[lay, 0], C[lay, 1], c=mag[lay], s=1.2, cmap="viridis", vmin=0, vmax=vmax, marker="s")
        a.add_patch(plt.Circle((NX, NY), 0.6, color="r"))
        a.set_title(f"{lab}: bed layer |U|\nr1-5 {m['bed_r1_5']}  F/B/L/R {m['front']}/{m['back']}/{m['left']}/{m['right']} m/s",
                    fontsize=9)
        a.set_aspect("equal")
        sec = (np.abs(C[:, 1] - NY) < 0.13) & (np.abs(C[:, 0]) < 40) & (C[:, 2] < 5)
        a = ax[1, j]
        a.scatter(C[sec, 0], C[sec, 2], c=mag[sec], s=1.2, cmap="viridis", vmin=0, vmax=vmax, marker="s")
        sh = m["slot_share_pct"]
        a.set_title(f"XZ at nozzle Y; slot share L/R/rear {sh['left']}/{sh['right']}/{sh['rear']} %", fontsize=9)
        a.set_aspect("equal")
    fig.colorbar(sc, ax=ax, shrink=0.6, label="|U| m/s")
    fig.savefig(out, dpi=110)


def main():
    if sys.argv[1] == "--plot":
        n = (len(sys.argv) - 3) // 2
        plot(sys.argv[2:2 + n], sys.argv[2 + n:2 + 2 * n], sys.argv[-1])
        return
    if sys.argv[1] == "--metrics":
        m = metrics(sys.argv[2])
        json.dump(m, open(f"{sys.argv[2]}/metrics.json", "w"), indent=1)
        print(json.dumps(m, indent=1))
        return
    case, stl = sys.argv[1], os.path.abspath(sys.argv[2])
    n_proc = int(sys.argv[sys.argv.index("--np") + 1]) if "--np" in sys.argv else 4
    iters = int(sys.argv[sys.argv.index("--iters") + 1]) if "--iters" in sys.argv else 800
    if os.path.exists(case):
        shutil.rmtree(case)
    os.makedirs(case)
    area = geometry(case, stl)
    write_case(case, n_proc, iters)
    print(f"inlet area {area:.1f} mm2 -> {Q_IN / (area * 1e-6):.2f} m/s")
    run(case, "blockMesh", "blockMesh")
    run(case, f"decomposePar -force", "decompose0")
    run(case, f"mpirun --allow-run-as-root -np {n_proc} snappyHexMesh -overwrite -parallel", "snappy")
    run(case, "reconstructParMesh -constant", "reconstructMesh")
    run(case, "rm -rf processor* && cp -r 0.orig 0 && checkMesh -constant", "checkMesh")
    run(case, "decomposePar -force", "decompose")
    run(case, f"mpirun --allow-run-as-root -np {n_proc} simpleFoam -parallel", "simpleFoam")
    run(case, "reconstructPar -latestTime", "reconstruct")
    m = metrics(case)
    json.dump(m, open(f"{case}/metrics.json", "w"), indent=1)
    print(json.dumps(m, indent=1))


if __name__ == "__main__":
    main()
