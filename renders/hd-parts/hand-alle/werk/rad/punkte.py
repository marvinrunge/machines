"""punkte.py <ID> <node> [merge]: corner points of the plain original (classic/models/red), triangles by index, per texture"""
import json,sys,numpy as np
m=json.load(open(f"C:/Projekte/machines/classic/models/red/{sys.argv[1]}.json"))
for n in m["rig"]["nodes"]:
    if n["name"]!=sys.argv[2]: continue
    for p in n["parts"]:
        t=np.array(p["positions"],float).reshape(-1,3); q,i=np.unique(t.round(2)+0.,axis=0,return_inverse=True); i=i.reshape(-1,3); i=i[(i[:,0]!=i[:,1])&(i[:,1]!=i[:,2])&(i[:,0]!=i[:,2])]
        print("#",p.get("texture","").split("/")[-1],len(i)," ".join(f"{k}:({a:g},{b:g},{c:g})" for k,(a,b,c) in enumerate(q)),"|"," ".join("-".join(map(str,x)) for x in i[:26]))
