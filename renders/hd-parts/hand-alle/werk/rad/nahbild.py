"""Crops of studio pictures at full size side by side: nahbild.py -- <out> <size> <x,y,w,h 0..1 from top left>;... <pictures...>"""
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index("--")+1:]; s=int(a[1]); R=[tuple(map(float,r.split(","))) for r in a[2].split(";")]; F=a[3:]; O=np.ones((s*len(R),s*len(F),4),np.float32)
for k,f in enumerate(F):
    i=bpy.data.images.load(f); w,h=i.size; p=np.empty(w*h*4,np.float32); i.pixels.foreach_get(p); p=p.reshape(h,w,4)[::-1]; b=p[...,:3].min(-1)<.9; y,x=np.where(b.any(1))[0],np.where(b.any(0))[0]; p=p[y[0]:y[-1],x[0]:x[-1]]; H,W=p.shape[:2]
    for j,(X,Y,U,V) in enumerate(R):
        q=p[int(Y*H):int((Y+V)*H),int(X*W):int((X+U)*W)]; t=bpy.data.images.new("t",q.shape[1],q.shape[0],float_buffer=True); t.pixels.foreach_set(q.ravel()); m=s/max(q.shape[:2]); t.scale(int(q.shape[1]*m),int(q.shape[0]*m)); W2,H2=t.size; z=np.empty(W2*H2*4,np.float32); t.pixels.foreach_get(z); O[j*s:j*s+H2,k*s:k*s+W2]=z.reshape(H2,W2,4)
j=bpy.data.images.new("o",O.shape[1],O.shape[0]); O[...,3]=1; j.pixels.foreach_set(O[::-1].ravel()); j.filepath_raw=a[0]; j.file_format="PNG"; j.save(); print("RESULT",w,h)
