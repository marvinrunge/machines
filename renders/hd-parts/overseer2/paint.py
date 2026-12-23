import bpy,numpy as np,json
S="C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad/"; T="C:/Projekte/machines/classic/meshy/textures/administrator-2-overseer-"
def load(p):
    i=bpy.data.images.load(p); w,h=i.size; return np.array(i.pixels[:],np.float32).reshape(h,w,4)
def save(a,p,f):
    h,w=a.shape[:2]; o=bpy.data.images.new("o",w,h); o.pixels.foreach_set(a.ravel()); o.filepath_raw=p; o.file_format=f; bpy.context.scene.render.image_settings.quality=95; o.save()
al=load(S+"pulse-albedo.jpg"); em=load(S+"pulse-emi.png"); print("RESULT",al.shape,em.shape)
m=em[...,:3].max(-1); k=np.clip(m/0.35,0,1)
near=k.copy()
for ax in (0,1): near=sum(np.roll(near,s,ax) for s in range(-60,61,6))/21
w=np.clip((al[...,:3].min(-1)-.62)/.12,0,1)*np.clip((near-.12)/.1,0,1)
k=np.maximum(k,w)
for _ in range(3): k=np.maximum.reduce([k]+[np.roll(k,d,a)*.9 for d in (1,-1) for a in (0,1)])
k=k[...,None]
print("RESULT glow share",(m>.1).mean(),(k>.3).mean())
l=al[...,:3]@np.array([.3,.59,.11],np.float32)
deep=np.array([.04,.30,1.],np.float32); white=np.array([.75,.92,1.],np.float32)
lb=l*k[...,0]; kb=k[...,0].copy()
for ax in (0,1):
    lb=sum(np.roll(lb,s,ax) for s in range(-28,29,4))/15; kb=sum(np.roll(kb,s,ax) for s in range(-28,29,4))/15
lb=lb/np.maximum(kb,.02)
t=np.clip((lb-.72)/.28,0,1)[...,None]**2*.45
c=(deep*(1-t)+white*t)*(.45+.55*lb[...,None])
em[...,:3]=c*k; save(em,T+"pulse/emission.png","PNG")
al[...,:3]=al[...,:3]*(1-k)+c*.35*k; save(al,T+"pulse/albedo.jpg","JPEG")
# the orange dot between the grilles, left over where the hull's halves meet
hu=load(S+"ohull-albedo.jpg"); H,W=hu.shape[:2]
mo=json.load(open("C:/Projekte/machines/classic/built/models/red/ADMINISTRATOR_2_OVERSEER_LR_PULSE_RIFLE_X2.json"))
n=next(n for n in mo["rig"]["nodes"] if n["name"]=="body"); p=n["parts"][0]
P=np.array(p["positions"]).reshape(-1,3,3); U=np.array(p["uvs"]).reshape(-1,3,2)
seen=np.zeros((H,W),bool)
for tri,uv in zip(P,U):
    if tri[:,0].max()<.3 or tri[:,1].min()>.2 or tri[:,1].max()<-.2: continue
    n0=max(2,int(np.abs(uv.max(0)-uv.min(0)).max()*W*1.5)); a,b=np.meshgrid(np.linspace(0,1,n0),np.linspace(0,1,n0)); ok=a+b<=1; a,b=a[ok],b[ok]
    q=tri[0]+a[:,None]*(tri[1]-tri[0])+b[:,None]*(tri[2]-tri[0]); w=uv[0]+a[:,None]*(uv[1]-uv[0])+b[:,None]*(uv[2]-uv[0])
    s=(np.abs(q[:,1])<.10)&(q[:,2]>.40)&(q[:,2]<.68)&(q[:,0]>.3)
    for u,v in w[s]:
        seen[int((1-v)*H)%H,int(u*W)%W]=True
g=hu[...,1]/np.maximum(hu[...,0],.01); o=seen&(g>.42)&(hu[...,2]<.35)&(hu[...,0]>.5)
r=seen&(hu[...,0]>.6)&(g<.32); print("RESULT seen",seen.sum(),"orange",o.sum(),"red",r.sum())
for _ in range(6): o|=np.roll(o,1,0)|np.roll(o,-1,0)|np.roll(o,1,1)|np.roll(o,-1,1)
if r.sum()>50:
    hu[o,:3]=np.median(hu[r][:,:3],0); save(hu,T+"hull/albedo.jpg","JPEG")
