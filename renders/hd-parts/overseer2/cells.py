import bpy,sys,numpy as np
s,d=sys.argv[-2:]
i=bpy.data.images.load(s); w,h=i.size; p=np.array(i.pixels[:],dtype=np.float32).reshape(h,w,4); n=w//2
for name,y,x in (('1-front',n,0),('2-side',n,n),('3-back',0,0),('4-other',0,n)):
    o=bpy.data.images.new(name,n,n); o.colorspace_settings.name=i.colorspace_settings.name; o.pixels.foreach_set(p[y:y+n,x:x+n].ravel()); o.filepath_raw=d+'/'+name+'.png'; o.file_format='PNG'; o.save()
