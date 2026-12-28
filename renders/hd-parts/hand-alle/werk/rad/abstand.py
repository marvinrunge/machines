import bpy, sys, numpy as np
T="C:/Projekte/machines/renders/hd-parts/hand-alle/stufe/"; W="C:/Projekte/machines/renders/hd-parts/"; L=lambda f:(lambda i:(lambda q:(i.pixels.foreach_get(q),q.reshape(i.size[1],i.size[0],4)[...,:3])[1])(np.empty(i.size[0]*i.size[1]*4,np.float32)))(bpy.data.images.load(f))
for n,k in (("administrator-5-commander-hand-2","c5rumpf"),("administrator-5-commander-hand-2-hv","c5duese")):
    I=np.load(W+k+"/bau/karten.npz")["id"]; o=I>=0; e=L(T+n+"-eigen/albedo.jpg")
    for v in ("","-meshy"): d=np.abs(L(T+n+v+"/albedo.jpg")-e).mean(-1); print("RESULT",k,v or "mixed","mean difference to own",round(float(d[o].mean())*255,1),"of 255; texels over 10/255:",round(float((d[o]>10/255).mean())*100),"%")
