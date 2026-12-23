"""Behemoth 5 in red: the hip node (hull and the two rails) made anew from rumpf.npz (backen.py) and schiene.npz (schiene.py),
the eye box carried from the Builder 3 before (carry_piece.py) brought to the Behemoth's own eyes, lights and size.
    python bauen.py <built.json> [nohull]      (Blender's Python: numpy)"""
import json, sys, numpy as np
C = "C:/Projekte/machines/classic/"; W = "C:/Projekte/machines/renders/hd-parts/behemoth5/bau/"; J = sys.argv[1]
m = json.load(open(J)); o = json.load(open(C + "remake/models/red/CONSTRUCTOR_5_BEHEMOTH.json"))
b = json.load(open(C + "built/models/red/CONSTRUCTOR_3_BUILDER.json"))
N = {n["name"]: n for n in m["rig"]["nodes"]}; O = {n["name"]: n for n in o["rig"]["nodes"]}; E = {n["name"]: n for n in b["rig"]["nodes"]}


def part(npz, tex, mirror=False):
    z = np.load(W + npz); P, Nn, U = z["p"], z["n"], z["uv"]
    if mirror:  # rumpf.npz stands as Meshy built it, its left on the game's right: mirrored in y, every triangle turned round
        q = np.array([1, -1, 1.]); P = (P * q).reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3); Nn = (Nn * q).reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3)
        U = U.reshape(-1, 3, 2)[:, ::-1].reshape(-1, 2)
    return {"texture": "", "diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0],
            "positions": P.round(5).ravel().tolist(), "normals": Nn.round(5).ravel().tolist(), "uvs": U.round(6).ravel().tolist(),
            "indices": list(range(len(P))), "maps": {k: f"meshy/textures/{tex}/{k}.{'png' if 'rails' in tex else 'jpg'}" for k in ("albedo", "normal", "orm")}}


hip = N["hip"]
if "nohull" in sys.argv:  # the original hull without its rails
    hip["parts"] = [p for p in O["hip"]["parts"] if "behg1" not in p.get("texture", "")]
else:
    hip["parts"] = [part("rumpf.npz", "constructor-5-behemoth-hull", mirror=True)]
hip["parts"].append(part("schiene.npz", "constructor-5-behemoth-rails"))

# the eye box: the Builder 3's, carried onto this box; the Behemoth's own four eyes on its screen, the antenna fins at the
# Builder's size on the taller box's lid, the original's lights; no spinners (the fins replace them)
fp = N["fplat"]; lit = lambda p: p.get("emissive", [0, 0, 0])[0] > .5
own = [p for p in O["fplat"]["parts"] if lit(p)]
fins = [p for p in E["fplat"]["parts"] if p.get("fins")]
lid = max(np.array(p["positions"]).reshape(-1, 3)[:, 2].max() for p in O["fplat"]["parts"]) - \
      max(np.array(p["positions"]).reshape(-1, 3)[:, 2].max() for p in E["fplat"]["parts"] if not p.get("fins") and not lit(p))
for f in fins:
    P = np.array(f["positions"], float).reshape(-1, 3); P[:, 2] += lid; f["positions"] = P.round(5).ravel().tolist()
box = [p for p in fp["parts"] if not lit(p) and not p.get("fins")]
fp["parts"] = own + box + fins; fp["spinners"] = []; fp["sprites"] = O["fplat"]["sprites"]; m["spinners"] = []
print("eye box", len(own), "eye parts,", len(box), "box parts, fins raised", round(lid, 3))
json.dump(m, open(J, "w"), separators=(",", ":"))
tri = {n["name"]: sum(len(p["positions"]) // 9 for p in n["parts"]) for n in m["rig"]["nodes"]}
print("triangles", tri, "total", sum(tri.values()))
