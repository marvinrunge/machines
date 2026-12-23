import bpy, numpy as np
W="C:/Projekte/machines/renders/hd-parts/boss/"; T="C:/Projekte/machines/classic/meshy/textures/administrator-1-boss-torso/"
z=np.load(W+"rumpf.npz"); v=z["p"].reshape(-1,3,3)[1421]; u=z["uv"].reshape(-1,3,2)[1421]; n=z["n"].reshape(-1,3,3)[1421]; k=np.load(W+"rumpf-karten.npz")
M={}
for f in ("albedo.jpg","orm.jpg","normal.jpg","emission.png"):
    i=bpy.data.images.load(T+f); i.colorspace_settings.name="Non-Color"; h=i.size[0]; a=np.empty(h*h*4,np.float32); i.pixels.foreach_get(a); M[f]=a.reshape(h,h,4)[...,:3]
print("RESULT corner normals",n.round(2).tolist())
a,b,d=v[:,1:]; D=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0])
for y,zz in [(.6,-.56),(.6,-.6),(.6,-.65),(.6,-.7),(.6,-.8),(.56,-.56),(.5,-.6),(.45,-.6)]:
    s=((y-a[0])*(d[1]-a[1])-(zz-a[1])*(d[0]-a[0]))/D; t=((b[0]-a[0])*(zz-a[1])-(b[1]-a[1])*(y-a[0]))/D; q=u[0]+s*(u[1]-u[0])+t*(u[2]-u[0])
    print("RESULT",y,zz,{f[:3]:m[int((1-q[1])*len(m)),int(q[0]*len(m))].round(2).tolist() for f,m in M.items()},"world n",k["w"][int((1-q[1])*len(k["w"])),int(q[0]*len(k["w"]))].round(2).tolist())
