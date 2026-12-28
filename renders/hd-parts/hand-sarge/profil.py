"""profil.py <model> <mount> <x0 x1 y0 y1 step> [weapon model:mount:zmax]   height of the body over a mount, in the mount's axes (highest surface below 2 m)"""
import json, sys, numpy as np
Z = "C:/Projekte/machines/renders/hd-parts/probe-hand/"
def rig(m):
    N = json.load(open(Z + m + ".json"))["rig"]["nodes"]; W = []
    for n in N:
        t = np.array(n["transform"], float); M = np.eye(4); M[:3, :3] = t[:9].reshape(3, 3); M[3, :3] = t[9:]; W.append(M @ W[n["parent"]] if n["parent"] >= 0 else M)
    return N, W
def under(N, i, g):
    while i >= 0:
        if i == g: return True
        i = N[i]["parent"]
    return False
def tris(m, mount, weapon):
    N, W = rig(m); g = next(i for i, n in enumerate(N) if n["name"] == mount); inv = np.linalg.inv(W[g]); T = []
    guns = [i for i, n in enumerate(N) if n["name"] in ("l_gun", "r_gun", "gun")]
    for i, n in enumerate(N):
        if weapon != under(N, i, g) or (not weapon and any(under(N, i, q) for q in guns)): continue
        for p in n["parts"]:
            if not p.get("maps"): continue
            P = np.array(p["positions"]).reshape(-1, 3)[p["indices"]]; T.append((np.c_[P, np.ones(len(P))] @ (W[i] @ inv))[:, :3].reshape(-1, 3, 3))
    return np.concatenate(T)
def hoch(T, xs, ys, top=2., low=False):
    o = np.full((len(xs), len(ys)), np.nan)
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); k = abs(d) > 1e-9; a, b, c, d = a[k], b[k], c[k], d[k]
    for i, x in enumerate(xs):
        for j, y in enumerate(ys):
            u = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (y - a[:, 1])) / d; v = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (x - a[:, 0]) * (b[:, 1] - a[:, 1])) / d; h = (u >= 0) & (v >= 0) & (u + v <= 1); z = (a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (c[:, 2] - a[:, 2]))[h]; z = z[z < top]
            if len(z): o[i, j] = z.min() if low else z.max()
    return o
if __name__ == "__main__":
    m, g, x0, x1, y0, y1, s = sys.argv[1], sys.argv[2], *map(float, sys.argv[3:8]); w = len(sys.argv) > 8; xs, ys = np.arange(x0, x1 + .01, s), np.arange(y0, y1 + .01, s); o = hoch(tris(m, g, w), xs, ys, 9, w); print("x\\y  " + " ".join(f"{y:5.1f}" for y in ys))
    for x, r in zip(xs, o): print(f"{x:5.1f}", " ".join("  .  " if np.isnan(v) else f"{v:5.2f}" for v in r))
