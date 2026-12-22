"""The Knight 5's finished engines at twice their size on the Resource Carrier 4, their flaps hanging free (RigView.MoveFlaps), and the hull's
eight fins: the same flap mesh, but fixed to the hull (they stand up or out, a hanging flap would fall over). Run after einbau.py."""
import json, copy, numpy as np
C = "C:/Projekte/machines/classic/"; J = C + "built/models/red/RESOURCE_CARRIER_4.json"
m = json.load(open(J)); k = json.load(open(C + "built/models/red/AGGRESSOR_5_KNIGHT_LRT_PLASMA_CANNON2_X3.json")); N, M = k["rig"]["nodes"], m["rig"]["nodes"]; at = {n["name"]: i for i, n in enumerate(M)}
def big(p, f=2.): q = copy.deepcopy(p); q["positions"] = (np.array(p["positions"]) * f).round(5).tolist(); return q
for n in N:
    if n["name"] in ("r_hv", "l_hv"): d = M[at[n["name"]]]; d["parts"] = [big(p) for p in n["parts"]]; d["spinners"] = []; d["sprites"] = []
flaps = m["rig"]["flaps"] = []
for n in N:
    if n["name"].startswith("flap_"):
        q = copy.deepcopy(n); q["parent"] = at[N[n["parent"]]["name"]]; q["transform"][9:12] = [2 * v for v in q["transform"][9:12]]; q["parts"] = [big(p) for p in n["parts"]]; flaps.append(len(M)); M.append(q)
# fins: two corners at the hull, two outer ones
FINS = [((-4.15, 1.80, 2.01), (-4.14, .05, 2.03), (-4.89, 1.34, 3.08), (-4.88, .49, 3.09)), ((-4.37, 2.16, 1.42), (-4.84, 3.27, -.54), (-5.82, 3.19, 1.62), (-6.00, 3.75, .65)),
        ((-4.31, 1.36, -2.01), (-4.28, 3.10, -2.02), (-5.05, 1.80, -3.07), (-5.03, 2.65, -3.08)), ((3.49, 3.37, -2.03), (4.50, 1.95, -2.03), (3.17, 2.57, -3.10), (3.66, 1.88, -3.10))]
base = next(n for n in N if n["name"].startswith("flap_"))["parts"]; hip = M[at["hip"]]["parts"]; X = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in base]); w0, d0 = np.ptp(X[:, 0]), -X[:, 2].min()
for f in FINS:
    for s in (1, -1):
        a, b, c, d = (np.array(v) * [1, s, 1] for v in f); o = (a + b) / 2; tip = (c + d) / 2 - o; L = np.linalg.norm(tip); z = -tip / L; x = b - a; w = np.linalg.norm(x); x -= z * (x @ z); x /= np.linalg.norm(x); y = np.cross(z, x)
        if y @ (o * [1, 1, 1] + tip * .5) < 0: x, y = -x, -y
        R = np.array([x, y, z])                                                     # rows: where the flap's own axes go
        for p in base:
            q = copy.deepcopy(p); P = np.array(p["positions"]).reshape(-1, 3) * [w / w0, 1.9, (L + .10) / d0]; P[:, 2] += .10; q["positions"] = (P @ R + o).round(5).ravel().tolist()
            K = np.array(p["normals"]).reshape(-1, 3) / [w / w0, 1.9, L / d0]; K /= np.linalg.norm(K, axis=1, keepdims=True); q["normals"] = (K @ R).round(4).ravel().tolist(); hip.append(q)
json.dump(m, open(J, "w"), separators=(",", ":")); print("engines on, flaps", len(flaps))
