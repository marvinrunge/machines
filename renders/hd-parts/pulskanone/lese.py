import bpy,json,numpy as np
R="C:/Projekte/machines/classic/"; T=R+"meshy/textures/administrator-5-commander-l_gun-hand/"
def load(p):
    i=bpy.data.images.load(p); w,h=i.size; return np.array(i.pixels[:],np.float32).reshape(h,w,4)[::-1]
al=load(T+"albedo.png"); em=load(T+"emission.png"); H,W=al.shape[:2]; print("RESULT",W,H,"lit",(em[...,:3].max(-1)>.1).mean())
N=json.load(open(R+"built/models/red/ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2.json"))["rig"]["nodes"]
for k in(3,9):
    p=N[k]["parts"][0]; print("RESULT keys",[x for x in p if x not in("positions","normals","uvs")],{x:(p[x] if not isinstance(p[x],list) else (len(p[x]),p[x][:3])) for x in p if x not in("positions","normals","uvs","maps")})
    P=np.array(p["positions"]).reshape(-1,3,3);U=np.array(p["uvs"]).reshape(-1,3,2); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    w=np.random.default_rng(0).dirichlet([1,1,1],40); s=np.einsum("kj,tjc->tkc",w,U); x=np.clip((s*[W,H]).astype(int),0,[W-1,H-1]); lit=em[x[...,1],x[...,0],:3].max(-1).mean(1)
    for i in np.where(lit>.15)[0]: print("RESULT",k,i,"lit",lit[i].round(2),"n",n[i].round(1),"p",P[i].round(2).tolist(),"uv",U[i].round(3).tolist())
