"""frei.py   the bumblebee's room, in metres: how far the tilting engines stay from everything else and from each other at -40..40 degrees; how far each automatic mount's weapon can turn about the upright before it
touches the body (engines at rest and tilted); how far its line of fire is free of the machine, level and 20 degrees down and up."""
import json, numpy as np
N = json.load(open("C:/Projekte/machines/renders/hd-parts/probe-hand/ADMINISTRATOR_4_BOSS.json", encoding="utf8"))["rig"]["nodes"]; W = {}


def cloud(T, d=.25):
    o = []
    for a, b, c in T:
        n = int(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / d) + 1; u, v = np.meshgrid(np.arange(n + 1) / n, np.arange(n + 1) / n); q = u + v <= 1.0001; u, v = u[q][:, None], v[q][:, None]; o.append(a + (b - a) * u + (c - a) * v)
    return np.unique(np.concatenate(o).round(1), axis=0).astype(np.float32)


def near(A, B, r=1.5):
    B = B[((B > A.min(0) - r) & (B < A.max(0) + r)).all(1)]
    if not len(B): return r, None
    A = A[((A > B.min(0) - r) & (A < B.max(0) + r)).all(1)]; best = (r, None)
    for i in range(0, len(A), 300):
        d = np.sqrt(((A[i:i + 300, None] - B[None]) ** 2).sum(-1)); j = np.unravel_index(d.argmin(), d.shape)
        if d[j] < best[0]: best = (float(d[j]), A[i + j[0]].round(1).tolist())
    return best


def world(i):
    if i not in W: t = np.array(N[i]["transform"], float); R, p = t[:9].reshape(3, 3), t[9:]; j = N[i]["parent"]; W[i] = (R, p) if j < 0 or j == i else (R @ world(j)[0], p @ world(j)[0] + world(j)[1])
    return W[i]


def turn(P, o, w, ax): c, s = np.cos(np.radians(w)), np.sin(np.radians(w)); return ((P - o) @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]] if ax == "y" else [[c, s, 0], [-s, c, 0], [0, 0, 1]]) + o).astype(np.float32)


ix = {n["name"]: i for i, n in enumerate(N)}; C = {n["name"]: cloud(np.concatenate([(np.array(p["positions"]).reshape(-1, 3) @ world(i)[0] + world(i)[1])[np.array(p["indices"])].reshape(-1, 3, 3) for p in n["parts"]])) for i, n in enumerate(N) if n["parts"] and not n["name"].startswith("adb")}
at = lambda n: world(ix[n])[1]; FAN = {"l_turbine": "l_turb", "l_wing": "l_fan", "r_turbine": "r_turb", "r_wing": "r_fan"}; ENG = {k: np.concatenate([C[k], C[v]]) for k, v in FAN.items()}; REST = {k: v for k, v in C.items() if k not in ENG and k not in FAN.values()}
print("engines, left side")
for w in (-40, -20, 0, 20, 40):
    P = {k: turn(ENG[k], at(k), w, "y") for k in ("l_turbine", "l_wing")}
    for k, p in P.items(): r = sorted((round(near(p, c)[0], 2), n, near(p, c)[1]) for n, c in REST.items() if near(p, c)[1]); print(f"  {k} {w} degrees:", r[:3])
    print("  between the two:", near(P["l_turbine"], P["l_wing"]))
# (the engine's own hub sits in the arm's collar by design: 'body' near 0 there)
for a in ("auto1", "auto3"):
    G = C[a + "_weapon"]; o = at(a); G = G if a == "auto1" else G[np.linalg.norm(G - o, axis=1) > .75]; B = np.concatenate([c for n, c in REST.items() if n != a + "_weapon"]); B = B[np.hypot(B[:, 0] - o[0], B[:, 1] - o[1]) > .62 * 1.3] if a == "auto1" else B[B[:, 0] > o[0] + .02]
    for w in (0, 40, -40): E = np.concatenate([turn(v, at(k), w, "y") for k, v in ENG.items()]); A = np.concatenate([B, E]); ok = [t for t in range(-180, 181, 10) if near(turn(G, o, t, "z"), A)[0] > .08]; print(a, "turns (engines", w, ") free at", ok)
    m = o + np.array((0, 0, .74 * 1.3 if a == "auto1" else 0))
    for el in (-20, 0, 20):
        free = []
        for t in range(-180, 180, 10): d = np.array((np.cos(np.radians(t)) * np.cos(np.radians(el)), np.sin(np.radians(t)) * np.cos(np.radians(el)), np.sin(np.radians(el)))); q = A - m; s = q @ d; k = (s > 1.6) & (np.linalg.norm(q - s[:, None] * d, axis=1) < .35); not k.any() and free.append(t)
        print(a, "line of fire, elevation", el, "free at", free)
for g in ("recoil", "r_recoil"):
    o = at(g); A = np.concatenate([c for n, c in {**REST, **ENG}.items() if n not in ("recoil", "r_recoil")]); print(g, "at", o.round(2), "free forward cone (degrees):", next(w for w in range(0, 90, 2) if not all((lambda q: (lambda s, r: not ((s > 1.) & (r < s * np.tan(np.radians(w + 1)) + .2)).any())(q[:, 0], np.hypot(q[:, 1], q[:, 2])))(A - o) for _ in (0,))))
for n in ("auto1", "auto2", "auto3", "l_recoil", "r_recoil", "recoil"): print(n, "from hip", (at(n) - at("hip")).round(2).tolist())
