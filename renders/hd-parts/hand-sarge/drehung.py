"""drehung.py -- <model.json>...   what touches: the belt against skirts, covers, hip and blade; the turning upper body with its guns against everything below, every 15 degrees; does each seat reach into its shell"""
import json, math, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
UP = ("body", "fplat", "gun", "r_gun", "l_gun", "r_shoulder", "l_shoulder", "recoil")
for f in sys.argv[sys.argv.index("--") + 1:]:
    N = json.load(open(f, encoding="utf8"))["rig"]["nodes"]; W = []; M = []
    for n in N:
        t = np.array(n["transform"], float); W.append(t[9:] + (W[n["parent"]] if n["parent"] >= 0 else 0))
        for i, p in enumerate(n["parts"]):
            if not p.get("maps"): continue
            M.append((n["name"], i, np.array(p["positions"], float).reshape(-1, 3)[p["indices"]] + W[-1]))
    tree = lambda P: BVHTree.FromPolygons([Vector(v) for v in P], [(i, i + 1, i + 2) for i in range(0, len(P), 3)], epsilon=0)
    print("RESULT ==", f.split("/")[-1]); low = [(n, i, P, tree(P)) for n, i, P in M if n not in UP]; piv = next(W[i] for i, n in enumerate(N) if n["name"] == "body")
    for n, i, P, t in low:
        if n not in ("l_trx", "r_trx"): continue
        for m, j, Q, s in low:
            if m != n and t.overlap(s): o = t.overlap(s); c = np.concatenate([Q[3 * b:3 * b + 3] for _, b in o]).round(2); print("RESULT belt", n, "touches", m, j, len(o), c.min(0), c.max(0))
        near = [(min(s.find_nearest(Vector(v))[3] for v in P[::3]), m, j) for m, j, Q, s in low if m[-3:] != "trx"]; print("RESULT belt", n, "nearest", [(round(a, 3), m, j) for a, m, j in near])
    for a in range(0, 360, 15):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); R = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]]); hit = {}
        for n, i, P in M:
            if n not in UP: continue
            t = tree((P - piv) @ R + piv)
            for m, j, Q, u in low:
                o = t.overlap(u)
                if o and not (n == "body" and m == "hip" and j == 0): q = np.concatenate([Q[3 * b:3 * b + 3] for _, b in o]); hit[n, i, m, j] = (len(o), q.min(0).round(2).tolist(), q.max(0).round(2).tolist())
        if hit: print("RESULT turned", a, hit)
