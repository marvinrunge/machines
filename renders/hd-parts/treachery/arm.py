import json, numpy as np
C="C:/Projekte/machines/classic/"; ID="ADMINISTRATOR_4_COMMANDER_L_MULTI_LAUNCHER5_R_TREACHERY"
for d in ("built/models/red/","models/red/"):
    N=json.load(open(C+d+ID+".json"))["rig"]["nodes"]
    def M(v): m=np.eye(4); m[:3,0],m[:3,1],m[:3,2],m[:3,3]=v[0:3],v[3:6],v[6:9],v[9:12]; return m
    def w(i): p=N[i]["parent"]; return (w(p) if 0<=p<len(N) and p!=i else np.eye(4))@M(N[i]["transform"])
    g=next(i for i,n in enumerate(N) if n["name"]=="r_gun"); inv=np.linalg.inv(w(g))
    for i,n in enumerate(N):
        for k,p in enumerate(n["parts"]):
            t=np.array(p["positions"],float).reshape(-1,3); t=(inv@w(i)@np.c_[t,np.ones(len(t))].T).T[:,:3]
            if (t.max(0)>[-.8,-.45,-.7]).all() and (t.min(0)<[.9,.75,.7]).all():
                q=t.reshape(-1,3,3); c=q[((q.min(1)<[.9,.75,.7])&(q.max(1)>[-.8,-.45,-.7])).all(1)].reshape(-1,3)
                if len(c): print(d,i,n["name"],k,p.get("texture"),p.get("maps",""),len(q),"all",t.min(0).round(2),t.max(0).round(2),"inside",c.min(0).round(2),c.max(0).round(2))
