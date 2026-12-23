import json,sys
m=json.load(open(sys.argv[1],encoding="utf8"))
for n in m["rig"]["nodes"]:
    if n.get("spinners"): print(n["name"],json.dumps(n["spinners"])[:900])
print([ (k, (v if len(json.dumps(v))<700 else json.dumps(v)[:700])) for k,v in m.items() if k not in("parts","rig")])
print(json.dumps({k:v for k,v in m["rig"].items() if k not in ("nodes","animations")})[:3000])
