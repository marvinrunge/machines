"""Nodes of a built HD export as one GLB for Meshy's Retexture (user 2026-12-18 on the Dozer's arms: keep the old
meshes, "nur neu texturieren lassen mit Meshy"): each node part in its rest pose, unwrapped afresh into one shared
atlas (Smart UV, the original UVs overlap) with the old texture, tinted by the part's diffuse colour as the game does,
baked onto it, so Meshy sees the old paint and keeps our UVs (enable_original_uv). The new UVs are written beside the
GLB (<out>.uvs.json: node index, part index, uvs per triangle corner in the part's own order) for retex_apply.py.
    blender -b --factory-startup --python-exit-code 1 -P retex_export.py -- <classic> <id> <out.glb> <node> [...]"""
import json, os, sys
import bpy
from mathutils import Matrix

args = sys.argv[sys.argv.index("--") + 1:]
classic, model_id, out, names = args[0], args[1], os.path.abspath(args[2]), args[3:]
SIZE = 1024
bpy.ops.wm.read_factory_settings(use_empty=True)
model = json.load(open(os.path.join(classic, "built", "models", "red", model_id + ".json")))
nodes = model["rig"]["nodes"]


def local(i):
    t = nodes[i]["transform"]
    return Matrix(((t[0], t[3], t[6], t[9]), (t[1], t[4], t[7], t[10]), (t[2], t[5], t[8], t[11]), (0, 0, 0, 1)))


def world(i):
    p = nodes[i]["parent"]
    return world(p) @ local(i) if 0 <= p < len(nodes) and p != i else local(i)


bake = bpy.data.images.new("bake", SIZE, SIZE)
objects, record = [], []
for i, n in enumerate(nodes):
    if n["name"] not in names:
        continue
    for k, part in enumerate(n["parts"]):
        if not part.get("texture"):
            continue
        P, U = part["positions"], part["uvs"]
        count = len(P) // 3
        verts = [(world(i) @ __import__("mathutils").Vector(P[3 * v:3 * v + 3]))[:] for v in range(count)]
        idx = part["indices"]
        me = bpy.data.meshes.new(f"{n['name']}.{k}")
        me.from_pydata(verts, [], [tuple(idx[3 * t:3 * t + 3]) for t in range(len(idx) // 3)])
        old = me.uv_layers.new(name="old")
        for li, loop in enumerate(me.loops):
            old.data[li].uv = (U[2 * loop.vertex_index], 1 - U[2 * loop.vertex_index + 1])
        import bmesh   # corners welded, so the unwrap makes islands, not one island per triangle (faces are found again by where their corners lie)
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(me); bm.free()
        me.uv_layers.new(name="new")
        ob = bpy.data.objects.new(me.name, me)
        bpy.context.scene.collection.objects.link(ob)
        tex = os.path.join(classic, "hd", os.path.splitext(part["texture"])[0] + ".png")
        mat = bpy.data.materials.new(me.name)
        mat.use_nodes = True
        nt = mat.node_tree
        for x in list(nt.nodes):
            nt.nodes.remove(x)
        uvn = nt.nodes.new("ShaderNodeUVMap"); uvn.uv_map = "old"
        img = nt.nodes.new("ShaderNodeTexImage"); img.image = bpy.data.images.load(tex)
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 1
        d = part.get("diffuse", [1, 1, 1, 1])
        mix.inputs[7].default_value = (d[0], d[1], d[2], 1)
        emit = nt.nodes.new("ShaderNodeEmission")
        outn = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(uvn.outputs[0], img.inputs[0]); nt.links.new(img.outputs[0], mix.inputs[6])
        nt.links.new(mix.outputs[2], emit.inputs[0]); nt.links.new(emit.outputs[0], outn.inputs[0])
        target = nt.nodes.new("ShaderNodeTexImage"); target.image = bake
        nt.nodes.active = target
        me.materials.append(mat)
        objects.append(ob)
        record.append((i, k, me.name))

for ob in objects:
    ob.data.uv_layers.active = ob.data.uv_layers["new"]
    ob.select_set(True)
bpy.context.view_layer.objects.active = objects[0]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.01)
bpy.ops.object.mode_set(mode="OBJECT")

sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.samples = 4
sc.render.bake.margin = 8
bpy.ops.object.bake(type="EMIT")
bake.filepath_raw = out[:-4] + "-old.png"
bake.file_format = "PNG"
bake.save()

objects_inv = {name: world(i).inverted() for i, k, name in record}
uvs = []
for i, k, name in record:
    me = bpy.data.objects[name].data
    new = me.uv_layers["new"]
    part = nodes[i]["parts"][k]
    P, idx = part["positions"], part["indices"]
    flat = [0.0] * (2 * (len(P) // 3))
    V = __import__("mathutils").Vector
    key = lambda pts: tuple(sorted(tuple(round(x, 4) for x in q) for q in pts))
    faces = {}
    for poly in me.polygons:
        faces.setdefault(key([objects_inv[name] @ me.vertices[v].co for v in poly.vertices]), poly)
    for t in range(len(idx) // 3):   # each triangle to the welded face at the same place, each corner to its loop
        corners = idx[3 * t:3 * t + 3]
        poly = faces.get(key([V(P[3 * v:3 * v + 3]) for v in corners]))
        if poly is None:
            continue
        for li in poly.loop_indices:
            co = objects_inv[name] @ me.vertices[me.loops[li].vertex_index].co
            c = min(corners, key=lambda v: (co - __import__("mathutils").Vector(P[3 * v:3 * v + 3])).length)
            flat[2 * c] = round(new.data[li].uv[0], 6)
            flat[2 * c + 1] = round(1 - new.data[li].uv[1], 6)
    uvs.append({"node": i, "part": k, "name": name, "uvs": flat})
json.dump(uvs, open(out[:-4] + ".uvs.json", "w"))

# the GLB: one plain material with the baked picture on the new UVs, only the new UV layer
plain = bpy.data.materials.new("old_paint")
plain.use_nodes = True
b = next(x for x in plain.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
t = plain.node_tree.nodes.new("ShaderNodeTexImage"); t.image = bake
plain.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
for ob in objects:
    ob.data.uv_layers.remove(ob.data.uv_layers["old"])
    ob.data.materials.clear(); ob.data.materials.append(plain)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True)
print("written", out, len(objects), "parts,", sum(len(o.data.polygons) for o in objects), "triangles")
