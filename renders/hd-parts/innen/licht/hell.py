import bpy,sys,glob,numpy as np
for f in sorted(glob.glob('C:/Projekte/machines/renders/hd-parts/innen/garrison-1/licht/ein-alt-f*-1-*.png')):
    b=bpy.data.images.load(f); b.colorspace_settings.name='Non-Color'; w,h=b.size; a=np.empty(w*h*4,np.float32); b.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1]; x,y=int(w*.63),int(h*.45); print('HELL',f[-13:],a[y-20:y+20,x-20:x+20,:3].mean().round(3), 'ganz',a[...,:3].mean().round(3))
