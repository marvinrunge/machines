# The middle prong's top and underside glow in green stripes between black ribs, as on the original; Meshy left them dark.
import bpy, json, numpy as np
R="C:/Projekte/machines/classic/"; T=R+"meshy/textures/administrator-5-commander-supercharge/albedo.jpg"
m=json.load(open(R+"built/models/red/ADMINISTRATOR_5_COMMANDER_L_PULSE_CANNON_R_SUPERCHARGE_SUPER.json"))
p=next(n for n in m["rig"]["nodes"] if n["name"]=="r_gun")["parts"][0]
P=np.array(p["positions"]).reshape(-1,3,3); U=np.array(p["uvs"]).reshape(-1,3,2)
n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); c=P.mean(1)
mid=(P[...,2].min()+P[...,2].max())/2; body=P[...,0].min()+(P[...,0].max()-P[...,0].min())*.74
sel=(c[:,0]>body)&(abs(n[:,2])>.75)&(abs(c[:,2]-mid)<.32)&(abs(c[:,1])<.3)
q=P[sel].reshape(-1,3); print("RESULT faces",sel.sum(),"x",q[:,0].min().round(2),q[:,0].max().round(2),"y",q[:,1].min().round(2),q[:,1].max().round(2),"z",np.unique(q[:,2].round(2)))
im=bpy.data.images.load(T); W,H=im.size; al=np.array(im.pixels[:],np.float32).reshape(H,W,4)[::-1].copy()
x0,x1=q[:,0].min(),q[:,0].max(); y1=abs(q[:,1]).max(); done=0
own=np.zeros((H,W),bool)
for t,u in zip(P[sel],U[sel]):
    r=u*[W,H]-.5; a0,b0=np.floor(r.min(0)).astype(int)-2; a1,b1=np.ceil(r.max(0)).astype(int)+2
    gx,gy=np.meshgrid(np.arange(a0,a1+1),np.arange(b0,b1+1)); e1,e2=r[1]-r[0],r[2]-r[0]; d=e1[0]*e2[1]-e1[1]*e2[0]
    if abs(d)<1e-6: continue
    rx,ry=gx-r[0,0],gy-r[0,1]; b=(rx*e2[1]-ry*e2[0])/d; k=(e1[0]*ry-e1[1]*rx)/d; pad=1/np.sqrt(abs(d))
    ok=(b>-pad)&(k>-pad)&(b+k<1+pad)&(gx>=0)&(gx<W)&(gy>=0)&(gy<H); gx,gy,b,k=gx[ok],gy[ok],b[ok],k[ok]
    pt=t[0]+b[:,None]*(t[1]-t[0])+k[:,None]*(t[2]-t[0]); f=((pt[:,0]-x0+.35*abs(pt[:,1]))/(x1-x0)*5)%1
    g=(f>.32)&(abs(pt[:,1])<y1*.86); al[gy,gx,:3]=np.where(g[:,None],[.13,.95,.16],[.05,.055,.06]); done+=len(gx); own[gy,gx]=True
o=bpy.data.images.new("o",W,H); o.pixels.foreach_set(al[::-1].ravel()); o.filepath_raw=T; o.file_format="JPEG"; bpy.context.scene.render.image_settings.quality=95; o.save()
print("RESULT texels",done)
