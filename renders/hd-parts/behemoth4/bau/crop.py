import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; i=bpy.data.images.load(a[0]); w,h=i.size; x0,y0,x1,y1=map(float,a[2:6])
p=np.array(i.pixels[:],np.float32).reshape(h,w,4)[::-1]; c=p[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
o=bpy.data.images.new('c',c.shape[1],c.shape[0]); o.pixels.foreach_set(np.ascontiguousarray(c[::-1]).ravel()); o.filepath_raw=a[1]; o.file_format='PNG'; o.save()
