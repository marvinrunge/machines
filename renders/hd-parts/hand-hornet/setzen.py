"""Puts both Hornets together: Wired's own model gives rig, pivots, motion and marks; hull, head, abdomen and gun pods come from this folder, engines, rotors, sting and eye box from the hand-built Boss 1,
all in the Wasp's metres and two fifths bigger here. The engines (l_wing, r_wing) turn on their own: the gun mounts hang on the body, not on them.
  setzen.py            -> probe-hand/ADMINISTRATOR_3_BOSS_T_WASP_LIGHT_STING.json and ..._VARIANTE_A.json, with triangles
  setzen.py ao         -> log/ao.json, log/aoa.json for weit_ao.py
  setzen.py kippen 40  -> probe-hand/bild-hand-hornet-kipp{C,A}/: every engine tilted forwards by so many degrees"""
import copy, json, os, subprocess, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-hornet/"; Z = H + "probe-hand/"; F = np.array([1, -1, 1.]); K = 1.4; ID = "ADMINISTRATOR_3_BOSS_T_WASP_LIGHT_STING"
rd = lambda f: json.load(open(f, encoding="utf8"))
p0 = next(p for n in rd(C + "remake/models/red/ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING.json")["rig"]["nodes"] for p in n["parts"] if p.get("normals")); t = np.array(p0["positions"], float).reshape(-1, 3, 3)
WANT = np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * np.array(p0["normals"], float).reshape(-1, 3, 3).mean(1)).sum(1).mean())


def part(f, tex, flip=False, glow=0, own=False):
    z = np.load(H + f + ".npz"); P, N = z["p"] * K, z["n"]
    if flip: P, N = P * F, N * F
    P, N, U = P.reshape(-1, 3, 3), N.reshape(-1, 3, 3).copy(), z["uv"].reshape(-1, 3, 2).copy(); turn = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * N.mean(1)).sum(1)) != WANT
    for a in (P, N, U): a[turn] = a[turn][:, [0, 2, 1]]
    d = f"meshy/textures/{tex}/"; maps = {**{k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}, **({k: d + k + ".png" for k in ("lack", "maske", "fest")} if os.path.exists(C + d + "lack.png") else {})}
    o = {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()], "normals": [round(float(v), 4) for v in N.ravel()], "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": maps}
    if glow and os.path.exists(C + d + "emission.png"): maps["emission"] = d + "emission.png"; o["emissionEnergy"] = glow
    if own: o["ownGlow"] = True
    return o


def machine(a=False, pods=True, tilt=0):
    m = rd(C + f"wired/models/red/{ID}.json"); N = m["rig"]["nodes"]; ix = {}; [ix.setdefault(n["name"], i) for i, n in enumerate(N)]; b = lambda n: "hand-boss/" + n; piece, tex = ("rumpfa", "administrator-3-boss-variant-hand") if a else ("rumpf", "administrator-3-boss-hand")
    at = lambda n: np.array(N[ix[n]]["transform"][9:], float)
    def put(n, p): N[ix[n]]["transform"] = [1, 0, 0, 0, 1, 0, 0, 0, 1, *[round(float(v), 6) for v in p]]
    for s in "rl": g = at(s + "_wing") + at(s + "_gun"); N[ix[s + "_gun"]]["parent"] = ix["body"]; put(s + "_gun", g)      # held by the hull: a tilting engine leaves the gun where it aims
    if a:      # the other chassis' own places, in the Wasp's metres from the body
        q = {"ab": (-2.30, 0, .26), "tail": (-3.70, 0, .43), "gun": (1.10, 0, -2.10)}; put("ab", np.array(q["ab"]) * K); put("tail", (np.array(q["tail"]) - q["ab"]) * K); N[ix["gun"]]["parent"] = ix["body"]; put("gun", np.array(q["gun"]) * K)
        for s, y in (("r", 1.575), ("l", -1.575)): put(s + "_gun", np.array((-.10, y, -2.577)) * K)
    eyes = next(n for n in rd(Z + "ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING.json")["rig"]["nodes"] if n["name"] == "fplat")
    for n in N:
        q = n["name"]
        if q == "hip": n["parts"] = []
        elif q in ("body", "head", "ab", "tail"): n["parts"] = [part(f"hand-hornet/{piece}/bau/{q}", tex, glow=1.6)]
        elif q in ("r_wing", "l_wing"): n["parts"] = [part(b(f"duese/bau/{g}"), "boss-engine-hand", flip=q[0] == "l") for g in ("duese", "arm")]
        elif q in ("r_fan", "l_fan"): n["parts"] = [part(b("rotor/bau/rotor"), "boss-rotor-hand", flip=q[0] == "l")]
        elif q == "recoil": n["parts"] = [part(b("licht/bau/licht"), "administrator-1-boss-light-sting-hand", glow=1.6, own=True)]
        elif q == "mult1.cdf": n["parts"] = [part("hand-hornet/pod/bau/pod", "boss-3-pod-hand", flip=N[n["parent"]]["name"][0] == "l")] if pods else []
        elif q == "fplat":
            n["parts"] = copy.deepcopy(eyes["parts"])
            for p in n["parts"]: p["positions"] = [round(v * K, 5) for v in p["positions"]]
        if tilt and q in ("r_wing", "l_wing"): c, s = np.cos(np.radians(tilt)), np.sin(np.radians(tilt)); n["transform"][:9] = [c, 0, -s, 0, 1, 0, s, 0, c]
    return m


def save(m, f): os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))


if "ao" in sys.argv:
    save(machine(pods=False), D + "log/ao.json"); save(machine(a=True, pods=False), D + "log/aoa.json"); sys.exit()
if "kippen" in sys.argv:
    for a, k in ((False, "C"), (True, "A")): save(machine(a=a, tilt=float(sys.argv[2])), Z + f"bild-hand-hornet-kipp{k}/{ID}.json")
    sys.exit()
for a, f in ((False, ID), (True, ID + "_VARIANTE_A")):
    if a and not os.path.exists(D + "rumpfa/bau/body.npz"): continue
    f = Z + f + ".json"; save(machine(a), f); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:]); m = rd(f); c = {}
    for n in m["rig"]["nodes"]: c[n["name"]] = c.get(n["name"], 0) + sum(len(p["indices"]) // 3 for p in n["parts"])
    P = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in m["parts"]]); print("A" if a else "C", "triangles", sum(c.values()), {k: v for k, v in c.items() if v}, "box", P.min(0).round(2), P.max(0).round(2))
