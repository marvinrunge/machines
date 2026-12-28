"""rotation of each node against its rest: axis (node's own space) and range per animation, with the frame of the extreme"""
import json,sys,numpy as np
m=json.load(open(sys.argv[1],encoding="utf8"));N=m["rig"]["nodes"];A=m["rig"]["animations"]
def mat(t): t=np.array(t,float); M=np.eye(4);M[:3,0],M[:3,1],M[:3,2],M[:3,3]=t[:3],t[3:6],t[6:9],t[9:];return M
R0={i:mat(n["transform"]) for i,n in enumerate(N)}
for t in A["rest"]["tracks"]:
    d=np.abs(mat(t["samples"][0])-R0[t["node"]]).max()
    if d>.01: print("rest differs",N[t["node"]]["name"],round(d,2))
for i,n in enumerate(N):
    o=[]
    for k,a in A.items():
        for t in a["tracks"]:
            if t["node"]!=i: continue
            w=[];ax=[];mv=0
            for s in t["samples"]:
                M=mat(s);R=R0[i][:3,:3].T@M[:3,:3];an=np.degrees(np.arccos(np.clip((np.trace(R)-1)/2,-1,1)));w.append(an);mv=max(mv,np.abs(M[:3,3]-R0[i][:3,3]).max())
                v=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]]);ax.append(v/max(1e-9,np.linalg.norm(v)))
            j=int(np.argmax(w)); o.append(f"{k[:9]}:{w[j]:.0f}@{j}{ax[j].round(1).tolist() if w[j]>3 else ''}"+(f" mv{mv:.2f}" if mv>.02 else ""))
    if o: print(n["name"]," ".join(o))
