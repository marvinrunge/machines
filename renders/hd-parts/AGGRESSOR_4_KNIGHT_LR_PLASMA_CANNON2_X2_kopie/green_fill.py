# The whole green inner face of a weapon glows evenly (user 2026-12-20: "die ganze Innenfläche grün leuchtend").
# Mask: green-dominant pixels of the original colour map, holes closed; emission = tint, paint = deep green there.
# -- <texfolder> <original albedo> [check.png]
import bpy,sys,numpy as np
a=sys.argv[sys.argv.index('--')+1:]; d,orig=a[0],a[1]
im=bpy.data.images.load(orig); w,h=im.size; O=np.array(im.pixels[:],np.float32).reshape(h,w,4)[...,:3]
r,g,b=O[...,0],O[...,1],O[...,2]
m=((g>r+0.06)&(g>b+0.06))|((g>r*1.18)&(g>b*1.12)&(g>0.03))
def grow(m,n):
    for _ in range(n): m=m|np.roll(m,1,0)|np.roll(m,-1,0)|np.roll(m,1,1)|np.roll(m,-1,1)
    return m
def shrink(m,n):
    for _ in range(n): m=m&np.roll(m,1,0)&np.roll(m,-1,0)&np.roll(m,1,1)&np.roll(m,-1,1)
    return m
m=shrink(grow(m,14),14)          # closes the dark lines and holes inside the face
m=grow(shrink(m,7),7)          # drops stray green specks elsewhere
print('green face', round(float(m.mean()*100),1),'%')
lum=O.max(-1)
tint=np.array([0.1,1,0.2],np.float32)
E=np.zeros((h,w,4),np.float32); E[...,3]=1
E[m,:3]=tint*(0.7+0.3*lum[m,None])
al=bpy.data.images.load(d+'/albedo.jpg'); A=np.array(al.pixels[:],np.float32).reshape(h,w,4)
A[m,:3]=np.array([0.06,0.55,0.12])*(0.5+0.5*lum[m,None])
def save(arr,f,fmt):
    o=bpy.data.images.new('x',w,h); o.colorspace_settings.name='Non-Color' if fmt=='PNG' else 'sRGB'; o.pixels[:]=arr.ravel(); o.filepath_raw=f; o.file_format=fmt; o.save()
save(E,d+'/emission.png','PNG'); save(A,d+'/albedo.jpg','JPEG')
if len(a)>2:
    C=O.copy(); C[m]=[1,0,1]; save(np.concatenate([C,np.ones((h,w,1),np.float32)],-1),a[2],'PNG')
