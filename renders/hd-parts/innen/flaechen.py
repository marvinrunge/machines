"""flat faces of an original's interior: flaechen.py <ID> [<texture>...]   coplanar triangles that touch, as one face: normal (into the room), box, area"""
import json, sys, collections, numpy as np
ID = sys.argv[1]; m = json.load(open(f"C:/Projekte/machines/classic/built/models/red/{ID}.json")); n = next(x for x in m["rig"]["nodes"] if x["name"] == "interior")
for p in n["parts"]:
    tx = (p.get("texture") or "-").split("/")[-1].split(".")[0]
    if len(sys.argv) > 2 and tx not in sys.argv[2:]: continue
    a = np.array(p["positions"]).reshape(-1, 3)[np.array(p["indices"])].reshape(-1, 3, 3); N = np.array(p["normals"]).reshape(-1, 3)[np.array(p["indices"])].reshape(-1, 3, 3).sum(1); c = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); ar = np.linalg.norm(c, axis=1) / 2; c /= np.maximum(ar * 2, 1e-9)[:, None]; c *= np.where((c * N).sum(1) < 0, -1, 1)[:, None]
    par = {}

    def f(i):
        while par[i] != i: i = par[i]
        return i
    for i, t in enumerate(a):
        if ar[i] < 1e-5: continue
        pl = (*np.round(c[i] / .06).astype(int), int(round(float(c[i] @ t[0]) / .06))); par[("t", i)] = ("t", i)
        for v in t: k = (pl, *np.round(v / .03).astype(int)); par.setdefault(k, k); par[f(k)] = f(("t", i))
    G = collections.defaultdict(list)
    for i in range(len(a)):
        if ("t", i) in par: G[f(("t", i))].append(i)
    print("##", tx, len(a))
    for g in sorted(G.values(), key=lambda g: -ar[g].sum()):
        q = a[g].reshape(-1, 3); lo, hi = q.min(0).round(2), q.max(0).round(2)
        if ar[g].sum() > float(__import__("os").environ.get("AB", ".6")): print("n", c[g[0]].round(2), "x", lo[0], hi[0], "y", lo[1], hi[1], "z", lo[2], hi[2], "A", ar[g].sum().round(1), len(g))
