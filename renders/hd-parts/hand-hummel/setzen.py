"""Puts the bumblebee together on the Boss 2's rig: hull, head, abdomen and weapons from this folder, engines, rotors and eye box from the hand-built Boss 2, 1.3 metres to a unit.
  setzen.py              -> probe-hand/ADMINISTRATOR_4_BOSS.json, with triangles; the same as probe-hand/bild-hand-hummel/<the Hornet's name>.json for the Studio
  setzen.py ao           -> log/ao.json for weit_ao.py
  setzen.py leer         -> probe-hand/bild-hand-hummel-leer/: every weapon place empty
  setzen.py kippen 40    -> probe-hand/bild-hand-hummel-kipp/: every engine tilted forwards by so many degrees"""
import copy, json, os, subprocess, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-hummel/"; Z = H + "probe-hand/"; F = np.array([1, -1, 1.]); K = 1.3; ID = "ADMINISTRATOR_4_BOSS"; SHOW = "ADMINISTRATOR_3_BOSS_T_WASP_LIGHT_STING"
rd = lambda f: json.load(open(f, encoding="utf8"))
p0 = next(p for n in rd(C + "remake/models/red/ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING.json")["rig"]["nodes"] for p in n["parts"] if p.get("normals")); t = np.array(p0["positions"], float).reshape(-1, 3, 3)
WANT = np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * np.array(p0["normals"], float).reshape(-1, 3, 3).mean(1)).sum(1).mean())
HULL, GUNS = "administrator-4-boss-hand", "administrator-4-boss-weapons-hand"; POD, EYES = 1.3, 1.2
AT = {"ab": (0, 0, -.9), "head": (1.62, 0, 3.74), "r_gun": (2.92, 1.60, -.10), "gun": (1.78, 0, -6.45), "auto2": (-.75, 4.20, -3.10), "auto3": (3.42, 0, 2.00), "r_turbine": (2.0, 5.45, -.9), "r_wing": (-2.05, 5.30, 3.15)}      # as in hummel.py, from the body


def part(f, tex, flip=False, glow=0, own=False, s=K, off=(0, 0, 0)):
    z = np.load(H + f + ".npz"); P, N = (z["p"] + np.array(off)) * s, z["n"]
    if flip: P, N = P * F, N * F
    P, N, U = P.reshape(-1, 3, 3), N.reshape(-1, 3, 3).copy(), z["uv"].reshape(-1, 3, 2).copy(); turn = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * N.mean(1)).sum(1)) != WANT
    for a in (P, N, U): a[turn] = a[turn][:, [0, 2, 1]]
    d = f"meshy/textures/{tex}/"; maps = {**{k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}, **({k: d + k + ".png" for k in ("lack", "maske", "fest")} if os.path.exists(C + d + "lack.png") else {})}
    o = {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()], "normals": [round(float(v), 4) for v in N.ravel()], "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": maps}
    if glow and os.path.exists(C + d + "emission.png"): maps["emission"] = d + "emission.png"; o["emissionEnergy"] = glow
    if own: o["ownGlow"] = True
    return o


