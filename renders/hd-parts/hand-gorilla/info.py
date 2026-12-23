"""info.py <json>: nodes, parents, places, triangles, boxes, animations"""
import json,sys,numpy as np
m=json.load(open(sys.argv[1],encoding="utf8"));N=m["rig"]["nodes"];W=[]
for i,n in enumerate(N):
    t=np.array(n["transform"],float);M=np.eye(4);M[:3,0],M[:3,1],M[:3,2],M[:3,3]=t[:3],t[3:6],t[6:9],t[9:];p=n["parent"];W.append(W[p]@M if 0<=p<i else M)
    c=sum(len(q["indices"])//3 for q in n.get("parts")or[]);P=np.concatenate([np.array(q["positions"],float).reshape(-1,3) for q in n["parts"]]) if c else None
    print(i,n["name"],"<",p,"tri",c,"at",W[i][:3,3].round(2).tolist(),"" if abs(W[i][:3,:3]-np.eye(3)).max()<.01 else "rot "+str(W[i][:3,:3].round(2).tolist()),"" if P is None else f"box {P.min(0).round(2).tolist()} {P.max(0).round(2).tolist()}",sorted({(q.get("texture") or str((q.get("maps") or {}).get("albedo"))).split("/")[-2 if q.get("maps") else -1] for q in n.get("parts") or []}))
print({k:v for k,v in m["rig"].items() if k not in("nodes","animations")}.keys() if 1 else 0)
for k,a in m["rig"]["animations"].items(): print(k,{q:(v if not isinstance(v,list) else len(v)) for q,v in a.items()},[N[t["node"]]["name"] for t in a["tracks"]], [len(t["samples"]) for t in a["tracks"]][:3])
