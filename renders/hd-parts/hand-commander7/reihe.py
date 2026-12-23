"""log/reihe.json: the Commander 7 beside the Marshal and the Commander 5, in true relative size"""
import copy, json
H = "C:/Projekte/machines/renders/hd-parts/"; Z = H + "probe-hand/"; rd = lambda f: json.load(open(Z + f + ".json", encoding="utf8")); m = rd("ADMINISTRATOR_7_COMMANDER"); N = m["rig"]["nodes"]
for f, y in (("ADMINISTRATOR_6_COMMANDER_LR_PULSE_CANNON_X2", 13.2), ("ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2", 23.2)):
    o = len(N)
    for n in rd(f)["rig"]["nodes"]:
        n = copy.deepcopy(n); n["name"] = "x" + n["name"]
        if n["parent"] < 0: n["parent"] = 0; n["transform"][10] += y
        else: n["parent"] += o
        N.append(n)
m["rig"]["animations"] = {}; m["rig"].pop("idle", None); json.dump(m, open(H + "hand-commander7/log/reihe.json", "w"))
