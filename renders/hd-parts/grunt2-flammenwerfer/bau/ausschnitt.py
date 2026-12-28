import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; i=bpy.data.images.load(a[0]); w,h=i.size; A=np.array(i.pixels[:],np.float32).reshape(h,w,4)
x0,y0,x1,y1=map(int,a[2:6]); C=A[h-y1:h-y0,x0:x1]; j=bpy.data.images.new("c",x1-x0,y1-y0); j.pixels.foreach_set(np.ascontiguousarray(C).ravel()); j.scale((x1-x0)*2,(y1-y0)*2); j.filepath_raw=a[1]; j.file_format="PNG"; j.save()
