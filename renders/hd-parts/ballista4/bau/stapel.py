import bpy, numpy as np, sys
a=sys.argv[sys.argv.index("--")+1:]; out=a[0]; ims=[]
for n in a[1:]:
    i=bpy.data.images.load(n); w,h=i.size; x=np.empty(w*h*4,np.float32); i.pixels.foreach_get(x); ims.append(x.reshape(h,w,4))
W=max(i.shape[1] for i in ims); H=sum(i.shape[0] for i in ims); o=np.ones((H,W,4),np.float32); y=H
for i in ims: y-=i.shape[0]; o[y:y+i.shape[0],:i.shape[1]]=i
j=bpy.data.images.new("t",W,H); j.pixels.foreach_set(o.ravel()); j.scale(W//2,H//2); j.filepath_raw=out; j.file_format="PNG"; j.save()
