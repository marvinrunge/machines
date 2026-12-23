"""Outline points of an original machine's parts, in the node's own space: umriss.py <ID> [node,node] ; each connected piece with its size and corner rings by height"""
import json, sys, numpy as np, os
C = "C:/Projekte/machines/classic/remake/models/red/"; m = json.load(open(C + sys.argv[1] + ".json")); W = sys.argv[2].split(",") if len(sys.argv) > 2 else None
for n in m["rig"]["nodes"]:
    if W and n["name"] not in W or not n["parts"]: continue
    V = []; T = []; X = []
    for p in n["parts"]:
        if not p["positions"]: continue
        v = np.array(p["positions"]).reshape(-1, 3)[np.array(p["indices"], int)]; V.append(v); X += [os.path.basename(p.get("texture") or "-")] * (len(v) // 3)
    V = np.concatenate(V); K, i = np.unique((V * 50).round().astype(int), axis=0, return_inverse=True); i = i.reshape(-1, 3); par = list(range(len(K)))
    def f(a):
        while par[a] != a: a = par[a]
        return a
    for t in i:
        a = f(t[0]); par[f(t[1])] = a; par[f(t[2])] = a
    g = np.array([f(t[0]) for t in i]); print("==", n["name"], "origin", np.round(n["transform"][9:], 2))
    for q in sorted(set(g), key=lambda q: -np.ptp(K[np.unique(i[g == q])] / 50, axis=0).prod())[:14]:
        k = K[np.unique(i[g == q])] / 50; print(" piece", (g == q).sum(), "tris", k.min(0), k.max(0), sorted({X[j] for j in np.nonzero(g == q)[0]}), "points", len(k))
        if len(k) > 5:
            for z in sorted(set(k[:, 2].round(1)))[:14]:
                r = k[abs(k[:, 2].round(1) - z) < .01]; r = r[np.argsort(np.arctan2(r[:, 1], r[:, 0]))]; print("   z", z, " ".join(f"({a:.2f},{b:.2f})" for a, b, _ in r[:14]), "..." if len(r) > 14 else "")
