import bpy, numpy as np, sys
a=sys.argv[sys.argv.index("--")+1:]; out=a[0]; ims=[]
for n in a[1:]:
    i=bpy.data.images.load(n); w,h=i.size; x=np.empty(w*h*4,np.float32); i.pixels.foreach_get(x); ims.append(x.reshape(h,w,4))
H=max(i.shape[0] for i in ims); W=sum(i.shape[1] for i in ims); o=np.ones((H,W,4),np.float32); x=0
for i in ims: o[H-i.shape[0]:,x:x+i.shape[1]]=i; x+=i.shape[1]
j=bpy.data.images.new("t",W,H); j.pixels.foreach_set(o.ravel()); j.filepath_raw=out; j.file_format="PNG"; j.save()
