"""Trial fit: Builder 3's finished arms, claws and eye box on the Behemoth 4's rig. Segment = pivot to next pivot, frame from its rest pose."""
import json,numpy as np
C="C:/Projekte/machines/classic/"; ID="CONSTRUCTOR_4_BEHEMOTH"
m=json.load(open(C+f"remake/models/red/{ID}.json")); b=json.load(open(C+"built/models/red/CONSTRUCTOR_3_BUILDER.json"))
def idx(M): return {n["name"]:n for n in M["rig"]["nodes"]}
def world(M):
    W=[]
    for n in M["rig"]["nodes"]:
        t=np.array(n["transform"]).reshape(4,3); R,o=t[:3].T,t[3]; p=n["parent"]
        if p>=0: R,o=W[p][0]@R,W[p][0]@o+W[p][1]
        W.append((R,o))
    return {n["name"]:w for n,w in zip(M["rig"]["nodes"],W)}
N,E,Wn,We=idx(m),idx(b),world(m),world(b)
for a in m["rig"]["animations"].values():
    for t in a["tracks"]:
        s=np.array(t["samples"]); print(m["rig"]["nodes"][t["node"]]["name"],"origin range",s[:,9:12].min(0).round(2),s[:,9:12].max(0).round(2),"keys",len(s))
def pts(n,W): return np.concatenate([np.array(p["positions"]).reshape(-1,3) for p in n["parts"]])@W[0].T+W[1]
def frame(d,up=np.array([0,0,1.])):
    x=d/np.linalg.norm(d); y=np.cross(up,x); y/=np.linalg.norm(y); return np.stack([x,y,np.cross(x,y)],1)
def tip(M,W,c): # gripper direction: mean of the claw tips
    return np.mean([pts(M[k],W[k])[pts(M[k],W[k])[:,0].argmax()] for k in c],0)
rep=[]
for s in "rl":
    # builder ends of each piece
    for tgt,src,tn,sn in ((s+"_arm02",s+"_arm01",s+"_arm03",s+"_arm02"),(s+"_arm03",s+"_arm02",None,None)):
        T,S=Wn[tgt],We[src]
        claws=(s+"_clawT",s+"_clawB")
        P0,P1=T[1],(Wn[tn][1] if tn else np.mean([Wn[c][1] for c in claws],0))
        q=pts(E[src],S)
        # use the shell's own long axis ends (mean of the vertices near each end), builder pivots sit off-axis
        x=q[:,0]; lo,hi=x.min(),x.max(); L=hi-lo
        A=q[x<lo+.12*L].mean(0); B=q[x>hi-.12*L].mean(0)
        o=pts(N[tgt],T); xo=o[:,0]; l2,h2=xo.min(),xo.max(); K=h2-l2
        P0=o[xo<l2+.15*K]; P0=(P0.min(0)+P0.max(0))/2; P1=o[xo>h2-.15*K]; P1=(P1.min(0)+P1.max(0))/2
        k=np.linalg.norm(P1-P0)/np.linalg.norm(B-A); R=frame(P1-P0)@frame(B-A).T; rep.append((tgt,"scale",round(k,2)))
        def put(M_,W_,name,TW,out,k=k,R=R,A=A,P0=P0):
            res=[]
            for p in E[name]["parts"]:
                p=json.loads(json.dumps(p)); v=np.array(p["positions"]).reshape(-1,3)@W_[0].T+W_[1]; nn=np.array(p["normals"]).reshape(-1,3)@W_[0].T
                v=((v-A)*k)@R.T+P0; p["positions"]=((v-TW[1])@TW[0]).round(5).ravel().tolist(); p["normals"]=(nn@R.T@TW[0]).round(4).ravel().tolist(); res.append(p)
            N[out]["parts"]=res
        ob=np.ptp(o,0)
        put(None,S,src,T,tgt); nb=np.ptp(pts(N[tgt],T),0); rep.append((tgt,"old box",ob.round(2),"new",nb.round(2)))
        if not tn:
            for c in claws: put(None,We[c],c,Wn[c],c); print(c,"tip x",pts(N[c],Wn[c])[:,0].max().round(2))
# eye box, same size
f=json.loads(json.dumps(E["fplat"]));
for p in f["parts"]: pass
N["fplat"]["parts"]=f["parts"]; N["fplat"]["sprites"]=N["fplat"].get("sprites")
for r in rep: print(*r)
json.dump(m,open("probe.json","w"),separators=(",",":"))
# hull alone: all nodes but hip emptied, box corners kept so the camera stands as before
import sys
n=json.load(open(C+f"remake/models/red/{ID}.json"))
keep=("hip",)
for o in [n,*n["rig"]["nodes"]]:
    o["sprites"]=[]; o["spinners"]=[]
    if o.get("name") in keep: continue
    out=[]
    for p in o["parts"] or []:
        P=np.array(p["positions"]).reshape(-1,3); a_,b_=P.min(0),P.max(0); q=json.loads(json.dumps(p)); q["positions"]=[*a_]*3+[*b_]*3; q["normals"]=[0,0,1]*6; q["indices"]=list(range(6))
        if q.get("uvs"): q["uvs"]=[0.]*12
        out.append(q)
    if o is not n: o["parts"]=out
json.dump(n,open("nackt.json","w"),separators=(",",":"))
h=[x for x in n["rig"]["nodes"] if x["name"]=="hip"][0]
for p in h["parts"]:
    P=np.array(p["positions"]).reshape(-1,3); print(p["texture"],len(p["indices"])//3,P.min(0).round(2),P.max(0).round(2))
