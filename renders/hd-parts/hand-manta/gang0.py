import json, numpy as np
m=json.load(open("C:/Projekte/machines/classic/models/red/AGGRESSOR_5_NINJA_L_MULTI_LAUNCHER7_T_GORILLA_PUNCH_R_MULTI_LAUNCHER7.json",encoding="utf8"));N=m["rig"]["nodes"];A=m["rig"]["animations"]
def mat(t):
    t=np.array(t,float);M=np.eye(4)
    M[:3,0],M[:3,1],M[:3,2],M[:3,3]=t[:3],t[3:6],t[6:9],t[9:];return M
ix={n["name"]:i for i,n in enumerate(N)}
def L(anim,f):
    R=[mat(n["transform"]) for n in N]
    if anim:
        for t in A[anim]["tracks"]:
            R[t["node"]]=mat(t["samples"][min(f,len(t["samples"])-1)])
    return R
def W(R,i): return (W(R,N[i]["parent"]) if N[i]["parent"]>=0 else np.eye(4))@R[i]
for a in A:
    print(a,A[a]["duration"],len(A[a]["tracks"][0]["samples"]),{k:v for k,v in A[a].items() if k not in("tracks","duration")})
R=L(None,0)
for n in ("hip","hip_old","r_thigh","r_shin","r_toe","waist","head"): print(n,W(R,ix[n])[:3,3].round(2),W(R,ix[n])[:3,:3].round(2).tolist())
n=len(A["walk"]["tracks"][0]["samples"])
for f in range(0,n,2):
    R=L("walk",f);print(f,*[str(W(R,ix[q])[:3,3].round(2)) for q in ("hip_old","r_shin","r_toe","l_toe")],np.degrees(np.arcsin(-W(R,ix["r_toe"])[2,0])).round(),np.degrees(np.arcsin(-W(R,ix["r_shin"])[2,0])).round())
print(m["rig"]["eye"],m["rig"]["upperBody"],m["rig"]["faceplate"],str(m["rig"]["idle"])[:200])
