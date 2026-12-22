"""Commander 5 trial: the glowing core of the pulse cannons fills its cage, the hull's lamps shine stronger.   c5_kern.py <model.json>"""
import json, sys, numpy as np
m = json.load(open(sys.argv[1]))
for n in m["rig"]["nodes"]:
    for p in n["parts"]:
        a = (p.get("maps") or {}).get("albedo", "")
        if "pulse-core" in a:
            v = np.array(p["positions"]).reshape(-1, 3); c = (v.min(0) + v.max(0)) / 2; f = np.array([1.03, 1.20, 1.24]); q = np.array(p["normals"]).reshape(-1, 3) / f; q /= np.linalg.norm(q, axis=1, keepdims=True); p["positions"] = [round(float(x), 5) for x in ((v - c) * f + c).ravel()]; p["normals"] = [round(float(x), 4) for x in q.ravel()]; print("core", v.min(0).round(2), v.max(0).round(2), "->", ((v - c) * f + c).min(0).round(2), ((v - c) * f + c).max(0).round(2))
        elif "commander-hand" in a and p.get("emissionEnergy"): p["emissionEnergy"] = 2.0
json.dump(m, open(sys.argv[1], "w"), separators=(",", ":"))