def machine(weapons=True, tilt=0, autos=True):
    m = rd(Z + "ADMINISTRATOR_2_BOSS_T_BEE_BOMB.json"); m["id"] = ID; [m.pop(k, None) for k in ("upgrade", "meshy")]; g = m["rig"]; old = g["nodes"]; b = lambda n: "hand-boss/" + n
    eyes = next(n for n in old if n["name"] == "fplat"); N = []; ix = {}; I = [1, 0, 0, 0, 1, 0, 0, 0, 1]
    def node(name, parent, p=(0, 0, 0), parts=(), rot=I, src=None): N.append({"name": name, "parent": ix[parent] if parent else -1, "transform": [*rot, *[round(float(v), 6) for v in p]], "parts": list(parts), "sprites": copy.deepcopy(src["sprites"]) if src else [], "spinners": []}); ix[name] = len(N) - 1
    a = lambda n, parent=None: (np.array(AT[n], float) - (np.array(AT[parent], float) if parent else 0)) * K; mir = lambda p: np.array(p) * F
    N.append(copy.deepcopy(old[0])); ix["root"] = 0; node("hip", "root", (0, 0, 24.0)); node("body", "hip", (0, 0, 0), [part("hand-hummel/rumpf/bau/body", HULL, glow=1.6)]); node("ab", "body", a("ab"), [part("hand-hummel/rumpf/bau/ab", HULL, glow=1.6)]); node("head", "body", a("head"), [part("hand-hummel/rumpf/bau/head", HULL, glow=1.6)])
    e = copy.deepcopy(eyes["parts"])
    for p in e: p["positions"] = [round(v * EYES, 5) for v in p["positions"]]
    w = np.radians(12); node("fplat", "head", np.array((2.05, 0, -.84)) * K, e, [np.cos(w), 0, -np.sin(w), 0, 1, 0, np.sin(w), 0, np.cos(w)], eyes)
    for s in N[-1]["sprites"]: s["centre"] = [v * EYES for v in s["centre"]]; s["width"] *= EYES; s["height"] *= EYES
    c, s_ = np.cos(np.radians(tilt)), np.sin(np.radians(tilt)); T = [c, 0, -s_, 0, 1, 0, s_, 0, c]; up = np.array((0, 0, 1.4315)) * POD * K
    for n, fan in (("r_turbine", "r_turb"), ("r_wing", "r_fan")):
        for l in (False, True):
            f = mir if l else (lambda p: p); q = "l" + n[1:] if l else n; node(q, "body", f(a(n)), [part(b("duese/bau/duese"), "boss-engine-hand", flip=l, s=POD * K, off=(0, .132, 0))], T); node("l" + fan[1:] if l else fan, q, up, [part(b("rotor/bau/rotor"), "boss-rotor-hand", flip=l, s=POD * K)])
    node("brake", "body", (.7, 0, -5.6)); node("thrust", "body", (-9., 0, .2)); on = lambda x: x if weapons else []; au = lambda x: x if weapons and autos else []; wp = lambda n, **q: weapons and part(f"hand-hummel/waffen/bau/{n}", GUNS, glow=1.6, own=True, **q)
    node("r_gun", "body", a("r_gun")); node("r_recoil", "r_gun", parts=on([wp("kanone")])); node("l_gun", "body", mir(a("r_gun"))); node("l_recoil", "l_gun", parts=on([wp("kanone")])); node("gun", "ab", a("gun", "ab")); node("recoil", "gun", parts=on([wp("stachel")]))
    node("auto1", "ab", mir(a("auto2", "ab"))); node("auto1_weapon", "auto1", parts=au([wp("rakete", flip=True, off=(.10, 0, 0))])); node("auto2", "ab", a("auto2", "ab")); node("auto2_weapon", "auto2", parts=au([wp("rakete", off=(.10, 0, 0))])); node("auto3", "head", a("auto3", "head")); node("auto3_weapon", "auto3", parts=au([wp("gatling", s=K * 1.15)]))
    names = {i: n["name"] for i, n in enumerate(old)}; idle = []
    for q in g["idle"]:
        n = names[q["node"]]; q = copy.deepcopy(q); q["node"] = ix[n]; p = N[ix[n]]["transform"][9:]; p0_ = q["samples"][0][9:]; q0 = list(q["samples"][0])
        for v in q["samples"]:
            if n != "hip": v[:9] = [round(float(x), 6) for x in (np.array(v[:9]).reshape(3, 3) @ np.array(q0[:9]).reshape(3, 3).T).ravel()]      # the Boss 2's hind rotors lean, these stand upright
            else: U, _, Vt = np.linalg.svd(np.array(v[:9]).reshape(3, 3) + np.eye(3)); v[:9] = [round(float(x), 6) for x in (U @ Vt).ravel()]      # it sways half as far: it is heavy
            v[9:] = [round(float(x + y - z), 5) for x, y, z in zip(v[9:], p, p0_)]
        idle.append(q)
    g.update(nodes=N, idle=idle, weapons=[{"node": ix["recoil"], "mounting": "top"}, {"node": ix["r_recoil"], "mounting": "right"}, {"node": ix["l_recoil"], "mounting": "left"}], faceplate=ix["fplat"]); g["eye"] = [v * EYES for v in g["eye"]]
    return m


def save(m, f): os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))


def flat(f): r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:])


if __name__ == "__main__":
    if "ao" in sys.argv: save(machine(), D + "log/ao.json"); sys.exit()
    if "leer" in sys.argv: f = Z + f"bild-hand-hummel-leer/{SHOW}.json"; save(machine(weapons=False), f); flat(f); sys.exit()
    if "kippen" in sys.argv: f = Z + f"bild-hand-hummel-kipp/{SHOW}.json"; save(machine(tilt=float(sys.argv[2])), f); flat(f); sys.exit()
    f = Z + ID + ".json"; save(machine(), f); flat(f); m = rd(f); c = {}
    for n in m["rig"]["nodes"]: c[n["name"]] = c.get(n["name"], 0) + sum(len(p["indices"]) // 3 for p in n["parts"])
    P = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in m["parts"]]); print("triangles", sum(c.values()), {k: v for k, v in c.items() if v}, "box", P.min(0).round(2), P.max(0).round(2)); os.makedirs(Z + "bild-hand-hummel", exist_ok=True); open(Z + f"bild-hand-hummel/{SHOW}.json", "w", encoding="utf8").write(open(f, encoding="utf8").read())
