"""The large flat faces of the body nodes in world metres: normal, area, corners."""
import json,sys,re,numpy as np
sys.path.insert(0,"C:/Projekte/machines/renders/hd-parts/labtech2")
from nackt import world
C="C:/Projekte/machines/classic/remake/models/red/"
for t in sys.argv[1:]:
    m=json.load(open(C+t+".json")); T=world(m); print("=====",t)
    for n,(R,o) in zip(m["rig"]["nodes"],T):
        if re.search(r"_arm|_wrt|_fin|fplat|_w\d|_tr[xs]|cdf",n["name"]): continue
        for p in n["parts"]:
            P=(np.array(p["positions"]).reshape(-1,3)[p["indices"]]@R.T+o).reshape(-1,3,3); N=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); a=np.linalg.norm(N,axis=1)/2; N=N/np.maximum(a,1e-9)[:,None]/2
            G={}
            for q,k,s in zip(P,N,a):
                if s<.004: continue
                key=next((g for g in G if np.dot(g[:3],k)>.995 and abs(np.dot(k,q[0])-g[3])<.03),None)
                if key is None: key=(*k,float(np.dot(k,q[0]))); G[key]=[]
                G[key].append((q,s))
            print("--",n["name"],p["texture"].split("/")[-1])
            for g,l in sorted(G.items(),key=lambda x:-sum(s for _,s in x[1]))[:14]:
                s=sum(s for _,s in l)
                if s<.05: continue
                V=np.unique(np.concatenate([q for q,_ in l]).round(2),axis=0)
                if len(V)>9: 
                    c=V.mean(0); V=V[np.argsort(-np.linalg.norm(V-c,axis=1))[:8]]
                print("  n",np.round(g[:3],2).tolist(),"A %.2f"%s,V.tolist())
