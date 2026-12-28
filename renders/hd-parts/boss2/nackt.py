"""The template without engines, fans, bomb holder and eye box; each keeps two empty triangles at its box's corners, so that the camera stands as before."""
import json, numpy as np
W = "C:/Projekte/machines/renders/hd-parts/boss2/"; m = json.load(open(W + "vorlage.json"))
for n in m["rig"]["nodes"]:
    if n["name"] not in ("r_turbine", "l_turbine", "r_wing", "l_wing", "r_turb", "l_turb", "r_fan", "l_fan", "gun", "recoil", "fplat"): continue
    n["spinners"] = []; out = []
    for p in n["parts"]:
        P = np.array(p["positions"]).reshape(-1, 3); q = json.loads(json.dumps(p)); a, b = P.min(0), P.max(0)
        q["positions"] = [*a] * 3 + [*b] * 3; q["normals"] = [0, 0, 1] * 6; q["indices"] = list(range(6))
        if q.get("uvs"): q["uvs"] = [0.0] * 12
        out.append(q)
    n["parts"] = out
m["spinners"] = []
for k in ("sprites",):
    for o in [m, *m["rig"]["nodes"]]:
        if o.get(k): print(k, o.get("name"), len(o[k])); o[k] = []
json.dump(m, open("C:/Projekte/machines/classic/built/models/red/ADMINISTRATOR_2_BOSS_T_BEE_BOMB.json", "w"))
