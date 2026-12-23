"""python platte.py <folder>: sets a plain red mounting plate into t-body.json where the eye box sits (it covers the box's back a little wider)."""
import json, sys, numpy as np
f = sys.argv[1]; W = "C:/Projekte/machines/renders/hd-parts/"; ID, home, x1, m = {"geo3": ("GEO_LOCATOR_3", "body", -.22, .0), "spy3": ("SPY_LOCATOR_3", "head", -.09, .0), "spy5": ("SPY_LOCATOR_5", "head", -.035, 0)}[f]
o = json.load(open(f"C:/Projekte/machines/classic/remake/models/red/{ID}.json")); F = next(n for n in o["rig"]["nodes"] if n["name"] == "fplat")
T = np.array(F["transform"]); R = T[:9].reshape(3, 3).T; t = T[9:12]
P = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in F["parts"]]); a, b = P.min(0), P.max(0); print("box", a, b, "R", R.round(2).tolist(), "t", t)
a = np.array([a[0], a[1] - m, a[2] - m]); b = np.array([x1, b[1] + m, b[2] + m]); pos, nor = [], []
if f == "spy5": a[2], b[2] = -.23, .2  # the box is larger than the cabin: only the face behind it
for ax in range(3):
    for s in (0, 1):
        u, v = (ax + 1) % 3, (ax + 2) % 3; q = []
        for i, j in ((0, 0), (1, 0), (1, 1), (0, 1)):
            c = np.zeros(3); c[ax] = (a, b)[s][ax]; c[u] = (a, b)[i][u]; c[v] = (a, b)[j][v]; q.append(c)
        if not s: q = q[::-1]
        n = np.zeros(3); n[ax] = 2 * s - 1
        for k in (0, 1, 2, 0, 2, 3): pos.append(R @ q[k] + t); nor.append(R @ n)
j = json.load(open(W + f + "/t-body.json")); N = next(n for n in j["rig"]["nodes"] if n["name"] == home)
# the winding of the file's own triangles decides whether ours must be turned
p0 = N["parts"][0]; X = np.array(p0["positions"]).reshape(-1, 3, 3); K = np.array(p0["normals"]).reshape(-1, 3, 3)[:, 0]
if (np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]) * K).sum() < 0: pos = [pos[i] for k in range(0, 36, 3) for i in (k, k + 2, k + 1)]
N["parts"] = [p for p in N["parts"] if p.get("texture") or len(p["indices"]) != 36]
N["parts"].append({"texture": "", "diffuse": [.8, .07, .05, 1], "ambient": [.8, .07, .05], "emissive": [0, 0, 0], "positions": np.array(pos).ravel().tolist(), "normals": np.array(nor).ravel().tolist(), "uvs": [0.] * 72, "indices": list(range(36)), "ao": [1.] * 36})
json.dump(j, open(W + f + "/t-body.json", "w"), separators=(",", ":"))
