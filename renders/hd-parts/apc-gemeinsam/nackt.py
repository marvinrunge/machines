"""Temporary built models of the three APCs: only the bare hull; tracks, eye box, engines, fans, sprites and the emblem plate are gone."""
import json
C = "C:/Projekte/machines/classic/"
for i in ("APC_2", "APC_4", "APC_5"):
    m = json.load(open(C + f"remake/models/red/{i}.json")); m["sprites"] = []; m["spinners"] = []
    for n in m["rig"]["nodes"]:
        n["sprites"] = []; n["spinners"] = []
        if n["name"] != ("hip" if i == "APC_2" else "body"): n["parts"] = []
        n["parts"] = [p for p in n["parts"] if "logo1" not in str(p.get("texture"))]
    json.dump(m, open(C + f"built/models/red/{i}.json", "x"))
