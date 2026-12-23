import bpy, numpy as np
i=bpy.data.images.load("C:/Projekte/machines/renders/hd-parts/ballista3/rad.png"); w,h=i.size; a=np.empty(w*h*4,np.float32); i.pixels.foreach_get(a); a=a.reshape(h,w,4)[::-1,:,:3]
c=a[h//2:,w//2:]; m=c.min(2)<.8; y,x=np.where(m); print("RESULT side box",x.min(),x.max(),y.min(),y.max())
cx,cy=(x.min()+x.max())/2,(y.min()+y.max())/2; R=(x.max()-x.min())/2
yy,xx=np.mgrid[:c.shape[0],:c.shape[1]]; rr=np.hypot(xx-cx,yy-cy)/R
for lo in np.arange(0,1,.05):
    s=(rr>=lo)&(rr<lo+.05); q=c[s]; print("RESULT r %.2f"%lo, np.median(q,0).round(3), (q[:,0]-q[:,2]).mean().round(3))
