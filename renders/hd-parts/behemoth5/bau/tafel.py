import bpy,sys,numpy as np
o,cols,*f=sys.argv[sys.argv.index('--')+1:]; cols=int(cols); A=[]
for p in f:
    i=bpy.data.images.load(p); w,h=i.size; A.append(np.array(i.pixels[:],np.float32).reshape(h,w,4)[::-1])
A=[np.concatenate([x[...,:3]*x[...,3:]+1-x[...,3:],np.ones_like(x[...,3:])],-1) for x in A]
while len(A)%cols: A.append(np.ones_like(A[0]))
T=np.concatenate([np.concatenate(A[r:r+cols],1) for r in range(0,len(A),cols)]); h,w=T.shape[:2]
i=bpy.data.images.new('t',w,h); i.pixels.foreach_set(T[::-1].astype(np.float32).ravel()); i.filepath_raw=o; i.file_format='PNG'; i.save()
