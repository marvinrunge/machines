"""Puts the tank together: hull and tracks on the Colossus's nodes, a turret with an empty flange on either side, the Grunt 1's eye box. setzen.py [spiel] -> log/ or, with spiel, classic/built/models/red/AGGRESSOR_6_BALLISTA.json;  setzen.py ao -> log/ao.json"""
import copy, json, math, os, subprocess, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-raketenpanzer/"; F = np.array([1, -1, 1.]); K = 1.45
rd = lambda f: json.load(open(f, encoding="utf8")); src = open(H + "hand-thresher/setzen.py", encoding="utf8").read(); exec(src[src.index("p0 = next"):src.index("def machine")])
BASE = "AGGRESSOR_5_BALLISTA_LRT_MULTI_LAUNCHER2_X3"; ID = "AGGRESSOR_6_BALLISTA"; HULL, TOP = "rocket-tank-hull-hand", "rocket-tank-turret-hand"; PV = (-.15, 0, 2.09); AX = 3.42; Y = .49; E = 1; EYE = (.60 + .27, 0, 3.40); TR = (0, 1.735, 1.0)


def rounded(P, r, n):
    o = []; P = [np.array(p, float) for p in P]
    for i, p in enumerate(P):
        u, w = P[i - 1] - p, P[(i + 1) % len(P)] - p; l = min(r, np.linalg.norm(u) * .48, np.linalg.norm(w) * .48); a, b = p + u / np.linalg.norm(u) * l, p + w / np.linalg.norm(w) * l; o += [(1 - t) ** 2 * a + 2 * t * (1 - t) * p + t * t * b for t in (k / n for k in range(n + 1))]
    return o


def belt():
    """round the track's outline (x, z from the ground), up behind, forward on top"""
    P = [(1.40, 0), (-1.52, 0), (-2.20, .52), (-2.22, 1.50), (-1.74, 2.02), (1.66, 2.02), (2.18, 1.62), (1.98, .42)]; P = [p for p in rounded(P, .40, 3)]; n = len(P); th = .16; w = .54; I, N = [], []
    for i in range(n): a, b = P[i] - P[i - 1], P[(i + 1) % n] - P[i]; a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); m = np.array([-a[1] - b[1], a[0] + b[0]]); m /= np.linalg.norm(m); N.append(m); I.append(P[i] - m * th)
    c = np.mean(P, 0); s0 = 1 if sum((p - c) @ m for p, m in zip(P, N)) > 0 else -1; N = [m * s0 for m in N]; I = [p - m * th for p, m in zip(P, N)]
    L = [0.]; [L.append(L[-1] + float(np.linalg.norm(P[(i + 1) % n] - P[i]))) for i in range(n)]; turns = round(L[-1] / .76); v = [x / L[-1] * turns for x in L]; o = dict(p=[], n=[], u=[]); at = np.array([TR[0], 0, TR[2]])
    def quad(c, nn, uv):
        for t in ((0, 1, 2), (0, 2, 3)):
            g = np.cross(np.subtract(c[t[1]], c[t[0]]), np.subtract(c[t[2]], c[t[0]])); t = t if np.sign(g @ np.array(nn[t[0]])) == WANT else (t[0], t[2], t[1]); [(o["p"].append(c[q] * K), o["n"].append(nn[q]), o["u"].append(uv[q])) for q in t]
    q3 = lambda p, y: np.array([p[0], y, p[1]]) - at
    for i in range(n):
        j = (i + 1) % n; a, b = v[i], v[i + 1]; na, nb = (np.array([N[k][0], 0, N[k][1]]) for k in (i, j)); quad([q3(P[i], -w), q3(P[j], -w), q3(P[j], w), q3(P[i], w)], [na, nb, nb, na], [(0, a), (0, b), (.5, b), (.5, a)])
        for s in (-1, 1): e = np.array([0, s, 0.]); quad([q3(P[i], s * w), q3(P[j], s * w), q3(I[j], s * w), q3(I[i], s * w)], [e] * 4, [(.5, a), (.5, b), (.75, b), (.75, a)])
    m = {k: f"meshy/textures/tread-blocks/{k}.png" for k in ("albedo", "normal", "orm")}; f = lambda x, d: np.array(x, float).ravel().round(d).tolist()
    return {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": f(o["p"], 5), "normals": f(o["n"], 4), "uvs": f(o["u"], 6), "indices": list(range(len(o["p"]))), "maps": m}, turns / L[-1] / K


def piece(g, tex, move=(0, 0, 0), **kw): p = part(f"hand-raketenpanzer/{g}", tex, scale=K, **kw); q = np.array(p["positions"]).reshape(-1, 3) - np.array(move) * K; p["positions"] = [round(float(v), 5) for v in q.ravel()]; return p
place = lambda x, y, z: [1, 0, 0, 0, 1, 0, 0, 0, 1, *[round(v * K, 5) for v in (x, y, z)]]


def bare(q): return dict(name=q, parent=2, transform=[], parts=[], sprites=[], spinners=[])


def machine(ao=False):
    """the hull with its turret and two empty flanges: the game hangs the hero's weapons on them (HeroSeat)"""
    m = rd(C + f"built/models/red/{BASE}.json"); g = m["rig"]; N = {n["name"]: n for n in g["nodes"]}; G = rd(C + "built/models/red/AGGRESSOR_1_GRUNT_R_BOLTER.json")["rig"]; box = copy.deepcopy(G["nodes"][G["faceplate"]])
    for p in N["agb4.cdf"]["parts"]: q = np.array(p["positions"]).reshape(-1, 3); q = (q - [(q[:, 0].max() + q[:, 0].min()) / 2, 0, 0]) * [6.85 / np.ptp(q[:, 0]), 7.0 / np.ptp(q[:, 1]), 1]; p["positions"] = [round(float(v), 5) for v in q.ravel()]
    for p in box["parts"]: p["positions"] = [round(v * E, 5) for v in p["positions"]]      # the Grunt 1's box with its one half shut eye
    for p in box["sprites"]: p["centre"] = [round(v * E, 5) for v in p["centre"]]; p["width"] *= E; p["height"] *= E
    N["hip"].update(transform=place(0, 0, 0), parts=[piece("wanne/bau/wanne", HULL), piece("wanne/bau/kamera", HULL)]); N["turret"].update(name="body", transform=place(*PV), parts=[piece("turm/bau/turm", TOP, PV)]); box.update(name="fplat", parent=2, transform=place(*np.subtract(EYE, PV))); L = [N["agb4.cdf"], N["hip"], N["turret"], bare("l_gun"), bare("r_gun"), box]
    for sd, a in ((1, "r"), (-1, "l")):
        L[3 if sd < 0 else 4]["transform"] = place(-.08, sd * Y, AX - PV[2]); t = place(TR[0], sd * TR[1], TR[2])
        for q, parts in ((a + "_trs", [piece("wanne/bau/skirt", HULL)]), (a + "_trx", [belt()[0]])): N[q].update(parent=1, transform=t, parts=parts); L.append(N[q])
    for n in L[1:]: n["spinners"] = []; n["sprites"] = n["sprites"] if n is box else []
    names = [n["name"] for n in L]; g["nodes"] = L; g["upperBody"] = 2; g["faceplate"] = 5; g["eye"] = [round(v * E, 5) for v in G["eye"]]; g["tracks"] = dict(repeatsPerMeter=-round(belt()[1], 4), left=names.index("l_trx"), right=names.index("r_trx")); g.pop("weapons", None); print("idle", str(g.get("idle"))[:200])
    [m.pop(k, None) for k in ("upgrade", "meshy", "nachher")]; m.update(id=ID, spinners=[], sprites=[]); return m


save = lambda m, f: json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))
if "kaesten" in sys.argv:      # a picture of the tank with the user's boxes of nine: trial folder, never the game
    m = machine(); N = m["rig"]["nodes"]
    for n in N[3:5]: sd = 1 if n["name"][0] == "r" else -1; n["parts"] = [piece("werfer/bau/werfer", "rocket-tank-pod-hand", (0, -.905, 0), flip=sd < 0)] if sd > 0 else [piece("werfer/bau/werfer", "rocket-tank-pod-hand", (0, .905, 0), flip=True)]
    m["id"] = BASE; f = H + f"probe-hand/rocket-tank/{BASE}.json"; save(m, f); print(subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True).stderr[-300:]); sys.exit()
