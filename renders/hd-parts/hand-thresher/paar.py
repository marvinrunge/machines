"""The Thresher with a Reaper 3 beside it at true relative size, as one model for the Studio -> probe-hand/bild-hand-thresher-paar/"""
import json, os
H = "C:/Projekte/machines/renders/hd-parts/"; A = "AGGRESSOR_4_ASSASSIN_LR_PLASMA_RIFLE_X2"; L = lambda i: json.load(open(H + "probe-hand/" + i + ".json", encoding="utf8")); a, b = L(A), L("AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2"); n = len(a["rig"]["nodes"])
for q in b["rig"]["nodes"]:
    if q["parent"] < 0: q["transform"][10] += 6.6; q["transform"][9] += 0
    else: q["parent"] += n
    a["rig"]["nodes"].append(q)
a["rig"]["animations"] = {}; d = H + "probe-hand/bild-hand-thresher-pose/paar/"; os.makedirs(d, exist_ok=True); json.dump(a, open(d + A + ".json", "w")); print(n, len(a["rig"]["nodes"]))
