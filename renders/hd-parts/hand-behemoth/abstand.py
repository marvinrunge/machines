"""abstand.py -- <model.json>...: every moment of the building animation: which arm parts cut into which other parts, and how near the moving arms come to the red front (Blender)"""
import sys, json, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def mat(t): t = np.array(t, float); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t[:3], t[3:6], t[6:9], t[9:]; return M
for f in sys.argv[sys.argv.index("--") + 1:]:
    m = json.load(open(f, encoding="utf8")); N = m["rig"]["nodes"]; TR = {t["node"]: t["samples"] for t in m["rig"]["animations"]["construct"]["tracks"]}; n = max(map(len, TR.values())); G = {}
    for i, q in enumerate(N):
        P, F, o = [], [], 0
        for p in q["parts"]: X = np.array(p["positions"], float).reshape(-1, 3); P.append(X); F.append(np.array(p["indices"], int).reshape(-1, 3) + o); o += len(X)
        if P and "cdf" not in q["name"][:5]: G[i] = (np.concatenate(P), np.concatenate(F))
    def world(k):
        W = []
        for i, q in enumerate(N): s = TR.get(i); M = mat(s[round(k / max(1, n - 1) * (len(s) - 1))] if s and k >= 0 else q["transform"]); W.append(W[q["parent"]] @ M if q["parent"] >= 0 else M)
        return W
    arm = [i for i in G if N[i]["name"][2:5] in ("arm", "cla")]; rest = [i for i in G if i not in arm and N[i]["name"] not in ("com5.cdf", "como4.cdf")]; hits = {}; near = {}
    for k in range(-1, n):
        W = world(k); T = {i: BVHTree.FromPolygons([Vector(v) for v in P @ W[i][:3, :3].T + W[i][:3, 3]], [tuple(map(int, t)) for t in F]) for i, (P, F) in G.items()}
        for a in arm:
            for b in rest + [c for c in arm if c > a and N[c]["name"][0] != N[a]["name"][0]]:
                c = len(T[a].overlap(T[b])); key = N[a]["name"] + "/" + N[b]["name"]
                if c: h = hits.setdefault(key, [0, 0]); h[0] += 1; h[1] = max(h[1], c)
            if N[a]["name"][2:] != "arm02":
                P = G[a][0] @ W[a][:3, :3].T + W[a][:3, 3]
                for b in rest: d = min(T[b].find_nearest(Vector(v))[3] for v in P[::5]); key = N[a]["name"] + "/" + N[b]["name"]; near[key] = min(near.get(key, 99), d)
    print("RESULT", f.split("/")[-1], "moments", n + 1, "touching {pair: [moments, triangles]}", hits); print("RESULT   nearest, forearms and claws:", {k: round(v, 2) for k, v in sorted(near.items(), key=lambda x: x[1])[:5]})
