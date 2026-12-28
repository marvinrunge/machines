"""The Boss 2 for its drawing sheet: the original with the Boss 1's finished engines and fans in place of its four drums, the arms kept."""
import json, numpy as np
C = "C:/Projekte/machines/classic/"; ID = "ADMINISTRATOR_2_BOSS_T_BEE_BOMB"
m = json.load(open(C + f"remake/models/red/{ID}.json")); b = json.load(open(C + "built/models/red/ADMINISTRATOR_1_BOSS_T_WASP_LIGHT_STING.json"))
N = {n["name"]: n for n in m["rig"]["nodes"]}; E = {n["name"]: n for n in b["rig"]["nodes"]}
def put(p, R, s, o):
    q = json.loads(json.dumps(p)); P = np.array(p["positions"]).reshape(-1, 3) * s @ R.T + o; K = np.array(p["normals"]).reshape(-1, 3) @ R.T
    q["positions"] = P.round(5).ravel().tolist(); q["normals"] = K.round(4).ravel().tolist(); return q
for side, y in (("r", 1), ("l", -1)):
    I = np.eye(3); F = np.array(N[side + "_fan"]["transform"][:9]).reshape(3, 3).T
    for node, fan, R, s, lo in ((side + "_turbine", side + "_turb", I, 1.4, 1.98), (side + "_wing", side + "_fan", F, .88, .98)):
        n = N[node]; at = np.array(N[fan]["transform"][9:12]); keep = []
        for p in n["parts"]:
            t = np.array(p["positions"]).reshape(-1, 3, 3); g = (t[:, :, 1] * y).min(1) < -lo - .1  # the arm reaches inward past the drum
            if not g.any(): continue
            q = json.loads(json.dumps(p)); k = np.repeat(g, 3)
            for a, w in (("positions", 3), ("normals", 3), ("uvs", 2)):
                if p.get(a): q[a] = np.array(p[a]).reshape(-1, w)[k].ravel().tolist()
            q["indices"] = list(range(int(k.sum()))); keep.append(q)
        top = np.array([0, -.13 * y, 1.5]) * s  # the shaft's mouth comes to the old fan
        n["parts"] = keep + [put(p, R, s, at - R @ top) for p in E[side + "_wing"]["parts"]]
        N[fan]["parts"] = [put(p, I, s, np.array([0, 0, -.1])) for p in E[side + "_fan"]["parts"]]; print(node, "arm triangles", sum(len(q["indices"]) // 3 for q in keep))
json.dump(m, open(C + f"built/models/red/{ID}.json", "w"), separators=(",", ":"))
