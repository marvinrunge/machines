import json,numpy as np,sys
C="C:/Projekte/machines/classic/"
for d,i in (("remake","AGGRESSOR_4_BALLISTA_LR_MULTI_LAUNCHER2_X2"),("remake","AGGRESSOR_3_BALLISTA_T_MULTI_LAUNCHER1"),("remake","AGGRESSOR_3_BALLISTA_T_VORTEX")):
    m=json.load(open(C+f"{d}/models/red/{i}.json"));print("##",i,list(m),list(m["rig"]))
    for n in m["rig"]["nodes"]:
        P=[np.array(p["positions"]).reshape(-1,3) for p in n["parts"]] 
        a=np.concatenate(P) if P else np.zeros((1,3))
        print(n["name"],n.get("parent"),"at",np.round(n["transform"][9:12],2),"min",a.min(0).round(2),"max",a.max(0).round(2),"tri",sum(len(p["indices"])//3 for p in n["parts"]),{(p.get("texture") or p.get("material")or"?") if not isinstance(p.get("material"),dict) else str(p["material"])[:60] for p in n["parts"]},[k for k in n if k not in("name","parent","transform","parts")])
