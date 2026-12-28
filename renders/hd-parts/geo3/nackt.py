"""python nackt.py <id> <out.json> <what>: a model with only one piece, for a Studio render of the drawing template.
geo3 body | geo3 engine | spy3 body | spy3 camera | spy5 body"""
import json, sys, numpy as np
C = "C:/Projekte/machines/classic/"; ID, OUT, what = sys.argv[1:]
m = json.load(open(C + f"remake/models/red/{ID}.json")); N = {n["name"]: n for n in m["rig"]["nodes"]}
def comps(p):
    T = np.array(p["positions"]).reshape(-1, 3, 3); par = list(range(len(T))); key = {}
    def f(i):
        while par[i] != i: i = par[i]
        return i
    for i, t in enumerate(T):
        for v in t:
            k = tuple(v.round(3))
            if k in key: par[f(i)] = f(key[k])
            else: key[k] = i
    g = {}
    for i in range(len(T)): g.setdefault(f(i), []).append(i)
    return g.values()
def cut(p, ids):
    q = json.loads(json.dumps(p)); s = np.sort(np.concatenate([np.arange(3) + 3 * i for i in ids]))
    for a, w in (("positions", 3), ("normals", 3), ("uvs", 2), ("ao", 1)):
        if p.get(a): q[a] = np.array(p[a]).reshape(-1, w)[s].ravel().tolist()
    q["indices"] = list(range(len(s))); return q
def pick(n, ok):
    out = []
    for p in n["parts"]:
        assert p["indices"] == list(range(len(p["indices"])))
        for g in comps(p):
            q = np.array(p["positions"]).reshape(-1, 3, 3)[g].reshape(-1, 3)
            if ok(len(g), q.min(0), q.max(0), p): out.append(cut(p, g))
    return out
keep = {}
if what == "body" and ID.startswith("GEO"): keep["body"] = pick(N["body"], lambda t, a, b, p: t > 10)
elif what == "engine": keep["r_wing"] = N["r_wing"]["parts"]
elif what == "body":
    keep["hip"] = N["hip"]["parts"]
    keep["head"] = pick(N["head"], lambda t, a, b, p: t in (73, 8, 66))
    for p in keep["head"]:
        if "logo1" in p["texture"]: p["texture"] = ""; p["diffuse"] = [.8, .07, .05, 1]
elif what == "camera":
    P = pick(N["head"], lambda t, a, b, p: t in (90, 18, 3) and a[1] > .7)
    L = next(p for p in P if len(p["indices"]) == 54); T = np.array(L["positions"]).reshape(-1, 3, 3)
    k = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(k, axis=1); print("lens normals", (k / ar[:, None]).round(2)[ar > ar.max() * .3])
    # the box's own axes: the three longest-running face directions
    B = next(p for p in P if len(p["indices"]) == 270); T = np.array(B["positions"]).reshape(-1, 3, 3); k = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); d = {}
    for v in k:
        l = np.linalg.norm(v)
        if l > 1e-6: u = tuple((v / l).round(2)); d[u] = d.get(u, 0) + l
    for u, a in sorted(d.items(), key=lambda x: -x[1])[:10]: print("face", u, round(a, 4))
    if len(sys.argv) > 0:
        import os
        if os.path.exists(os.path.dirname(OUT) + "/kamera-achse.json"):
            R = np.array(json.load(open(os.path.dirname(OUT) + "/kamera-achse.json")))  # rows: the camera's forward, left, up
            for p in P:
                for a in ("positions", "normals"): p[a] = (np.array(p[a]).reshape(-1, 3) @ R.T).ravel().tolist()
            Q = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in P]); print("size", np.ptp(Q, 0).round(3))
    keep["head"] = P
for n in m["rig"]["nodes"]: n["parts"] = keep.get(n["name"], []); n["spinners"] = []; n["sprites"] = []
m["sprites"] = []; m["spinners"] = []
print(ID, what, {k: sum(len(p["indices"]) // 3 for p in v) for k, v in keep.items()})
json.dump(m, open(OUT, "w"), separators=(",", ":"))
