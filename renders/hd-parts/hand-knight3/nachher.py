"""After every "setzen": the two antennae that turn to the camera, which einbau.py drops, and the plasma's strength. Plain Python."""
import json
R = "C:/Projekte/machines/"; Z = R + "renders/hd-parts/probe-hand/"; E = json.load(open(R + "renders/hd-parts/hand-knight3/einheit.json")); part = lambda m: next(n for n in m["rig"]["nodes"] if n["name"] == "fplat")
for ID in E["modelle"]:
    m = json.load(open(Z + ID + ".json")); old = json.load(open(R + "classic/built/models/red/" + ID + ".json")); m["spinners"] = old["spinners"]; part(m)["spinners"] = part(old)["spinners"]; N = m["rig"]["nodes"]
    for n in N:
        for p in n["parts"]:
            if "plasma-cannon1-hand" in (p.get("maps") or {}).get("albedo", ""): p["emissionEnergy"] = 2.6
    json.dump(m, open(Z + ID + ".json", "w"), separators=(",", ":")); print(ID, {n["name"]: sum(len(p["indices"]) // 3 for p in n["parts"]) for n in N if n["parts"]}, "spinners", len(m["spinners"]), sum(len(n.get("spinners") or []) for n in N))
