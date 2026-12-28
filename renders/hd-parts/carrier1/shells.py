"""Connected shells of a node (vertices welded at 1 mm), each with box, triangles, texture and, for small ones, its corner points: python shells.py <id> <node> [max corners]"""
import json, sys, numpy as np
ID, node = sys.argv[1:3]; mx = int(sys.argv[3]) if len(sys.argv) > 3 else 16
m = json.load(open(f"C:/Projekte/machines/classic/remake/models/red/{ID}.json"))
n = next(n for n in m["rig"]["nodes"] if n["name"] == node); T = []; X = []
for p in n["parts"]:
    t = np.array(p["positions"]).reshape(-1, 3)[p["indices"]].reshape(-1, 3, 3); T.append(t); X += [(p.get("texture") or "plain").split("/")[-1][:-4]] * len(t)
T = np.concatenate(T); X = np.array(X); V, ix = np.unique(T.reshape(-1, 3).round(3), axis=0, return_inverse=True); ix = ix.reshape(-1, 3); par = list(range(len(V)))
def f(a):
    while par[a] != a: par[a] = par[par[a]]; a = par[a]
    return a
for a, b, c in ix: par[f(a)] = f(b); par[f(b)] = f(c)
g = np.array([f(a) for a in ix[:, 0]])
for r in sorted(set(g), key=lambda r: -(g == r).sum()):
    k = g == r; P = np.unique(T[k].reshape(-1, 3).round(2), axis=0); tx = dict(zip(*np.unique(X[k], return_counts=True)))
    print("shell", int(k.sum()), "tri", {a: int(b) for a, b in tx.items()}, "min", P.min(0), "max", P.max(0), "size", np.ptp(P, 0).round(2), "verts", len(P))
    if len(P) <= mx: print("   ", " ".join("(%g,%g,%g)" % tuple(q) for q in P))
