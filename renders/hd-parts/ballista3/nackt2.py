"""The hull without its antenna, the vortex claw without the six loose triangles of the effect."""
import json, numpy as np
C = "C:/Projekte/machines/classic/built/models/red/"; W = "C:/Projekte/machines/renders/hd-parts/ballista3/"
def comps(T):
    v = {}; idx = np.array([[v.setdefault(tuple(c), len(v)) for c in t] for t in T.round(3)]); p = list(range(len(v)))
    def f(a):
        while p[a] != a: a = p[a]
        return a
    for t in idx: p[f(t[0])] = f(t[1]); p[f(t[1])] = f(t[2])
    return np.array([f(t[0]) for t in idx])
import sys
what = sys.argv[1]
m = json.load(open(W + ("temp-hull-VORTEX.json" if what == "hull" else "temp-gun-VORTEX.json")))
n = next(n for n in m["rig"]["nodes"] if n["name"] == ("hip" if what == "hull" else "gun")); out = []
for p in n["parts"]:
    P = np.array(p["positions"]).reshape(-1, 3); I = np.array(p["indices"]).reshape(-1, 3); T = P[I]; c = comps(T); keep = np.ones(len(T), bool)
    if what == "hull":
        for k in set(c):
            t = T[c == k].reshape(-1, 3); a, b = t.min(0), t.max(0); anten = b[2] > 1.8 or (np.ptp(t[:, 1]) < .1 and a[2] > .7)
            print(k, (c == k).sum(), a.round(2), b.round(2), "ANTENNA" if anten else "")
            if anten: keep[c == k] = False
    elif p["texture"] == "" and len(T) == 6: keep[:] = False
    if not keep.any(): continue
    p["indices"] = I[keep].ravel().tolist(); out.append(p)
    used = np.unique(I[keep]); q = np.full(len(P), -1); q[used] = range(len(used)); p["indices"] = q[I[keep]].ravel().tolist()
    for k, w in (("positions", 3), ("normals", 3), ("uvs", 2), ("ao", 1)):
        if p.get(k) and len(p[k]) == len(P) * w: p[k] = np.array(p[k]).reshape(-1, w)[used].ravel().tolist()
n["parts"] = out
json.dump(m, open(C + "AGGRESSOR_3_BALLISTA_T_VORTEX.json", "w"))
