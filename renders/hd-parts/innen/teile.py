"""what stands in an original's interior: teile.py <ID> [<min triangles>]   its pieces (triangles that share corners, over all textures), each with its box, textures and count"""
import json, sys, collections, numpy as np
ID = sys.argv[1]; m = json.load(open(f"C:/Projekte/machines/classic/built/models/red/{ID}.json")); n = next(x for x in m["rig"]["nodes"] if x["name"] == "interior"); T, X = [], []
for p in n["parts"]:
    a = np.array(p["positions"]).reshape(-1, 3)[np.array(p["indices"])].reshape(-1, 3, 3); T.append(a); X += [(p.get("texture") or "-").split("/")[-1].split(".")[0]] * len(a)
T = np.concatenate(T); key = {}; par = {}


def f(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i


for i, t in enumerate(T):
    par[("t", i)] = ("t", i)
    for v in t:
        k = tuple(np.round(v / .02).astype(int)); par.setdefault(k, k); par[f(k)] = f(("t", i))
G = collections.defaultdict(list)
for i in range(len(T)): G[f(("t", i))].append(i)
L = []
for g in G.values(): a = T[g].reshape(-1, 3); L.append((a.min(0).round(2), a.max(0).round(2), len(g), dict(collections.Counter(X[i] for i in g))))
L.sort(key=lambda q: (-round(float(np.prod(q[1] - q[0] + .05)), 1), q[0][1])); print(len(L), "pieces")
for a, b, c, x in L: print("x", a[0], b[0], "y", a[1], b[1], "z", a[2], b[2], "|", c, x)
