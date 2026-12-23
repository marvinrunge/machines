"""Puts the Titan together (runs in Blender for its ray casts): Wired's own model gives rig, pivots, motion, mounts; arms, skirts, belts and eye box are the Behemoth 5's as it stands
in probe-hand; the hull is hull6; the launcher is the Ballista 4's, 1.6 times as large as Wired has it. Triangles nobody can ever see are left out.
  titan.py -- setzen   -> probe-hand/CONSTRUCTOR_6_BEHEMOTH.json, and ..._LEER.json in log/ (ring without weapon)
  titan.py -- ao       -> log/ao6.json for weit_ao.py (no launcher, nothing left out)"""
import sys, os, json, copy, math, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-behemoth/"; Z = H + "probe-hand/"; F = np.array([1, -1, 1.]); K, LIFT = 1.6, .25
rd = lambda f: json.load(open(f, encoding="utf8")); save = lambda m, f: json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":")); step = sys.argv[sys.argv.index("--") + 1]
m = rd(C + "wired/models/red/CONSTRUCTOR_6_BEHEMOTH.json"); five = {n["name"]: n for n in rd(Z + "CONSTRUCTOR_5_BEHEMOTH.json")["rig"]["nodes"]}; four = rd(Z + "AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2.json"); N = m["rig"]["nodes"]
q0 = five["hip"]["parts"][0]; t = np.array(q0["positions"], float).reshape(-1, 3)[q0["indices"]].reshape(-1, 3, 3); n0 = np.array(q0["normals"], float).reshape(-1, 3)[q0["indices"]].reshape(-1, 3, 3).mean(1); WANT = np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * n0).sum(1).mean())


def part(f, tex, glow=0, off=(0, 0, 0)):
    z = np.load(H + f + ".npz"); P, Q, U = (z["p"] + np.array(off)).reshape(-1, 3, 3), z["n"].reshape(-1, 3, 3).copy(), z["uv"].reshape(-1, 3, 2).copy(); turn = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * Q.mean(1)).sum(1)) != WANT
    for a in (P, Q, U): a[turn] = a[turn][:, [0, 2, 1]]
    d = f"meshy/textures/{tex}/"; maps = {**{k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}, **({k: d + k + ".png" for k in ("lack", "maske", "fest")} if os.path.exists(C + d + "lack.png") else {})}
    o = {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()], "normals": [round(float(v), 4) for v in Q.ravel()], "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": maps}
    if glow and os.path.exists(C + d + "emission.png"): maps["emission"] = d + "emission.png"; o["emissionEnergy"] = glow
    return o


HULL = "constructor-6-behemoth-hand"; glow = next((p.get("emissionEnergy", 0) for p in five["hip"]["parts"] if p.get("emissionEnergy")), 1.6)
for n in N:
    q = n["name"]; n["spinners"] = []
    if q == "hip": n["parts"] = [part("hand-behemoth/hull6/bau/hip", HULL, glow), part("hand-behemoth/hull6/bau/sign", HULL, glow)]
    elif q == "mult2.cdf":
        L = copy.deepcopy(next(x for x in four["rig"]["nodes"] if x["name"] == "mult2.cdf")["parts"]); at = np.array(n["transform"][9:]) + np.array(N[n["parent"]]["transform"][9:])
        for p in L: P = np.array(p["positions"], float).reshape(-1, 3) * K; P[:, 2] += LIFT; p["positions"] = [round(float(v), 5) for v in P.ravel()]
        n["parts"] = L + [part("hand-behemoth/hull6/bau/saddle", HULL, 0, (-at[0], -at[1] + .03, -at[2]))]
    elif q in five and five[q]["parts"]: n["parts"] = copy.deepcopy(five[q]["parts"]); [n.__setitem__(k, copy.deepcopy(five[q][k])) for k in five[q] if k not in n]
