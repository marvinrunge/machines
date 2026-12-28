import bpy,numpy as np,os
W=os.path.dirname(os.path.abspath(__file__))+"/"
i=bpy.data.images.load(W+"nackt.png"); w,h=i.size; p=np.array(i.pixels[:],np.float32).reshape(h,w,4)[::-1]
out=np.ones((2800,2800,4),np.float32); k=2.12; H=700
for n,(x,y) in enumerate(((396,465),(602+966,455),(484,449+966),(315+966,459+966))):
    x,y=int(x*k),int(y*k); r,c=divmod(n,2); out[r*1400:(r+1)*1400,c*1400:(c+1)*1400]=p[y-H:y+H,x-H:x+H]
o=bpy.data.images.new("o",2800,2800); o.pixels.foreach_set(out[::-1].ravel()); o.scale(2048,2048); o.filepath_raw=W+"bogen.png"; o.file_format="PNG"; o.save()
