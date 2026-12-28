"""Puts the boxes and the bolter cores of kaesten/ on finished trial models of other families, as the very last step: run it again after any setzen of theirs. What it put on before comes off first.
  anbau.py [out folder] [short name...]     short names: harvester thresher gorilla grunt3 knight3"""
import json, os, subprocess, sys
import numpy as np
from setzen import part, rd, Z, R, D
TEX = "wired-kasten-hand"; O = sys.argv[1] if len(sys.argv) > 1 else Z; ONLY = sys.argv[2:]; RAISE = .18
M = {"harvester": ("AGGRESSOR_5_ASSASSIN_LR_PLASMA_RIFLE_X2", [("body", "harvester", None, (-.15, y, .30)) for y in (-2.55, 2.50)] + [("body", "sockel", None, (0, -.03, 3.67))]),
     "thresher": ("AGGRESSOR_4_ASSASSIN_LR_PLASMA_RIFLE_X2", [("body", "thresher", None, (-.10, y, -.03)) for y in (-1.97, 1.92)]),
     "gorilla": ("AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7", [("head", "gorilla", g, (0, 0, .04 - RAISE)) for g in ("l_gun", "r_gun")]),
     "grunt3": ("AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2", [(g, "kern1", None, 0) for g in ("l_gun", "r_gun")]),
     "knight3": ("AGGRESSOR_3_KNIGHT_LR_HEAVY_BOLTER2_X2", [(g, "kern2", None, 0) for g in ("l_gun", "r_gun")])}
for k, (f, L) in M.items():
    if ONLY and k not in ONLY: continue
    m = rd(Z + f + ".json"); N = m["rig"]["nodes"]; at = lambda n: next(q for q in N if q["name"] == n); size = lambda: sum(len(p["indices"]) // 3 for q in N for p in q["parts"])
    for q in N: q["parts"] = [p for p in q["parts"] if TEX not in ((p.get("maps") or {}).get("albedo") or "")]
    was = size()
    if k == "gorilla":
        for g in ("l_gun", "r_gun"): n = at(g); z = n.setdefault("raisedFrom", n["transform"][11]); n["transform"][11] = round(z + RAISE, 4)
    for node, piece, mount, off in L:
        p = part(f"hand-sarge/kaesten/bau/{piece}", TEX); P, V = np.array(p["positions"]).reshape(-1, 3), np.array(p["normals"]).reshape(-1, 3)
        if off: P = P + off
        if mount: t = np.array(at(mount)["transform"], float); A = t[:9].reshape(3, 3); P, V = P @ A + t[9:], V @ A
        p["positions"] = [round(float(v), 5) for v in P.ravel()]; p["normals"] = [round(float(v), 4) for v in V.ravel()]; at(node)["parts"].append(p)
    o = os.path.join(O, f + ".json"); json.dump(m, open(o + ".neu", "w", encoding="utf8"), separators=(",", ":")); os.replace(o + ".neu", o)      # a new file: some of them are hard links
    r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", o], capture_output=True, text=True); print(k, "triangles", was, "->", size(), "TOO MANY" if size() > 8000 else "", r.stderr[-300:] if r.returncode else "")
