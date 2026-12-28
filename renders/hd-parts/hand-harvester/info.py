import json,sys,numpy as np
for f in sys.argv[1:]:
    m=json.load(open(f)); N=m["rig"]["nodes"]; W=[]; print(f.split("/")[-1], list(m), list(m["rig"]), {k:len(v["tracks"]) for k,v in m["rig"]["animations"].items()})
    for i,n in enumerate(N):
        t=np.array(n["transform"],float); M=np.eye(4); M[:3,0],M[:3,1],M[:3,2],M[:3,3]=t[:3],t[3:6],t[6:9],t[9:]; W.append(W[n["parent"]]@M if n["parent"]>=0 else M)
        P=[np.array(p["positions"]).reshape(-1,3) for p in n["parts"]]; s=""
        if P: P=np.concatenate(P); s=f"{P.min(0).round(2)} {P.max(0).round(2)} n{len(P)} "+str({p.get('texture','').split('/')[-1] for p in n['parts']})
        print(i,n["name"],n["parent"],t[9:].round(3),"R" if abs(t[:9]-np.eye(3).ravel()).max()>1e-3 else "", "W",W[-1][:3,3].round(2),s, "spr",len(n.get("sprites",[])),"spin",len(n.get("spinners",[])))
