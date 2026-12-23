"""Probe: the Knight 5's finished hover engines (HD) at twice their size on the Carrier 4. Writes the temporary built model; the hull stays the original."""
import json, numpy as np
C = "C:/Projekte/machines/classic/"
m = json.load(open(C + "remake/models/red/RESOURCE_CARRIER_4.json")); k = json.load(open(C + "built/models/red/AGGRESSOR_5_KNIGHT_LRT_PLASMA_CANNON2_X3.json"))
E = {n["name"]: n for n in k["rig"]["nodes"]}
for n in m["rig"]["nodes"]:
    if n["name"] in ("r_hv", "l_hv"):
        n["parts"] = json.loads(json.dumps(E[n["name"]]["parts"])); n["spinners"] = []; n["sprites"] = []
        for p in n["parts"]: p["positions"] = (np.array(p["positions"]) * 2).round(4).tolist()
N = k["rig"]["nodes"]; M = m["rig"]["nodes"]; at = {n["name"]: i for i, n in enumerate(M)}
for n in N:  # the striped flaps are nodes of their own under each engine
    if n["name"].startswith("flap_"):
        q = json.loads(json.dumps(n)); q["parent"] = at[N[n["parent"]]["name"]]; q["transform"][9:12] = [2 * v for v in q["transform"][9:12]]
        for p in q["parts"]: p["positions"] = (np.array(p["positions"]) * 2).round(4).tolist()
        M.append(q)
json.dump(m, open(C + "built/models/red/RESOURCE_CARRIER_4.json", "w"))
