import bpy,sys,numpy as np
a,b=sys.argv[sys.argv.index("--")+1:]
i=bpy.data.images.load(a); w,h=i.size; p=np.array(i.pixels[:],np.float32).reshape(h,w,4)[:,::-1]
o=bpy.data.images.new("o",w,h); o.pixels.foreach_set(p.ravel()); o.filepath_raw=b; o.file_format="PNG"; o.save()
