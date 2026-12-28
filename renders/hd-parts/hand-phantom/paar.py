"""The hand-built Phantom with the hand-built Spy Locator 5 beside it, in true size -> probe-hand/bild-hand-phantom-paar/SPY_LOCATOR_6.json (pictures: s.sh paar Hd <az_el>)"""
import copy, json, os
Z = "C:/Projekte/machines/renders/hd-parts/probe-hand/"; rd = lambda n: json.load(open(Z + n + ".json", encoding="utf8")); a, b = rd("SPY_LOCATOR_6"), rd("SPY_LOCATOR_5"); n = len(a["rig"]["nodes"])
for q in copy.deepcopy(b["rig"]["nodes"]):
    if q["parent"] < 0: q["transform"][10] += -5.2; q["transform"][9] += 1.0
    else: q["parent"] += n
    a["rig"]["nodes"].append(q)
d = Z + "bild-hand-phantom-paar/"; os.makedirs(d, exist_ok=True); json.dump(a, open(d + "SPY_LOCATOR_6.json", "w", encoding="utf8"))
