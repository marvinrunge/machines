"""What einheit.py cannot say, run after every "setzen": the Commander 4 borrows the Knights' nozzle, smaller, its sixteen flaps hang at that rim, two a side;
strength of the lamps and of the weapons' light. Plain Python."""
import json, subprocess, sys, numpy as np
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-knights45")
R = "C:/Projekte/machines/"; Z = R + "renders/hd-parts/probe-hand/"; E = json.load(open(R + "renders/hd-parts/hand-commander/einheit.json"))
X, Y0, Y1, ZR = 1.25, .56, 2.59, -2.05; S, SZ, DY, DZ = .735, .800, .100, .015; GAP = .03      # the Knights' rim; scale across and in height, shift


def turn(p, M, t=(0, 0, 0)):
    M = np.array(M, float); P = np.array(p["positions"]).reshape(-1, 3) @ M + np.array(t); K = np.array(p["normals"]).reshape(-1, 3) @ np.linalg.inv(M).T; K /= np.linalg.norm(K, axis=1, keepdims=True); q = dict(p)
    q["positions"] = [round(float(v), 5) for v in P.ravel()]; q["normals"] = [round(float(v), 4) for v in K.ravel()]; return q


GLOW = {"treachery-hand": 2.4, "supercharge-hand": 1.9, "pulse-hand": 1.9, "commander-hand": 2.0, "hull-hand": 2.0, "nozzle-hand": 2.0}
for ID, e in E["modelle"].items():
    m = json.load(open(Z + ID + ".json")); N = m["rig"]["nodes"]
    if m.pop("nachher", None): print(ID, "already done"); continue
    for n in N:
        if n["name"] in ("r_hv", "l_hv") and e["stufe"] == 4: n["parts"] = [turn(p, np.diag([S, S, SZ]), (0, DY * (1 if n["name"][0] == "r" else -1), DZ)) for p in n["parts"]]
        for p in n["parts"]:
            a = (p.get("maps") or {}).get("albedo", "")
            for w, v in GLOW.items():
                if w in a and p.get("emissionEnergy"): p["emissionEnergy"] = v
    if e["stufe"] == 4:
        F = m["rig"]["flaps"]; assert len(F) == 16
        for g in (F[:8], F[8:]):
            s = 1 if N[N[g[0]]["parent"]]["name"][0] == "r" else -1; y0, y1 = sorted((s * (Y0 * S + DY), s * (Y1 * S + DY))); x = X * S; i = 0
            for (sx, sy), (ax, ay), (ox, oy) in (((x, y0), (0, 1), (1, 0)), ((x, y1), (-1, 0), (0, 1)), ((-x, y1), (0, -1), (-1, 0)), ((-x, y0), (1, 0), (0, -1))):
                l = 2 * x if ax else y1 - y0; w = (l - GAP) / 2
                for j in range(2):
                    t = w / 2 + j * (w + GAP); n = N[g[i]]; n["transform"] = [oy, -ox, 0, ox, oy, 0, 0, 0, 1, round(sx + ax * t + ox * .015, 5), round(sy + ay * t + oy * .015, 5), round(ZR * SZ + DZ, 5)]; i += 1
                    n["parts"] = [turn(p, np.diag([w / .97, .8, SZ])) for p in n["parts"]]
    m["nachher"] = 1; json.dump(m, open(Z + ID + ".json", "w"), separators=(",", ":")); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", Z + ID + ".json"], capture_output=True, text=True); T = {n["name"]: sum(len(p["indices"]) // 3 for p in n["parts"]) for n in N if n["parts"]}
    print(ID[14:], r.returncode, "all", sum(sum(len(p["indices"]) // 3 for p in n["parts"]) for n in N), T)
