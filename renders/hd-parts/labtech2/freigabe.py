"""freigabe.png of a folder: the original's slanted view | A | B, 1320 px each. Arguments after --: folders"""
import bpy,sys,numpy as np
W="C:/Projekte/machines/renders/hd-parts/"; S=1320
def load(f):
    i=bpy.data.images.load(f); w,h=i.size; k=S/max(w,h); i.scale(round(w*k),round(h*k)); w,h=i.size; a=np.array(i.pixels[:],np.float32).reshape(h,w,4)
    a[...,:3]=a[...,:3]*a[...,3:]+1-a[...,3:]; o=np.ones((S,S,4),np.float32); y,x=(S-h)//2,(S-w)//2; o[y:y+h,x:x+w,:3]=a[...,:3]; return o
for d in sys.argv[sys.argv.index("--")+1:]:
    a=np.concatenate([load(W+d+"/"+f) for f in ("o-35_25.png","A.png","B.png")],1); a[:,[S,2*S],:3]=.6
    o=bpy.data.images.new(d,3*S,S); o.pixels.foreach_set(a.ravel()); o.filepath_raw=W+d+"/freigabe.png"; o.file_format="PNG"; o.save(); print("ok",d,3*S,S)