m["spinners"] = []; [m.setdefault(k, v) for k, v in rd(Z + "CONSTRUCTOR_5_BEHEMOTH.json").items() if k not in ("id",)]
count = lambda: {n["name"]: sum(len(p["indices"]) // 3 for p in n["parts"]) for n in N if n["parts"]}
if step == "ao":
    for n in N:
        if n["name"] == "mult2.cdf": n["parts"] = n["parts"][-1:]
    save(m, D + "log/ao6.json"); sys.exit()

print("RESULT before", sum(count().values()), count())
# what can be seen: rays from every triangle to all sides, arms and launcher down to 30 degrees from below, the body to 3 (it stands on its tracks); what moves against each other does not cover each other
rays = lambda low: [Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) for e in np.radians([*low, 0, 12, 25, 40, 55, 72]) for a in np.linspace(0, 2 * math.pi, 28, endpoint=False) + e] + [Vector((0, 0, 1))]
world = []
for n in N: T = np.array(n["transform"], float); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = T[:3], T[3:6], T[6:9], T[9:]; world.append(world[n["parent"]] @ M if n["parent"] >= 0 else M)
move = {i for i, n in enumerate(N) if n["name"][:5] in ("l_arm", "r_arm", "l_cla", "r_cla") or n["name"] in ("mult2.cdf", "gun")}; body = [i for i, n in enumerate(N) if i not in move and n["parts"] and n["name"] not in ("com5.cdf",)]
for grp in [body] + [[i] for i in move if N[i]["parts"]]:
    RAYS = rays([-3] if grp is body else [-30, -15])
    V, own = [], []
    for i in grp:
        for j, p in enumerate(N[i]["parts"]):
            X = np.array(p["positions"], float).reshape(-1, 3)[np.array(p["indices"], int)] @ world[i][:3, :3].T + world[i][:3, 3]; V.append(X.reshape(-1, 3, 3)); own += [(i, j, k) for k in range(len(X) // 3)]
    V = np.concatenate(V); tree = BVHTree.FromPolygons([Vector(v) for v in V.reshape(-1, 3)], [(3 * k, 3 * k + 1, 3 * k + 2) for k in range(len(V))]); nr = np.cross(V[:, 1] - V[:, 0], V[:, 2] - V[:, 0]) * WANT; nr /= np.maximum(np.linalg.norm(nr, axis=1), 1e-12)[:, None]; seen = {}
    NET = {}
    def net(n):      # points over a triangle, its rims included: a face that shows by a finger's breadth must stay
        if n not in NET: NET[n] = [(1/3, 1/3, 1/3)] + [tuple(.985 * v / n + .005 for v in (a, b, n - a - b)) for a in range(n + 1) for b in range(n + 1 - a)]
        return NET[n]
    for k, o in enumerate(own):
        nn = Vector(nr[k]); dirs = [d for d in RAYS if d.dot(nn) > .03]; ok = N[o[0]]["name"] == "fplat"
        for w in net(int(min(48, max(4, np.linalg.norm(V[k] - np.roll(V[k], 1, 0), axis=1).max() / .13)))):
            if ok: break
            p = Vector(w[0] * V[k][0] + w[1] * V[k][1] + w[2] * V[k][2]) + nn * .004
            ok = any(tree.ray_cast(p, d, 60)[0] is None for d in dirs)
        seen.setdefault(o[:2], []).append(ok)
    for (i, j), s in seen.items(): p = N[i]["parts"][j]; I = np.array(p["indices"], int).reshape(-1, 3)[np.array(s)]; p["indices"] = I.ravel().tolist()


def tight(p):
    """only the corners still in use"""
    I = np.array(p["indices"], int); u, inv = np.unique(I, return_inverse=True); p["indices"] = inv.ravel().tolist()
    for k, w in (("positions", 3), ("normals", 3), ("uvs", 2)):
        if p.get(k): p[k] = np.array(p[k]).reshape(-1, w)[u].ravel().tolist()


for n in N: n["parts"] = [p for p in n["parts"] if p["indices"]]; [tight(p) for p in n["parts"]]
print("RESULT after", sum(count().values()), count()); save(m, Z + "CONSTRUCTOR_6_BEHEMOTH.json"); os.makedirs(D + "log/titan", exist_ok=True)
for n in N:
    if n["name"] == "mult2.cdf": n["parts"] = []
os.makedirs(D + "log/leer", exist_ok=True); save(m, D + "log/leer/CONSTRUCTOR_6_BEHEMOTH.json")
