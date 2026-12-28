# After the pieces are fitted: the six legs alike (their nodes hold the same original parts), the HD eye box with the
# Overseer 3's own two eyes, no loose antenna sprites (the HD box has solid ones). Run from the project's root.
import copy, json
import numpy as np
ID = "ADMINISTRATOR_3_OVERSEER_LR_PULSE_RIFLE_X2"
path = f"classic/built/models/red/{ID}.json"
m = json.load(open(path)); nodes = m["rig"]["nodes"]
orig = json.load(open(f"classic/remake/models/red/{ID}.json"))["rig"]
at = {n["name"]: n for n in nodes}


def bolt(part, r, y0, y1, z):
    """A plain dark six-sided pin across the joint, on the pivot: the long step opens the knee and the ankle."""
    P = np.array(part["positions"]).reshape(-1, 3, 3); Nn = np.array(part["normals"]).reshape(-1, 3, 3)
    sign = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * Nn.mean(1)).sum())
    c = [(r * np.cos(t), z + r * np.sin(t)) for t in np.arange(6) * np.pi / 3]; tris = []
    q = lambda k, y: np.array([c[k % 6][0], y, c[k % 6][1]])
    for k in range(6):
        tris += [(q(k, y0), q(k + 1, y0), q(k + 1, y1)), (q(k, y0), q(k + 1, y1), q(k, y1))]
    for y in (y0, y1):
        tris += [(q(0, y), q(k, y), q(k + 1, y)) for k in range(1, 5)]
    mid = np.array([0, (y0 + y1) / 2, z])
    for t in tris:
        t = np.array(t); n = np.cross(t[1] - t[0], t[2] - t[0]); n /= np.linalg.norm(n)
        if n @ (t.mean(0) - mid) < 0:
            n = -n; t = t[::-1]
        if sign < 0:
            t = t[::-1]
        first = len(part["positions"]) // 3
        part["positions"] += [round(float(v), 5) for v in t.reshape(-1)]; part["normals"] += [round(float(v), 5) for v in n] * 3
        part["uvs"] += [.228, .725, .23, .725, .228, .727]; part["indices"] += [first, first + 1, first + 2]


bolt(at["l3_shin"]["parts"][0], .12, -.32, .28, -.19)
bolt(at["l3_toe"]["parts"][0], .08, -.15, .07, -.15)
for seg in ("thigh", "shin", "toe"):
    for leg in ("r1", "r2", "r3", "l1", "l2"):
        at[f"{leg}_{seg}"]["parts"] = copy.deepcopy(at[f"l3_{seg}"]["parts"])
# The shoulders end inside the rifles, not in front of them: beyond 1.1 m the flank is drawn in, the antennas stay.
for p in at["body"]["parts"]:
    P = np.array(p["positions"]).reshape(-1, 3); far = np.clip(np.abs(P[:, 1]) - 1.1, 0, None)
    P[:, 1] -= np.sign(P[:, 1]) * far * .6 * np.clip((1.45 - P[:, 2]) / .3, 0, 1)
    p["positions"] = [round(float(v), 5) for v in P.reshape(-1)]
face = orig["faceplate"]
lit = lambda p: sum(p.get("emissive", [0])[:3]) > 0 and sum(p.get("diffuse", [1])[:3]) == 0
own = [p for p in orig["nodes"][face]["parts"] if lit(p)]
have = [p for p in nodes[face]["parts"] if lit(p)]
print("eyes: own", len(own), "carried", len(have))
if own and have:
    eyes = copy.deepcopy(own[0]); P = np.array(eyes["positions"]).reshape(-1, 3); Q = np.array(have[0]["positions"]).reshape(-1, 3)
    print("  own box", P.min(0).round(3), P.max(0).round(3), "carried", Q.min(0).round(3), Q.max(0).round(3))
    P[:, 0] += Q[:, 0].max() - P[:, 0].max(); eyes["positions"] = [round(float(v), 5) for v in P.reshape(-1)]
    nodes[face]["parts"] = [eyes] + [p for p in nodes[face]["parts"] if not lit(p)]
nodes[face]["spinners"] = []; m["spinners"] = []
json.dump(m, open(path, "w"))
total = 0
for n in nodes:
    t = sum(len(p["positions"]) // 9 for p in n["parts"]); total += t if n["parts"] and n["parent"] != -1 else 0
print("triangles", total)
