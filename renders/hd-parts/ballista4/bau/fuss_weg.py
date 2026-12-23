# the drawn flat pedestal under the launcher box painted out (white) in the front and side views: the foot is built by hand
import bpy, numpy as np, sys
W="C:/Projekte/machines/renders/hd-parts/ballista4/bau/"
def load(n):
    i=bpy.data.images.load(W+n); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); return a.reshape(h,w,4)[::-1].copy()
def save(a,n):
    h,w=a.shape[:2]; i=bpy.data.images.new("x",w,h); i.pixels.foreach_set(np.ascontiguousarray(a[::-1]).astype(np.float32).ravel()); i.filepath_raw=W+n; i.file_format="PNG"; i.save()
for n in ("werfer-vorn","werfer-seite"):
    a=load(n+".png"); m=a[:,:,:3].min(2)<.85; w=m.sum(1); mx=w.max(); rows=np.where(w>.75*mx)[0]; bot=rows.max()
    # the box ends where the wide rows end; everything below goes
    a[bot+3:,:,:3]=1; print("RESULT",n,"box rows",rows.min(),bot,"of",a.shape[0]); save(a,n+".png")
