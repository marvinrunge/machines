"""Two more maps for lack.py on the unwrap that is there (szene.blend of baukasten.py's run()): how near the plate's edge is, softly and
wide (1 at the edge, 0 at <reach>), and a wide shade of the fine mesh; also which group a texel belongs to.
  blender -b <bau>/szene.blend -P mehr_karten.py -- <bau> <reach of the edge in m> <reach of the shade in m>      -> <bau>/karten2.npz"""
import bpy, sys, time, numpy as np
out, reach, wide = sys.argv[sys.argv.index("--") + 1:]; out = out.rstrip("/") + "/"; sc = bpy.context.scene; hi, lo = bpy.data.objects["fein"], bpy.data.objects["grob"]; size = int(sc["size"]); sc.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; sc.cycles.device = "GPU"
except Exception as e: print("RESULT on the processor", e); sc.cycles.device = "CPU"
sc.render.threads_mode = "FIXED"; sc.render.threads = 6
m = bpy.data.materials.new("mehr"); m.use_nodes = True; nt = m.node_tree; hi.data.materials.clear(); hi.data.materials.append(m); hi.data.polygons.foreach_set("material_index", [0] * len(hi.data.polygons)); tn = next(n for n in lo.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE"); lo.data.materials[0].node_tree.nodes.active = tn


def bake(kind, n, margin):
    nt.nodes.clear(); N = nt.nodes.new; em = N("ShaderNodeEmission"); nt.links.new(em.outputs[0], N("ShaderNodeOutputMaterial").inputs[0]); geo = N("ShaderNodeNewGeometry")
    if kind == "edge": b = N("ShaderNodeBevel"); b.samples = 12; b.inputs["Radius"].default_value = float(reach); d = N("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; nt.links.new(b.outputs[0], d.inputs[0]); nt.links.new(geo.outputs["Normal"], d.inputs[1]); nt.links.new(d.outputs["Value"], em.inputs[0])
    elif kind == "ao": a = N("ShaderNodeAmbientOcclusion"); a.samples = 12; a.inputs["Distance"].default_value = float(wide); nt.links.new(a.outputs["AO"], em.inputs[0])
    else: nt.links.new(geo.outputs["Position"], em.inputs[0])
    im = bpy.data.images.new(kind, size, size, float_buffer=True, is_data=True); tn.image = im; sc.cycles.samples = n; sc.render.bake.margin = margin
    bpy.ops.object.select_all(action="DESELECT"); hi.select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo; t = time.time(); bpy.ops.object.bake(type="EMIT"); q = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(q); print("RESULT", kind, round(time.time() - t, 1), "s"); return q.reshape(size, size, 4)[..., 0]


e = np.degrees(np.arccos(np.clip(bake("edge", 32, 10), -1, 1))) / 45      # half a right angle at the very edge of a box
np.savez(out + "karten2.npz", kante=np.clip(e, 0, 1.5).astype(np.float16), ao=bake("ao", 32, 10).astype(np.float16), gruppe=np.rint(bake("pos", 1, 10) / 60).astype(np.int8), reach=float(reach)); print("RESULT edge", np.percentile(e, [5, 25, 50, 75, 95]).round(2))
