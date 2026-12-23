# The Commander 5's pulse cannon: its glowing core (a plain six-sided prism behind the ribs, 16 faces) gets its own small
# picture: at the muzzle the original's (mach_b: a white star with balls of light above and below in dark blue glass),
# between the ribs blue above and white below, as on the original (user 2026-12-21: "Original da drauf ... leuchten
# lassen, auch zwischen den Rippen"). Run again after any rebuild of the cannon; then flat_parts.py.
import bpy, json, os, sys, numpy as np
R="C:/Projekte/machines/classic/"; F="meshy/textures/administrator-5-commander-pulse-core/"; T=R+F; os.makedirs(T,exist_ok=True)
def load(p):
    i=bpy.data.images.load(p); w,h=i.size; return np.array(i.pixels[:],np.float32).reshape(h,w,4)[::-1].copy()
def save(a,p,data=False):
    h,w=a.shape[:2]; o=bpy.data.images.new("o",w,h); 
    if data: o.colorspace_settings.name="Non-Color"
    o.pixels.foreach_set(np.concatenate([a,np.ones((h,w,1),np.float32)],-1).astype(np.float32)[::-1].ravel()); o.filepath_raw=p; o.file_format="PNG"; o.save()
src=load(R+"hd/models/texture4/mach_b.png")[...,:3]; h,w=src.shape[:2]; print("RESULT source",w,h)
def pick(u,v):
    x=np.clip(u*w-.5,0,w-1.01); y=np.clip(v*h-.5,0,h-1.01); a=x.astype(int); b=y.astype(int); fx=(x-a)[...,None]; fy=(y-b)[...,None]
    return (src[b,a]*(1-fx)+src[b,a+1]*fx)*(1-fy)+(src[b+1,a]*(1-fx)+src[b+1,a+1]*fx)*fy
N=1024; pic=np.zeros((N,N,3),np.float32)
gy,gx=np.mgrid[0:N,0:N//2]; s=(gx+.5)/(N//2)*2-1; t=1-(gy+.5)/N*2     # s: across (-1 = y+), t: up
U0,V0,V1=.9385,.258,.3745                                              # the middle, the outer and the inner end of the half picture
r2=lambda q:np.sqrt(q*q+.0009)                                          # both halves alike, soft over the middle
pic[:,:N//2]=pick(U0+r2(s)*.042,V1-r2(t)*(V1-V0-.004))
for _ in range(10):                                                     # the source is only 120 texels high here
    for ax in 0,1: pic[:,:N//2]=(np.roll(pic[:,:N//2],1,ax)+pic[:,:N//2]*2+np.roll(pic[:,:N//2],-1,ax))/4
save(pic[:,:N//2],os.path.dirname(os.path.abspath(sys.argv[sys.argv.index("-P")+1]))+"/muendung.png")
front=pic[:,:N//2]; lum=front.max(-1,keepdims=True)
emi=np.zeros_like(pic); sat=np.clip((lum-.08)/.92,0,1)
grey=front.min(-1,keepdims=True)/np.maximum(lum,1e-3)                  # white light stays white, blue is made a clear blue
emi[:,:N//2]=(np.array([.86,.95,1.])*grey**5+np.array([.02,.27,1.])*(1-grey**5))*sat**(1.1+1.1*np.clip((grey-.55)/.45,0,1))
rng=np.random.default_rng(3); cloud=np.zeros((N,N//2))
for k,a in((4,.5),(9,.3),(17,.2)):
    g=rng.random((k+1,k+1)); X=(gx+.5)/(N//2)*k; Y=(gy+.5)/N*k; i,j=Y.astype(int),X.astype(int); f=lambda q:q*q*(3-2*q); y,x=f(Y-i),f(X-j)
    cloud+=a*((g[i,j]*(1-x)+g[i,j+1]*x)*(1-y)+(g[i+1,j]*(1-x)+g[i+1,j+1]*x)*y)
up=np.clip((t-.02)/.03+.5,0,1)[...,None]                               # above the widest edge blue, below white
emi[:,N//2:]=(np.array([.04,.34,1.])*up+np.array([.86,.95,1.])*(1-up))*(.72+.5*cloud[...,None]).clip(0,1.05)
emi=emi.clip(0,1)
alb=emi*.45; alb[:,:N//2]=np.maximum(alb[:,:N//2],front*.45)
save(alb,T+"albedo.png"); save(emi,T+"emission.png"); save(np.tile(np.array([1,.35,0],np.float32),(64,64,1)),T+"orm.png",True)
maps={k:F+k+".png" for k in("albedo","emission","orm")}
for race in "red","blue","green","yellow":
    for i in "ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2","ADMINISTRATOR_5_COMMANDER_L_PULSE_CANNON_R_SUPERCHARGE_SUPER":
        path=R+f"built/models/{race}/{i}.json"
        if not os.path.exists(path): continue
        m=json.load(open(path)); done=0
        for n in m["rig"]["nodes"]:
            if n["name"]!="recoil" or any((p.get("maps") or {}).get("albedo")==maps["albedo"] for p in n["parts"]): continue
            p=n["parts"][0]; ix=np.array(p["indices"]).reshape(-1,3); P=np.array(p["positions"]).reshape(-1,3); O=np.array(p["normals"]).reshape(-1,3); V=np.array(p["uvs"]).reshape(-1,2)
            tri=P[ix]; core=(V[ix][...,1].min(1)>.97)&(V[ix][...,1].max(1)<.999)&(V[ix][...,0].max(1)<.14); assert core.sum()==16,core.sum()
            q=ix[core].ravel(); a,b=P[q],O[q]; f=np.repeat(np.linalg.norm(np.diff(tri[core][...,0],axis=1),axis=1)<1e-4,3)&(a[:,0]>1.6)
            ym,zm=abs(a[:,1]).max(),abs(a[:,2]).max()
            uv=np.stack([np.where(f,(.5-a[:,1]/ym/2)*.5,.5+.02+a[:,0]/1.66*.46),.5-a[:,2]/zm*.498],1)
            new=dict(p); new.update(positions=a.round(5).ravel().tolist(),normals=b.round(5).ravel().tolist(),uvs=uv.round(5).ravel().tolist(),indices=list(range(len(q))),maps=dict(maps),emissionEnergy=3.0)
            if "ao" in p: new.pop("ao")
            r=ix[~core].ravel(); p["positions"]=P[r].ravel().tolist(); p["normals"]=O[r].ravel().tolist(); p["uvs"]=V[r].ravel().tolist(); p["indices"]=list(range(len(r)))
            n["parts"].append(new); done+=1
        json.dump(m,open(path,"w"),separators=(",",":")); print("RESULT",race,i[27:],"cores",done)
