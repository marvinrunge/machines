import json,numpy as np
ID="ADMINISTRATOR_3_OVERSEER_LR_PULSE_RIFLE_X2"
def load(k): return json.load(open(f"classic/{k}/models/red/{ID}.json"))["rig"]["nodes"]
def world(N,i):
    M=np.eye(4)
    while i>=0:
        t=np.array(N[i]["transform"],float); T=np.eye(4)
        T[:3,:3]=t[:9].reshape(3,3).T if t.size==12 else 0; T[:3,3]=t[9:12]; M=T@M; i=N[i]["parent"]
    return M
def tri(N,i,to):
    P=np.concatenate([np.array(p["positions"]).reshape(-1,3) for p in N[i]["parts"]]); M=np.linalg.inv(world(N,to))@world(N,i)
    return (P@M[:3,:3].T+M[:3,3]).reshape(-1,3,3)
for k in("remake","built"):
    N=load(k); B=tri(N,21,21); G=tri(N,24,21); H=tri(N,25,21); 
    r=np.random.default_rng(0); w=r.dirichlet([1,1,1],400); pts=np.einsum("kj,tjc->tkc",w,B).reshape(-1,3); pts=np.concatenate([pts,B.reshape(-1,3)])
    print(k,"body",pts.min(0).round(2),pts.max(0).round(2)); print(" r_gun",G.reshape(-1,3).min(0).round(2),G.reshape(-1,3).max(0).round(2)," l_gun",H.reshape(-1,3).min(0).round(2),H.reshape(-1,3).max(0).round(2))
    for z in np.arange(-.2,2.2,.2):
        s=pts[abs(pts[:,2]-z)<.1]
        if len(s): print("  z %.1f y %.2f..%.2f x %.2f..%.2f"%(z,s[:,1].min(),s[:,1].max(),s[:,0].min(),s[:,0].max()), " outer end x",*(s[s[:,1]>s[:,1].max()-.12][:,0].min().round(2),s[s[:,1]>s[:,1].max()-.12][:,0].max().round(2)))
