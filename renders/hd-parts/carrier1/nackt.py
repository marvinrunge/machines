"""Bare models for the drawing templates, as temporary built models: python nackt.py <n> ; without eye box, wheels, tracks, skirts, emblems and sprites.
Each emptied node keeps two empty triangles at its box's corners, so that the camera stands as before. The greenish leg yellow of the Carrier 3 stays."""
import json, os, sys, numpy as np
C = "C:/Projekte/machines/classic/"; ID = "RESOURCE_CARRIER_" + sys.argv[1]; out = C + f"built/models/red/{ID}.json"
if os.path.exists(out): sys.exit("EXISTS")
m = json.load(open(C + f"remake/models/red/{ID}.json")); m["sprites"] = []; m["spinners"] = []
for n in m["rig"]["nodes"]:
    n["sprites"] = []; n["spinners"] = []
    if n["name"] == "hip": n["parts"] = [p for p in n["parts"] if "trn2l1" not in (p.get("texture") or "")]
    if n["name"] != "fplat" and n["name"][1:] not in ("_w1", "_w2", "_w3", "_trx", "_trs"): continue
    for p in n["parts"]:
        P = np.array(p["positions"]).reshape(-1, 3); a, b = P.min(0), P.max(0)
        p["positions"] = [*a] * 3 + [*b] * 3; p["normals"] = [0, 0, 1] * 6; p["indices"] = list(range(6))
        if p.get("uvs"): p["uvs"] = [0.0] * 12
json.dump(m, open(out, "w"))
