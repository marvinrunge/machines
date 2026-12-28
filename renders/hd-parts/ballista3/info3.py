import json,numpy as np
C="C:/Projekte/machines/classic/remake/models/red/"
for k,g in(("MULTI_LAUNCHER1","mult1.cdf"),("VORTEX","gun")):
  m=json.load(open(C+"AGGRESSOR_3_BALLISTA_T_%s.json"%k))
  for n in m["rig"]["nodes"]:
    if n["name"]==g:
      print(k,n["spinners"],n["sprites"])
      for p in n["parts"]:
        X=np.array(p["positions"]).reshape(-1,3); print({a:b for a,b in p.items() if not isinstance(b,list)},len(p["indices"])//3,X.min(0).round(2),X.max(0).round(2))