if "waffe" in sys.argv:      # the box as a weapon of its own, standing on its mounts: no machine, only what carries it
    m = machine(); g = m["rig"]; N = g["nodes"]; g["nodes"] = N[1:5]; w = "ROCKET_BOX_LR_MULTI_LAUNCHER8_X2"
    for n in g["nodes"]: n["parent"] -= 1
    g["nodes"][0]["parts"] = []; g["nodes"][1]["parts"] = []; g["nodes"][0]["parent"] = -1; g["upperBody"] = 1; [g.pop(q, None) for q in ("faceplate", "eye", "tracks", "idle")]
    for n in g["nodes"][2:]: n["parts"] = [piece("werfer/bau/werfer", "rocket-tank-pod-hand", (0, 0, -.905), flip=n["name"][0] == "l")]
    m["id"] = w; f = C + f"built/models/red/{w}.json"; save(m, f); print(subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True).stderr[-300:]); P = np.array(g["nodes"][3]["parts"][0]["positions"]).reshape(-1, 3); print("box", P.min(0).round(2), P.max(0).round(2)); sys.exit()
if "aopod" in sys.argv: m = machine(); N = m["rig"]["nodes"]; N[4]["parts"] = [piece("werfer/bau/werfer", "rocket-tank-pod-hand", (0, -.905, 0))]; save(m, D + "log/aopod.json"); sys.exit()
if "ao" in sys.argv: save(machine(True), D + "log/ao.json"); sys.exit()
f = C + f"built/models/red/{ID}.json" if "spiel" in sys.argv else D + f"log/{ID}.json"; save(machine(), f); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:])
m = rd(f); c = {}
for n in m["rig"]["nodes"]: c[n["name"]] = c.get(n["name"], 0) + sum(len(p["indices"]) // 3 for p in n["parts"])
P = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in m["parts"]]); print("triangles", sum(c.values()), {k: v for k, v in c.items() if v}, "box", P.min(0).round(2), P.max(0).round(2))
