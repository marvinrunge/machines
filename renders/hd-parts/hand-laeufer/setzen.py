"""Puts the hand-built walker together: the Gorilla's rig and cycles with narrower joints (gelenke.py), the pieces from this folder, a finished HD eye box under the crest.
  setzen.py            -> probe-hand/AGGRESSOR_5_NINJA_PROTO.json, and the same under the Gorilla's file name -> hand-laeufer/studio/ (the Studio only shows known ids)
  setzen.py ao         -> log/ao.json for weit_ao.py"""
import copy, json, os, subprocess, sys
import numpy as np
from gelenke import HOCH, SRC, VORN, narrow, spreizen, world
from schlag import eigen
from formen import DREIECKE, RUMPF, rahmen
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-laeufer/"; Z = H + "probe-hand/"; F = np.array([1, -1, 1.]); GORILLA = "AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7"; ID = "AGGRESSOR_5_NINJA_PROTO"
rd = lambda f: json.load(open(f, encoding="utf8")); STUMM = ("walker-proto-limbs-hand",)      # nothing glows on the limbs
BODY, LIMB = "walker-proto-body-hand", "walker-proto-limbs-hand"
p0 = next(p for n in rd(C + "remake/models/red/AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2.json")["rig"]["nodes"] for p in n["parts"] if p.get("normals")); t = np.array(p0["positions"], float).reshape(-1, 3, 3)
WANT = np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * np.array(p0["normals"], float).reshape(-1, 3, 3).mean(1)).sum(1).mean())
KASTEN = 1.1      # the Knight 4's box is .40 of its body's width; so it is here
AUGE = np.array([1.79 + VORN, 0, 2.64 - HOCH])      # where the eye box sits, in the torso's space: its back edge in the hull
KOPF = (np.array([VORN, 0, -HOCH]), *np.eye(3))      # the torso is modelled from the Gorilla's waist joint, which stands higher here


def part(f, tex, flip=False, glow=0, frame=None):
    z = np.load(D + f + ".npz"); P, N = z["p"], z["n"]
    if frame is not None: o, u, v, n = frame; M = np.stack([u, v, n]) * np.array([[np.sign(np.dot(np.cross(u, v), n))], [1], [1]]); P, N = P @ M + o, N @ M
    if flip: P, N = P * F, N * F
    P, N, U = P.reshape(-1, 3, 3), N.reshape(-1, 3, 3).copy(), z["uv"].reshape(-1, 3, 2).copy(); P = P.copy(); turn = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * N.mean(1)).sum(1)) != WANT
    for a in (P, N, U): a[turn] = a[turn][:, [0, 2, 1]]
    d = f"meshy/textures/{tex}/"; maps = {**{k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}, **({k: d + k + ".png" for k in ("lack", "maske", "fest")} if os.path.exists(C + d + "lack.png") else {})}
    o = {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()], "normals": [round(float(v), 4) for v in N.ravel()], "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": maps}
    if glow and tex not in STUMM and os.path.exists(C + d + "emission.png"): maps["emission"] = d + "emission.png"; o["emissionEnergy"] = glow
    return o


KNIGHT = C + "built/models/red/AGGRESSOR_4_KNIGHT_LR_MULTI_LAUNCHER3_X2.json"


def eyes():
    """the Knight 4's own eye box as it stands, with the two antennae on it and their clamps (those are cut out of its upper body's meshes): only scaled evenly by KASTEN and placed; returns the faceplate's node, the antennae in the torso's space, the eye"""
    R_ = rd(KNIGHT)["rig"]; f = R_["nodes"][R_["faceplate"]]; h = R_["nodes"][f["parent"]]; o = np.array(f["transform"][9:12]); r = lambda a, n=5: [round(float(v), n) for v in np.asarray(a).ravel()]; f = copy.deepcopy(f); P = []
    for p in f["parts"]: p["positions"] = r(np.array(p["positions"]) * KASTEN)
    for s in f["sprites"]: s["centre"] = r(np.array(s["centre"]) * KASTEN); s["width"] *= KASTEN; s["height"] *= KASTEN
    for i, p in enumerate(h["parts"][:2]):
        I = np.array(p["indices"]).reshape(-1, 3); x = np.array(p["positions"], float).reshape(-1, 3); t = x[I]; lo, hi = t.min(1), t.max(1); ok = (lo[:, 0] > 1.2) if i else (lo[:, 0] > 1.45) & (hi[:, 0] < 1.71) & (lo[:, 2] > 1.15) & (hi[:, 2] < 1.37) & (np.abs(t[..., 1]).min(1) > .23) & (np.abs(t[..., 1]).max(1) < .57); j = I[ok].ravel()
        q = {k: copy.deepcopy(v) for k, v in p.items() if k not in ("positions", "normals", "uvs", "indices", "emissionEnergy")}; q["maps"].pop("emission", None); q["positions"] = r((x[j] - o) * KASTEN + AUGE); q["normals"] = r(np.array(p["normals"]).reshape(-1, 3)[j], 4); q["uvs"] = r(np.array(p["uvs"]).reshape(-1, 2)[j], 6); q["indices"] = list(range(len(j))); P.append(q)
    return f, P, r(np.array(R_["eye"]) * KASTEN)


