"""Puts the bunker together: probe-hand/GARRISON_1_BUNKER.json, and as GARRISON_1 (the Studio knows no bunker yet) into probe/ and probe-offen/ here."""
import json, os, subprocess, sys, copy, numpy as np
H = "C:/Projekte/machines/renders/hd-parts/"; D = H + "bau-bunker/"; PY = sys.executable; E = json.load(open(D + "bau.json", encoding="utf8")); J = D + "probe/GARRISON_1.json"
I3 = [1, 0, 0, 0, 1, 0, 0, 0, 1]; node = lambda n, p, t: {"name": n, "parent": p, "transform": t, "sprites": [], "spinners": [], "parts": []}
SL, DR, LEN = 4.25, 2.70, 5.95      # a leaf goes SL sideways and DR down; the game moves it LEN along y in its parent's space (LARGE_DOOR, RigView.AddDoors)


def tor(s):
    """a leaf's parent, turned about x and drawn together, so that LEN along y becomes (SL, -DR); the leaf itself undoes that. Columns are the images of the axes"""
    c, q = SL / LEN, DR / LEN; return np.array([[np.hypot(c, q), 0, 0], [0, c, s * q], [0, -s * q, c]])


flat = lambda M, p: [round(float(v), 7) for v in [*np.array(M).T.ravel(), *p]]
N = [node("gb1e.cdf", -1, I3 + [0, 0, 0]), node("gb1e", 0, I3 + [0, 0, 0])]
for n, s in (("l", -1), ("r", 1)): N.append(node(n + "_tor", 1, flat(tor(s), (0, 0, 0))))
for i, (n, s) in enumerate((("l_d", -1), ("r_d", 1))): M = np.linalg.inv(tor(s)); N.append(node(n, 2 + i, flat(M, M @ np.array([7.15, s * 2.1, 3.30]))))
N.append(node("interior", 0, I3 + [0, 0, 0]))
g = json.load(open(H + "probe-hand/GARRISON_1.json")); g["rig"]["nodes"] = N
g["rig"]["lights"] = [{"position": [-1.5, 0, 6.3], "colour": [.9, .9, .9], "range": 22}, {"position": [-4.5, 4, 5.6], "colour": [1.1, 1.05, .95], "range": 11}, {"position": [-4.5, -4, 5.6], "colour": [1.1, 1.05, .95], "range": 11}]
os.makedirs(D + "probe", exist_ok=True); json.dump(g, open(J, "w"))


def spec(s):
    f, *o = s.split(":"); t, q = f.split("/"); return ":".join([f"bau-bunker/{t}/bau/{q}", E["teile"][t]["textur"], "glow", *o])


r = subprocess.run([PY, H + "rad/einbau.py", "GARRISON_1", *[n + "=" + ",".join(map(spec, l)) for n, l in E["knoten"].items()]], env={**os.environ, "EINBAU_ZIEL": D + "probe/"}, capture_output=True, text=True); print(r.stdout.strip(), r.stderr[-600:])
if r.returncode: sys.exit(1)
m = json.load(open(J)); N = m["rig"]["nodes"]


def plain(P, n, col, amb):
    """an untextured flat part, wound as the others are"""
    P = np.array(P, float).reshape(-1, 3, 3); q = N[1]["parts"][0]; t = np.array(q["positions"]).reshape(-1, 3, 3); K = np.array(q["normals"]).reshape(-1, 3, 3).mean(1); cr = lambda a: np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); want = np.sign((cr(t) * K).sum(1).mean()); k = len(P) * 3
    f = np.sign(cr(P) @ np.array(n, float)) != want; P[f] = P[f][:, [0, 2, 1]]
    return {"texture": "", "diffuse": col, "ambient": amb, "emissive": [0, 0, 0], "positions": [round(float(v), 4) for v in P.ravel()], "normals": list(n) * k, "uvs": [0, 0] * k, "indices": list(range(k)), "ao": [1.] * k}


sq = lambda a, b, c, d: [a, b, c, a, c, d]
N[0]["parts"] = [plain(sq((-10.9, -9.9, .05), (10.6, -9.9, .05), (10.6, 9.9, .05), (-10.9, 9.9, .05)), (0, 0, 1), [0, 0, 0, .498039], [0, 0, 0])]
N[-1]["parts"].append(plain(sq((6.42, -4.25, .02), (6.42, 4.25, .02), (6.42, 3.6, 6.5), (6.42, -3.6, 6.5)), (-1, 0, 0), [.0196078, .0196078, .0196078, 1], [.0196078] * 3))      # the shut doorway seen from inside, as the garrison's


def schreib(m, f, ident):
    os.makedirs(os.path.dirname(f), exist_ok=True); m = copy.deepcopy(m); m["id"] = ident; json.dump(m, open(f, "w"), separators=(",", ":")); r = subprocess.run([PY, "C:/Projekte/machines/tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True)
    if r.returncode: sys.exit("flat_parts " + r.stderr[-300:])


schreib(m, J, "GARRISON_1"); schreib(m, H + "probe-hand/GARRISON_1_BUNKER.json", "GARRISON_1_BUNKER"); o = copy.deepcopy(m)
for n, d in E["tueren"].items():
    if n != "interior": q = next(x for x in o["rig"]["nodes"] if x["name"] == n); q["transform"][9:] = [a + b for a, b in zip(q["transform"][9:], d)]
schreib(o, D + "probe-offen/GARRISON_1.json", "GARRISON_1")
c = {n["name"]: sum(len(p["indices"]) // 3 for p in n["parts"]) for n in m["rig"]["nodes"]}; print("RESULT triangles", c, "outside", sum(v for k, v in c.items() if k != "interior"), "all", sum(c.values()))
