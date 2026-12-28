"""belt_overhauled.py for a machine without side plates (APC 2): stand-in plates in a scratch copy, the finished belts brought back.  band_ohne_blech.py <ID> <round> <step>"""
import json, sys, os, subprocess, tempfile, numpy as np
from collections import defaultdict
C = "C:/Projekte/machines/classic/"; ID = sys.argv[1]; T = tempfile.mkdtemp(prefix="band-"); F = {k: f"{k}/models/red/{ID}.json" for k in ("remake", "built")}
def hull(p):
    p = sorted(map(tuple, np.unique(p.round(4), axis=0))); cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); r = []
    for q in (p, p[::-1]):
        h = []
        for x in q:
            while len(h) > 1 and cr(h[-2], h[-1], x) <= 1e-4: h.pop()
            h.append(x)
        r += h[:-1]
    return np.array(r)
for k, f in F.items():
    m = json.load(open(C + f)); N = m["rig"]["nodes"]
    for s in "lr":
        x = next(n for n in N if n["name"] == s + "_trx"); src = next(n for n in json.load(open(C + F["remake"]))["rig"]["nodes"] if n["name"] == s + "_trx")
        v = np.concatenate([np.array(p["positions"]).reshape(-1, 3) for p in src["parts"]]); h = hull(v[:, [0, 2]]); c = h.mean(0); P = []
        for y, a in ((v[:, 1].min(), v[:, 1].min() - .1), (v[:, 1].max(), v[:, 1].max() + .1)):
            for i in range(len(h)): P += [c[0], a, c[1], h[i][0], y, h[i][1], *(lambda q: (q[0], y, q[1]))(h[(i + 1) % len(h)])]
        n = len(P) // 3; N.append({"name": s + "_trs", "parent": x["parent"], "transform": list(x["transform"]), "sprites": [], "spinners": [], "parts": [{"texture": "", "diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "positions": P, "normals": [0, 1, 0] * n, "uvs": [0., 0.] * n, "indices": list(range(n))}]})
    os.makedirs(os.path.dirname(f"{T}/{f}"), exist_ok=True); json.dump(m, open(f"{T}/{f}", "w"))
r = subprocess.run([sys.executable, "tools/tripo-hd/belt_overhauled.py", T, ID, *sys.argv[2:]], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
print(r.stdout.strip().splitlines()[-2:]); m = json.load(open(f"{T}/{F['built']}")); m["rig"]["nodes"] = [n for n in m["rig"]["nodes"] if not n["name"].endswith("_trs")]; json.dump(m, open(C + F["built"], "w"), separators=(",", ":"))
