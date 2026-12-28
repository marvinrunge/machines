import json,numpy as np
C="C:/Projekte/machines/classic/remake/models/red/"
M=[json.load(open(C+"AGGRESSOR_3_BALLISTA_T_%s.json"%k)) for k in("MULTI_LAUNCHER1","VORTEX")]
for a in M[0]["rig"]["nodes"]:
  for b in M[1]["rig"]["nodes"]:
    if a["name"]==b["name"]:
      d=max([abs(np.array(a["transform"])-b["transform"]).max()]+[abs(np.array(p["positions"])-q["positions"]).max() if len(p["positions"])==len(q["positions"]) else 99 for p,q in zip(a["parts"],b["parts"])])
      print(a["name"],"max difference",round(float(d),5),[ (k) for p,q in zip(a["parts"],b["parts"]) for k in p if p[k]!=q.get(k)][:8])
A,B=[json.load(open(C+x)) for x in("AGGRESSOR_3_BALLISTA_T_VORTEX.json","AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2.json")]
for n in B["rig"]["nodes"]:
  P=[p["positions"] for p in n["parts"]]
  X=np.concatenate([np.array(p).reshape(-1,3) for p in P]) if P else np.zeros((1,3))
  print(n["name"],n["parent"],np.round(n["transform"][9:],2),np.ptp(X,0).round(2),sorted({str(p.get("texture")) for p in n["parts"]}))
print(M[0]["rig"]["weapons"],M[1]["rig"]["weapons"],M[1]["rig"]["wheels"])
