import json,glob,numpy as np
C="C:/Projekte/machines/classic/"
def X(n): return np.concatenate([np.array(q["positions"]).reshape(-1,3) for q in n["parts"]])
def nodes(p): return {n["name"]:n for n in json.load(open(p))["rig"]["nodes"]}
a=nodes(C+"remake/models/red/SPY_LOCATOR_3.json"); b=nodes(C+"remake/models/red/SPY_LOCATOR_5.json")
for k in ("r_hv","l_hv","hip"):
    A,B=X(a[k]),X(b[k]); print(k,A.shape,B.shape)
    if A.shape==B.shape:
        for ax in range(3): print(" axis",ax,"fit",np.polyfit(A[:,ax],B[:,ax],1).round(3),"resid",np.abs(np.polyval(np.polyfit(A[:,ax],B[:,ax],1),A[:,ax])-B[:,ax]).max().round(3))
A,B=X(a["r_hv"]),X(a["l_hv"])
from itertools import product
print("mirror r/l",np.abs(np.sort(A[:,1])+np.sort(B[:,1])[::-1]).max().round(3))
ref=X(a["r_hv"]); r=np.ptp(ref,0)
for p in sorted(glob.glob(C+"remake/models/red/*.json")):
    try: m=json.load(open(p))
    except Exception: continue
    for n in (m.get("rig") or {}).get("nodes",[]):
        if "hv" in n["name"] and n["parts"]:
            Q=X(n); print(p.split("/")[-1].split("\\")[-1],n["name"],"tri",len(Q)//3,"size",np.ptp(Q,0).round(2),"same count" if Q.shape==ref.shape else "")
# loose parts of heads
def loose(n):
    out=[]
    for q in n["parts"]:
        P=np.array(q["positions"]).reshape(-1,3); T=P.reshape(-1,3,3); key={}; par=list(range(len(T)))
        def f(i):
            while par[i]!=i: i=par[i]
            return i
        for i,t in enumerate(T):
            for v in t:
                k=tuple(v.round(3)); 
                if k in key: par[f(i)]=f(key[k])
                else: key[k]=i
        g={}
        for i in range(len(T)): g.setdefault(f(i),[]).append(i)
        for ids in g.values(): Q=T[ids].reshape(-1,3); out.append((len(ids),Q.min(0).round(2).tolist(),Q.max(0).round(2).tolist(),q["texture"].split("/")[-1]))
    return sorted(out,key=lambda x:-x[0])
for t,m in (("spy3",a),("spy5",b),("geo3",nodes(C+"remake/models/red/GEO_LOCATOR_3.json"))):
    for k,n in m.items():
        if n["parts"]:
            print(t,k)
            for o in loose(n)[:22]: print("   ",*o)
