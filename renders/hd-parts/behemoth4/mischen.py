"""b.png: b-3.png with the front opening of the slanted front view taken from b-2.png, where the half dome still sits inside the hull."""
import bpy,numpy as np,os
W=os.path.dirname(os.path.abspath(__file__))+"/"
def pic(n): i=bpy.data.images.load(W+n); w,h=i.size; return np.array(i.pixels[:],np.float32).reshape(h,w,4)[::-1].copy()
a,b=pic("b-3.png"),pic("b-2.png"); h,w=a.shape[:2]; Y,X=np.mgrid[:h,:w]/np.float32(w/1932)
m=np.clip(np.minimum.reduce([X-603,776-X,Y-600,790-Y])/4,0,1)[...,None]; p=a*(1-m)+b*m
o=bpy.data.images.new("o",w,h); o.pixels.foreach_set(p[::-1].astype(np.float32).ravel()); o.filepath_raw=W+"b.png"; o.file_format="PNG"; o.save()
