"""blender -P waffen.py -- [write]   puts the Marshal's loadouts together where the game's own seats have them (log/sitze.json, made by sitz) and tells what each weapon touches: at rest, at its real recoil (data/original/parmdata.dat)
and with the body turned over the feet. Contacts are named by where they lie (in the hull's metres). With write the loadouts go to log/w-<n>.json, and with the guns run back to log/r-<n>.json, for the Studio."""
import copy, json, sys, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
H = "C:/Projekte/machines/renders/hd-parts/"; D = H + "hand-marshal/"; Z = H + "probe-hand/"; rd = lambda f: json.load(open(f, encoding="utf8")); base = rd(Z + "ADMINISTRATOR_6_COMMANDER_LR_PULSE_CANNON_X2.json"); K = 1.25
RECOIL = {"PULSE_CANNON": 1.8, "PLASMA_CANNON1": 2., "PLASMA_CANNON2": 3., "HEAVY_BOLTER1": .75, "HEAVY_BOLTER2": 1.5, "SUPERCHARGE": 0, "TREACHERY": 0}; run = lambda w: RECOIL.get(w, 1.)
P = np.eye(4)[[0, 2, 1, 3]]      # the game's axes and the exporter's: y and z swapped


def mat(t): t = np.array(t, float); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t[:3], t[3:6], t[6:9], t[9:]; return M


def flat(M): return [round(float(x), 6) for x in np.concatenate([M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3]])]


def world(N, i, L={}): M = mat(N[i]["transform"]) @ L.get(i, np.eye(4)); p = N[i]["parent"]; return world(N, p, L) @ M if p >= 0 else M


def under(N, i, a): return i == a or (N[i]["parent"] >= 0 and under(N, N[i]["parent"], a))


def tris(n):
    p, f, o = [], [], 0
    for q in n.get("parts") or []: a = np.array(q["positions"], float).reshape(-1, 3); p.append(a); f.append(np.array(q["indices"], int).reshape(-1, 3) + o); o += len(a)
    return (np.concatenate(p), np.concatenate(f)) if p else None


def tree(N, i, L={}): p, f = tris(N[i]); M = world(N, i, L); q = p @ M[:3, :3].T + M[:3, 3]; return BVHTree.FromPolygons([Vector(v) for v in q], [tuple(map(int, t)) for t in f]), q[f].mean(1)


def compose(seats):
    m = copy.deepcopy(base); N = m["rig"]["nodes"]; name = lambda s: {"Left": "l_gun", "Right": "r_gun", "Top": "gun"}[s]; drop = [i for i in range(len(N)) if N[i]["parent"] >= 0 and N[N[i]["parent"]]["name"] in ("l_gun", "r_gun")]
    for i in drop: N[i]["parts"] = []
    for g in ("l_gun", "r_gun"): next(n for n in N if n["name"] == g)["parts"] = []
    guns = {}
    for s in seats:
        g = next(i for i, n in enumerate(N) if n["name"] == name(s["side"]) and i < 12); d = rd(Z + s["model"] + ".json")["rig"]; at = {}; v = s["seat"]; S = np.eye(4); S[:3, 0], S[:3, 1], S[:3, 2], S[:3, 3] = v[:3], v[3:6], v[6:9], v[9:]
        N[g]["transform"] = flat(mat(N[g]["transform"]) @ (P @ S @ P))
        for j, n in enumerate(d["nodes"]):
            if j == s["mount"]: N[g]["parts"] = n.get("parts") or []; at[j] = g
        while True:
            new = [j for j, n in enumerate(d["nodes"]) if j not in at and n["parent"] in at]
            if not new: break
            for j in new: q = copy.deepcopy(d["nodes"][j]); q["parent"] = at[q["parent"]]; at[j] = len(N); N.append(q)
        guns[s["side"]] = (g, s["weapon"], [at[w["node"]] for w in d.get("weapons") or [] if w["node"] in at])
    m["rig"]["weapons"] = [{"node": k, "mounting": side.lower()} for side, (_, _, r) in guns.items() for k in r]; return m, guns


def where(p):
    x, y, z = p; y = abs(y)
    if y < 2.52 and (x - .13) ** 2 + (z + .09) ** 2 < .36 ** 2: return "peg"
    if x < -1.50 or (z > 1.62): return "hose"
    if z > 1.27 and np.hypot(x + .10, y - 2.55) < .47: return "collar"
    if x < -1.10: return "back wall"
    return "chest" if y < 1.95 else "hood"


def tell(N, guns, L, B, W):
    inv = np.linalg.inv(W); r = {}
    for side, (g, w, _) in guns.items():
        for i in range(len(N)):
            if under(N, i, g) and tris(N[i]):
                t, _c = tree(N, i, L)
                for o, (b, c) in B.items():
                    for _, k in t.overlap(b):
                        q = (inv @ np.append(c[k], 1))[:3] / K; e = f"{side} {w}: {where(q) if o == 'body' else o}"; r.setdefault(e, []).append(q)
    return {k: (len(v), np.min(v, 0).round(2).tolist(), np.max(v, 0).round(2).tolist()) if "peg" not in k and "collar" not in k else len(v) for k, v in r.items()}


S = rd(D + "log/sitze.json"); order = list(dict.fromkeys(s["loadout"] for s in S))
for n, lo in enumerate(order):
    m, guns = compose([s for s in S if s["loadout"] == lo]); N = m["rig"]["nodes"]; up = m["rig"]["upperBody"]; own = [i for i in range(1, 12) if tris(N[i]) and not any(under(N, i, g) for g, _, _ in guns.values())]; W = world(N, up)
    B = {N[i]["name"]: tree(N, i) for i in own}; print("RESULT", n, lo, "rest", tell(N, guns, {}, B, W)); back = {}
    for g, w, r in guns.values():
        for k in r: T = np.eye(4); T[0, 3] = -run(w); back[k] = T
    print("RESULT", n, "   recoil", tell(N, guns, back, B, W)); T = {}
    pair = [(a, b) for a in guns for b in guns if a < b]; x = {}
    for a, b in pair:
        c = sum(len(tree(N, i)[0].overlap(tree(N, j)[0])) for i in range(len(N)) if under(N, i, guns[a][0]) and tris(N[i]) for j in range(len(N)) if under(N, j, guns[b][0]) and tris(N[j]))
        if c: x[a + "/" + b] = c
    low = [i for i in own if not under(N, i, up)]
    for deg in range(0, 360, 15):
        c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); R = np.eye(4); R[:2, :2] = [[c, -s], [s, c]]; F = {N[i]["name"]: tree(N, i) for i in low}; e = tell(N, guns, {up: R}, F, W)
        if e: T[deg] = {k: v[0] for k, v in e.items()}
    print("RESULT", n, "   weapons on each other", x, "| turning", T)
    if "write" in sys.argv:
        json.dump(m, open(D + f"log/w-{n}.json", "w")); q = copy.deepcopy(m)
        for k, A in back.items(): q["rig"]["nodes"][k]["transform"] = flat(mat(q["rig"]["nodes"][k]["transform"]) @ A)
        json.dump(q, open(D + f"log/r-{n}.json", "w"))
