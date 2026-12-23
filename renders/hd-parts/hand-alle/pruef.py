"""Every trial model against the present one: triangles, textures, nodes, pivots, children, animations. pruef.py [kurz] ; writes log/pruef.json. Plain Python, reads only."""
import glob, json, os, sys, numpy as np
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; C = R + "classic/"; Z = H + "probe-hand/"; M = C + "built/models/red/"; ok_hand = json.load(open(H + "hand-alle/handgebaut.json")) if os.path.exists(H + "hand-alle/handgebaut.json") else []
have = {os.path.basename(f)[:-5] for f in glob.glob(M + "*.json")}; mine = {os.path.basename(f)[:-5] for f in glob.glob(Z + "*.json")}; out = {}; gen = {}
print("no trial model:", sorted(have - mine)); print("trial without present model:", sorted(mine - have))
def flat(o, p=""):
    """everything of the model but the meshes, as path -> value"""
    if isinstance(o, dict): return {k2: v2 for k, v in o.items() if k not in ("parts",) for k2, v2 in flat(v, p + "/" + k).items()}
    if isinstance(o, list) and o and not isinstance(o[0], (int, float)): return {k2: v2 for i, v in enumerate(o) for k2, v2 in flat(v, f"{p}[{i}]").items()}
    return {p: o}
for ID in sorted(mine):
    m = json.load(open(Z + ID + ".json", encoding="utf8")); N = m["rig"]["nodes"]; P = [p for n in N for p in n["parts"]]; t = sum(len(p["indices"]) // 3 for p in P); err = []
    if t > 8000: err.append(f"TRIANGLES {t}")
    T = {}
    for n in N:
        for p in n["parts"]:
            a = (p.get("maps") or {})
            if not a:
                if sum(p["emissive"][:3]) == 0: err.append(f"no maps on {n['name']} ({len(p['indices'])//3}, tex {p.get('texture')})")
                continue
            tex = a["albedo"].split("/")[-2]; T.setdefault(tex, [0, set()]); T[tex][0] += len(p["indices"]) // 3; T[tex][1].add(n["name"])
            for k in ("albedo", "orm", "normal", "lack", "maske", "fest"):
                if k not in a: err.append(f"{tex} lacks {k}") if f"{tex} lacks {k}" not in err else None
            for k, f in a.items():
                if not os.path.exists(C + f): err.append(f"MISSING FILE {f}")
            if os.path.exists(C + f"meshy/textures/{tex}/emission.png") and "emission" not in a: err.append(f"{tex} has emission, {n['name']} does not use it")
        for p in n["parts"]:
            q = np.array(p["positions"]);
            if not np.isfinite(q).all() or max(p["indices"], default=0) >= len(q) // 3: err.append("bad mesh " + n["name"])
    if ID in have:
        o = json.load(open(M + ID + ".json", encoding="utf8")); a, b = flat(o), flat(m)
        for k in sorted(set(a) | set(b)):
            if a.get(k) != b.get(k):
                x, y = a.get(k), b.get(k)
                if isinstance(x, list) and isinstance(y, list) and len(x) == len(y) and x and isinstance(x[0], (int, float)):
                    d = max(abs(u - v) for u, v in zip(x, y)); s = f"{k} off {d:.3g}"
                else: s = f"{k} {str(x)[:50]} -> {str(y)[:50]}"
                i = k.split("nodes[")[1].split("]")[0] if "nodes[" in k else None; err.append(s + (f" ({N[int(i)]['name']})" if i and int(i) < len(N) else ""))
        E = [o["rig"]["nodes"][i]["name"] for i in range(min(len(N), len(o["rig"]["nodes"]))) if o["rig"]["nodes"][i]["parts"] and not N[i]["parts"]]; E and err.append("empty now: " + " ".join(E))
    out[ID] = {"dreiecke": t, "texturen": {k: [v[0], sorted(v[1])] for k, v in T.items()}, "fehler": err}; print(ID, t, "|", len(T), "tex |", *(e for e in err[:12]), sep="  " if err else " ")
    if len(err) > 12: print("   ... +", len(err) - 12)
json.dump(out, open(H + "hand-alle/log/pruef.json", "w"), indent=1)
A = {}
for ID, q in out.items():
    for k, v in q["texturen"].items(): A.setdefault(k, set()).add(ID)
print(); [print(k, "| lack" if os.path.exists(C + f"meshy/textures/{k}/lack.png") else "| NO LACK", "|", len(v), *sorted(v)[:3]) for k, v in sorted(A.items())]
