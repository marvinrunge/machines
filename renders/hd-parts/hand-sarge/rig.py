"""rig.py <model.json>...  nodes, parents, places and boxes"""
import json,sys,numpy as np
for f in sys.argv[1:]:
    m=json.load(open(f,encoding="utf8")); N=m["rig"]["nodes"]; W=[]
    print("==",f.split("/")[-1],"keys",list(m.keys()),"rig",list(m["rig"].keys()), "clips",[a.get("name") if isinstance(a,dict) else a for a in m["rig"].get("animations",m["rig"].get("clips",[]))][:9])
    for i,n in enumerate(N):
        t=np.array(n["transform"]); w=t[9:]; 
        R=t[:9].reshape(3,3)
        if n["parent"]>=0: A,b=W[n["parent"]]; w=A.T@w+b if 0 else w@A+b; R=R@A
        W.append((R,w)); print(i,n["name"],"<",n["parent"],"at",w.round(3),"" if np.allclose(R,np.eye(3),atol=1e-3) else "TURN "+str(R.round(2).tolist()),[k for k in n if k not in("name","parent","transform","parts") and n[k]])
        for p in n["parts"]:
            P=np.array(p["positions"]).reshape(-1,3); print("    ",len(p["indices"])//3,(p.get("maps",{}).get("albedo") or p["texture"]).split("textures/")[-1],P.min(0).round(2),P.max(0).round(2),[k for k in p if k not in("texture","diffuse","ambient","emissive","positions","normals","uvs","indices","maps")])
