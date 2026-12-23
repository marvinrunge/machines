import re
s = open("C:/Projekte/machines/renders/hd-parts/hand-manta/stoss.py", encoding="utf8").read(); exec(s[:s.index("R0, P0 = cut")])
i, j = [next(k for k in MESH if N[k]["name"] == n) for n in ("r_thigh", "r_shin")]; n = len(A["walk"]["tracks"][0]["samples"])
for k in range(0, n, 4):
    W = places("walk", k); P = {}; T = {}
    for q in (i, j): p = MESH[q][0]; P[q] = p @ W[q][:3, :3].T + W[q][:3, 3]; T[q] = BVHTree.FromPolygons([Vector(v) for v in P[q]], [(a, a + 1, a + 2) for a in range(0, len(p), 3)])
    o = T[i].overlap(T[j])
    if o: a, b = (np.array(sorted({x[c] for x in o})) for c in (0, 1)); I = lambda q, f: MESH[q][0][(f[:, None] * 3 + np.arange(3)).ravel()]; c = lambda q, f: I(q, f).reshape(-1, 3, 3).mean(1).round(2).tolist(); print("RESULT", round(k / (n - 1), 2), len(o), "thigh faces at", c(i, a)[:7], "shin faces at", c(j, b)[:9])
