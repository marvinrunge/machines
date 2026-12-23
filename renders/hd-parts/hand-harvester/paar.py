"""One of the two with its smaller sister beside it at true relative size, as one model for the Studio: paar.py <h|w> -> probe-hand/bild-hand-harvester-paar-<h|w>/   (h beside the Thresher, w beside the Reaper 3)"""
import json, os, sys, shutil
H = "C:/Projekte/machines/renders/hd-parts/"; w = sys.argv[1]; I = lambda n: f"AGGRESSOR_{n}_ASSASSIN_LR_PLASMA_RIFLE_X2"; n, o, dy = {"h": (5, 4, 7.6), "w": (6, 3, 8.2)}[w]; L = lambda i: json.load(open(H + "probe-hand/" + i + ".json", encoding="utf8")); a, b = L(I(n)), L(I(o)); c = len(a["rig"]["nodes"])
for q in b["rig"]["nodes"]:
    if q["parent"] < 0: q["transform"][10] += dy
    else: q["parent"] += c
    a["rig"]["nodes"].append(q)
a["rig"]["animations"] = {}; d = H + f"probe-hand/bild-hand-harvester-paar-{w}/"; os.makedirs(d, exist_ok=True); json.dump(a, open(d + I(n) + ".json", "w")); shutil.copy(H + "probe-hand/" + I(3) + ".json", d)
