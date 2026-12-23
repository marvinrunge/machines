"""Puts the hand-built Phantom together: Wired's own model (classic/wired) gives rig, pivots, mounts, idle motion and marks, the pieces come from this folder, the eye box from the hand-built Spy Locator 5 in the size
tools/wired-models gives it (x 1.6, without its antennas: the hood is over them). -> probe-hand/SPY_LOCATOR_6.json, mounts bare as in the present model: the game hangs the weapons on (HeroRig).   setzen.py ao -> log/ao.json"""
import copy, json, math, os, subprocess, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-phantom/"; Z = H + "probe-hand/"; F = np.array([1, -1, 1.]); K = 2.4; ID = "SPY_LOCATOR_6"
rd = lambda f: json.load(open(f, encoding="utf8")); src = open(H + "hand-thresher/setzen.py", encoding="utf8").read(); exec(src[src.index("p0 = next"):src.index("def machine")])
HULL, CLOAK = "spy-locator-6-hand", "spy-locator-6-cloak-hand"; ZH = 3.504      # the hip's height
FACE = (1.0, 0, 6.70); K = 1.6      # the eye box: its node moves up into the hood (the present model has it at 1.31, 0, 4.82 and 2.4 times the Spy Locator 5's)
BLADES = [(52, .62, 1.36, 3.62, 19, .95, .90), (98, -.40, .92, 5.22, 21, 1.0, 1.32), (148, -.80, .56, 5.12, 22, 1.0, 1.30)]      # a side's cloak: angle from the front, hinge x, y, z, tilt, width, length


def stand(p, a, x, y, z0, tilt, s, l, flip):
    a, t = math.radians(a), math.radians(tilt); r = np.array([math.cos(a), math.sin(a), 0]); u = np.array([-math.sin(a), math.cos(a), 0]); z = np.array([0, 0, 1.]); M = np.stack([u, math.cos(t) * r + math.sin(t) * z, math.cos(t) * z - math.sin(t) * r]); f = F if flip else np.ones(3)
    P = np.array(p["positions"]).reshape(-1, 3) * [s, 1, l] @ M + [x, y, z0 - ZH]; N = np.array(p["normals"]).reshape(-1, 3) @ M; P, N, U = (P * f).reshape(-1, 3, 3), (N * f).reshape(-1, 3, 3), np.array(p["uvs"]).reshape(-1, 3, 2)
    w = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * N.mean(1)).sum(1)) != WANT
    for q in (P, N, U): q[w] = q[w][:, [0, 2, 1]]
    return {**p, "positions": P.ravel().round(5).tolist(), "normals": N.ravel().round(4).tolist(), "uvs": U.ravel().round(6).tolist()}


def machine(ao=False):
    m = rd(C + f"wired/models/red/{ID}.json"); r = lambda g: "hand-phantom/rumpf/bau/" + g; b = lambda g: "hand-phantom/mantel/bau/" + g; blade = part(b("blatt"), CLOAK)
    for n in m["rig"]["nodes"]:
        q = n["name"]; n["spinners"] = []
        if q == "head": n["parts"] = [part(r("kopf"), HULL, glow=1.6)]
        elif q == "hip": n["parts"] = [part(r("becken"), HULL)] + ([] if ao else [stand(blade, *w, f) for w in BLADES for f in (False, True)])
        elif q in ("l_hv", "r_hv"): n["parts"] = [part(b("duese"), CLOAK, flip=q[0] == "l", glow=1.6)]
        elif q == "fplat":
            n["transform"][9:] = [FACE[0], FACE[1], round(FACE[2] - 4.44, 6)]
            n["parts"] = [copy.deepcopy(p) for p in next(e for e in rd(Z + "SPY_LOCATOR_5.json")["rig"]["nodes"] if e["name"] == "fplat")["parts"] if not p.get("fins")]
            for p in n["parts"]: p["positions"] = [round(v * K, 5) for v in p["positions"]]
    if ao: m["rig"]["nodes"].append({"name": "blatt", "parent": 0, "transform": [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0], "parts": [blade], "sprites": [], "spinners": []})
    m["spinners"] = []; return m


def save(m, f): json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))


if __name__ == "__main__":
    if "ao" in sys.argv: save(machine(True), D + "log/ao.json"); sys.exit()
    f = Z + ID + ".json"; save(machine(), f); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:]); m = rd(f); c = {}
    for n in m["rig"]["nodes"]: c[n["name"]] = c.get(n["name"], 0) + sum(len(p["indices"]) // 3 for p in n["parts"])
    P = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in m["parts"]]); print("triangles", sum(c.values()), {k: v for k, v in c.items() if v}, "box", P.min(0).round(2), P.max(0).round(2))
