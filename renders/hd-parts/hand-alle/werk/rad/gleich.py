"""Rebuilt machines against the ones before (rad/alt-rot): the same nodes, places, triangles, sprites, spinners.   gleich.py <ID>..."""
import json,sys,numpy as np
H="C:/Projekte/machines/"
for i in sys.argv[1:]:
    a,b=(json.load(open(f)) for f in (H+f"renders/hd-parts/rad/alt-rot/{i}.json",H+f"classic/built/models/red/{i}.json")); A,B=a["rig"]["nodes"],b["rig"]["nodes"]; bad=[]
    if [n["name"] for n in A]!=[n["name"] for n in B]: bad.append("nodes")
    for x,y in zip(A,B):
        f=lambda n:sum(len(p["indices"])//3 for p in n["parts"]); e=lambda n:np.concatenate([np.array(p["positions"],float).reshape(-1,3) for p in n["parts"]]) if f(n) else np.zeros((1,3))
        d=max(np.abs(e(x).min(0)-e(y).min(0)).max(),np.abs(e(x).max(0)-e(y).max(0)).max())
        if f(x)!=f(y) or d>.01 or not np.allclose(x["transform"],y["transform"],atol=1e-3) or len(x.get("sprites",[]))!=len(y.get("sprites",[])) or len(x.get("spinners",[]))!=len(y.get("spinners",[])): bad.append((x["name"],f(x),f(y),round(float(d),3),len(x.get("spinners",[])),len(y.get("spinners",[]))))
    k=[json.dumps({q:v for q,v in m["rig"].items() if q!="nodes"},sort_keys=True) for m in (a,b)]
    print(i,"same" if not bad and k[0]==k[1] else (bad,"rig differs" if k[0]!=k[1] else ""),"lack" if '"lack"' in json.dumps(b) else "")
