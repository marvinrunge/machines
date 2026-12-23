"""What einheit.py cannot say, run after every "setzen": the flaps hang at the hand-built nozzle's rim (all nodes bear one name but have two widths), the Knight 5's
nozzle is lower, the Knight 4's launcher is the Knight 5's turned and larger (its left one mirrored), the plasma's strength, the antennae. Plain Python."""
import json, subprocess, sys, numpy as np
R = "C:/Projekte/machines/"; Z = R + "renders/hd-parts/probe-hand/"; E = json.load(open(R + "renders/hd-parts/hand-knights45/einheit.json")); X, Y0, Y1, ZR = 1.25, .56, 2.59, -2.05; GAP = .03


def turn(p, M, t=(0, 0, 0)):
    """positions times M (rows: where x, y, z go) plus t; normals along; a mirroring turns the triangles round"""
    M = np.array(M, float); P = np.array(p["positions"]).reshape(-1, 3) @ M + np.array(t); K = np.array(p["normals"]).reshape(-1, 3) @ np.linalg.inv(M).T; K /= np.linalg.norm(K, axis=1, keepdims=True); q = dict(p)
    if np.linalg.det(M) < 0: q["indices"] = np.array(p["indices"]).reshape(-1, 3)[:, [0, 2, 1]].ravel().tolist()
    q["positions"] = [round(float(v), 5) for v in P.ravel()]; q["normals"] = [round(float(v), 4) for v in K.ravel()]; return q


for ID, e in E["modelle"].items():
    m = json.load(open(Z + ID + ".json")); N = m["rig"]["nodes"]; five = e["stufe"] == 5; sz, dy, dz = (.792, .174, .039) if five else (1., 0., 0.)
    if m.pop("nachher", None): print(ID, "already done"); continue
    for n in N:
        if n["name"] in ("r_hv", "l_hv") and five: n["parts"] = [turn(p, np.diag([1, 1, sz]), (0, dy * (1 if n["name"][0] == "r" else -1), dz)) for p in n["parts"]]
        if n["name"] == "mult3.cdf":
            s = 1 if N[n["parent"]]["name"] == "r_gun" else -1; n["parts"] = [turn(p, np.array([[1.2, 0, 0], [0, 0, -1.2], [0, 1.2, 0]]) @ np.diag([1, s, 1]), (-.679, -.042 * s, .0024)) for p in n["parts"]]
        for p in n["parts"]:
            if "plasma-cannon-hand" in (p.get("maps") or {}).get("albedo", ""): p["emissionEnergy"] = 2.6
    old = json.load(open(R + "classic/built/models/red/" + ID + ".json")); m["spinners"] = old["spinners"]      # einbau.py drops the two antennae, which turn to the camera
    next(n for n in N if n["name"] == "fplat")["spinners"] = next(n for n in old["rig"]["nodes"] if n["name"] == "fplat")["spinners"]
    F = m["rig"]["flaps"]; assert len(F) == 20
    for g in (F[:10], F[10:]):
        s = 1 if N[N[g[0]]["parent"]]["name"][0] == "r" else -1; y0, y1 = sorted((s * (Y0 + dy), s * (Y1 + dy))); i = 0      # front, +y side, back, -y side
        for (sx, sy), (ax, ay), (ox, oy), k in (((X, y0), (0, 1), (1, 0), 2), ((X, y1), (-1, 0), (0, 1), 3), ((-X, y1), (0, -1), (-1, 0), 2), ((-X, y0), (1, 0), (0, -1), 3)):
            L = 2 * X if ax else y1 - y0; w = (L - GAP * (k - 1)) / k
            for j in range(k):
                t = w / 2 + j * (w + GAP); n = N[g[i]]; n["transform"] = [oy, -ox, 0, ox, oy, 0, 0, 0, 1, round(sx + ax * t + ox * .02, 5), round(sy + ay * t + oy * .02, 5), round(ZR * sz + dz, 5)]; i += 1
                n["parts"] = [turn(p, np.diag([w / .97, 1, .86 if five else 1])) for p in n["parts"]]
    m["nachher"] = 1; json.dump(m, open(Z + ID + ".json", "w"), separators=(",", ":")); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", Z + ID + ".json"], capture_output=True, text=True); print(ID, r.returncode, r.stdout.strip()[-60:], {n["name"]: sum(len(p["indices"]) // 3 for p in n["parts"]) for n in N if n["parts"]})
