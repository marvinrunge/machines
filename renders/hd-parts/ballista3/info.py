import json,numpy as np
C="C:/Projekte/machines/classic/remake/models/red/"
M=[json.load(open(C+"AGGRESSOR_3_BALLISTA_T_%s.json"%k)) for k in("MULTI_LAUNCHER1","VORTEX")]
print(M[0].keys(), M[0]["rig"].keys(), M[0]["rig"]["nodes"][0].keys(), {k:v for k,v in (M[0]["rig"]["nodes"][1]["parts"] or [{}])[0].items() if not isinstance(v,list)})
def h(n): return hash(json.dumps(n["parts"]))
O=[{n["name"]:n for n in m["rig"]["nodes"]} for m in M]
for i,m in enumerate(M):
  print("=====",i,sum(len(p["indices"])//3 for n in m["rig"]["nodes"] for p in n["parts"]))
  for n in m["rig"]["nodes"]:
    o=O[1-i].get(n["name"]); P=[p for p in n["parts"]]
    if P:
      X=np.concatenate([np.array(p["positions"]).reshape(-1,3) for p in P]); s=(X.min(0).round(2).tolist(),(X.max(0)-X.min(0)).round(2).tolist(),sum(len(p["indices"])//3 for p in P),[p.get("texture") or p.get("material") for p in P])
    else: s="-"
    print(n["name"],n.get("parent"),np.round(n["transform"],2)[9:].tolist(),s,"SAME" if o and h(o)==h(n) and o["transform"]==n["transform"] else "only" if not o else "DIFF", "sp",len(n.get("spinners") or []),len(n.get("sprites") or []))
