import bpy,sys,numpy as np
src,out,x0,y0,x1,y1=sys.argv[sys.argv.index('--')+1:]; x0,y0,x1,y1=map(int,(x0,y0,x1,y1))
i=bpy.data.images.load(src); w,h=i.size; a=np.array(i.pixels[:],np.float32).reshape(h,w,4)[::-1][y0:y1,x0:x1]
j=bpy.data.images.new('c',x1-x0,y1-y0); j.pixels.foreach_set(a[::-1].ravel()); j.filepath_raw=out; j.file_format='PNG'; j.save()
