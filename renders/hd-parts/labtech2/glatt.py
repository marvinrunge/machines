"""Smooths the Studio material's grain out of the dark areas of a sheet: in.png=out.png ..."""
import bpy,sys,numpy as np
def load(f): i=bpy.data.images.load(f); w,h=i.size; return np.array(i.pixels[:],np.float32).reshape(h,w,4)[::-1].copy()
def save(a,f): h,w=a.shape[:2]; o=bpy.data.images.new("o",w,h); o.pixels.foreach_set(a[::-1].astype(np.float32).ravel()); o.filepath_raw=f; o.file_format="PNG"; o.save()
def box(a,r):
    for ax in (0,1):
        p=np.concatenate([np.repeat(a.take([0],ax),r+1,ax),a,np.repeat(a.take([-1],ax),r,ax)],ax).cumsum(ax,dtype=np.float64); n=a.shape[ax]
        a=((p.take(range(2*r+1,2*r+1+n),ax)-p.take(range(0,n),ax))/(2*r+1)).astype(np.float32)
    return a
def glatt(a,r=7):
    c=a[...,:3]; hi,lo=c.max(-1),c.min(-1); m=((hi<.42)&(hi-lo<.09)).astype(np.float32); w=box(m,r); s=box(c*m[...,None],r)/np.maximum(w,1e-6)[...,None]
    d=np.abs(c-s).max(-1); k=np.clip(1-(d-.06)/.05,0,1)*m; a=a.copy(); a[...,:3]=c*(1-k[...,None])+s*k[...,None]; return a
if __name__=="__main__":
    for f in sys.argv[sys.argv.index("--")+1:]: i,o=f.split("="); save(glatt(load(i)),o)
