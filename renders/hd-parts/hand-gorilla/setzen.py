"""Puts the hand-built Gorilla together: rig, pivots and motion of the original (classic/remake), the pieces from this folder, the eye box of the APC 4 (the same four-eyed box) with the Gorilla's own eyes.
-> probe-hand/<ID>.json
  setzen.py            whole, with triangles        setzen.py ao     for weit_ao.py -> log/ao.json
  setzen.py pose <anim> <frame>...                  the machine standing in that frame -> probe-hand/bild-hand-gorilla-pose/<anim>-<frame>/   (left out: its animations)"""
import copy, json, os, subprocess, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-gorilla/"; Z = H + "probe-hand/"; F = np.array([1, -1, 1.]); ID = "AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7"
rd = lambda f: json.load(open(f, encoding="utf8")); BODY, ARM, LEG, GUN = "aggressor-5-ninja-hand", "aggressor-5-ninja-arm-hand", "aggressor-5-ninja-leg-hand", "multi-launcher-7-hand"
p0 = next(p for n in rd(C + "remake/models/red/AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2.json")["rig"]["nodes"] for p in n["parts"] if p.get("normals")); t = np.array(p0["positions"], float).reshape(-1, 3, 3)
WANT = np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * np.array(p0["normals"], float).reshape(-1, 3, 3).mean(1)).sum(1).mean())


def part(f, tex, flip=False, glow=0, move=(0, 0, 0)):
    z = np.load(D + f + ".npz"); P, N = z["p"], z["n"]
    if flip: P, N = P * F, N * F
    P, N, U = (P + np.array(move)).reshape(-1, 3, 3), N.reshape(-1, 3, 3).copy(), z["uv"].reshape(-1, 3, 2).copy(); turn = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * N.mean(1)).sum(1)) != WANT
    for a in (P, N, U): a[turn] = a[turn][:, [0, 2, 1]]
    d = f"meshy/textures/{tex}/"; maps = {**{k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}, **({k: d + k + ".png" for k in ("lack", "maske", "fest")} if os.path.exists(C + d + "lack.png") else {})}
    o = {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()], "normals": [round(float(v), 4) for v in N.ravel()], "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": maps}
    if glow and os.path.exists(C + d + "emission.png"): maps["emission"] = d + "emission.png"; o["emissionEnergy"] = glow
    return o


def eyes(own):
    """the APC's box and antennae in the finish the game mixes, where it exists; the glowing plate of the Gorilla's own"""
    P = copy.deepcopy(next(n for n in rd(C + "built/models/red/APC_4.json")["rig"]["nodes"] if n["name"] == "fplat")["parts"]); lit = lambda p: sum(p.get("emissive", [0])[:3]) > 0 and sum(p.get("diffuse", [1])[:3]) == 0; xs = lambda p: np.array(p["positions"], float).reshape(-1, 3)
    old = next(p for p in P if lit(p)); mine = [copy.deepcopy(p) for p in own if lit(p)]
    for p in mine: v = xs(p); v[:, 0] += xs(old)[:, 0].max() - v[:, 0].max(); p["positions"] = [round(float(q), 5) for q in v.ravel()]
    P = [p for p in P if not lit(p)]
    for p in P:
        t = ((p.get("maps") or {}).get("albedo") or "").split("/")
        if len(t) > 2 and os.path.exists(C + f"meshy/textures/{t[2]}-lack/lack.png"): d = f"meshy/textures/{t[2]}-lack/"; e = p["maps"].get("emission"); p["maps"] = {**{k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}, **{k: d + k + ".png" for k in ("lack", "maske", "fest")}, **({"emission": e} if e else {})}
    for p in mine + P: v = xs(p); v[:, 0] += .06; p["positions"] = [round(float(q), 5) for q in v.ravel()]      # clear of the cheek plate
    return mine + P


def machine(ao=False):
    m = rd(C + f"remake/models/red/{ID}.json"); have = lambda f: os.path.exists(D + f + ".npz"); G = 1.6; mid = {n["name"]: n["spinners"][0]["base"][:2] for n in rd(C + f"models/red/{ID}.json")["rig"]["nodes"] if n.get("spinners")}
    def put(n, *l):      # (piece, texture, glow, move)
        l = [q for q in l if have(q[0])]
        if l: n["parts"] = [part(q[0], q[1], n["name"][0] == "l" if n["name"] != "mult7.cdf" else False, q[2] if len(q) > 2 else 0, q[3] if len(q) > 3 else (0, 0, 0)) for q in l]; n["spinners"] = []
    for n in m["rig"]["nodes"]:
        q = n["name"]; b = q[2:] if q[:2] in ("l_", "r_") else ""
        if q == "head": put(n, ("rumpf/bau/trunk", BODY, G))
        elif q == "hip_old": put(n, ("bein/bau/pelvis", LEG, G))
        elif q in ("hip", "waist"): n["parts"] = []
        elif b in ("thigh", "shin", "toe"): put(n, ("bein/bau/" + b, LEG, G))
        elif b == "arm01": put(n, ("arm/bau/block" + ("gelb" if q[0] == "l" and not ao else ""), ARM, G))
        elif b == "arm02": put(n, ("arm/bau/unterarm", ARM, G))
        elif b == "hand": put(n, ("arm/bau/hand", ARM, G))
        elif q.endswith("_fng01") or q.endswith("_fng02"):
            if q[1] == "1": put(n, ("arm/bau/daumen" + q[-1], ARM, 0))
            else: put(n, ("arm/bau/finger" + q[-1], ARM, 0, (*mid[q], 0)))      # each finger on the original's own middle line
        elif q == "mult7.cdf": put(n, ("werfer/bau/werfer", GUN, G, (0, -.045, 0)))
        elif q == "fplat": n["parts"] = eyes(n["parts"]); n["spinners"] = []
        if ao and b == "arm01" and q[0] == "l": put(n, ("arm/bau/blockgelb", ARM, G))
    if not any(n["spinners"] for n in m["rig"]["nodes"]): m["spinners"] = []
    return m


def save(m, f): json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))


def flat(f): r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:])


if __name__ == "__main__":
    if "ao" in sys.argv: save(machine(True), D + "log/ao.json"); sys.exit()
    if "pose" in sys.argv:
        i = sys.argv.index("pose")
        for fr in sys.argv[i + 2:]:
            m = machine(); A = m["rig"]["animations"]; T = {t["node"]: t["samples"][min(int(fr), len(t["samples"]) - 1)] for t in A[sys.argv[i + 1]]["tracks"]}; m["rig"]["animations"] = {}
            for j, n in enumerate(m["rig"]["nodes"]):
                if j in T: n["transform"] = T[j]
            d = Z + f"bild-hand-gorilla-pose/{sys.argv[i + 1]}-{fr}/"; os.makedirs(d, exist_ok=True); save(m, d + ID + ".json"); flat(d + ID + ".json")
        sys.exit()
    m = machine(); f = Z + ID + ".json"; save(m, f); flat(f); c = {}
    for n in m["rig"]["nodes"]: c[n["name"]] = c.get(n["name"], 0) + sum(len(p["indices"]) // 3 for p in n["parts"])
    print("triangles", sum(c.values()), "TOO MANY" if sum(c.values()) > 8000 else "", {k: v for k, v in c.items() if v and k[:2] not in ("l_", "l1", "l2", "l3", "l4")})
