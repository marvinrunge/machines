"""node table of a model: liste.py <json>..."""
import json,sys,numpy as np
for f in sys.argv[1:]:
    m=json.load(open(f,encoding="utf8"));r=m["rig"];N=r["nodes"];print("##",f.split("/")[-2:],{k:(v if len(str(v))<260 else str(type(v))+str(len(v))) for k,v in {**m,**r}.items() if k not in("nodes","rig")})
    for i,n in enumerate(N):
        x=[k for k in n if k not in("name","parent","transform","parts") and n[k]]
        print(i,n["name"],"<",n["parent"],np.round(n["transform"][9:],3).tolist(),"" if np.allclose(n["transform"][:9],np.eye(3).ravel(),atol=1e-3) else "R"+str(np.round(n["transform"][:9],2).tolist()),{k:str(n[k])[:160] for k in x})
        for p in n["parts"]:
            q=np.array(p["positions"],float).reshape(-1,3);mp=p.get("maps") or {};print("     ",(mp.get("albedo") or p.get("texture") or "?").replace("meshy/textures/",""),len(p["indices"])//3,q.min(0).round(3).tolist(),q.max(0).round(3).tolist(),"GLOW%s"%p.get("emissionEnergy") if "emission" in mp else "","lack" if "lack" in mp else "")
