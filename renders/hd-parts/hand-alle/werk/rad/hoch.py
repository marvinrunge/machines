"""The fine mesh of a hand-modelled machine to a texturing service and its colours back onto the game mesh (user 2026-12-22: "mit Meshy
oder mit etwas anderem texturieren"). Works on <bau>/szene.blend, which baukasten.py's run() leaves behind.
  blender -b szene.blend -P hoch.py -- glb  <bau>                      -> <bau>/hoch.glb, front towards the viewer, the fine mesh's own unwrap
  blender -b szene.blend -P hoch.py -- bake <bau> <folder of maps>     -> <bau>/fremd.npz: colour, roughness, metal on the game mesh's unwrap"""
import bpy, sys, os, glob, numpy as np
from mathutils import Matrix
a = sys.argv[sys.argv.index("--") + 1:]; out = a[1].rstrip("/\\") + "/"; sc = bpy.context.scene; hi, lo = bpy.data.objects["fein"], bpy.data.objects["grob"]
if a[0] == "glb":
    bpy.ops.object.select_all(action="DESELECT"); hi.select_set(True); bpy.context.view_layer.objects.active = hi
    hi.data.materials.clear(); hi.data.materials.append(bpy.data.materials.new("fein")); hi.data.polygons.foreach_set("material_index", [0] * len(hi.data.polygons))
    n = len(hi.data.vertices); co = np.empty(n * 3, np.float32); hi.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); g = np.rint(co[:, 0] / 60).astype(int); co[:, 0] -= g * 60; co += np.array(sc["places"], np.float32).reshape(-1, 3)[g]; hi.data.vertices.foreach_set("co", co.ravel())      # the machine put together
    hi.data.transform(Matrix(((0, 1, 0, 0), (-1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1)))); bpy.ops.object.shade_smooth()
    bpy.ops.export_scene.gltf(filepath=out + "hoch.glb", use_selection=True, export_apply=True, export_animations=False)
    hi.data.calc_loop_triangles(); print("RESULT", len(hi.data.loop_triangles), "triangles", os.path.getsize(out + "hoch.glb") // 1024, "KB")
else:
    size = int(sc["size"]); sc.render.engine = "CYCLES"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"
    except Exception: sc.cycles.device = "CPU"
    m = bpy.data.materials.new("fremd"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(em.outputs[0], nt.nodes.new("ShaderNodeOutputMaterial").inputs[0]); t = nt.nodes.new("ShaderNodeTexImage"); nt.links.new(t.outputs[0], em.inputs[0])
    hi.data.materials.clear(); hi.data.materials.append(m); hi.data.polygons.foreach_set("material_index", [0] * len(hi.data.polygons)); tn = next(n for n in lo.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE"); lo.data.materials[0].node_tree.nodes.active = tn; R = {}; sc.cycles.samples = 4
    for k in ("base_color", "roughness", "metallic"):
        f = os.path.join(a[2], k + ".png")
        if not os.path.exists(f): print("RESULT no", k); continue
        i = bpy.data.images.load(f); i.colorspace_settings.name = "Non-Color"; t.image = i; im = bpy.data.images.new(k, size, size, float_buffer=True, is_data=True); tn.image = im
        bpy.ops.object.select_all(action="DESELECT"); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo; bpy.ops.object.bake(type="EMIT")
        q = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(q); q = q.reshape(size, size, 4); R[k] = (q[..., :3] if k == "base_color" else q[..., 0]).astype(np.float16); print("RESULT", k, "mean", q[..., :3].mean((0, 1)).round(3), "size", i.size[:])
    np.savez(out + "fremd.npz", **R)
