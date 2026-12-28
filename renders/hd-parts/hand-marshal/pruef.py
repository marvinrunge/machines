"""blender -P pruef.py: what cuts into what while the Marshal moves (body turning over the hip, guns recoiling), and whether the family's other weapons fit under the hoods. Writes log/dreh.json (body turned 50 degrees) and
log/paar.json (the Commander 5 beside it at true relative size) for the Studio."""
import copy, glob, json, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H = "C:/Projekte/machines/renders/hd-parts/"; D = H + "hand-marshal/"; Z = H + "probe-hand/"; rd = lambda f: json.load(open(f, encoding="utf8")); ID, C5 = "ADMINISTRATOR_6_COMMANDER_LR_PULSE_CANNON_X2", "ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2"


def mat(t): t = np.array(t, float); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t[:3], t[3:6], t[6:9], t[9:]; return M


def rz(a): M = np.eye(4); c, s = np.cos(a), np.sin(a); M[:2, :2] = [[c, -s], [s, c]]; return M


def tri(n, s=1.):
    P, F, o = [], [], 0
    for q in n.get("parts") or []:
        p = np.array(q["positions"], float).reshape(-1, 3) * s; f = np.array(q["indices"], int).reshape(-1, 3); P.append(p); F.append(f + o); o += len(p)
    return (np.concatenate(P), np.concatenate(F)) if P else None


def world(N, i, extra): M = mat(N[i]["transform"]) @ extra.get(i, np.eye(4)); p = N[i]["parent"]; return world(N, p, extra) @ M if p >= 0 else M


def tree(N, i, extra, s=1.): P, F = tri(N[i], s); M = world(N, i, extra); return BVHTree.FromPolygons([Vector(p) for p in P @ M[:3, :3].T + M[:3, 3]], [tuple(map(int, f)) for f in F])


m = rd(Z + ID + ".json"); N = m["rig"]["nodes"]; nm = [n["name"] for n in N]; up = m["rig"].get("upperBody", 2); inside = lambda i: i == up or (N[i]["parent"] >= 0 and inside(N[i]["parent"])); has = [i for i in range(1, len(N)) if tri(N[i])]
print("RESULT upper body", nm[up], [k for k in m["rig"] if k != "nodes"])
for a in range(0, 181, 15):
    E = {up: rz(np.radians(a))}; T = {i: tree(N, i, E) for i in has}; print("RESULT turn", a, {nm[i] + "/" + nm[j]: c for i in has if inside(i) for j in has if not inside(j) for c in [len(T[i].overlap(T[j]))] if c})
for back in (0, .2, .4, .6):
    E = {i: np.block([[np.eye(3), np.array([[-back], [0], [0]])], [np.zeros((1, 3)), np.ones((1, 1))]]) for i in has if nm[i] == "recoil"}; T = {i: tree(N, i, E) for i in has}; b = nm.index("body"); print("RESULT recoil", back, {nm[i] + str(i): len(T[i].overlap(T[b])) for i in has if nm[i] in ("recoil", "r_gun", "l_gun")})
for f in sorted(glob.glob(Z + "ADMINISTRATOR_5_COMMANDER_*.json")):
    c = rd(f)["rig"]["nodes"]; T0 = tree(N, nm.index("body"), {}); r = {}
    for i, n in enumerate(c):
        if n["name"] in ("l_gun", "r_gun") or (n["parent"] >= 0 and c[n["parent"]]["name"] in ("l_gun", "r_gun")):
            if not tri(n): continue
            g = n["name"] if n["name"] in ("l_gun", "r_gun") else c[n["parent"]]["name"]; Q = tri(n, 1.25); M = world(N, nm.index(g), {}) @ (np.eye(4) if g == n["name"] else mat([*n["transform"][:9], *(1.25 * v for v in n["transform"][9:])]))
            P = Q[0] @ M[:3, :3].T + M[:3, 3]; h = BVHTree.FromPolygons([Vector(p) for p in P], [tuple(map(int, t)) for t in Q[1]]).overlap(T0); B = tri(N[nm.index("body")]); W = world(N, nm.index("body"), {}); BP = B[0] @ W[:3, :3].T + W[:3, 3]; pts = np.array([BP[B[1][t]].mean(0) for _, t in h]) if h else None
            inv = np.linalg.inv(W); r[g + ">" + n["name"]] = (len(h), None if pts is None else ((pts @ inv[:3, :3].T + inv[:3, 3]) / 1.25).round(1).min(0).tolist(), None if pts is None else ((pts @ inv[:3, :3].T + inv[:3, 3]) / 1.25).round(1).max(0).tolist())
    print("RESULT weapon", os.path.basename(f)[27:-5], r)
d = copy.deepcopy(m); M = mat(d["rig"]["nodes"][up]["transform"]) @ rz(np.radians(50)); d["rig"]["nodes"][up]["transform"] = [round(float(v), 6) for v in np.concatenate([M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3]])]; json.dump(d, open(D + "log/dreh.json", "w"))
b = rd(Z + C5 + ".json"); n = len(N)
for q in b["rig"]["nodes"]:
    if q["parent"] < 0: q["transform"][10] += 9.2
    else: q["parent"] += n
    m["rig"]["nodes"].append(q)
m["rig"]["animations"] = {}; m["rig"].pop("idle", None); json.dump(m, open(D + "log/paar.json", "w"))
