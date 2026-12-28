"""Puts the hand-built Thresher together: Wired's own model (classic/wired) gives rig, pivots, motion and marks, the pieces come from this folder, the eye box and the guns from the
hand-built Reaper 3 a fifth bigger, as tools/wired-models makes it. -> probe-hand/AGGRESSOR_4_ASSASSIN_LR_{PLASMA_RIFLE,AUTO_CANNON}_X2.json
  setzen.py        both loadouts, with their triangles       setzen.py ao    the machine for weit_ao.py -> log/ao.json (one shoulder, no guns)"""
import copy, json, os, subprocess, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-thresher/"; Z = H + "probe-hand/"; F = np.array([1, -1, 1.]); K = 1.2
rd = lambda f: json.load(open(f, encoding="utf8")); BODY, LEG = "aggressor-4-assassin-hand", "aggressor-4-assassin-leg-hand"
p0 = next(p for n in rd(C + "remake/models/red/AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2.json")["rig"]["nodes"] for p in n["parts"] if p.get("normals")); t = np.array(p0["positions"], float).reshape(-1, 3, 3)
WANT = np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * np.array(p0["normals"], float).reshape(-1, 3, 3).mean(1)).sum(1).mean())


def part(f, tex, flip=False, glow=0, scale=1.):
    z = np.load(H + f + ".npz"); P, N = z["p"] * scale, z["n"]
    if flip: P, N = P * F, N * F
    P, N, U = P.reshape(-1, 3, 3), N.reshape(-1, 3, 3).copy(), z["uv"].reshape(-1, 3, 2).copy(); turn = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * N.mean(1)).sum(1)) != WANT
    for a in (P, N, U): a[turn] = a[turn][:, [0, 2, 1]]
    d = f"meshy/textures/{tex}/"; maps = {**{k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}, **({k: d + k + ".png" for k in ("lack", "maske", "fest")} if os.path.exists(C + d + "lack.png") else {})}
    o = {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()], "normals": [round(float(v), 4) for v in N.ravel()], "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": maps}
    if glow and os.path.exists(C + d + "emission.png"): maps["emission"] = d + "emission.png"; o["emissionEnergy"] = glow
    return o


def machine(gun, arms=2):
    m = rd(C + "wired/models/red/AGGRESSOR_4_ASSASSIN_LR_PLASMA_RIFLE_X2.json"); eyes = next(n for n in rd(D + "augen.json")["rig"]["nodes"] if n["name"] == "fplat")
    r = lambda g: f"hand-thresher/rumpf/bau/{g}"; b = lambda g: f"hand-thresher/bein/bau/{g}"; w = lambda f: f"hand-reaper/{f}"
    for n in m["rig"]["nodes"]:
        q = n["name"]
        if q == "hip": n["parts"] = [part(r("becken"), BODY, glow=1.6)]
        elif q == "body": n["parts"] = [part(r("rumpf"), BODY, glow=1.6), part(r("arm"), BODY, glow=1.6), part(r("arm"), BODY, flip=True, glow=1.6)][:1 + arms]
        elif len(q) == 3 and q[0] in "lr" and q[1] in "12": n["parts"] = [part(b(g), LEG, glow=1.6) for g in (("thigh",) if q[2] == "t" else ("shin", "schild"))]
        elif q == "fplat":
            n["parts"] = copy.deepcopy(eyes["parts"])
            for p in n["parts"]: p["positions"] = [round(v * K, 5) for v in p["positions"]]
        elif q == "recoil": n["parts"] = [] if not gun else [part(w("plasma/bau/gun"), "plasma-rifle-hand", glow=1.6, scale=K)] if gun == "plasma" else [part(w("gatling/bau/sitz"), "auto-cannon-hand", scale=K), part(w("gatling/bau/gun"), "auto-cannon-hand", scale=K)]
        n["spinners"] = []
    m["spinners"] = []; return m


def save(m, f): json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))


if not os.path.exists(D + "augen.json"):      # the Reaper 3's eye box as it is today, kept here: its model is being worked on
    save({"rig": {"nodes": [n for n in rd(Z + "AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2.json")["rig"]["nodes"] if n["name"] == "fplat"]}}, D + "augen.json")
if "ao" in sys.argv: save(machine(None, 1), D + "log/ao.json"); sys.exit()
for gun, name in (("plasma", "PLASMA_RIFLE"), ("cannon", "AUTO_CANNON")):
    f = Z + f"AGGRESSOR_4_ASSASSIN_LR_{name}_X2.json"; save(machine(gun), f); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:])
    m = rd(f); c = {}
    for n in m["rig"]["nodes"]: c[n["name"]] = c.get(n["name"], 0) + sum(len(p["indices"]) // 3 for p in n["parts"])
    P = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in m["parts"]]); print(name, "triangles", sum(c.values()), {k: v for k, v in c.items() if v}, "box", P.min(0).round(2), P.max(0).round(2))