WERFER, SITZ = 1.38, np.array([-.10, -.14, 1.31])      # the Commander 4's Multi Launcher 5: its scale here, its middle from the node


def launcher():
    """the Commander 4's own Multi Launcher 5 as it stands (left and right are the same mesh), only scaled evenly and set on the bracket"""
    P = copy.deepcopy([n for n in rd(C + "built/models/red/ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2.json")["rig"]["nodes"] if n["name"] == "mult5.cdf"][-1]["parts"])
    for p in P: p["positions"] = [round(float(v), 5) for v in (np.array(p["positions"]).reshape(-1, 3) * WERFER + SITZ).ravel()]
    return P


WAS = {}


def machine(ao=False):
    m = rd(SRC); places = narrow(m["rig"]); spreizen(m["rig"]); eigen(m["rig"]); m["id"] = ID; N = m["rig"]["nodes"]; G = 1.6; seen = 0; have = lambda f: os.path.exists(D + f + ".npz")
    for n in N:
        q = n["name"]; b = q[2:] if q[:2] in ("l_", "r_") else ""; l = []; n["spinners"] = []; flip = q[0] == "l"
        if q == "head": l = [("rumpf/bau/trunk", BODY, False, G, KOPF), ("rumpf/bau/stuetze", BODY, False, 0, KOPF), ("glieder/bau/dreieck", LIMB, False, 0, (DREIECKE["head"][0] + KOPF[0], *DREIECKE["head"][1:]))]
        elif q == "hip_old": l = [("glieder/bau/pelvis", LIMB, False, 0)]
        elif b in ("thigh", "shin", "toe"): l = [("glieder/bau/" + b, LIMB, flip, G)] + ([("glieder/bau/dreieck", LIMB, False, 0, DREIECKE["r_thigh"])] if q == "r_thigh" else [])
        elif b in ("arm01", "arm02", "hand"): l = [("glieder/bau/" + {"arm01": "oberarm", "arm02": "unterarm", "hand": "hand"}[b], LIMB, flip, G)]
        elif q == "mult7.cdf":
            seen += 1
            if N[n["parent"]]["name"] == "l_gun": n["parts"] = launcher(); continue
        elif q == "fplat": k_, ANT, EYE = eyes(); n["parts"], n["sprites"], n["spinners"] = k_["parts"], k_["sprites"], []; n["transform"][9:12] = [round(float(a), 5) for a in AUGE]; continue
        n["parts"] = [part(f, t, fl, g, *fr) for f, t, fl, g, *fr in l if have(f)]; WAS[id(n)] = [q_ for q_ in l if have(q_[0])]
    if ao:      # the launcher stands aside, the loose pieces are left out: their shade would fall on both halves of a mirrored piece
        for n in N:
            if n["name"] == "l_gun": n["transform"][11] += 40; n["parts"] = [part("rumpf/bau/stuetze", BODY)]
            else: n["parts"] = [p for p, (f, *_) in zip(n["parts"], WAS.get(id(n), [])) if not f.endswith(("stuetze", "dreieck"))]
    if not ao: next(n for n in N if n["name"] == "head")["parts"] += ANT
    m["spinners"] = []; R_ = m["rig"]; R_["eye"] = EYE; R_["weapons"] = [w for w in R_["weapons"] if N[N[w["node"]]["parent"]]["name"] == "l_gun"]; return m, places


def save(m, f): os.makedirs(os.path.dirname(f), exist_ok=True); json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))


def flat(f): r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:])


if __name__ == "__main__":
    if "ao" in sys.argv: save(machine(True)[0], D + "log/ao.json"); sys.exit()
    m, places = machine(); f = Z + ID + ".json"; save(m, f); flat(f); m = rd(f); m["id"] = GORILLA; save(m, D + "studio/" + GORILLA + ".json"); c = {}
    for n in m["rig"]["nodes"]: c[n["name"]] = c.get(n["name"], 0) + sum(len(p["indices"]) // 3 for p in n["parts"])
    print("triangles", sum(c.values()), "TOO MANY" if sum(c.values()) > 8000 else "", {k: v for k, v in c.items() if v and k[:2] != "l_"})
