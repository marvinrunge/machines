"""The Ballista 4 put together, red: hull (backen.py rumpf) on hip, one launcher (backen.py werfer) on the right mount and
its mirror twin on the left, each with the original's pointed wedge foot built by hand in the launcher's paint. The eye box
was carried before (carry_piece.py), tracks after (bauen.sh). Blender's Python (numpy)."""
import json
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; W = R + "renders/hd-parts/ballista4/bau/"
ID = "AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2"; J = C + "built/models/red/" + ID + ".json"
m = json.load(open(J)); orig = json.load(open(C + "remake/models/red/" + ID + ".json")); N = m["rig"]["nodes"]; O = orig["rig"]["nodes"]
i_of = {n["name"]: i for i, n in enumerate(N)}


def winding():
    p = next(p for p in O[i_of["hip"]]["parts"] if p.get("normals")); t = np.array(p["positions"], float).reshape(-1, 3)[p["indices"]].reshape(-1, 3, 3)
    n = np.array(p["normals"], float).reshape(-1, 3)[p["indices"]].reshape(-1, 3, 3).mean(1)
    return np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * n).sum(1).mean())
WANT = winding()


def part(P, Nn, U, tex):
    P, Nn, U = P.reshape(-1, 3, 3).copy(), Nn.reshape(-1, 3, 3).copy(), U.reshape(-1, 3, 2).copy()
    s = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * Nn.mean(1)).sum(1)); f = s != WANT
    for a in (P, Nn, U): a[f] = a[f][:, [0, 2, 1]]
    d = f"meshy/textures/aggressor-4-ballista-{tex}/"; maps = {k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}
    return {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()],
            "normals": [round(float(v), 4) for v in Nn.ravel()], "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": maps}


def piece(n): z = np.load(W + n + ".npz"); return z["p"], z["n"], z["uv"]


FLIP = np.array([1, -1, 1.])
# --- hull: all on hip (the original's hull is one node)
H = piece("rumpf"); N[i_of["hip"]]["parts"] = [part(*H, "hull")]
# --- the launcher's foot: the original's inverted pyramid (apex on the mount, base inside the box), in a dark steel patch of the launcher's paint
z = np.load(W + "werfer-karten.npz"); c = z["c"]; S = c.shape[0]; lum = c @ [.3, .59, .11]; sat = c.max(2) - c.min(2)
ok = ((lum > .12) & (lum < .32) & (sat < .08) & (np.abs(z["p"]).sum(2) > 0)).astype(float); k = 40; cs = ok.cumsum(0).cumsum(1)
win = cs[k:, k:] - cs[:-k, k:] - cs[k:, :-k] + cs[:-k, :-k]; win[:40] = win[-40:] = 0; win[:, :40] = win[:, -40:] = 0; y, x = np.unravel_index(win.argmax(), win.shape); print("foot patch", x, y, "full", win.max() / k / k)
u0, v0, du = x / S, y / S, (k - 4) / S
foot = next(p for p in O[i_of["mult2.cdf"]]["parts"] if not p.get("texture"))
FP = np.array(foot["positions"], float).reshape(-1, 3)[foot["indices"]]; FN = np.array(foot["normals"], float).reshape(-1, 3)[foot["indices"]]
lo, hi = FP.min(0), FP.max(0)
FU = np.c_[u0 + (FP[:, 0] - lo[0]) / (hi[0] - lo[0]) * du, 1 - v0 - (np.abs(FP[:, 1]) + FP[:, 2]) / (np.abs(FP[:, 1]) + FP[:, 2]).max() * du]
L = piece("werfer-rohre"); launcher = (np.r_[L[0], FP], np.r_[L[1], FN], np.r_[L[2], FU])
for n in N:
    if n["name"] != "mult2.cdf": continue
    left = N[n["parent"]]["name"] == "l_gun"
    n["parts"] = [part(launcher[0] * FLIP, launcher[1] * FLIP, launcher[2], "launcher")] if left else [part(*launcher, "launcher")]
    print(n["name"], "on", N[n["parent"]]["name"], "mirrored" if left else "")
json.dump(m, open(J, "w"), separators=(",", ":"))
print("triangles", {n["name"]: sum(len(p["positions"]) // 9 for p in n["parts"]) for n in N if n["parts"]}, sum(len(p["positions"]) // 9 for n in N for p in n["parts"]))
