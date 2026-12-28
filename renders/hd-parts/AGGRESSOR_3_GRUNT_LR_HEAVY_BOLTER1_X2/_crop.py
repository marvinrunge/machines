import bpy,numpy as np,sys
R=sys.argv[-1]; rows=[]
for v,(x0,x1,y0,y1) in (("60",(.02,.62,.5,.92)),("130",(.27,.97,.42,.84))):
    row=[]
    for s in ("vor","sk"):
        im=bpy.data.images.load(f"{R}/studio-{s}-{v}/grunt/grunt-3-context.png"); w,h=im.size
        a=np.array(im.pixels[:]).reshape(h,w,4)[::-1]; a=a[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
        a=a[...,:3]*a[...,3:]+1-a[...,3:]; ys=np.linspace(0,a.shape[0]-1,700).astype(int); xs=np.linspace(0,a.shape[1]-1,1000).astype(int); row.append(a[ys][:,xs])
    rows.append(np.concatenate(row,1))
o=np.concatenate(rows,0); o=np.concatenate([o,np.ones(o.shape[:2]+(1,))],2)
i=bpy.data.images.new("o",o.shape[1],o.shape[0]); i.pixels[:]=o[::-1].ravel(); i.filepath_raw=R+"/blech-vorher-nachher.png"; i.file_format="PNG"; i.save()
