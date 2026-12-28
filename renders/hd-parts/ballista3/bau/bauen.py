"""The Ballista 3 put together, red, both loadouts: hull (Meshy, backen.py rumpf) on hip with a thin antenna blade (the HD antenna
blade of the Grunt 3's eye box, laid onto the original's blade), the shared hand-modelled wheel (hd-parts/rad) six times (left ones mirrored), the
vortex claw (backen.py vortex) in gun with the original's six glowing effect triangles and its sprite, or the launcher (backen.py
werfer) with its mount block in mult1.cdf. The eye box was carried before (carry_piece.py); it keeps the Ballista's own eyes.
Blender's Python (numpy).   bauen.py <ID>"""
import json, sys
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; W = R + "renders/hd-parts/ballista3/bau/"; ID = sys.argv[1]
J = C + "built/models/red/" + ID + ".json"; m = json.load(open(J)); O = json.load(open(C + "remake/models/red/" + ID + ".json"))
N = m["rig"]["nodes"]; ON = O["rig"]["nodes"]; i_of = {n["name"]: i for i, n in enumerate(N)}


def winding():
    p = next(p for p in ON[i_of["hip"]]["parts"] if p.get("normals")); t = np.array(p["positions"], float).reshape(-1, 3, 3); n = np.array(p["normals"], float).reshape(-1, 3, 3).mean(1)
    return np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * n).sum(1).mean())


WANT = winding(); print("winding", WANT)


def part(P, Nn, U, tex, energy=None, extra=None):
    P, Nn, U = P.reshape(-1, 3, 3).copy(), Nn.reshape(-1, 3, 3).copy(), U.reshape(-1, 3, 2).copy()
    s = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * Nn.mean(1)).sum(1)); f = s != WANT
    for a in (P, Nn, U): a[f] = a[f][:, [0, 2, 1]]
    d = f"meshy/textures/{tex}/"; ext = "png" if tex == "aggressor-3-assassin-antenna" else "jpg"; maps = {k: d + k + "." + ext for k in ("albedo", "orm", "normal")}
    out = {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()],
           "normals": [round(float(v), 4) for v in Nn.ravel()], "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": maps}
    if energy: maps["emission"] = d + "emission.png"; out["emissionEnergy"] = energy
    if extra: out.update(extra)
    return out


def piece(n): z = np.load(W + n + ".npz"); return z["p"], z["n"], z["uv"]


FLIP = np.array([1, -1, 1.])
# --- hull with the antenna blade
H = piece("rumpf"); hull = [part(*H, "aggressor-3-ballista-hull", 1.5)]
g = json.load(open(C + "built/models/red/AGGRESSOR_3_GRUNT_LR_HEAVY_BOLTER1_X2.json")); gf = next(n for n in g["rig"]["nodes"] if n["name"] == "fplat")
bl = next(p for p in gf["parts"] if "antenna" in (p.get("maps") or {}).get("albedo", "")); T = np.array(bl["positions"]).reshape(-1, 3, 3); keep = T.mean(1)[:, 1] > 0
P = T[keep].reshape(-1, 3); K = np.array(bl["normals"]).reshape(-1, 3, 3)[keep].reshape(-1, 3); U = np.array(bl["uvs"]).reshape(-1, 3, 2)[keep].reshape(-1, 2)
ant = next(t for t in np.array(ON[i_of["hip"]]["parts"][0]["positions"]).reshape(-1, 3, 3) if t[:, 2].max() > 2.5); lo, hi = P.min(0), P.max(0)
# the blade's y (its width) -> x, its x (thickness) -> y, z -> z, onto the original's blade (x -1.51..-1.21, z .72..2.91, y -.98)
tx = (ant[:, 0].min(), ant[:, 0].max()); tz = (ant[:, 2].min() - .05, ant[:, 2].max()); ty = (ant[0, 1] - .03, ant[0, 1] + .03)
sc = np.array([(tx[1] - tx[0]) / (hi[1] - lo[1]), (ty[1] - ty[0]) / (hi[0] - lo[0]), (tz[1] - tz[0]) / (hi[2] - lo[2])])
Q = np.c_[tx[0] + (P[:, 1] - lo[1]) * sc[0], ty[0] + (P[:, 0] - lo[0]) * sc[1], tz[0] + (P[:, 2] - lo[2]) * sc[2]]
KN = np.c_[K[:, 1] / sc[0], K[:, 0] / sc[1], K[:, 2] / sc[2]]; KN /= np.linalg.norm(KN, axis=1, keepdims=True)
hull.append(part(Q, KN, U, "aggressor-3-assassin-antenna", extra={"fins": True}))
N[i_of["hip"]]["parts"] = hull; N[i_of["hip"]]["spinners"] = []; print("antenna", Q.min(0).round(2), Q.max(0).round(2))
# --- wheels: one mesh, the left ones mirrored (hub outwards)
z = np.load(R + "renders/hd-parts/rad/rad.npz"); Wh = z["p"], z["n"], z["uv"]        # the hand-modelled wheel all wheeled machines share
for n in N:
    if n["name"][1:3] == "_w":
        left = n["name"][0] == "l"
        n["parts"] = [part(Wh[0] * FLIP, Wh[1] * FLIP, Wh[2], "wheel-hd") if left else part(*Wh, "wheel-hd")]; n["spinners"] = []
# --- turret
if "VORTEX" in ID:
    V = piece("vortex"); glow = [p for p in ON[i_of["gun"]]["parts"] if sum(p.get("emissive", [0])[:3]) > 0]
    N[i_of["gun"]]["parts"] = [part(*V, "aggressor-3-ballista-vortex")] + glow; print("vortex glow kept", [len(p["positions"]) // 9 for p in glow])
else:
    L = piece("werfer"); N[i_of["gun"]]["parts"] = []; N[i_of["mult1.cdf"]]["parts"] = [part(*L, "aggressor-3-ballista-launcher")]; N[i_of["mult1.cdf"]]["spinners"] = []
# --- the eye box keeps the Ballista's own eyes, on the carried box's screen
lit = lambda p: sum(p.get("emissive", [0])[:3]) > 0 and sum(p.get("diffuse", [1])[:3]) == 0
F_ = N[i_of["fplat"]]; own = [dict(p) for p in ON[i_of["fplat"]]["parts"] if lit(p)]; old = [p for p in F_["parts"] if lit(p)]; xs = lambda p: np.array(p["positions"], float).reshape(-1, 3)
for p in own: v = xs(p); v[:, 0] += xs(old[0])[:, 0].max() - v[:, 0].max(); p["positions"] = [round(float(q), 5) for q in v.ravel()]
F_["parts"] = own + [p for p in F_["parts"] if not lit(p)]; F_["spinners"] = []; m["spinners"] = []
json.dump(m, open(J, "w"), separators=(",", ":"))
print("triangles", {n["name"]: sum(len(p["positions"]) // 9 for p in n["parts"]) for n in N if n["parts"]}, sum(len(p["positions"]) // 9 for n in N for p in n["parts"]))
