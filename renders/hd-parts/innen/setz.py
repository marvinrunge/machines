"""setz.py <building>: the trial = the installed model, its interior exchanged and nothing else. <building>/plan.py lists the pieces: P(piece, group, deg, at, flip=, scale=, schnitt=, neig=) and which of the original's parts stay.
Writes <building>/roh.json (one part per piece, for the shade), <building>/plan.json and probe-hand/<ID>.json (one part per sheet)."""
import json, os, sys, copy, subprocess, numpy as np
H = "C:/Projekte/machines/renders/hd-parts/"; I = H + "innen/"; b = sys.argv[1]; D = I + b + "/"; E = json.load(open(D + "bau.json", encoding="utf8")); ID = E["id"]; C = "C:/Projekte/machines/classic/"; src = C + f"built/models/red/{ID}.json"; roh = open(src, encoding="utf8").read(); M = json.loads(roh)
node = next(n for n in M["rig"]["nodes"] if n["name"] == "interior"); alt = node["parts"]; L = []; rest = []
TEX = {"kit": "interior-kit-hand", "leuchten": "interior-lamps-hand", **{t: q["textur"] for t, q in E["teile"].items()}}; ORT = {"kit": I + "kit/alles/bau/", "leuchten": I + "leuchten/alles/bau/", **{t: D + t + "/bau/" for t in E["teile"]}}
p0 = next(p for n in M["rig"]["nodes"] for p in n["parts"] if p.get("normals") and p.get("maps")); ix = np.array(p0["indices"]); t = np.array(p0["positions"], float).reshape(-1, 3)[ix].reshape(-1, 3, 3); nn = np.array(p0["normals"], float).reshape(-1, 3)[ix].reshape(-1, 3, 3).mean(1); WANT = np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * nn).sum(1).mean())


def schneiden(z, n, d):
    A = np.concatenate([z["p"], z["n"], z["uv"]], 1).reshape(-1, 3, 8); n = np.array(n, float); out = []
    for t in A:
        h = t[:, :3] @ n - d; q = []
        for i in range(3):
            j = (i + 1) % 3
            if h[i] >= 0: q.append(t[i])
            if h[i] * h[j] < 0: q.append(t[i] + (t[j] - t[i]) * h[i] / (h[i] - h[j]))
        out += [np.array([q[0], q[i], q[i + 1]]) for i in range(1, len(q) - 1)]
    o = np.concatenate(out); return {"p": o[:, :3], "n": o[:, 3:6], "uv": o[:, 6:]}


def P(piece, group, deg=0., at=(0, 0, 0), flip=False, scale=(1, 1, 1), schnitt=(), neig=0., matrix=None):
    if piece == "kit" and group.startswith("boden_"): group += E.get("boden", "")
    """schnitt: [(normal, d)...] in the BUILDING's space: only what has p . n > d stays; neig: tilted about y first; matrix: 3x3, takes the piece's own space to the room's, instead of all others but at"""
    z = dict(np.load(ORT[piece] + group + ".npz")); p, n = z["p"] * np.array(scale, float), z["n"] / np.array(scale, float); n = n / np.linalg.norm(n, axis=1, keepdims=True); f = np.array([1, -1 if flip else 1, 1.]); p, n = p * f, n * f; R = np.eye(3)
    if neig: c, s = np.cos(np.radians(neig)), np.sin(np.radians(neig)); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    c, s = np.cos(np.radians(deg)), np.sin(np.radians(deg)); R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ R; z = {"p": p @ R.T + np.array(at, float), "n": n @ R.T, "uv": z["uv"]}
    if matrix is not None: z = np.load(ORT[piece] + group + ".npz"); A = np.array(matrix, float); n = z["n"] @ np.linalg.inv(A); z = {"p": z["p"] @ A.T + np.array(at, float), "n": n / np.linalg.norm(n, axis=1, keepdims=True), "uv": z["uv"]}
    for c in schnitt: z = schneiden(z, *c)
    L.append((piece, group, z))


def leuchte(at, n, laengs, art="k"):
    """a lit panel at a place of the room, shining along n, its long side along laengs"""
    n, l = (np.array(v, float) for v in (n, laengs)); n = n / np.linalg.norm(n); l = l - n * (l @ n); l = l / np.linalg.norm(l); P("leuchten", "leuchte_" + art, at=at, matrix=np.stack([n, l, np.cross(n, l)], 1)); print("RESULT lamp", np.round(at, 2), "shines", np.round(n, 2))


def teil(z, tex):
    p, n, u = (z[k].reshape(-1, 3, q).copy() for k, q in (("p", 3), ("n", 3), ("uv", 2))); a = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1) > 1e-6; p, n, u = p[a], n[a], u[a]
    f = np.sign((np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) * n.mean(1)).sum(1)) != WANT
    for q in (p, n, u): q[f] = q[f][:, [0, 2, 1]]
    d = f"meshy/textures/{tex}/"; m = {**{k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}, **{k: d + k + ".png" for k in ("lack", "maske", "fest")}}
    if os.path.exists(C + d + "emission.png"): m["emission"] = d + "emission.png"
    return {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 4) for v in p.ravel()], "normals": [round(float(v), 4) for v in n.ravel()], "uvs": [round(float(v), 6) for v in u.ravel()], "indices": list(range(len(p) * 3)), "maps": m, **({"emissionEnergy": 1.6} if "emission" in m else {})}


