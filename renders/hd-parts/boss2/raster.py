import bpy, numpy as np
n=1024; a=np.ones((n,n,4),np.float32); h=n//2; y,x=np.mgrid[:h,:h]/h
def g(v): return np.dstack([v]*3)
c=np.full((h,h),.14); e=np.maximum(abs(x-.5),abs(y-.5)); c[(e>.33)&(e<.36)]=.05; c[(e<.33)&((y*18)%1<.35)]=.05; a[:h,:h,:3]=g(c); a[:h,:h,:3][(e>.455)&(e<.475)]=(.85,.6,.05)
c=np.full((h,h),.15); a[:h,h:,:3]=g(c)
c=.10+.12*(np.sin(y*2*np.pi*6)>0); a[h:,:h,:3]=g(c)
c=np.zeros((h,h,3)); c[:]=(.75,.12,.08); c[abs(y-.5)<.04]=(.1,.1,.1); a[h:,h:,:3]=c
i=bpy.data.images.new("r",n,n); i.pixels.foreach_set(a[::-1].ravel()); i.filepath_raw="C:/Projekte/machines/renders/hd-parts/boss2/raster.png"; i.file_format="PNG"; i.save()
