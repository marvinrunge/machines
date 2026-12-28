"""blender -P stoss.py   Do parts run through each other in any cycle? Triangle pairs that cut, of all moving parts against each other, against what cuts at rest (joints sit in each other). Also: lowest point of each foot, and how far a standing foot slides at the clip's own speed."""
import json, numpy as np, sys
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-manta"); import gestell as G
m = json.load(open("C:/Projekte/machines/renders/hd-parts/probe-hand/AGGRESSOR_7_MANTA.json", encoding="utf8")); N = m["rig"]["nodes"]; A = m["rig"]["animations"]


def mat(t): t = np.array(t, float); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t[:3], t[3:6], t[6:9], t[9:]; return M


MESH = {i: (np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in n["parts"]]),) for i, n in enumerate(N) if i and n["parts"]}
def places(name, k):
    L = [mat(n["transform"]) for n in N]
    if name:
        for t in A[name]["tracks"]: L[t["node"]] = mat(t["samples"][k])
    W = []
    for i, n in enumerate(N): W.append(W[n["parent"]] @ L[i] if n["parent"] >= 0 else L[i])
    return W
def cut(W):
    T = {}; P = {}
    for i, (p,) in MESH.items(): q = p @ W[i][:3, :3].T + W[i][:3, 3]; P[i] = q; T[i] = BVHTree.FromPolygons([Vector(v) for v in q], [(j, j + 1, j + 2) for j in range(0, len(q), 3)])
    leg = [i for i in T if N[i]["name"][:2] in ("r_", "l_") and N[i]["name"] not in ("r_gun", "l_gun")]
    return {(min(a, b), max(a, b)): len(T[a].overlap(T[b])) for a in leg for b in T if a != b}, P
R0, P0 = cut(places(None, 0)); nm = lambda q: N[q[0]]["name"] + "/" + N[q[1]]["name"]; print("RESULT rest", {nm(q): c for q, c in R0.items() if c}, "lowest", round(min(P0[i][:, 2].min() for i in P0), 3))
for name in A:
    if name == "rest": continue
    n = len(A[name]["tracks"][0]["samples"]); worst = {}; low = 9
    for k in range(0, n, 2):
        c, P = cut(places(name, k)); low = min(low, min(P[i][:, 2].min() for i in P if N[i]["name"].endswith("toe")))
        for q, v in c.items():
            if v > R0[q] and v > worst.get(nm(q), (0,))[0]: worst[nm(q)] = (v, R0[q], round(k / (n - 1), 2))
    print("RESULT", name, "lowest", round(low, 3), "cuts (now, at rest, when)", worst)
