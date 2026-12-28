import json, glob, os
for f in sorted(glob.glob("C:/Projekte/machines/classic/models/red/*.json") + glob.glob("C:/Projekte/machines/classic/wired/models/red/*.json")):
    m = json.load(open(f, encoding="utf8"))
    if not m.get("rig"): continue
    a = m["rig"].get("animations")
    if not a or not isinstance(a, dict): continue
    n = m["rig"]["nodes"]; w = a.get("walk")
    if not w: continue
    ch = w.get("channels") or w.get("tracks") or w; names = [q["name"] for q in n]
    print(os.path.basename(f)[:-5], len(n), list(a), str(names[1:14]))
m = json.load(open("C:/Projekte/machines/classic/models/red/AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7.json", encoding="utf8"))
print(list(m), list(m["rig"])); w = m["rig"]["animations"]["walk"]; print(str(w)[:900]); print({k: (type(v).__name__, len(v) if hasattr(v, "__len__") else v) for k, v in w.items()} if isinstance(w, dict) else len(w))
