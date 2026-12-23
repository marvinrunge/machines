import json,sys,numpy as np
m=json.load(open(sys.argv[1])); r=m["rig"]; N=r["nodes"]; print([k for k in m],[k for k in r],{k:(v if not isinstance(v,(list,dict)) else len(v)) for k,v in r.items()})
print("animations",{k:(list(v)[:6] if isinstance(v,dict) else type(v).__name__) for k,v in r.get("animations",{}).items()})
W=[]
for i,n in enumerate(N):
    T=np.array(n["transform"],float); R=T[:9].reshape(3,3); t=T[9:]; p=n.get("parent",-1)
    A=np.eye(4); A[:3,:3]=R; A[:3,3]=t; W.append(A if p is None or p<0 else W[p]@A)
    P=[np.array(q["positions"]).reshape(-1,3) for q in n["parts"]]; P=np.concatenate(P) if P else None
    print(i,n["name"],"p",p,"t",t.round(2).tolist(),"w",W[-1][:3,3].round(2).tolist(),"" if P is None else ("tris %d"%(len(P)//3 if "indices" not in n["parts"][0] else sum(len(q["indices"]) for q in n["parts"])//3),P.min(0).round(2).tolist(),P.max(0).round(2).tolist(),[q["texture"] for q in n["parts"]][:3]),{k:v for k,v in n.items() if k not in("name","parent","transform","parts","sprites","spinners")})
