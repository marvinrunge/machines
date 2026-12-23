"""python nackt.py <loadout> <hull|gun|wheel>: a temporary HD model with only that piece, for a Studio render."""
import json, sys, os
C = "C:/Projekte/machines/classic/"; L, what = sys.argv[1:]; ID = "AGGRESSOR_3_BALLISTA_T_" + L; O = C + f"built/models/red/{ID}.json"
m = json.load(open(C + f"remake/models/red/{ID}.json"))
keep = {"hull": ("hip",), "gun": ("gun", "mult1.cdf"), "wheel": ("l_w1",)}[what]
for n in m["rig"]["nodes"]:
    if n["name"] in keep: continue
    n["parts"] = []; n["spinners"] = []; n["sprites"] = []
m["sprites"] = []; m["spinners"] = []
if what == "gun": [n.update(sprites=[]) for n in m["rig"]["nodes"]]
json.dump(m, open(O, "w"), separators=(",", ":"))
