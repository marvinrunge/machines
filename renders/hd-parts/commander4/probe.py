# Trial: the Commander 4 with the Knight 4's HD launcher (without its tail fins) and hover pods, hull still the Overhauled one.
import json, copy, numpy as np
M="C:/Projekte/machines/classic/%s/models/red/%s.json"; K="AGGRESSOR_4_KNIGHT_LR_MULTI_LAUNCHER3_X2"; C="ADMINISTRATOR_4_COMMANDER_LR_MULTI_LAUNCHER5_X2"
L=lambda s,i: json.load(open(M%(s,i))); kr,kb,m=L("remake",K),L("built",K),L("remake",C)
def pts(n): return np.concatenate([np.array(p["positions"]).reshape(-1,3) for p in n["parts"]])
def body(n): P=pts(n); return P[P[:,0]>=-1.31]
def comps(P,I):
    par=list(range(len(P)))
    def f(a):
        while par[a]!=a: par[a]=par[par[a]]; a=par[a]
        return a
    seen={}
    for i,p in enumerate(P.round(3)): par[f(i)]=f(seen.setdefault(tuple(p),i))
    for t in I: par[f(t[0])]=f(t[1]); par[f(t[1])]=f(t[2])
    return np.array([f(i) for i in range(len(P))])
def take(src,a,b,fins):
    out=[]
    for p in copy.deepcopy(src["parts"]):
        P=np.array(p["positions"]).reshape(-1,3); I=np.array(p["indices"]).reshape(-1,3); N=np.array(p["normals"]).reshape(-1,3)
        if fins:
            g=comps(P,I); far={k for k in set(g) if P[g==k][:,0].min()<-1.5}; I=I[[g[t[0]] not in far for t in I]]
        s=(b.max(0)-b.min(0))/(a.max(0)-a.min(0)); U=np.array(p["uvs"]).reshape(-1,2); J=I.ravel(); P=(P[J]-a.min(0))*s+b.min(0); N=N[J]/s; p["uvs"]=U[J].ravel().tolist(); I=np.arange(len(J)).reshape(-1,3); N/=np.linalg.norm(N,axis=1,keepdims=True)
        p["positions"]=P.round(6).ravel().tolist(); p["normals"]=N.round(6).ravel().tolist(); p["indices"]=I.ravel().tolist(); out.append(p); print(len(I),"triangles",s.round(3))
    return out
kn,k0,cn=kb["rig"]["nodes"],kr["rig"]["nodes"],m["rig"]["nodes"]
for c,k,fins in((9,8,1),(10,9,1),(7,6,0),(8,7,0)):
    assert cn[c]["name"][:4]==kn[k]["name"][:4]; cn[c]["parts"]=take(kn[k],body(k0[k]) if fins else pts(k0[k]),pts(cn[c]),fins)
json.dump(m,open(M%("built",C),"w"),separators=(",",":"))
