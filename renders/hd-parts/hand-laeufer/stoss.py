"""stoss.py -- [model id]    every frame of every cycle: which pieces pass through each other (game mesh, BVH overlap); joints between neighbours are left out"""
import bpy, sys, json, numpy as np
from mathutils import Matrix
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; NAH = "nah" in a; a = [q for q in a if q != "nah"];      # nah: shoulder, elbow and wrist too, without what lies within the joint
ID = a[0] if a else "AGGRESSOR_5_NINJA_PROTO"
m = json.load(open("C:/Projekte/machines/renders/hd-parts/probe-hand/" + ID + ".json", encoding="utf8")); N = m["rig"]["nodes"]
mat = lambda t: Matrix(((t[0], t[3], t[6], t[9]), (t[1], t[4], t[7], t[10]), (t[2], t[5], t[8], t[11]), (0, 0, 0, 1)))
G = {}
for i, n in enumerate(N):
    P = [np.array(p["positions"], float).reshape(-1, 3)[np.array(p["indices"], int)] for p in n["parts"] if len(p["indices"]) >= 9]
    if i and P: G[i] = np.concatenate(P)
name = {i: N[i]["name"] + (("-" + N[N[i]["parent"]]["name"]) if "mult" in N[i]["name"] else "") for i in G}
def near(i, j):
    if N[i]["parent"] == j or N[j]["parent"] == i: return True
    x = {name[i], name[j]}; return any(x == {s + p, q} for s in ("l_", "r_") for p, q in (("arm01", "fplat"),)) or "fplat" in x and "head" in x or x in ({"head", "mult7.cdf-l_gun"}, {"head", "mult7.cdf-r_gun"}, {"head", "hip_old"}, {"l_shin", "l_toe"}, {"r_shin", "r_toe"})
pairs = [(i, j) for i in G for j in G if i < j and not near(i, j)]
if NAH:
    pairs = [(i, j) for i in G for j in G if i < j and any({name[i], name[j]} == {s + p, (s if q != "head" else "") + q} for s in ("l_", "r_") for p, q in (("arm01", "head"), ("arm01", "arm02"), ("arm02", "hand")))]
    for i in G:      # what sits inside the joints is left out: the shoulder's dark axle, the elbow's ball, the wrist's knob
        t = G[i].reshape(-1, 3, 3); n = name[i][2:]; r = np.linalg.norm(t, axis=2).max(1)
        if n == "arm01": t = t[~((np.hypot(t[..., 0], t[..., 2]).max(1) < .36))]
        elif n == "arm02": t = t[r > .37]
        elif n == "hand": t = t[r > .37]
        elif name[i] == "head": c = t.copy(); t = t[~((np.hypot(c[..., 0] + .94 - .55, c[..., 2] - 4.07).max(1) < .48) & (np.abs(c[..., 1]).min(1) > 1.5))]
        G[i] = t.reshape(-1, 3); out = {}
out = {}
for an, q in m["rig"]["animations"].items():
    for f in range(max(len(t["samples"]) for t in q["tracks"])):
        T = [mat(n["transform"]) for n in N]
        for t in q["tracks"]: T[t["node"]] = mat(t["samples"][min(f, len(t["samples"]) - 1)])
        W = []
        for i, n in enumerate(N): W.append(W[n["parent"]] @ T[i] if n["parent"] >= 0 else T[i])
        B, lo, hi = {}, {}, {}
        for i, p in G.items(): M = np.array(W[i]); v = p @ M[:3, :3].T + M[:3, 3]; lo[i], hi[i] = v.min(0), v.max(0); B[i] = v
        t_ = {}
        for i, j in pairs:
            if (lo[i] > hi[j]).any() or (lo[j] > hi[i]).any(): continue
            for k in (i, j):
                if k not in t_: t_[k] = BVHTree.FromPolygons(B[k].tolist(), np.arange(len(B[k])).reshape(-1, 3).tolist())
            c = len(t_[i].overlap(t_[j]))
            if c: out.setdefault((an, name[i], name[j]), []).append((f, c))
for (an, i, j), l in sorted(out.items()): print("RESULT", an, i, "x", j, f"frames {l[0][0]}-{l[-1][0]} ({len(l)})", "worst", max(l, key=lambda q: q[1]))
print("RESULT done", ID)
