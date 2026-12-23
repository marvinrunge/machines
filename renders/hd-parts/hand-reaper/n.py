import json,sys,numpy as np
m=json.load(open(sys.argv[1],encoding="utf8"))
for n in m["rig"]["nodes"][int(sys.argv[2]):]:
    P=[np.array(p["positions"],float).reshape(-1,3) for p in n["parts"]]
    t=[len(p["indices"])//3 for p in n["parts"]]
    P=np.concatenate(P) if P else None
    ex={k:v for k,v in n.items() if k not in("name","parts","parent","transform")}
    print(n["name"],"<",n.get("parent"),t,(P.min(0).round(2).tolist(),P.max(0).round(2).tolist()) if P is not None else "",[((p.get("maps")or{}).get("albedo") or p.get("texture") or str(p["diffuse"])+str(p["emissive"])).replace("meshy/textures/","") for p in n["parts"]],[round(v,2) for v in n["transform"]],json.dumps(ex)[:260])
print(json.dumps(m["rig"]["weapons"])[:300], list(m["rig"]["animations"]) if isinstance(m["rig"]["animations"],dict) else str(m["rig"]["animations"])[:600])
