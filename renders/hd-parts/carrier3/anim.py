"""Which nodes each animation of the Carrier 3 moves: largest turn in degrees and way in metres."""
import json, numpy as np
m = json.load(open("C:/Projekte/machines/classic/remake/models/red/RESOURCE_CARRIER_3.json")); ns = m["rig"]["nodes"]
for k, a in m["rig"]["animations"].items():
    o = []
    for t in a["tracks"]:
        S = np.array(t["samples"]); R = S[:, :9]; d = max(np.degrees(np.arccos(np.clip((r @ R[0] - 1) / 2, -1, 1))) for r in R); w = np.ptp(S[:, 9:], 0).round(2).tolist()
        if d > .5 or max(w) > 0: o.append(f"{ns[t['node']]['name']} {d:.0f} {w if max(w) > 0 else ''}")
    print(k, a["duration"], "; ".join(o))
