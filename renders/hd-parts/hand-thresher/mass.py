"""Outer size at rest: mass.py <json>...  the whole machine standing, without its shadow plate; and body (with guns), legs by themselves"""
import json, sys, numpy as np
for f in sys.argv[1:]:
    m = json.load(open(f, encoding="utf8")); N = m["rig"]["nodes"]; W = []; G = {}
    for i, n in enumerate(N):
        t = np.array(n["transform"], float); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = t[:3], t[3:6], t[6:9], t[9:]; p = n["parent"]; W.append(W[p] @ M if 0 <= p < i else M)
        for q in n.get("parts") or []:
            P = np.array(q["positions"], float).reshape(-1, 3)
            if i == 0 or np.ptp(P, 0).min() < 1e-3 and not q.get("maps") and not q.get("texture"): continue
            P = P @ W[i][:3, :3].T + W[i][:3, 3]; k = "legs" if n["name"][0] in "lr" and n["name"][-1] in "ts" and len(n["name"]) == 3 else "hip" if n["name"] == "hip" else "guns" if n["name"] in ("recoil", "gun", "l_gun", "r_gun") else "eyes" if n["name"] == "fplat" else "body"
            G.setdefault(k, []).append(P); G.setdefault("all", []).append(P)
    print(f.split("/")[-1])
    for k, l in G.items(): P = np.concatenate(l); print("  ", k, P.min(0).round(2), P.max(0).round(2), "size", np.ptp(P, 0).round(2))
