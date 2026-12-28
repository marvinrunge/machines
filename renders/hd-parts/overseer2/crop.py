import bpy,sys,numpy as np
s,d,n=sys.argv[-3],sys.argv[-2],int(sys.argv[-1])
i=bpy.data.images.load(s); w,h=i.size; p=np.array(i.pixels[:]).reshape(h,w,4)
q=p[h-n:h-n+n,:n] ; q=q.copy(); q[:int(n*0.12)]=1 if False else q[:int(n*0.12)]
q[:100]=[1,1,1,1]
o=bpy.data.images.new('o',n,n); o.colorspace_settings.name=i.colorspace_settings.name; o.pixels=q.ravel().tolist(); o.filepath_raw=d; o.file_format='PNG'; o.save()
