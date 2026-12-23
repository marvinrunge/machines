"""lists the big flat faces of an original's nodes: flaechen.py <ID> <node|-> <min area> [remake]"""
import json, sys, numpy as np
f, node, amin = sys.argv[1], sys.argv[2], float(sys.argv[3]); m = json.load(open(f"C:/Projekte/machines/classic/{'remake/' if len(sys.argv) > 4 else ''}models/red/{f}.json", encoding="utf8"))
for n in m["rig"]["nodes"]:
    if n["name"] in ("interior",) and node != "interior" or n["name"].endswith(".cdf") or node != "-" and n["name"] != node or not n["parts"]: continue
    print("##", n["name"], np.round(n["transform"][9:], 2).tolist()); G = {}
    for p in n["parts"]:
        P = np.array(p["positions"]).reshape(-1, 3); T = np.array(p["indices"]).reshape(-1, 3); N = np.array(p["normals"]).reshape(-1, 3) if p.get("normals") else None; t = str((p.get("maps") or {}).get("albedo", p.get("texture"))).split("/")[-1]
        for q in T:
            a, b, c = P[q]; k = np.cross(b - a, c - a); A = np.linalg.norm(k) / 2
            if A < 1e-4: continue
            k /= 2 * A
            if N is not None and k @ N[q].sum(0) < 0: k = -k
            key = (t, *np.round(k, 1) + 0., round(float(k @ a), 1)); G.setdefault(key, [0, []]); G[key][0] += A; G[key][1] += [tuple(np.round(v, 2)) for v in (a, b, c)]
    for k, (A, v) in sorted(G.items(), key=lambda x: -x[1][0]):
        if A < amin: continue
        V = np.array(sorted(set(v))); c = V.mean(0); nn = np.array(k[1:4]); u = np.cross(nn, [0, 0, 1.]) if abs(nn[2]) < .9 else np.array([1., 0, 0]); u /= np.linalg.norm(u); w = np.cross(nn, u); o = np.argsort(np.arctan2((V - c) @ w, (V - c) @ u)); print(k[0][:10], "n", [float(x) for x in k[1:4]], "A", round(A, 1), " ".join("(%g,%g,%g)" % tuple(x) for x in V[o][:12]), "" if len(V) <= 12 else f"+{len(V)-12}")
