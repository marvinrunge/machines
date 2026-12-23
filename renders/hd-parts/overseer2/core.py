# The pulse rifle's core: upper faces glow blue, lower ones white, the muzzle white in the middle (user 2026-12-21).
# Works from the paint before any glow repaint (pulse-albedo.jpg, pulse-emi.png beside this file).
import bpy,numpy as np,json
F="C:/Projekte/machines/renders/hd-parts/overseer2/"; T="C:/Projekte/machines/classic/meshy/textures/administrator-2-overseer-pulse/"
J="C:/Projekte/machines/classic/built/models/red/ADMINISTRATOR_2_OVERSEER_LR_PULSE_RIFLE_X2.json"
def load(p):
    i=bpy.data.images.load(p); w,h=i.size; return np.array(i.pixels[:],np.float32).reshape(h,w,4)[::-1].copy()
def save(a,p,f):
    h,w=a.shape[:2]; o=bpy.data.images.new("o",w,h); o.pixels.foreach_set(a[::-1].ravel()); o.filepath_raw=p; o.file_format=f; bpy.context.scene.render.image_settings.quality=95; o.save()
al=load(F+"pulse-albedo.jpg"); em=load(F+"pulse-emi.png"); H,W=al.shape[:2]; rgb=al[...,:3]
def spread(a,r,st):
    for ax in(0,1): a=sum(np.roll(a,s,ax) for s in range(-r,r+1,st))/(2*r//st+1)
    return a
k=np.clip(em[...,:3].max(-1)/.35,0,1); near=spread(k,60,6)
k=np.maximum(k,np.clip((rgb.min(-1)-.62)/.12,0,1)*np.clip((near-.12)/.1,0,1))
m=json.load(open(J)); p=m["rig"]["nodes"][11]["parts"][0]
P=np.array(p["positions"]).reshape(-1,3,3); U=np.array(p["uvs"]).reshape(-1,3,2)
Z=np.full((H,W),np.nan,np.float32); Y=Z.copy(); front=np.zeros((H,W),bool)
for t,u in zip(P,U):
    q=u*[W,H]-.5; x0,y0=np.floor(q.min(0)).astype(int)-1; x1,y1=np.ceil(q.max(0)).astype(int)+1
    gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); e1,e2=q[1]-q[0],q[2]-q[0]; d=e1[0]*e2[1]-e1[1]*e2[0]
    if abs(d)<1e-9: continue
    rx,ry=gx-q[0,0],gy-q[0,1]; b=(rx*e2[1]-ry*e2[0])/d; c=(e1[0]*ry-e1[1]*rx)/d; pad=.8/np.sqrt(abs(d))
    ok=(b>-pad)&(c>-pad)&(b+c<1+pad)&(gx>=0)&(gx<W)&(gy>=0)&(gy<H)
    n=np.cross(t[1]-t[0],t[2]-t[0]); n=abs(n[0])/max(np.linalg.norm(n),1e-9)
    gx,gy,b,c=gx[ok],gy[ok],b[ok],c[ok]
    Z[gy,gx]=t[0,2]+b*(t[1,2]-t[0,2])+c*(t[2,2]-t[0,2]); Y[gy,gx]=t[0,1]+b*(t[1,1]-t[0,1])+c*(t[2,1]-t[0,1])
    front[gy,gx]=n>.7 and t[:,0].min()>1.95
barrel=~np.isnan(Z)
blue_paint=np.clip((rgb[...,2]-rgb[...,0]-.10)/.10,0,1)*np.clip((rgb[...,2]-.22)/.1,0,1)
k=np.where(barrel,np.maximum(k,blue_paint),k)
for _ in range(2): k=np.maximum.reduce([k]+[np.roll(k,d,a)*.85 for d in(1,-1) for a in(0,1)])
blue=np.array([.05,.34,1.],np.float32); white=np.array([.86,.95,1.],np.float32)
split=.015  # height of the dark band along the barrel's widest edge
w=np.where(barrel&(Z<split),1.,0.)
r=np.sqrt((np.nan_to_num(Y)/.085)**2+((np.nan_to_num(Z)-split)/.17)**2); w=np.where(front&barrel,np.clip(1.25-r,0,1)**1.3,w)
c=(blue*(1-w[...,None])+white*w[...,None]).astype(np.float32); k=k[...,None].astype(np.float32)
em[...,:3]=c*k; save(em,T+"emission.png","PNG")
al[...,:3]=rgb*(1-k)+c*.45*k; save(al,T+"albedo.jpg","JPEG")
def energy(parts):
    for q in parts:
        if "emissionEnergy" in q: q["emissionEnergy"]=3.0
energy(m["parts"]); [energy(n["parts"]) for n in m["rig"]["nodes"]]; json.dump(m,open(J,"w"))
z=Z[barrel&(k[...,0]>.5)&~front]; print("RESULT glow: over the band",(z>=split).sum(),"under",(z<split).sum(),"muzzle",(front&(k[...,0]>.5)).sum())
