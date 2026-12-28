"""masse.py <model> [node filter]: nodes with place and box of their mesh"""
import json, sys
d = json.load(open("C:/Projekte/machines/renders/hd-parts/probe-hand/" + sys.argv[1] + ".json"))
for i, n in enumerate(d["rig"]["nodes"]):
    if len(sys.argv) > 2 and sys.argv[2] not in n["name"]: continue
    b = [v for p in n["parts"] for v in p["positions"]]
    print(i, n["name"], n["parent"], {k: ([round(x, 2) for x in v] if isinstance(v, list) and k == "transform" else "") for k, v in n.items() if k not in ("parts", "name", "parent")} if len(str(n)) < 1e9 else "", [(round(min(b[a::3]), 2), round(max(b[a::3]), 2)) for a in range(3)] if b else "leer", sum(len(p["indices"]) for p in n["parts"]) // 3)
print({k: v for k, v in d["rig"].items() if k in ("weapons", "upperBody")})
