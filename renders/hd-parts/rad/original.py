"""original.py <model json> <node>...: the original's faces, coplanar triangles joined to outlines, in the node's own space (reading aid for modell.py)"""
import json, sys, numpy as np
m = json.load(open(sys.argv[1], encoding="utf8"))
for n in m["rig"]["nodes"]:
    if n["name"] not in sys.argv[2:]: continue
    print("##", n["name"])
    V = []; T = []
    for p in n["parts"]:
        P = np.array(p["positions"], float).reshape(-1, 3); I = np.array(p["indices"], int).reshape(-1, 3); K = np.array(p["normals"], float).reshape(-1, 3) if p.get("normals") else None
        for t in I:
            q = []
            for i in t:
                k = next((j for j, v in enumerate(V) if np.abs(v - P[i]).max() < .004), None)
                if k is None: k = len(V); V.append(P[i])
                q.append(k)
            if len(set(q)) == 3:
                c = np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]); c /= np.linalg.norm(c) + 1e-12
                if K is not None and c @ K[t].sum(0) < 0: c = -c; q = [q[0], q[2], q[1]]
                T.append((tuple(q), c, (p.get("texture") or "").split("/")[-1]))
    G = []
    for q, c, tex in T:
        for g in G:
            if g[1] == tex and g[0] @ c > .995 and abs((V[q[0]] - V[g[2][0][0]]) @ c) < .006 and any(len(set(q) & set(r)) == 2 for r in g[2]): g[2].append(q); break
        else: G.append([c, tex, [q]])
    print(" ".join(f"{i}({v[0]:.2f},{v[1]:.2f},{v[2]:.2f})" for i, v in enumerate(V)))
    for c, tex, q in G:
        E = {(a, b) for r in q for a, b in zip(r, r[1:] + r[:1])}; E = dict((a, b) for a, b in E if (b, a) not in E); o = [next(iter(E))] if E else []
        while o and len(o) < 40 and E.get(o[-1]) not in (None, o[0]): o.append(E[o[-1]])
        print(tex, c.round(2).tolist(), o)
