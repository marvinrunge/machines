"""The Commander 4 with launcher (left) and big supercharge (right), red: everything but the right hand from the
finished one with two launchers, the supercharge from the Commander 5 (same node, same original box)."""
import json
C = "C:/Projekte/machines/classic/"; ID = "ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_SUPERCHARGE_SUPER"
load = lambda p: json.load(open(C + p + ".json"))
m = load("remake/models/red/" + ID)
two = load("built/models/red/ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2")
five = load("built/models/red/ADMINISTRATOR_5_COMMANDER_L_PULSE_CANNON_R_SUPERCHARGE_SUPER")
N, T = m["rig"]["nodes"], two["rig"]["nodes"]
for n in N:
    if n["name"] == "r_gun":
        n["parts"] = next(k for k in five["rig"]["nodes"] if k["name"] == "r_gun")["parts"]
        continue
    s = [k for k in T if k["name"] == n["name"]][-1]
    assert s["transform"] == n["transform"], n["name"]
    n["parts"], n["spinners"] = s["parts"], []
# the flaps' nodes, for pod_flaps.py to replace (it reads the old depth and look off them)
m["rig"]["flaps"] = []
for i in two["rig"]["flaps"]:
    assert N[T[i]["parent"]]["name"] == T[T[i]["parent"]]["name"]
    m["rig"]["flaps"].append(len(N)); N.append(T[i])
m["spinners"] = []
P = two["meshy"]["pieces"]
m["meshy"] = {"pieces": {**{k: dict(v, carried_from=two["id"]) for k, v in P.items() if k != "r_gun"},
                         "l_gun": dict(P["r_gun"], carried_from=two["id"], **{"shared with": []}),
                         "r_gun": dict(five["meshy"]["pieces"]["r_gun"], carried_from=five["id"])}}
if "upgrade" in two: m["upgrade"] = two["upgrade"]
json.dump(m, open(C + "built/models/red/" + ID + ".json", "w"), separators=(",", ":"))
