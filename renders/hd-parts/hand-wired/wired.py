"""The six hand-built Wired chassis: the finished sister as it stands in probe-hand (glow, eye box, hover housings), the Wired rig's mounts as they are, and the console of halter/ in the node that carries them.
  wired.py ao       -> log/ao.json for weit_ao.py: every console with what it stands on
  wired.py setzen   -> probe-hand/<ID>_WIRED.json      Repeat after every change of a sister. The sister's belts, fans and view are kept: they belong to its meshes."""
import json, os, subprocess, sys, numpy as np
R = "C:/Projekte/machines/"; C = R + "classic/"; H = R + "renders/hd-parts/"; Z = H + "probe-hand/"; T = "wired-mount-hand"; d = f"meshy/textures/{T}/"
WAS = {"CONSTRUCTOR_1_DOZER": ("head", "dozer"), "CONSTRUCTOR_3_BUILDER": ("head", "builder"), "CONSTRUCTOR_4_BEHEMOTH": ("hip", "behemoth"), "SPY_LOCATOR_3": ("head", "spy3"), "SPY_LOCATOR_5": ("head", "spy5"), "GEO_LOCATOR_3": ("body", "geo3")}
rd = lambda f: json.load(open(f, encoding="utf8")); find = lambda N, n: next(q for q in N if q["name"] == n)


def part(g, near):
    z = np.load(H + f"hand-wired/halter/bau/{g}.npz"); P, K, U = z["p"].reshape(-1, 3, 3).copy(), z["n"].reshape(-1, 3, 3).copy(), z["uv"].reshape(-1, 3, 2).copy()
    I = np.array(near["indices"], int); t = np.array(near["positions"], float).reshape(-1, 3)[I].reshape(-1, 3, 3); q = np.array(near["normals"], float).reshape(-1, 3)[I].reshape(-1, 3, 3).mean(1); want = np.sign((np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) * q).sum(1).mean())
    f = np.sign((np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * K.mean(1)).sum(1)) != want
    for a in (P, K, U): a[f] = a[f][:, [0, 2, 1]]
    m = {k: d + k + ".jpg" for k in ("albedo", "orm", "normal")}; os.path.exists(C + d + "lack.png") and m.update({k: d + k + ".png" for k in ("lack", "maske", "fest")})
    return {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "", "positions": [round(float(v), 5) for v in P.ravel()], "normals": [round(float(v), 4) for v in K.ravel()], "uvs": [round(float(v), 6) for v in U.ravel()], "indices": list(range(len(P) * 3)), "maps": m}


def islands(p):
    """the pieces of a part that hang together, as lists of triangles"""
    T_ = np.array(p["positions"], float).reshape(-1, 3)[np.array(p["indices"], int)].reshape(-1, 3, 3); key = [tuple(v) for v in T_.reshape(-1, 3).round(3)]; up = {}
    def top(a):
        while up.setdefault(a, a) != a: a = up[a]
        return a
    for j in range(len(T_)):
        for q in (1, 2): up[top(key[3 * j + q])] = top(key[3 * j])
    out = {}; [out.setdefault(top(key[3 * j]), []).append(j) for j in range(len(T_))]; return [(l, T_[l].reshape(-1, 3).min(0), T_[l].reshape(-1, 3).max(0)) for l in out.values()]


def clear(ID, parts):
    """what of the sister stands where the weapon goes: the Spy 3's short spike under the neck is left out; so are the Spy 5's two lamps, and its two left blades sit lower, in the bracket, and both ends of its hull are pressed flat beyond y .5, or they would stick through the rings"""
    near = lambda a, b: np.abs(np.array(a) - b).max() < .03
    if ID == "SPY_LOCATOR_3":
        p, l = next((p, l) for p in parts for l, lo, hi in islands(p) if near((-.17, .06, .78), lo) and near((-.01, .30, 1.35), hi)); I = np.delete(np.array(p["indices"]).reshape(-1, 3), l, 0).ravel()
        for key, w in (("positions", 3), ("normals", 3), ("uvs", 2)): p[key] = np.array(p[key]).reshape(-1, w)[I].ravel().tolist()   # the game draws the corners in their order and does not look at indices
        p["indices"] = list(range(len(I)))
    if ID == "SPY_LOCATOR_5":
        lamps = [p for p in parts if "/spy-locator-3-hull" in p["maps"]["albedo"]]; assert len(lamps) == 2; parts = [p for p in parts if not any(p is q for q in lamps)]; n = 0
        for p in parts:
            P = np.array(p["positions"], float).reshape(-1, 3); I = np.array(p["indices"]).reshape(-1, 3)
            K = np.array(p["normals"], float).reshape(-1, 3)
            for l, lo, hi in islands(p):
                if near((-.04, -1.41, .20), lo) or near((-.01, -1.60, -.03), lo): P[np.unique(I[l])] -= [0, 0, .30]; n += 1
                elif len(l) in (20, 80) and (lo[1] < -.9 or .5 < hi[1] < .82):
                    v = np.unique(I[l]); v = v[abs(P[v, 1]) > .5]; P[v, 1] = np.sign(P[v, 1]) * (.5 + (abs(P[v, 1]) - .5) * .1); K[v] *= [1, 10, 1]; K[v] /= np.linalg.norm(K[v], axis=1)[:, None]
            p["normals"] = K.round(4).ravel().tolist()
            p["positions"] = P.round(5).ravel().tolist()
        assert n == 2, n
    return parts


ao = []
for i, (ID, (n, g)) in enumerate(WAS.items()):
    m, w = rd(Z + ID + ".json"), rd(C + f"wired/models/red/{ID}_WIRED.json"); N, O = m["rig"]["nodes"], w["rig"]["nodes"]; k = len(N)
    assert [(q["name"], q["parent"]) for q in N] == [(q["name"], q["parent"]) for q in O[:k]] and all(q["name"].endswith("gun") and not q["parts"] and O[q["parent"]]["name"] == n for q in O[k:]), ID
    find(N, n)["parts"] = clear(ID, find(N, n)["parts"])
    p = part(g, max((q for q in find(N, n)["parts"] if q.get("maps")), key=lambda q: len(q["indices"])))
    if sys.argv[1] == "ao": ao.append({"name": g, "parent": -1, "transform": [1, 0, 0, 0, 1, 0, 0, 0, 1, i * 60, 0, 0], "parts": find(N, n)["parts"] + [p]}); continue
    find(N, n)["parts"].append(p); N += O[k:]; m["id"] = ID + "_WIRED"; f = Z + ID + "_WIRED.json"; json.dump(m, open(f, "w", encoding="utf8"), separators=(",", ":"))
    r = subprocess.run([sys.executable, R + "tools/tripo-hd/flat_parts.py", f], capture_output=True, text=True); r.returncode and sys.exit(r.stderr[-900:])
    print(ID + "_WIRED triangles", sum(len(p["indices"]) // 3 for q in rd(f)["rig"]["nodes"] for p in q["parts"]), "mount", len(p["indices"]) // 3)
if ao: json.dump({"rig": {"nodes": ao}}, open(H + "hand-wired/log/ao.json", "w"))
