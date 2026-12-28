"""The Manta with a Reaper 3 beside it at true relative size, as one model for the Studio -> log/paar.json"""
import json
H = "C:/Projekte/machines/renders/hd-parts/"; L = lambda i: json.load(open(H + "probe-hand/" + i + ".json", encoding="utf8")); a, b = L("AGGRESSOR_7_MANTA"), L("AGGRESSOR_3_ASSASSIN_LR_PLASMA_RIFLE_X2"); n = len(a["rig"]["nodes"])
for q in b["rig"]["nodes"]:
    if q["parent"] < 0: q["transform"][10] += 9.0
    else: q["parent"] += n
    a["rig"]["nodes"].append(q)
a["rig"]["animations"] = {}; json.dump(a, open(H + "hand-manta/log/paar.json", "w")); print(n, len(a["rig"]["nodes"]))
