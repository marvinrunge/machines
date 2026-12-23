import json,sys,numpy as np
C="C:/Projekte/machines/classic/"
for f in sys.argv[1:]:
    m=json.load(open(C+f)); print("==",f,m.keys(), m["rig"].keys())
    ns=m["rig"]["nodes"]; T={}
    W=[]
    for i,n in enumerate(ns):
        t=np.array(n["transform"]).reshape(4,3) if len(n["transform"])==12 else None
        R,o=t[:3].T,t[3]
        p=n.get("parent",-1)
        if isinstance(p,str): p=[k["name"] for k in ns].index(p) if p else -1
        if p is not None and p>=0: Rp,op=W[p]; R,o=Rp@R,Rp@o+op
        W.append((R,o))
        P=np.concatenate([np.array(q["positions"]).reshape(-1,3) for q in n["parts"]]) if n["parts"] else np.zeros((1,3))
        V=P@R.T+o; tri=sum(len(q["indices"])//3 for q in n["parts"])
        tx=sorted({q["texture"].split("/")[-1] for q in n["parts"]})
        print(i,n["name"],"par",ns[p]["name"] if p is not None and p>=0 else "-",tri,"local",np.ptp(P,0).round(2),"min",V.min(0).round(2),"max",V.max(0).round(2),"piv",o.round(2),tx,"spin",len(n.get("spinners") or []),"spr",len(n.get("sprites") or []))
    a=m["rig"].get("animations") or m.get("animations"); 
    for c in a or []: print("anim",{k:(v if not isinstance(v,(list,dict)) else len(v)) for k,v in c.items()} if isinstance(c,dict) else c)
