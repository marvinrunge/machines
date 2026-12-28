"""rig.py: the Gorilla's joints, how much their places move in the cycles, its weapons"""
import json, numpy as np
m = json.load(open("C:/Projekte/machines/classic/remake/models/red/AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7.json", encoding="utf8")); R = m["rig"]; N = R["nodes"]; W = []
for i, n in enumerate(N):
    t = np.array(n["transform"], float); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t[:3], t[3:6], t[6:9], t[9:]; p = n["parent"]; W.append(W[p] @ M if 0 <= p < i else M); print(i, n["name"], p, W[i][:3, 3].round(2).tolist(), "eye" if abs(W[i][:3, :3] - np.eye(3)).max() < .01 else W[i][:3, :3].round(2).tolist())
print({k: v for k, v in R.items() if k not in ("nodes", "animations")}, {k: v for k, v in m.items() if k not in ("rig", "parts")}.keys())
for a, q in R["animations"].items():
    print(a, {k: v for k, v in q.items() if k != "tracks"}, [(N[t["node"]]["name"], (np.ptp(np.array(t["samples"])[:, 9:], 0)).round(2).tolist()) for t in q["tracks"] if np.ptp(np.array(t["samples"])[:, 9:], 0).max() > .02])
