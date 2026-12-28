"""Puts the hand-built Harvester and Widow together: Wired's own models give rig, pivots, motion and marks, the pieces come from this folder, the eye box and the plasma rifle from the hand-built Reaper 3 in the
size tools/wired-models gives them. -> probe-hand/AGGRESSOR_{5,6}_ASSASSIN_LR_PLASMA_RIFLE_X2.json
  setzen.py [h|w]      with their triangles       setzen.py ao [h|w]    the machines for weit_ao.py -> log/ao-{h,w}.json (one shoulder, no guns)"""
import copy, json, os, re, subprocess, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; D = H + "hand-harvester/"; Z = H + "probe-hand/"
rd = lambda f: json.load(open(f, encoding="utf8")); F = np.array([1, -1, 1.])
src = open(H + "hand-thresher/setzen.py", encoding="utf8").read(); exec(src[src.index("p0 = next"):src.index("def machine")])      # part() and the winding as the Thresher's
NAME = {"h": "AGGRESSOR_5_ASSASSIN_LR_PLASMA_RIFLE_X2", "w": "AGGRESSOR_6_ASSASSIN_LR_PLASMA_RIFLE_X2"}; SIZE = {"h": 1.32, "w": 1.}; G = 1.6      # G: the light of the energy fields behind the ribs, in the shoulder slots, in the side windows
TEX = {"h": ("aggressor-5-assassin-hand", "aggressor-5-assassin-leg-hand"), "w": ("aggressor-6-assassin-hand", "aggressor-6-assassin-leg-hand")}


def machine(w, gun=True, arms=2):
    m = rd(C + f"wired/models/red/{NAME[w]}.json"); eyes = next(n for n in rd(H + "hand-thresher/augen.json")["rig"]["nodes"] if n["name"] == "fplat"); K = SIZE[w]; BODY, LEG = TEX[w]; ru, be = ("rumpf", "bein") if w == "h" else ("wrumpf", "wbein")
    r = lambda g: f"hand-harvester/{ru}/bau/{g}"; b = lambda g: f"hand-harvester/{be}/bau/{g}"
    for n in m["rig"]["nodes"]:
        q = n["name"]
        if q == "hip": n["parts"] = [part(r("becken"), BODY)]
        elif q == "body": n["parts"] = [part(r("rumpf"), BODY, glow=G)] + [part(r("arm"), BODY, glow=G), part(r("arm"), BODY, flip=True, glow=G)][:arms] + ([part("hand-harvester/wleib/bau/leib", "aggressor-6-assassin-abdomen-hand")] if w == "w" else [])
        elif re.fullmatch("[lr][12][ts]b?", q): n["parts"] = [part(b("thigh" if q[2] == "t" else "shin"), LEG, glow=G)]
        elif q == "fplat":
            n["parts"] = copy.deepcopy(eyes["parts"])
            for p in n["parts"]: p["positions"] = [round(v * K, 5) for v in p["positions"]]
        elif q == "recoil": n["parts"] = [part("hand-reaper/plasma/bau/gun", "plasma-rifle-hand", glow=1.6, scale=K)] if gun else []
        n["spinners"] = []
    m["spinners"] = []; return m


def save(m, f): json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))


for w in [a for a in sys.argv[1:] if a in "hw"] or ["h", "w"]:
    if "ao" in sys.argv: save(machine(w, False, 1), D + f"log/ao-{w}.json"); continue
    f = Z + NAME[w] + ".json"; save(machine(w), f); r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and print("FAILED", r.stderr[-400:])
    m = rd(f); c = {}
    for n in m["rig"]["nodes"]: c[n["name"]] = c.get(n["name"], 0) + sum(len(p["indices"]) // 3 for p in n["parts"])
    P = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in m["parts"]]); print(w, "triangles", sum(c.values()), {k: v for k, v in c.items() if v}, "box", P.min(0).round(2), P.max(0).round(2))
