"""Puts the hand-built Phantom together: Wired's own model (classic/wired) gives rig, pivots, mounts, idle motion and marks, the pieces come from this folder, the eye box from the hand-built Spy Locator 5 in the size
tools/wired-models gives it (x 1.18, without its antennas: the hood is over them). -> probe-hand/SPY_LOCATOR_6.json, mounts bare as in the present model: the game hangs the weapons on (HeroRig).   setzen.py ao -> log/ao.json"""
import copy, json, math, os, subprocess, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-phantom/"; Z = H + "probe-hand/"; F = np.array([1, -1, 1.]); K = 2.4; ID = "SPY_LOCATOR_6"
rd = lambda f: json.load(open(f, encoding="utf8")); src = open(H + "hand-thresher/setzen.py", encoding="utf8").read(); exec(src[src.index("p0 = next"):src.index("def machine")])
HULL, CLOAK = "spy-locator-6-hand", "spy-locator-6-cloak-hand"
FACE = (.86, 0, 7.21); K = 1.18      # the eye box: its node moves up into the hood (the present model has it at 1.31, 0, 4.82 and 2.4 times the Spy Locator 5's)
ZB = 5.62; BLADES = [(a, (.76, 1.02)[o], (.86, 1.)[o], (.85, 1.)[o], (1., 1.03)[o]) for a, o in ((60, 1), (90, 0), (120, 1), (150, 0), (180, 1))]; BLADES[1] = (90, .86, .86, .85, 1.)      # a side's cloak in two layers, every second plate lies over its neighbours and nothing cuts through anything: angle from the front, hinge radius, width, flare, length; the last one hangs over the spine


def stand(p, a, h, s, w, l, flip):
    a = math.radians(a); r = np.array([math.cos(a), math.sin(a), 0]); u = np.array([-math.sin(a), math.cos(a), 0]); M = np.stack([u, r, [0, 0, 1.]]); f = F if flip else np.ones(3)
    P = np.array(p["positions"]).reshape(-1, 3) * [s, w, l] @ M + r * h + [-.02, 0, ZB - 4.44]; N = np.array(p["normals"]).reshape(-1, 3) @ M; P, N, U = (P * f).reshape(-1, 3, 3), (N * f).reshape(-1, 3, 3), np.array(p["uvs"]).reshape(-1, 3, 2)
    w = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * N.mean(1)).sum(1)) != WANT
    for q in (P, N, U): q[w] = q[w][:, [0, 2, 1]]
    return {**p, "positions": P.ravel().round(5).tolist(), "normals": N.ravel().round(4).tolist(), "uvs": U.ravel().round(6).tolist()}


# the antennas: the Spy Locator 5's own finished blade, longer, its broad side along the machine, swept back; root and tip of each pair
ANT = [((-.62, .78, 6.32), (-2.02, 1.12, 8.95), 1.75), ((-.64, 1.20, 6.34), (-2.16, 1.72, 7.95), 1.5), ((-.60, 1.62, 6.28), (-1.98, 2.30, 7.10), 1.25)]


def antenna(p, a, b, w, flip):
    P = np.array(p["positions"]).reshape(-1, 3, 3); N = np.array(p["normals"]).reshape(-1, 3, 3); U = np.array(p["uvs"]).reshape(-1, 3, 2); ok = P[..., 1].mean(1) > 0; P, N, U = P[ok], N[ok], U[ok].copy(); lo, hi = P[..., 2].min(), P[..., 2].max()
    end = lambda z: P[np.abs(P[..., 2] - z) < .03].mean(0); r, t = end(lo), end(hi); f = ((P[..., 2] - lo) / (hi - lo))[..., None]; d = P - (r + (t - r) * f); a, b = np.array(a) - [0, 0, 4.44], np.array(b) - [0, 0, 4.44]
    Q = a + (b - a) * f + np.stack([d[..., 1] * w, d[..., 0] * w * .8, 0 * d[..., 0]], -1); N = N[..., [1, 0, 2]].copy()
    if flip: Q, N = Q * F, N * F
    e = np.sign((np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]) * N.mean(1)).sum(1)) != WANT
    for q in (Q, N, U): q[e] = q[e][:, [0, 2, 1]]
    return {**{k: v for k, v in p.items() if k != "fins"}, "positions": Q.ravel().round(5).tolist(), "normals": N.ravel().round(4).tolist(), "uvs": U.ravel().round(6).tolist(), "indices": list(range(Q.size // 3))}


def machine(ao=False):
    m = rd(C + f"wired/models/red/{ID}.json"); r = lambda g: "hand-phantom/rumpf/bau/" + g; b = lambda g: "hand-phantom/mantel/bau/" + g; blade = part(b("blatt"), CLOAK); fins = next(p for e in rd(Z + "SPY_LOCATOR_5.json")["rig"]["nodes"] for p in e["parts"] if p.get("fins"))
    for n in m["rig"]["nodes"]:
        q = n["name"]; n["spinners"] = []
        if q == "head": n["parts"] = [part(r("kopf"), HULL, glow=1.6)] + ([] if ao else [stand(blade, *w, f) for w in BLADES for f in (False, True)[:1 if w[0] == 180 else 2]] + [antenna(fins, *w, f) for w in ANT for f in (False, True)])
        elif q == "hip": n["parts"] = [part(r("becken"), HULL)]
        elif q in ("l_hv", "r_hv"): n["parts"] = [part(b("duese"), CLOAK, flip=q[0] == "l", glow=1.6)]; P = n["parts"][0]["positions"]; P[1::3] = [round(v * .85 + (-.05 if q[0] == "l" else .05), 5) for v in P[1::3]]      # a little slimmer and nearer the middle: the cloak hangs free of it
        elif q == "fplat":
            n["transform"][9:] = [FACE[0], FACE[1], round(FACE[2] - 4.44, 6)]
            n["parts"] = [copy.deepcopy(p) for p in next(e for e in rd(Z + "SPY_LOCATOR_5.json")["rig"]["nodes"] if e["name"] == "fplat")["parts"] if not p.get("fins")]
            for p in n["parts"]: p["positions"] = [round(v * K, 5) for v in p["positions"]]
    if ao: m["rig"]["nodes"].append({"name": "blatt", "parent": 0, "transform": [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0], "parts": [blade], "sprites": [], "spinners": []})
    m["spinners"] = []; return m


def save(m, f):      # a new file put in its place: other agents hold hard links to the old one
    with open(f + ".neu", "w", encoding="utf8") as o: json.dump(m, o, separators=(",", ":"))
    os.replace(f + ".neu", f)


if __name__ == "__main__":
    if "ao" in sys.argv: save(machine(True), D + "log/ao.json"); sys.exit()
    f = Z + ID + ".json"; save(machine(), f); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:]); m = rd(f); c = {}
    for n in m["rig"]["nodes"]: c[n["name"]] = c.get(n["name"], 0) + sum(len(p["indices"]) // 3 for p in n["parts"])
    P = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in m["parts"]]); print("triangles", sum(c.values()), {k: v for k, v in c.items() if v}, "box", P.min(0).round(2), P.max(0).round(2))