def behalten(name, wahl=lambda a, n: True, dz=(0, 0, 0)):
    """triangles of the original that stay: wahl(corners 3x3, normal)"""
    for q in alt:
        if (q.get("texture") or "").split("/")[-1].split(".")[0] != name or q.get("maps"): continue
        i = np.array(q["indices"]).reshape(-1, 3); p = np.array(q["positions"], float).reshape(-1, 3); n = np.array(q["normals"], float).reshape(-1, 3); w = np.array([bool(wahl(p[t], n[t].mean(0))) for t in i])
        if not w.any(): continue
        j = i[w]; e, inv = np.unique(j, return_inverse=True); o = copy.deepcopy(q); o["indices"] = inv.ravel().tolist()
        for k, m in (("positions", 3), ("normals", 3), ("uvs", 2)): o[k] = np.array(q[k]).reshape(-1, m)[e].ravel().tolist()
        if q.get("ao"): o["ao"] = np.array(q["ao"])[e].tolist()
        o["positions"] = [round(v + dz[i % 3], 4) for i, v in enumerate(o["positions"])]; rest.append(o); print("RESULT kept of the original:", name or "(plain black)", int(w.sum()), "triangles")


exec(compile(open(D + "plan.py", encoding="utf8").read(), D + "plan.py", "exec")); J = lambda f, d: json.dump(d, open(f, "w"), separators=(",", ":"))
neu = {**node, "parts": [teil(z, TEX[p]) for p, g, z in L]}; at = M["rig"]["nodes"].index(node); M["rig"]["nodes"][at] = neu; J(D + "roh.json", M); J(D + "plan.json", [f"{p}/{g}" for p, g, z in L]); G = []
for x in dict.fromkeys(p for p, g, z in L): q = [z for p, g, z in L if p == x]; G.append(teil({k: np.concatenate([z[k] for z in q]) for k in ("p", "n", "uv")}, TEX[x]))
if E.get("rueck"):      # backs for the ceilings, so that the sun over the roof throws no light through them (faces seen from behind cast no shadow)
    z = {k: np.concatenate([z[k] for p, g, z in L if p == "raum"]).reshape(-1, 3, q) for k, q in (("p", 3), ("n", 3), ("uv", 2))}; a = np.linalg.norm(np.cross(z["p"][:, 1] - z["p"][:, 0], z["p"][:, 2] - z["p"][:, 0]), axis=1) / 2; m = z["n"].mean(1); w = (a > E["rueck"]) & (m[:, 2] < -.25); q = {k: v[w] for k, v in z.items()}; q["p"] = q["p"] - m[w][:, None] * .03; q["n"] = -q["n"]; q["uv"] = np.zeros_like(q["uv"]) + next(z["uv"][0] for p, g, z in L if g == "hinten" or g == "schiff"); G.append(teil({k: v.reshape(-1, v.shape[2]) for k, v in q.items()}, TEX["raum"])); print("RESULT backs", int(w.sum()))
    for k in ("positions", "normals", "uvs"): G[[p for p in dict.fromkeys(p for p, g, z in L)].index("raum")][k] += G[-1][k]
    G.pop(); r_ = G[[p for p in dict.fromkeys(p for p, g, z in L)].index("raum")]; r_["indices"] = list(range(len(r_["positions"]) // 3))
[g.update(ownGlow=True) for g in G for t in E.get("eigen", []) if g["maps"]["albedo"].split("/")[2] == TEX[t]]; neu["parts"] = G + rest; o = json.loads(roh); f = H + f"probe-hand/{ID}.json"; J(f + ".neu", M); s = lambda v: json.dumps(v, separators=(",", ":"))
r = subprocess.run([sys.executable, "C:/Projekte/machines/tools/tripo-hd/flat_parts.py", f + ".neu"], capture_output=True, text=True)
if r.returncode: sys.exit("flat_parts " + r.stderr[-300:])
M = json.load(open(f + ".neu"))
for x, y in zip(o["rig"]["nodes"], M["rig"]["nodes"]): assert x["name"] == "interior" or s(x) == s(y), x["name"]
assert s({k: v for k, v in o["rig"].items() if k != "nodes"}) == s({k: v for k, v in M["rig"].items() if k != "nodes"}); anders = [k for k in o if k not in ("rig", "parts") and s(o[k]) != s(M[k])]; os.replace(f + ".neu", f); c = {}
for p, g, z in L: c[f"{p}/{g}"] = c.get(f"{p}/{g}", 0) + len(z["p"]) // 3
print("RESULT", ID, "interior", sum(len(p["indices"]) // 3 for p in neu["parts"]), "triangles, was", sum(len(p["indices"]) // 3 for p in alt), "| surfaces", len(neu["parts"]), "| shell unchanged; other keys changed:", anders); print("RESULT", c)
q, a = (np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in l]) for l in (neu["parts"], alt)); print("RESULT box", q.min(0), q.max(0), "was", a.min(0), a.max(0))
