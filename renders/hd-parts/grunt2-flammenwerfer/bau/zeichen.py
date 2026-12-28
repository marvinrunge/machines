# the original's flame sign: the square of mach_b the diamond's UVs cover, from the HD mach_b, both v conventions
import bpy, numpy as np
i=bpy.data.images.load("C:/Projekte/machines/classic/hd/models/texture4/mach_b.png"); w,h=i.size; print("size",w,h)
a=np.array(i.pixels[:],np.float32).reshape(h,w,4)  # row 0 = bottom
def save(c,n):
    H,W_=c.shape[:2]; j=bpy.data.images.new(n,W_,H); j.pixels.foreach_set(np.ascontiguousarray(c).ravel()); j.filepath_raw="C:/Projekte/machines/renders/hd-parts/grunt2-flammenwerfer/bau/"+n; j.file_format="PNG"; j.save()
u0,u1=int(.4395*w),int(.502*w); 
save(a[0:int(.0622*h),u0:u1],"zeichen-unten.png")   # v from bottom
save(a[h-int(.0622*h):h,u0:u1],"zeichen-oben.png")  # v from top
