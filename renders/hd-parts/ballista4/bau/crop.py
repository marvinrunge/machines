import bpy, sys
a=sys.argv[sys.argv.index("--")+1:]; i=bpy.data.images.load(a[0]); w,h=i.size; x0,y0,x1,y1=map(int,a[2:6])
import numpy as np; p=np.empty(w*h*4,np.float32); i.pixels.foreach_get(p); p=p.reshape(h,w,4)[::-1][y0:y1,x0:x1][::-1]
j=bpy.data.images.new("c",x1-x0,y1-y0); j.pixels.foreach_set(np.ascontiguousarray(p).ravel()); j.filepath_raw=a[1]; j.file_format="PNG"; j.save()
