"""Demonstration only: the heavy bolters with a closed core between foot and barrel, hidden in the shoulder drum at home -> log/probe-b (links and two changed copies)"""
import json, os, glob
H = "C:/Projekte/machines/renders/hd-parts/"; D = H + "hand-sarge/log/probe-b/"; os.makedirs(D, exist_ok=True)
for f in glob.glob(H + "probe-hand/*.json"):
    q = D + os.path.basename(f)
    if os.path.exists(q): os.remove(q)
    os.link(f, q)
for m, box in (("AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2", (-.24, -.2, -.6, .66, .2, .36)), ("AGGRESSOR_3_KNIGHT_LR_HEAVY_BOLTER2_X2", (-.8, -.3, -.42, .93, .3, .5))):
    d = json.load(open(D + m + ".json")); print(m, list(d["rig"]["nodes"][3]["parts"][0]))
    for n in d["rig"]["nodes"]:
        if n["name"] not in ("l_gun", "r_gun"): continue
        p = n["parts"][0]; P, N, U, I = p["positions"], p["normals"], p["uvs"], p["indices"]; print({k: len(v) for k, v in p.items() if isinstance(v, list)})
        big = max(range(0, len(I), 3), key=lambda t: sum((max(P[3 * v + a] for v in I[t:t + 3]) - min(P[3 * v + a] for v in I[t:t + 3])) for a in range(3)) if min(P[3 * v + 2] for v in I[t:t + 3]) < -.5 else 0)
        c = [sum(U[2 * v + a] for v in I[big:big + 3]) / 3 for a in (0, 1)]
        for a in range(3):
            for s in (0, 1):
                o, (e, g) = len(P) // 3, [x for x in range(3) if x != a]
                for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    v = [0] * 3; v[a] = box[a + 3 * s]; v[e] = box[e + 3 * i]; v[g] = box[g + 3 * j]; P += v; N += [(2 * s - 1) if x == a else 0 for x in range(3)]; U += c
                w = [0, 1, 2, 0, 2, 3]; flip = (a == 1) == bool(s)
                A = P[3 * I[big]:3 * I[big] + 3]; I += [o + x for x in (w[::-1] if flip else w)]
    os.remove(D + m + ".json"); json.dump(d, open(D + m + ".json", "w"))
