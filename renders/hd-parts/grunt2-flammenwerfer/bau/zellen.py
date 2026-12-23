import bpy, numpy as np
W="C:/Projekte/machines/renders/hd-parts/grunt2-flammenwerfer/bau/"
def load(n):
    i=bpy.data.images.load(W+n); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); return a.reshape(h,w,4)[::-1].copy()
def save(a,n,size=None):
    h,w=a.shape[:2]; i=bpy.data.images.new("x",w,h); i.pixels.foreach_set(np.ascontiguousarray(a[::-1]).astype(np.float32).ravel())
    if size: i.scale(size,size)
    i.filepath_raw=W+n; i.file_format="PNG"; i.save()
def tight(c,extra=.06):
    """the piece alone in a square, the grey ground turned white"""
    rgb=c[:,:,:3]; g=rgb.min(2); sat=rgb.max(2)-g
    m=(g<.80)|(sat>.12); y,x=np.where(m); cy,cx=(y.min()+y.max())/2,(x.min()+x.max())/2; r=int(max(np.ptp(y),np.ptp(x))/2*(1+2*extra))
    out=np.ones((2*r,2*r,4),np.float32); H,Wd=g.shape
    y0,x0=int(cy)-r,int(cx)-r; ys=slice(max(0,y0),min(H,y0+2*r)); xs=slice(max(0,x0),min(Wd,x0+2*r)); s=c[ys,xs].copy()
    k=np.clip((s[:,:,:3].min(2)-.84)/.07,0,1)[...,None]*(s[:,:,:3].max(2,keepdims=True)-s[:,:,:3].min(2,keepdims=True)<.05); s[:,:,:3]=s[:,:,:3]*(1-k)+k
    out[ys.start-y0:ys.stop-y0,xs.start-x0:xs.stop-x0]=s; out[...,3]=1; return out
import sys
for n in sys.argv[sys.argv.index("--")+1:]:
    a=load(n+".png"); h=a.shape[0]//2
    for k,c in zip(("schraeg","hinten","vorn","seite"),(a[:h,:h],a[:h,h:],a[h:,:h],a[h:,h:])): save(tight(c),f"{n}-{k}.png",1024)
