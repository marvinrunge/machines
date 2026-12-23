import bpy,sys,numpy as np
for f in sys.argv[sys.argv.index("--")+1:]:
    im=bpy.data.images.load(f); im.colorspace_settings.name="Non-Color"; a=np.array(im.pixels[:]).reshape(-1,4); print("ORM",f.split("/")[-2],"rough",np.percentile(a[:,1],[5,25,50,75,95]).round(2),"metal",np.percentile(a[:,2],[5,25,50,75,95]).round(2))
