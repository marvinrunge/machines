"""dicht.py -- <out> <columns> <w> <h> <pictures>: tiles without gaps"""
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index("--")+1:]; o,c,w,h=a[0],int(a[1]),int(a[2]),int(a[3]); F=a[4:]; r=-(-len(F)//c); O=np.zeros((r*(h+6),c*(w+6),4),np.float32); O[...,3]=1
for i,f in enumerate(F):
    b=bpy.data.images.load(f); b.colorspace_settings.name="Non-Color"; b.scale(w,h); p=np.empty(w*h*4,np.float32); b.pixels.foreach_get(p); y=(r-1-i//c)*(h+6); x=i%c*(w+6); O[y:y+h,x:x+w]=p.reshape(h,w,4)
O[...,3]=1; q=bpy.data.images.new("o",O.shape[1],O.shape[0]); q.colorspace_settings.name="Non-Color"; q.pixels.foreach_set(O.ravel()); q.filepath_raw=o; q.file_format="PNG"; q.save()
