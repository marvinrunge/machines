"""roh.py -- <bau> <groups,comma> <out png>: the baked foreign colours as they are, on the game mesh (trial folder zz-<n>)"""
import sys,shutil,os,bpy,numpy as np; sys.path.insert(0,"C:/Projekte/machines/renders/hd-parts/hand-alle/werk/rad"); import baukasten as B
a=sys.argv[sys.argv.index("--")+1:]; o=a[0].rstrip("/")+"/"; n="zz-"+a[3]; T=B.ROOT+f"renders/hd-parts/hand-alle/stufe/{n}/"; os.makedirs(T,exist_ok=True); z=np.load(o+"fremd.npz"); s=z["base_color"].shape[0]
shutil.copy(B.ROOT+f"renders/hd-parts/hand-alle/stufe/{a[4]}/normal.jpg",T)
def save(q,k,c): p=np.ones((s,s,4),np.float32); p[...,:3]=q; j=bpy.data.images.new(k,s,s); j.colorspace_settings.name="sRGB" if c else "Non-Color"; j.pixels.foreach_set(p.ravel()); j.filepath_raw=T+k+".jpg"; j.file_format="JPEG"; j.save()
save(z["base_color"].astype(np.float32),"albedo",1); save(np.stack([np.ones((s,s)),np.maximum(z["roughness"],.5),z["metallic"]*.6],-1),"orm",0)
B.preview(n,o,[(g,[(0,0,0)]) for g in a[1].split(",")],a[2],[(35,25),(215,25),(0,0),(90,0)],size=900)
