"""Inventory of the rig nodes of the carriers: python inv.py <id> ..."""
import json, sys, numpy as np
for ID in sys.argv[1:]:
    m = json.load(open(f"C:/Projekte/machines/classic/remake/models/red/{ID}.json")); r = m["rig"]
    print("==", ID, "rig keys", {k: (len(v) if hasattr(v, "__len__") else v) for k, v in r.items()}, "upgrade", str(m["upgrade"])[:300]); tot = 0
    for n in r["nodes"]:
        P = [np.array(p["positions"]).reshape(-1, 3) for p in n["parts"]]; t = [len(p["indices"]) // 3 for p in n["parts"]]; tot += sum(t)
        s = "-"
        if P: Q = np.concatenate(P); s = "box " + str(Q.min(0).round(2)) + " " + str(Q.max(0).round(2)) + " size " + str((Q.max(0) - Q.min(0)).round(2))
        print(n["name"], "<-", n.get("parent"), "at", np.round(n["transform"][9:12], 2), s, t, [p.get("texture") or p.get("material") for p in n["parts"]], "spr", len(n.get("sprites") or []), "spin", len(n.get("spinners") or []), {k: str(v)[:80] for k, v in n.items() if k not in ("name", "parent", "transform", "parts", "sprites", "spinners")})
    print("total", tot); [print(" anim", str(a)[:260]) for a in (r.get("animations") or [])]
