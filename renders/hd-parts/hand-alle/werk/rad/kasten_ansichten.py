import bpy, numpy as np
H="C:/Projekte/machines/renders/hd-parts/"; i=bpy.data.images.load(H+"brainbox5/B.png"); w,h=i.size; p=np.empty(w*h*4,np.float32); i.pixels.foreach_get(p); p=p.reshape(h,w,4)[::-1]; f=w/1932
for n,(x0,y0,x1,y1),cut in (("vorn",(40,1400,430,1890),None),("seite",(1210,1400,1690,1890),None),("schraeg",(125,400,530,910),(300,300,405,95))):
    q=p[int(y0*f):int(y1*f),int(x0*f):int(x1*f)].copy()
    if cut: q[:int(60*f),int(330*f):]=1
    s=int(max(q.shape[:2])*1.1); o=np.ones((s,s,4),np.float32); t,l=(s-q.shape[0])//2,(s-q.shape[1])//2; o[t:t+q.shape[0],l:l+q.shape[1]]=q
    for m in ([n,"hinten"] if n=="seite" else [n]): j=bpy.data.images.new(m,s,s); j.pixels.foreach_set(o[::-1].ravel()); j.filepath_raw=H+f"kasten/bau/v-{m}.png"; j.file_format="PNG"; j.save()
