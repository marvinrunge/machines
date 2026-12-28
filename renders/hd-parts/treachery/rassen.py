"""The Treachery's light in the other races' colours, as the original tints its rod and floor: the painted quarter of the
colour map (netz.py) and the emission map, red turned to the race's light. The metal above stays as it is."""
import bpy, os
import numpy as np
D="C:/Projekte/machines/classic/meshy/textures/administrator-4-commander-treachery/"
# light: the glow; pale: what red turns into where the paint is nearly white-hot
LIGHT={"blue":(.03,.30,1),"green":(.10,1,.05),"yellow":(1,.72,.02)}
def load(n,cs):
    i=bpy.data.images.load(D+n); i.colorspace_settings.name=cs; a=np.array(i.pixels[:],np.float32).reshape(i.size[1],i.size[0],4); return a
def save(a,n,fmt):
    i=bpy.data.images.new(n,a.shape[1],a.shape[0]); i.colorspace_settings.name="Non-Color"; i.pixels.foreach_set(a.ravel()); i.update(); i.file_format=fmt; i.filepath_raw=D+n
    bpy.context.scene.render.image_settings.quality=94; i.save(quality=94) if fmt=="JPEG" else i.save()
al,em=load("albedo.jpg","Non-Color"),load("emission.png","Non-Color")
n=al.shape[0]//4
for race,c in LIGHT.items():
    c=np.array(c,np.float32); a=al.copy(); s=a[:n,:,:3]
    base=np.minimum(s[...,1],s[...,2])[...,None]; lead=np.maximum(0,s[...,:1]-base)
    a[:n,:,:3]=np.clip(base+lead*c,0,1)
    e=em.copy(); e[...,:3]=em[...,:3].max(-1,keepdims=True)*c
    save(a,f"albedo-{race}.jpg","JPEG"); save(e,f"emission-{race}.png","PNG"); print("RESULT",race)
