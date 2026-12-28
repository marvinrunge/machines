"""ecken.py <ID> <node> [min area]: the flat faces of the overhauled mesh (area, normal, corners), y >= 0 side only"""
import json,sys,numpy as np
m=json.load(open(f"C:/Projekte/machines/classic/remake/models/red/{sys.argv[1]}.json")); A0=float(sys.argv[3]) if len(sys.argv)>3 else .3
for n in m["rig"]["nodes"]:
    if n["name"]!=sys.argv[2]: continue
    for p in n["parts"]:
        t=np.array(p["positions"],float).reshape(-1,3,3); c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); a=np.linalg.norm(c,axis=1)/2; k=a>1e-6; t,c,a=t[k],c[k],a[k]; u=c/(2*a[:,None]); G={}
        for i in range(len(t)): G.setdefault((*u[i].round(1)+0.,round(float(u[i]@t[i,0]),1)),[]).append(i)
        print("##",p.get("texture"),len(t))
        for key,I in sorted(G.items(),key=lambda x:-a[x[1]].sum()):
            s=a[I].sum(); q=np.unique(t[I].reshape(-1,3).round(2),axis=0)
            if s>=A0 and q[:,1].max()>-.02: print(round(s,1),key[:3],[tuple(map(float,v)) for v in q[:12]],"+%d"%(len(q)-12) if len(q)>12 else "")
