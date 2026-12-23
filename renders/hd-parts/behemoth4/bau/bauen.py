"""Behemoth 4, red: the baked hull (backen.py, rumpf.npz) into hip, the two hand-built rails moved onto the arms' slide lines,
the eye box carried before (carry_piece.py), the Builder 3's arms after (arme.py). Blender's Python (numpy)."""
import json, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; W = R + "renders/hd-parts/behemoth4/bau/"; ID = "CONSTRUCTOR_4_BEHEMOTH"
J = C + "built/models/red/" + ID + ".json"
m = json.load(open(J)); orig = json.load(open(C + "remake/models/red/" + ID + ".json")); N = m["rig"]["nodes"]; O = orig["rig"]["nodes"]
i_of = {n["name"]: i for i, n in enumerate(N)}
HULL_Y = .035                     # the original hull's middle (y -3.12 .. 3.19)
RAIL_X = .12                      # the rails' column from x 1.74 to about the original's 1.87 (arm pivots at 1.90)
RAIL_Y = {1: 1.64, -1: -1.55}     # each rail under its arm's pivot (original rails 1.72 / -1.515)


def winding():
    p = next(p for p in O[i_of["hip"]]["parts"] if p.get("normals")); t = np.array(p["positions"], float).reshape(-1, 3, 3); n = np.array(p["normals"], float).reshape(-1, 3, 3).mean(1)
    return np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * n).sum(1).mean())
WANT = winding()


def part(P, Nn, U, tex):
    P, Nn, U = P.reshape(-1, 3, 3).copy(), Nn.reshape(-1, 3, 3).copy(), U.reshape(-1, 3, 2).copy()
    s = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * Nn.mean(1)).sum(1)); f = s != WANT
    for a in (P, Nn, U): a[f] = a[f][:, [0, 2, 1]]
    d = "meshy/textures/wheel-hd/" if tex == "wheel" else f"meshy/textures/constructor-4-behemoth-{tex}/"; maps = {k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}
    return {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()],
            "normals": [round(float(v), 4) for v in Nn.ravel()], "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": maps}


z = np.load(W + "rumpf.npz"); P, Nn, U, rail = z["p"].reshape(-1, 3, 3).copy(), z["n"].reshape(-1, 3, 3), z["uv"].reshape(-1, 3, 2), z["rail"].astype(bool)
side = np.sign(P[:, :, 1].mean(1))
P[~rail, :, 1] += HULL_Y
for s in (1, -1):
    k = rail & (side == s); c = P[k].reshape(-1, 3); col = c[c[:, 2] < 6][:, 1].mean()
    P[k, :, 0] += RAIL_X; P[k, :, 1] += RAIL_Y[s] - col; print("rail", s, "centre", round(col, 3), "->", RAIL_Y[s])
hip = np.array(N[i_of["hip"]]["transform"][9:12])
N[i_of["hip"]]["parts"] = [part(P.reshape(-1, 3) - hip, Nn.reshape(-1, 3), U.reshape(-1, 2), "hull")]
z = np.load(R + "renders/hd-parts/rad/rad.npz")     # the hand-modelled wheel all wheeled machines share, brought to the old wheels' size; hubs outwards
for n, q in zip(N, O):
    if n["name"] in ("l_w1", "l_w2", "r_w1", "r_w2"):
        v = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in q["parts"]]); lo, hi = v.min(0), v.max(0); f = np.array([1, -1 if n["name"][0] == "l" else 1, 1.])
        k = (hi[2] - lo[2]) / 1.208; X = z["p"] * k * f; X += [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2 - (X[:, 1].min() + X[:, 1].max()) / 2, (lo[2] + hi[2]) / 2]
        n["parts"] = [part(X, z["n"] * f, z["uv"], "wheel")]; n["spinners"] = []; print(n["name"], "old", lo.round(2), hi.round(2), "new", X.min(0).round(2), X.max(0).round(2))
N[i_of["hip"]]["spinners"] = []; N[i_of["hip"]]["sprites"] = []
F = N[i_of["fplat"]]; F["spinners"] = []; m["spinners"] = []
# the box keeps the Behemoth's own three eyes: its lit screen (mach_b) instead of the Builder's two-eyed one
lit = lambda p: sum(p.get("emissive", [0])[:3]) > 0 and sum(p.get("diffuse", [1])[:3]) == 0
own = [p for p in O[i_of["fplat"]]["parts"] if lit(p)]; F["parts"] = own + [p for p in F["parts"] if not lit(p)]
for p in F["parts"]:  # carry_piece stretched the Builder's antenna blades with the box (x1.78 high): back to their own height above the box
    if "antenna" in p.get("maps", {}).get("albedo", ""):
        v = np.array(p["positions"]).reshape(-1, 3); v[:, 2] = .355 + (v[:, 2] - .355) / 1.78; p["positions"] = [round(float(q), 5) for q in v.ravel()]
json.dump(m, open(J, "w"), separators=(",", ":"))
Q = P.reshape(-1, 3); print("hull box", Q.min(0).round(2), Q.max(0).round(2), "hull tris", (~rail).sum(), "rails", rail.sum())
