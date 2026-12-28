"""Corner points without the bevel's doubles: python profile.py <id> <node> <texture part> ; prints points merged within 0.12 m, and the flat facets (merged by plane) with their outline boxes"""
import json, sys, numpy as np
ID, node, tex = sys.argv[1:4]; tol = float(sys.argv[4]) if len(sys.argv) > 4 else .12
m = json.load(open(f"C:/Projekte/machines/classic/remake/models/red/{ID}.json")); n = next(n for n in m["rig"]["nodes"] if n["name"] == node)
T = np.concatenate([np.array(p["positions"]).reshape(-1, 3)[p["indices"]].reshape(-1, 3, 3) for p in n["parts"] if any(t in (p.get("texture") or "plain") for t in tex.split(","))])
c = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); A = np.linalg.norm(c, axis=1) / 2; N = c / np.maximum(A[:, None] * 2, 1e-9)
G = []
for k in np.argsort(-A):
    for g in G:
        if N[k] @ g[0] > .985 and abs((T[k].mean(0) - g[1]) @ g[0]) < .06: g[2].append(k); break
    else: G.append([N[k], T[k].mean(0), [k]])
for g in sorted(G, key=lambda g: -A[g[2]].sum()):
    a = A[g[2]].sum()
    if a < .05: continue
    P = T[g[2]].reshape(-1, 3); Q = []
    for q in P:
        if all(np.linalg.norm(q - r) > tol for r in Q): Q.append(q)
    print(f"area {a:.2f} n {(-g[0]).round(2)} min {P.min(0).round(2)} max {P.max(0).round(2)}", " ".join("(%.2f,%.2f,%.2f)" % tuple(q) for q in Q[:14]))
