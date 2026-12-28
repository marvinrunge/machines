"""Tripo paints one side of the housing grey again and again (three runs, views swapped or not). The housing is the
same on both sides, so the good side is carried over: a copy of "fix" mirrored across the barrels' axis gives its
paint (emission of its own albedo) to the faces of the bad side, baked into their own place of the albedo; the rest
of the albedo stays as Tripo painted it. The bad side is the one whose side faces are less red.
    blender -b --python-exit-code 1 -P mirror_side.py -- <painted.glb> <out.glb>"""
import sys
import bmesh, bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
YC, H = 1.509, 0.592  # build_gun.py: the axis and the half height of the old cannon
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
fix = bpy.data.objects["fix"]
me = fix.data
mat = fix.active_material
tex = next(n for n in mat.node_tree.nodes if n.type == "TEX_IMAGE" and n.image and any(
    l.to_socket.name == "Base Color" for l in n.outputs["Color"].links))
A = tex.image
w, h = A.size
px = np.array(A.pixels[:], dtype=np.float32).reshape(h, w, 4)
uv = me.uv_layers.active.data


def colour(p):
    u = np.mean([uv[i].uv for i in p.loop_indices], axis=0)
    return px[min(h - 1, int(u[1] * h)), min(w - 1, int(u[0] * w))]


red = {}
for s in (-1, 1):
    side = [colour(p) for p in me.polygons if p.normal.y * s > 0.7 and (p.center.y - YC) * s > 0.4]
    c = np.mean(side, axis=0)
    red[s] = c[0] - (c[1] + c[2]) / 2
    print(f"side {s:+d}: {len(side)} faces, colour {np.round(c[:3], 3)}, red {red[s]:.3f}")
bad = min(red, key=red.get)
print("bad side", bad)

# the target: the faces of the bad side, in a copy of fix with its own material holding the new albedo
target = fix.copy()
target.data = me.copy()
bpy.context.scene.collection.objects.link(target)
bm = bmesh.new()
bm.from_mesh(target.data)
gone = [f for f in bm.faces if not ((f.calc_center_median().y - YC) * bad > 0.3 and (f.normal.y * bad > 0.3 or (f.calc_center_median().y - YC) * bad > 0.58))]
bmesh.ops.delete(bm, geom=gone, context="FACES")
print("faces carried over", len(bm.faces))
bm.to_mesh(target.data)
bm.free()
B = A.copy()
B.name = "albedo_mirrored"
tm = bpy.data.materials.new("target")
tm.use_nodes = True
node = tm.node_tree.nodes.new("ShaderNodeTexImage")
node.image = B
tm.node_tree.nodes.active = node
target.data.materials.clear()
target.data.materials.append(tm)

# the source: fix mirrored across the axis, glowing with its own albedo
source = fix.copy()
source.data = me.copy()
bpy.context.scene.collection.objects.link(source)
for v in source.data.vertices:
    v.co.y = 2 * YC - v.co.y
source.data.flip_normals()
sm = bpy.data.materials.new("source")
sm.use_nodes = True
nt = sm.node_tree
for n in list(nt.nodes):
    if n.type != "OUTPUT_MATERIAL":
        nt.nodes.remove(n)
out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
img = nt.nodes.new("ShaderNodeTexImage")
img.image = A
emit = nt.nodes.new("ShaderNodeEmission")
nt.links.new(img.outputs["Color"], emit.inputs["Color"])
nt.links.new(emit.outputs["Emission"], out.inputs["Surface"])
source.data.materials.clear()
source.data.materials.append(sm)

scene = bpy.context.scene
try:
    scene.render.engine = "CYCLES"
except TypeError as e:
    print(e)
scene.cycles.samples = 4
scene.cycles.device = "CPU"
fix.hide_render = True
bpy.ops.object.select_all(action="DESELECT")
source.select_set(True)
target.select_set(True)
bpy.context.view_layer.objects.active = target
bpy.ops.object.bake(type="EMIT", use_selected_to_active=True, cage_extrusion=0.02, max_ray_distance=0.06, margin=3,
                    use_clear=False)
B.pack()
tex.image = B
for o in (source, target):
    bpy.data.objects.remove(o)
fix.hide_render = False
for o in bpy.context.scene.objects:
    o.select_set(o.type == "MESH")
bpy.ops.export_scene.gltf(filepath=a[1], export_format="GLB", use_selection=True)
print("wrote", a[1])
