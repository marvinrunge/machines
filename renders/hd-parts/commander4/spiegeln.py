# The two hull drawings made consistent by mirroring their own good views (no new drawing):
# A: the red half of front and back over the yellow one, the red side view for both sides. B: the back is the front mirrored.
import bpy, numpy as np
W="C:/Projekte/machines/renders/hd-parts/commander4/"
def load(n):
    i=bpy.data.images.load(W+n); a=np.empty(4*2048*2048,np.float32); i.pixels.foreach_get(a); return a.reshape(2048,2048,4)[::-1].copy()
def save(a,n):
    i=bpy.data.images.new(n,2048,2048); i.pixels.foreach_set(a[::-1].ravel()); i.filepath_raw=W+n; i.file_format="PNG"; i.save()
def box(c):
    m=c[:,:,:3].min(2)<.8; y=np.where(m.sum(1)>2)[0]; x=np.where(m.sum(0)>2)[0]; return x[0],x[-1],y[0],y[-1]
def lay(src,like):   # src mirrored, its silhouette laid where like's is
    f=src[:,::-1]; a,b=box(f),box(like); return np.roll(f,(b[2]-a[2],b[0]-a[0]),(0,1)),(a,b)
H=1024
A=load("A.png")
for r,keep,axis in((0,"R",503),(H,"L",523)):
    c=A[r:r+H,:H].copy(); s=2*axis; X=np.arange(H); M=(s-X).clip(0,H-1)
    half=X<=s//2 if keep=="R" else X>s//2; c[:,half]=c[:,M[half]]; A[r:r+H,:H]=c; print("A mitte",s/2)
A[H:,H:],i=lay(A[:H,H:],A[H:,H:]); print(i); save(A,"A-gleich.png")
Z=load("B.png"); Z[H:,:H],i=lay(Z[:H,:H],Z[H:,:H]); print(i); save(Z,"B-gleich.png")
