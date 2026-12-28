"""Puts the four heavy Grunts together: Wired's own models give rig, pivots, marks; pieces from this folder; belts, eye box and heavy bolters are the hand-built Grunt 3's, 1.15 and 1.3 as big.
  setzen.py [ao]     -> probe-hand/AGGRESSOR_{4,5}_GRUNT_LR_HEAVY_BOLTER1_X2[_VORSTUFE].json, or log/ao-<name>.json for weit_ao.py"""
import copy, json, os, subprocess, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-sarge/"; Z = H + "probe-hand/"; F = np.array([1, -1, 1.]); N4 = "AGGRESSOR_%d_GRUNT_LR_HEAVY_BOLTER1_X2"
rd = lambda f: json.load(open(f, encoding="utf8")); TEX = {k: v["textur"] for k, v in rd(D + "einheit.json")["teile"].items()}
p0 = next(p for n in rd(C + "remake/models/red/AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2.json")["rig"]["nodes"] for p in n["parts"] if p.get("normals")); t = np.array(p0["positions"], float).reshape(-1, 3, 3)
WANT = np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * np.array(p0["normals"], float).reshape(-1, 3, 3).mean(1)).sum(1).mean())
if not os.path.exists(D + "grunt3.json"):      # belts and eye box of the finished Grunt 3, kept here
    m = rd(Z + N4 % 3 + ".json"); m["rig"]["nodes"] = [n for n in m["rig"]["nodes"] if n["name"] in ("fplat", "l_trx", "r_trx")]; json.dump({"rig": m["rig"]}, open(D + "grunt3.json", "w"))
G3 = rd(D + "grunt3.json")["rig"]; RPM = G3["tracks"]["repeatsPerMeter"]; G3 = {n["name"]: n for n in G3["nodes"]}


def part(f, tex, flip=False, glow=0, scale=1.):
    z = np.load(H + f + ".npz"); P, N = z["p"] * scale, z["n"]
    if flip: P, N = P * F, N * F
    P, N, U = P.reshape(-1, 3, 3), N.reshape(-1, 3, 3).copy(), z["uv"].reshape(-1, 3, 2).copy(); turn = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * N.mean(1)).sum(1)) != WANT
    for a in (P, N, U): a[turn] = a[turn][:, [0, 2, 1]]
    d = f"meshy/textures/{tex}/"; maps = {**{k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}, **({k: d + k + ".png" for k in ("lack", "maske", "fest")} if os.path.exists(C + d + "lack.png") else {})}
    o = {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()], "normals": [round(float(v), 4) for v in N.ravel()], "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": maps}
    if glow and os.path.exists(C + d + "emission.png"): maps["emission"] = d + "emission.png"; o["emissionEnergy"] = glow
    return o


def own(piece, group, **kw): return part(f"hand-sarge/{piece}/bau/{group}", TEX[piece], **{"glow": 2, **kw})


def scaled(parts, k):
    parts = copy.deepcopy(parts)
    for p in parts: p["positions"] = [round(v * k, 5) for v in p["positions"]]
    return parts


def machine(lv, body, hip, cover, guns=True, cover2=None):
    if not guns: body = [s for s in body if "flick" not in s]      # patches on one side would shade the mirrored other side as well
    """body, hip: lists of piece/group; cover: the group of kette over the tracks, or None"""
    k = {4: 1.15, 5: 1.3}[lv]; m = rd(C + f"wired/models/red/{N4 % lv}.json"); g = lambda l: [own(*s.split("/")) for s in l]; w = lambda f, left: [part("hbolter/bau/" + f, "grunt-heavy-bolter-hand", flip=left, scale=k)] if guns else []
    for n in m["rig"]["nodes"]:
        q = n["name"]; n["spinners"] = []; left = q[0] == "l"
        if q == "hip": n["parts"] = g(hip)
        elif q == "body": n["parts"] = g(body)
        elif q in ("l_trs", "r_trs"): c = (cover2 or cover) if left else cover; n["parts"] = [own("kette", x, flip=left, scale=k) for x in ("skirt", *([c] if c else []))]
        elif q in ("l_trx", "r_trx", "fplat"): n["parts"] = scaled(G3[q]["parts"], k)
        elif q in ("l_gun", "r_gun"): n["parts"] = w("gun", left)
        elif q in ("l_shoulder", "r_shoulder"): n["parts"] = w("schulter", left) + ([own("kette", "kasten", flip=left, scale=k)] if lv == 4 else [])      # the Sarge's drums have an armoured box below
        elif q == "recoil": n["parts"] = w("recoil", m["rig"]["nodes"][n["parent"]]["name"][0] == "l")
    m["spinners"] = []; m["rig"]["tracks"]["repeatsPerMeter"] = round(RPM / k, 6); return m


ALL = {"AGGRESSOR_4": (4, ["sarge/body", "sarge/flick"], ["sarge/hip", "sarge/schild"], "deckelc"), "AGGRESSOR_4_V": (4, ["frueh/body"], ["sarge/hip"], "deckela"),
       "AGGRESSOR_5": (5, ["eisen/body", "eisen/flick"], ["eisen/hip", "eisen/schild"], None), "AGGRESSOR_5_V": (5, ["eisenv/body"], ["eisen/hip", "eisenv/schild"], None)}
have = lambda a: all(os.path.exists(D + s.replace("/", "/bau/") + ".npz") for s in a[1] + a[2]); save = lambda m, f: json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))
if __name__ == "__main__":
    for n, a in ALL.items():
        if not have(a): print(n, "not built yet"); continue
        if "ao" in sys.argv: save(machine(*a, guns=False, cover2="deckela" if n == "AGGRESSOR_4" else None), D + f"log/ao-{n}.json"); continue
        f = Z + N4 % a[0] + ("_VORSTUFE" if n.endswith("V") else "") + ".json"; save(machine(*a), f); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:])
        m = rd(f); c = {}
        for q in m["rig"]["nodes"]: c[q["name"]] = c.get(q["name"], 0) + sum(len(p["indices"]) // 3 for p in q["parts"])
        P = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in m["parts"]]); print(n, "triangles", sum(c.values()), {k: v for k, v in c.items() if v}, "box", P.min(0).round(2), P.max(0).round(2))
