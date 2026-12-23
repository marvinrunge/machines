# close orthographic looks at Meshy's side face (az 0), its muzzle (az -90) and the same without colour
import bpy, math
from mathutils import Vector
W="C:/Projekte/machines/renders/hd-parts/treachery/"
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
for e in ("BLENDER_EEVEE_NEXT","BLENDER_EEVEE"):
    try: sc.render.engine=e; break
    except TypeError: pass
sc.render.resolution_x=sc.render.resolution_y=2048; w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; n=next(n for n in w.node_tree.nodes if n.type=="BACKGROUND"); n.inputs[0].default_value=(1,1,1,1)
sc.view_settings.view_transform="Standard"; bpy.ops.import_scene.gltf(filepath=W+"m75/model.glb")
l=bpy.data.objects.new("s",bpy.data.lights.new("s","SUN")); l.data.energy=3; sc.collection.objects.link(l); l.rotation_euler=(math.radians(50),0,math.radians(40))
c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera=c; c.data.type="ORTHO"
g=bpy.data.materials.new("g"); g.use_nodes=True; next(n for n in g.node_tree.nodes if n.type=="BSDF_PRINCIPLED").inputs["Base Color"].default_value=(.5,.5,.5,1)
vl=bpy.context.view_layer
for tag,mat in (("farbe",None),("grau",g)):
    vl.material_override=mat
    for name,d,s in (("seite",(0,-1,0),2.0),("muendung",(-1,0,0),2.0),("schraeg",(-.8,-.5,.35),2.2)):
        d=Vector(d).normalized(); c.data.ortho_scale=s; c.location=d*5; c.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=W+f"n-{tag}-{name}.png"; bpy.ops.render.render(write_still=True)
