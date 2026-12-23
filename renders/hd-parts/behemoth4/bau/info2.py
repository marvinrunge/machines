import bpy, numpy as np
W="C:/Projekte/machines/renders/hd-parts/behemoth4/bau/m-rumpf/"
side=np.array([[1,0,0],[0,-1,0],[0,0,1.]])
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=W+"model.glb")
o=[o for o in bpy.context.selected_objects if o.type=="MESH"][0]; o.data.transform(o.matrix_world.copy())
a=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get("co",a); h=a.reshape(-1,3)@side.T
np.save("C:/Users/marvi/AppData/Local/Temp/claude/s/969979887839/scratchpad/b4high.npy",h[::7])
for xs in ((-0.9,-0.6),(-0.5,-0.2),(0.0,0.3),(0.4,0.7)):
  for z in np.linspace(-0.6,0.6,13):
    s=h[(np.abs(h[:,2]-z)<.02)&(h[:,0]>xs[0])&(h[:,0]<xs[1])]
    if len(s): print("RESULT x",xs,"z %.2f |y| max %.3f  min y %.3f max y %.3f"%(z,np.abs(s[:,1]).max(),s[:,1].min(),s[:,1].max()))
