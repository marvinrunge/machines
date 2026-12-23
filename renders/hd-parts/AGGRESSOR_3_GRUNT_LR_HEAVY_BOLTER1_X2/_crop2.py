import bpy,numpy as np,sys
R=sys.argv[-1]; o=[]
for t in ("3.2","3.5","3.8","4.2","4.5"):
    im=bpy.data.images.load(f"{R}/spiel/nah-{t}.png"); w,h=im.size; a=np.array(im.pixels[:]).reshape(h,w,4)[::-1]; print("SIZE",w,h)
    o.append(a[int(.13*h):int(.38*h),int(.50*w):int(.80*w)])
o.append(o[-1]*0+1)
n=np.concatenate([np.concatenate(o[k:k+2],1) for k in (0,2,4)],0)
i=bpy.data.images.new("o",n.shape[1],n.shape[0]); i.pixels[:]=n[::-1].ravel(); i.filepath_raw=R+"/spiel-nah.png"; i.file_format="PNG"; i.save()
