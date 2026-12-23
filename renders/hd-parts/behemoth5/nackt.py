"""Behemoth 5's hull alone (hull and rails of the hip node): eye box, arms, claws, tracks and skirts emptied.
Emptied nodes keep two empty triangles near the hull's middle; the two rails and the hull stay as they are."""
import json
C = "C:/Projekte/machines/classic/"
m = json.load(open(C + "remake/models/red/CONSTRUCTOR_5_BEHEMOTH.json"))
for n in m["rig"]["nodes"]:
    n["spinners"] = []; n["sprites"] = []
    if n["name"] == "hip" or not n.get("parts"): continue
    p = dict(n["parts"][0]); p.update(positions=[0.0] * 9, normals=[0, 0, 1] * 3, indices=[0, 1, 2])
    if p.get("uvs"): p["uvs"] = [0.0] * 6
    n["parts"] = [p] if n["name"] != "com5.cdf" else n["parts"]
m["spinners"] = []; m["sprites"] = []
json.dump(m, open(C + "built/models/red/CONSTRUCTOR_5_BEHEMOTH.json", "w"))
