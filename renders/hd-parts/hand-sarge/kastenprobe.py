"""Trial: a plain box under the Sarge's drums, to see where the game's fitting puts the weapons then -> log/probe-b; kastenprobe.py x0 x1 y z0 z1 (gun node's axes, metres)"""
import json, os, sys, copy
H = "C:/Projekte/machines/renders/hd-parts/"; f = "AGGRESSOR_4_GRUNT_LR_HEAVY_BOLTER1_X2.json"; x0, x1, y, z0, z1 = map(float, sys.argv[1:6]); d = json.load(open(H + "probe-hand/" + f))
for n in d["rig"]["nodes"]:
    if "shoulder" not in n["name"]: continue
    p = copy.deepcopy(n["parts"][0]); P, N, I = [], [], []; lo, hi = (x0, -y, z0), (x1, y, z1)
    for a in range(3):
        for s in (0, 1):
            o, (e, g) = len(P) // 3, [x for x in range(3) if x != a]
            for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
                v = [0] * 3; v[a] = (lo, hi)[s][a]; v[e] = (lo, hi)[i][e]; v[g] = (lo, hi)[j][g]; P += v; N += [(2 * s - 1) if x == a else 0 for x in range(3)]
            w = [0, 1, 2, 0, 2, 3]; I += [o + x for x in (w[::-1] if (a == 1) == bool(s) else w)]
    p.update(positions=P, normals=N, indices=I, uvs=p["uvs"][:2] * (len(P) // 3)); n["parts"].append(p)
q = H + "hand-sarge/log/probe-b/" + f; os.path.exists(q) and os.remove(q); json.dump(d, open(q, "w"))
