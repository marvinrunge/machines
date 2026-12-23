import bpy,numpy as np,sys
src,dst,x0,y0,x1,y1=sys.argv[sys.argv.index("--")+1:]; x0,y0,x1,y1=map(int,(x0,y0,x1,y1))
im=bpy.data.images.load(src);w,h=im.size;a=np.array(im.pixels[:]).reshape(h,w,4)[::-1][y0:y1,x0:x1]
k=4;a=np.repeat(np.repeat(a,k,0),k,1).copy()
for x in range((x0+19)//20*20,x1,20): a[:,(x-x0)*k,:3]=(1,1,1) if x%100==0 else a[:,(x-x0)*k,:3]*.5+.0+np.array([0,.5,.5])
for y in range((y0+19)//20*20,y1,20): a[(y-y0)*k,:,:3]=(1,1,1) if y%100==0 else a[(y-y0)*k,:,:3]*.5+np.array([0,.5,.5])
o=bpy.data.images.new("o",a.shape[1],a.shape[0]);o.pixels[:]=a[::-1].ravel();o.filepath_raw=dst;o.file_format="PNG";o.save()
