# The upper body's drawing without the dish: everything from the waist line of each cell down turns white.
import bpy,numpy as np
O="C:/Projekte/machines/renders/hd-parts/overseer3/hull/"
i=bpy.data.images.load(O+"gemini-1.png"); w,h=i.size; a=np.array(i.pixels[:],np.float32).reshape(h,w,4)[::-1].copy(); n=h//2; y=round(701*n/1024)
print("RESULT",w,h,y)
for r in(0,n): a[r+y:r+n]=1
o=bpy.data.images.new("o",w,h); o.pixels.foreach_set(a[::-1].ravel()); o.filepath_raw=O+"chosen.png"; o.file_format="PNG"; o.save()
