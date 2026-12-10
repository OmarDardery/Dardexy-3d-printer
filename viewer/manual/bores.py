"""Find cylindrical bores (screw holes) in an STL: returns [(centre, axis, radius, z0, z1)] in the mesh's own frame."""
import numpy as np
import trimesh
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components


def find_bores(mesh, rmin=1.2, rmax=3.6, min_len=1.5):
    out = []
    for axis in np.eye(3):
        n = mesh.face_normals
        sel = np.where(np.abs(n @ axis) < 0.02)[0]
        if len(sel) < 6:
            continue
        adj = mesh.face_adjacency
        keep = np.isin(adj[:, 0], sel) & np.isin(adj[:, 1], sel)
        e = adj[keep]
        idx = {f: i for i, f in enumerate(sel)}
        rows = [idx[a] for a in e[:, 0]]; cols = [idx[b] for b in e[:, 1]]
        g = coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(len(sel), len(sel)))
        _, lab = connected_components(g, directed=False)
        for l in np.unique(lab):
            fs = sel[lab == l]
            if len(fs) < 8:
                continue
            tri = mesh.triangles[fs]                      # (k,3,3)
            pts = tri.reshape(-1, 3)
            p2 = np.delete(pts, np.argmax(np.abs(axis)), axis=1)
            A = np.c_[2 * p2, np.ones(len(p2))]
            b = (p2 ** 2).sum(1)
            sol, *_ = np.linalg.lstsq(A, b, rcond=None)
            c = sol[:2]; r = np.sqrt(max(sol[2] + c @ c, 0))
            if not (rmin <= r <= rmax):
                continue
            if np.abs(np.linalg.norm(p2 - c, axis=1) - r).max() > 0.25:
                continue
            ang = np.arctan2(p2[:, 1] - c[1], p2[:, 0] - c[0])
            if np.ptp(np.sort(ang)) < 4.5 and (np.diff(np.sort(ang)).max() > 1.5):
                continue                                      # not a full circle
            # inward-facing normals => hole (not a boss)
            cen = tri.mean(1)
            cc = np.insert(c, np.argmax(np.abs(axis)), 0.0)
            radial = cen - np.where(axis == 1, cen, cc) * 0  # placeholder
            k = np.argmax(np.abs(axis))
            rad = cen.copy(); rad[:, k] = 0
            cfull = np.zeros(3); ax = [i for i in range(3) if i != k]; cfull[ax] = c
            vec = rad - cfull * (1 - np.eye(3)[k])
            if (np.einsum('ij,ij->i', n[fs], vec) > 0).mean() > 0.3:
                continue
            z0, z1 = pts[:, k].min(), pts[:, k].max()
            if z1 - z0 < min_len:
                continue
            cfull[k] = (z0 + z1) / 2
            out.append(dict(c=cfull.tolist(), axis=int(k), r=round(float(r), 2), z0=float(z0), z1=float(z1)))
    return out


if __name__ == "__main__":
    import sys, json
    m = trimesh.load(sys.argv[1])
    for b in find_bores(m):
        print(b)
