"""Puts the hand-built Colossus together: Wired's own model gives rig, pivots and marks, the body comes from this folder, launchers and eye box from the hand-built Ballistas in the sizes tools/wired-models gives them.
The belt is laid here round a track's outline as the Ballista 4's (same picture). -> probe-hand/AGGRESSOR_5_BALLISTA_LRT_MULTI_LAUNCHER2_X3.json      setzen.py ao -> log/ao.json (no guns, the head as a node of its own)"""
import copy, json, math, subprocess, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-colossus/"; Z = H + "probe-hand/"; F = np.array([1, -1, 1.])
rd = lambda f: json.load(open(f, encoding="utf8")); src = open(H + "hand-thresher/setzen.py", encoding="utf8").read(); exec("import os\n" + src[src.index("p0 = next"):src.index("def machine")])
ID, B4 = "AGGRESSOR_5_BALLISTA_LRT_MULTI_LAUNCHER2_X3", "AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2"; HULL, DOME = "aggressor-5-ballista-rumpf-hand", "aggressor-5-ballista-turm-hand"; K = 1.25


def belt():
    """round the track's outline (x, z from the ground), up behind, forward on top: outside, inside, both edges; u 0-.5 the plates, .5-.75 the edges, .75-1 the inside"""
    P = [(-4.25, 0), (-4.80, .22), (-5.17, .66), (-5.27, 1.20), (-5.20, 1.78), (-4.92, 2.33), (-4.45, 2.68), (-3.85, 2.80), (1.4, 2.80), (6.75, 2.80), (7.45, 2.62), (7.98, 2.20), (8.30, 1.62), (8.27, 1.10), (7.92, .62), (7.35, .22), (6.60, 0), (1.2, 0)]
    P = [np.array(p) for p in P]; n = len(P); th = .40; w = 1.74; I = []; N = []
    for i in range(n):
        a, b = P[i] - P[i - 1], P[(i + 1) % n] - P[i]; a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); m = np.array([-a[1] - b[1], a[0] + b[0]]); m /= np.linalg.norm(m); N.append(m); I.append(P[i] - m * th / max(.5, m @ np.array([-a[1], a[0]])))
    L = [0.]
    for i in range(n): L.append(L[-1] + float(np.linalg.norm(P[(i + 1) % n] - P[i])))
    turns = round(L[-1] * .60); v = [x / L[-1] * turns for x in L]; o = dict(p=[], n=[], u=[]); at = np.array([.25, 0, 3.12])
    def quad(c, nn, uv):
        for t in ((0, 1, 2), (0, 2, 3)):
            g = np.cross(np.subtract(c[t[1]], c[t[0]]), np.subtract(c[t[2]], c[t[0]])); t = t if np.sign(g @ np.array(nn[t[0]])) == WANT else (t[0], t[2], t[1])
            for q in t: o["p"].append(c[q]); o["n"].append(nn[q]); o["u"].append(uv[q])
    q3 = lambda p, y: np.array([p[0], y, p[1]]) - at * [1, 0, 1]
    for i in range(n):
        j = (i + 1) % n; a, b = v[i], v[i + 1]; na, nb = (np.array([N[k][0], 0, N[k][1]]) for k in (i, j))
        quad([q3(P[i], -w), q3(P[j], -w), q3(P[j], w), q3(P[i], w)], [na, nb, nb, na], [(0, a), (0, b), (.5, b), (.5, a)]); quad([q3(I[i], w), q3(I[j], w), q3(I[j], -w), q3(I[i], -w)], [-na, -nb, -nb, -na], [(.75, a), (.75, b), (1, b), (1, a)])
        for s in (-1, 1): e = np.array([0, s, 0.]); quad([q3(P[i], s * w), q3(P[j], s * w), q3(I[j], s * w), q3(I[i], s * w)], [e] * 4, [(.5, a), (.5, b), (.75, b), (.75, a)])
    m = {k: f"meshy/textures/tread-plates/{k}.png" for k in ("albedo", "normal", "orm")}; f = lambda x, d: np.array(x, float).ravel().round(d).tolist()
    return {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": f(o["p"], 5), "normals": f(o["n"], 4), "uvs": f(o["u"], 6), "indices": list(range(len(o["p"]))), "maps": m}, turns / L[-1]


PV = (.37, 0, 5.62)      # what the turret turns about


def turret(g):
    """the helmet as a node of its own right after the hip, the upper body of the rig, with the three mounts under it: the numbers of all later nodes go up by one"""
    N = g["nodes"]; up = lambda i: i + 1 if i > 1 else i; t = part("hand-colossus/turm/bau/turm", DOME, glow=1.6); P = np.array(t["positions"]).reshape(-1, 3) - PV; t["positions"] = [round(float(v), 5) for v in P.ravel()]
    for n in N: n["parent"] = 2 if n["name"] in ("l_gun", "r_gun", "gun") else up(n["parent"])
    N.insert(2, {**{k: [] for k in ("sprites", "spinners") if k in N[1]}, "name": "turret", "parent": 1, "transform": [1, 0, 0, 0, 1, 0, 0, 0, 1, *PV], "parts": [t]}); assert not g["idle"] and not g.get("animations")
    g["upperBody"] = 2; g["faceplate"] = up(g["faceplate"]); g["tracks"] = {**g["tracks"], "left": up(g["tracks"]["left"]), "right": up(g["tracks"]["right"])}
    for w in g["weapons"]: w["node"] = up(w["node"])


def machine(ao=False):
    m = rd(C + f"wired/models/red/{ID}.json"); b4 = {n["name"]: n for n in rd(Z + B4 + ".json")["rig"]["nodes"]}; b = lambda g: "hand-colossus/" + g; T, per = belt(); N = m["rig"]["nodes"]
    for n in N:
        q = n["name"]; n["spinners"] = []
        if q in ("l_gun", "r_gun"): sd = 1 if q[0] == "r" else -1; n["transform"] = [1, 0, 0, 0, 0, -sd, 0, sd, 0, round(.45 - PV[0], 4), sd * 4.30, 8.0 - PV[2]]      # straight ahead on the arms of turm/modell.py, foot towards the turret (user 2026-12-23)
        if q == "gun": n["transform"][9] -= PV[0]; n["transform"][11] -= PV[2]
        if q == "hip": n["parts"] = [part(b("wanne/bau/wanne"), HULL, glow=1.6)] + ([] if ao else [part(b("turm/bau/sockel"), DOME)])
        elif q in ("l_trs", "r_trs"): n["parts"] = [part(b("wanne/bau/skirt"), HULL)]
        elif q in ("l_trx", "r_trx"): n["parts"] = [copy.deepcopy(T)]
        elif q == "fplat":
            n["parts"] = copy.deepcopy(b4["fplat"]["parts"])
            for p in n["parts"]: p["positions"] = [round(x * K, 5) for x in p["positions"]]
        elif q == "mult2.cdf": n["parts"] = [] if ao else [part("hand-ballista/mult2/bau/gun", "aggressor-4-ballista-launcher-hand", scale=K)]
        elif q == "mult1.cdf": n["parts"] = [] if ao else [part("hand-ballista/mult/bau/gun", "aggressor-3-ballista-launcher-hand", scale=1.5 * K)]
    if ao: N.append({"name": "turm", "parent": 1, "transform": [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0], "parts": [part(b("turm/bau/turm"), DOME), part(b("turm/bau/sockel"), DOME)], "sprites": [], "spinners": []})
    else: turret(m["rig"])
    m["rig"]["tracks"]["repeatsPerMeter"] = -round(per, 4); m["spinners"] = []; return m


save = lambda m, f: json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))
if "ao" in sys.argv: save(machine(True), D + "log/ao.json"); sys.exit()
f = Z + ID + ".json"; save(machine(), f); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:])
m = rd(f); c = {}
for n in m["rig"]["nodes"]: c[n["name"]] = c.get(n["name"], 0) + sum(len(p["indices"]) // 3 for p in n["parts"])
P = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in m["parts"]]); print("triangles", sum(c.values()), {k: v for k, v in c.items() if v}, "surfaces", sum(len(n["parts"]) for n in m["rig"]["nodes"]), "box", P.min(0).round(2), P.max(0).round(2))
