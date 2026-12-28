"""info.py <model.json>...: rig nodes, place, size, texture, triangles; flaps, mounts, animations"""
import json, sys, numpy as np
for f in sys.argv[1:]:
    m = json.load(open(f, encoding="utf8")); g = m["rig"]; N = g["nodes"]; print("##", f[-60:], list(m), list(g), "flaps", str(g.get("flaps"))[:400], "anims", {k: len(v["tracks"]) for k, v in (g.get("animations") or {}).items()})
    for j, n in enumerate(N):
        P = [np.array(p["positions"]).reshape(-1, 3) for p in n["parts"]]; t = [round(float(v), 2) for v in n["transform"]]; b = ""
        if P: P = np.concatenate(P); b = P.min(0).round(2).tolist(), P.max(0).round(2).tolist()
        tx = {(((p.get("maps") or {}).get("albedo") or p.get("texture") or "").split("/")[-2:][0]) for p in n["parts"]}
        print(j, n["name"], "^", n["parent"], t[9:] if t[:9] == [1, 0, 0, 0, 1, 0, 0, 0, 1] else t, b, sum(len(p["indices"]) // 3 for p in n["parts"]), tx or "", [k for k in n if k not in ("name", "parent", "transform", "parts") and n[k]])
