"""Puts hand-modelled pieces (baukasten.py, rad.py) onto a machine's rig, red. The eye box was carried before (carry_piece.py) and keeps the
machine's own eyes.   einbau.py <ID> <node or *suffix>=<folder/piece>:<texture>[:flip][:glow][,<second piece>...] ...     node "wheels": every ?_w<n>"""
import json, sys, os, re, fnmatch
import numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; W = R + "renders/hd-parts/"; ID = sys.argv[1]; J = os.environ.get("EINBAU_ZIEL", C + "built/models/red/") + ID + ".json"
m = json.load(open(J)); O = json.load(open(C + "remake/models/red/" + ID + ".json")); N = m["rig"]["nodes"]; ON = O["rig"]["nodes"]
p0 = next(p for n in ON for p in n["parts"] if p.get("normals")); t = np.array(p0["positions"], float).reshape(-1, 3, 3); nn = np.array(p0["normals"], float).reshape(-1, 3, 3).mean(1)
WANT = np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * nn).sum(1).mean())


def part(P, K, U, tex, glow, scale=1.):
    P, K, U = P.reshape(-1, 3, 3) * scale, K.reshape(-1, 3, 3).copy(), U.reshape(-1, 3, 2).copy(); f = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * K.mean(1)).sum(1)) != WANT
    for a in (P, K, U): a[f] = a[f][:, [0, 2, 1]]
    d = f"meshy/textures/{tex}/"; maps = {k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}
    o = {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()], "normals": [round(float(v), 4) for v in K.ravel()],
         "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": maps}
    if os.path.exists(C + d + "lack.png"): maps.update({k: d + k + ".png" for k in ("lack", "maske", "fest")})      # mixed by the game (zutaten.py)
    if glow and os.path.exists(C + d + "emission.png"): maps["emission"] = d + "emission.png"; o["emissionEnergy"] = 1.6
    return o


F = np.array([1, -1, 1.]); done = set()
for a in sys.argv[2:]:
    pat, spec = a.split("=")
    hit = [i for i, n in enumerate(N) if (re.fullmatch(r"[lr]_w\d", n["name"]) if pat == "wheels" else fnmatch.fnmatch(n["name"], pat))]; assert hit, pat
    for i in hit:
        parts = []
        for s in spec.split(","):
            f, tex, *opt = s.split(":"); z = np.load(W + f + ".npz"); P, K = z["p"], z["n"]; sc = 1.
            if pat == "wheels":
                old = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in ON[i]["parts"]]); sc = old[:, 2].max() / .604
                if N[i]["name"][0] == "l": P, K = P * F, K * F     # hubs outwards (r_ lies at +y)
            for q in opt:      # r / l: only that half; s<scale> or s<x>/<y>/<z>; y<shift>
                if q in "rl": P3 = P.reshape(-1, 3, 3); w = (P3[..., 1].mean(1) > 0) == (q == "r"); P, K = P3[w].reshape(-1, 3), K.reshape(-1, 3, 3)[w].reshape(-1, 3); z = {"uv": z["uv"].reshape(-1, 3, 2)[w].reshape(-1, 2)}
                elif q[0] == "s": f_ = np.array([float(v) for v in q[1:].split("/")]); P = P * f_; K = K / f_; K = K / np.linalg.norm(K, axis=1, keepdims=True)
                elif q[0] == "y": P = P + [0, float(q[1:]), 0]
            if "flip" in opt: P, K = P * F, K * F
            parts.append(part(P, K, z["uv"], tex, "glow" in opt, sc))
        N[i]["parts"] = parts; N[i]["spinners"] = []; done.add(i)
lit = lambda p: sum(p.get("emissive", [0])[:3]) > 0 and sum(p.get("diffuse", [1])[:3]) == 0
if "fplat" not in [n["name"] for n in N]:      # emplacements have no eye box
    m["spinners"] = []; json.dump(m, open(J, "w"), separators=(",", ":")); print("old meshes left in", [n["name"] for i, n in enumerate(N) if n["parts"] and i not in done]); sys.exit()
fi = next(i for i, n in enumerate(N) if n["name"] == "fplat"); FP = N[fi]; xs = lambda p: np.array(p["positions"], float).reshape(-1, 3); own = [dict(p) for p in ON[fi]["parts"] if lit(p)]; old = [p for p in FP["parts"] if lit(p)]
for p in own: v = xs(p); v[:, 0] += xs(old[0])[:, 0].max() - v[:, 0].max(); p["positions"] = [round(float(q), 5) for q in v.ravel()]
FP["parts"] = own + [p for p in FP["parts"] if not lit(p)]; FP["spinners"] = []; m["spinners"] = []
json.dump(m, open(J, "w"), separators=(",", ":"))
print("old meshes left in", [n["name"] for i, n in enumerate(N) if n["parts"] and i not in done and n["name"] != "fplat"])
