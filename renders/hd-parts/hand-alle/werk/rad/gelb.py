import bpy,numpy as np,glob,colorsys
def load(f): i=bpy.data.images.load(f); q=np.empty(i.size[0]*i.size[1]*4,np.float32); i.pixels.foreach_get(q); return q.reshape(-1,4)[:,:3]
P="C:/Projekte/machines/renders/hd-parts/"; S=P+"ADMINISTRATOR_5_COMMANDER_LR_PULSE_CANNON_X2/"
for n,f in (("original drawing sheet",S+"hull/sheet-1.png"),("sheet back",S+"hull/sheet-3.png"),("studio original",P+"rad/bild/c5Original-5-0_0.png"),("studio HD",P+"rad/bild/c5Hd-5-0_0.png"),("studio mine",P+"rad/bild/c5ZweiE-5-0_0.png")):
    c=load(f); mx,mn=c.max(1),c.min(1); d=mx-mn+1e-6; h=60*(c[:,1]-c[:,2])/d; k=(c[:,0]>=mx)&(h>26)&(h<56)&(d/mx>.4)&(mx>.6); q=np.median(c[k],0); print("RESULT",n,k.sum(),"rgb",q.round(3),"hue",round(float(np.median(h[k])),1),"sat",round(float(np.median((d/mx)[k])),2))
