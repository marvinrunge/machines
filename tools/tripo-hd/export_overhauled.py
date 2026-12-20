"""Exports pieces of an Overhauled (Stage-1 remake) machine as one GLB for Tripo to texture anew: the named rig nodes'
parts in their rest pose (also an HD export's parts with colour maps, e.g. the Meshy tracks' side plates), without parts
whose texture matches <skip> (the race emblem plate), turned into the game's
handedness (the original's axes are left-handed: y mirrored) so the model is not seen mirrored in Tripo. The original
UVs overlap (both sides of a hull share one strip of the texture), which would give mirrored halves the same new paint,
so the mesh is unwrapped afresh (Smart UV) and the Overhauled texture (classic/hd) baked onto the new layout. One
object per node, one shared material; the node names stay as object names.
    blender -b --factory-startup -P export_overhauled.py -- <model.json> <hd folder> <out.glb> <skip regex> <node> [...]
A node is named by its name or, where names repeat, by its index as #<i>."""
import json, os, re, sys
import bpy
from mathutils import Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
source, hd, out, skip, names = args[0], args[1], args[2], args[3], args[4:]
SIZE = 2048

bpy.ops.wm.read_factory_settings(use_empty=True)
model = json.load(open(source))
nodes = model["rig"]["nodes"]


def matrix(v):
    return Matrix(((v[0], v[3], v[6], v[9]), (v[1], v[4], v[7], v[10]), (v[2], v[5], v[8], v[11]), (0, 0, 0, 1)))


world = {}


def of(i):
    if i not in world:
        p = nodes[i]["parent"]
        world[i] = (of(p) @ matrix(nodes[i]["transform"])) if 0 <= p < len(nodes) and p != i else matrix(nodes[i]["transform"])
    return world[i]


mirror = Matrix.Scale(-1, 4, Vector((0, 1, 0)))
images = {}
material = bpy.data.materials.new("hull")
material.use_nodes = True
tree = material.node_tree
bsdf = next(n for n in tree.nodes if n.type == "BSDF_PRINCIPLED")
emit = tree.nodes.new("ShaderNodeEmission")
out_node = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
old_uv = tree.nodes.new("ShaderNodeUVMap"); old_uv.uv_map = "original"
textures = {}
objects = []
picks = {}  # per object: which texture each corner shows (index into textures)
for name in names:
    # A node by its name (the first so named) or, where names repeat (the two guns' "recoil"), by its index as #<i>.
    i = int(name[1:]) if name.startswith("#") else next(k for k, n in enumerate(nodes) if n["name"] == name)
    name = nodes[i]["name"]
    verts, faces, uvs, normals, mats, tints, which = [], [], [], [], [], [], []
    for part in nodes[i]["parts"]:
        tex = part.get("maps", {}).get("albedo") or part["texture"]
        if not tex or re.search(skip, tex):
            continue
        if tex not in textures:
            # An HD part's own colour map (under classic/), else the Overhauled picture of an original texture.
            png = (os.path.join(hd, "..", "..", "..", tex) if part.get("maps")
                   else os.path.join(hd, os.path.splitext(os.path.basename(tex))[0] + ".png"))
            node = tree.nodes.new("ShaderNodeTexImage")
            node.image = bpy.data.images.load(png)
            tree.links.new(old_uv.outputs["UV"], node.inputs["Vector"])
            textures[tex] = node
        # The game tints an original texture by the part's diffuse colour (the track plates' grey co256 by red, the
        # electric charge's one picture by five greys), kept per corner. A part that glows has a black diffuse colour
        # and shows its texture in its emissive one (the Commander's pulse cannon: the laser's blue core and white
        # coils, which came out as a black box without this), so the two are added.
        lit, glow = list(part.get("diffuse", [1, 1, 1, 1]))[:3], list(part.get("emissive", [0, 0, 0]))[:3]
        tint = (*[min(1.0, a + b) for a, b in zip(lit, glow)], 1) if not part.get("maps") else (1, 1, 1, 1)
        pos = part["positions"]
        nrm = part["normals"]
        uv = part["uvs"]
        idx = part.get("indices") or list(range(len(pos) // 3))
        m = mirror @ of(i)
        turn = m.to_3x3().inverted().transposed()
        base = len(verts)
        for k in range(len(pos) // 3):
            verts.append(m @ Vector(pos[3 * k:3 * k + 3]))
        for t in range(0, len(idx), 3):
            a, b, c = idx[t:t + 3]
            faces.append((base + a, base + c, base + b))  # mirrored: wind the other way
            for k in (a, c, b):
                uvs.append((uv[2 * k], 1 - uv[2 * k + 1]))
                normals.append((turn @ Vector(nrm[3 * k:3 * k + 3])).normalized())
                tints.append(tint)
                which.append(list(textures).index(tex))
            mats.append(tex)
    if not faces:
        continue
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    layer = me.uv_layers.new(name="original")
    for loop, value in zip(me.loops, uvs):
        layer.data[loop.index].uv = value
    me.normals_split_custom_set([tuple(n) for n in normals])
    colour = me.color_attributes.new("tint", "FLOAT_COLOR", "CORNER")
    for loop, value in zip(me.loops, tints):
        colour.data[loop.index].color = value
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(material)
    obj["texture"] = mats[0]
    objects.append(obj)
    picks[obj.name] = which
    print(f"{name}: {len(faces)} triangles")
# Several textures (a leg's plating, joints and toe): each corner picks its own through a 0/1 attribute per texture.
picked = list(textures.values())[0].outputs["Color"]
for k, node in enumerate(list(textures.values())[1:], 1):
    for obj in objects:
        layer = obj.data.color_attributes.new(f"use{k}", "FLOAT_COLOR", "CORNER")
        for loop, t in zip(obj.data.loops, picks[obj.name]):
            layer.data[loop.index].color = (1, 1, 1, 1) if t == k else (0, 0, 0, 1)
    use = tree.nodes.new("ShaderNodeVertexColor"); use.layer_name = f"use{k}"
    mix = tree.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    tree.links.new(use.outputs["Color"], mix.inputs["Factor"])
    tree.links.new(picked, mix.inputs["A"])
    tree.links.new(node.outputs["Color"], mix.inputs["B"])
    picked = mix.outputs["Result"]
if len(textures) > 1:
    print("textures:", list(textures))
tint = tree.nodes.new("ShaderNodeMix"); tint.data_type = "RGBA"; tint.blend_type = "MULTIPLY"
tint.inputs["Factor"].default_value = 1.0
tree.links.new(picked, tint.inputs["A"])
tint_attr = tree.nodes.new("ShaderNodeVertexColor"); tint_attr.layer_name = "tint"
tree.links.new(tint_attr.outputs["Color"], tint.inputs["B"])
tree.links.new(tint.outputs["Result"], emit.inputs["Color"])

# Weld the triangle soup (UVs stay per corner), then a fresh unwrap shared by all objects.
for obj in objects:
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.select_all(action="DESELECT"); obj.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.remove_doubles(threshold=1e-4)
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.data.uv_layers.new(name="UVMap")
    obj.data.uv_layers.active = obj.data.uv_layers["UVMap"]
bpy.ops.object.select_all(action="DESELECT")
for obj in objects:
    obj.select_set(True)
bpy.context.view_layer.objects.active = objects[0]
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.01, scale_to_bounds=True)
bpy.ops.object.mode_set(mode="OBJECT")

# Bake the old texture (through the original UVs) onto the new layout.
baked = bpy.data.images.new("hull_baked", SIZE, SIZE)
target = tree.nodes.new("ShaderNodeTexImage"); target.image = baked
for n in tree.nodes:
    n.select = False
target.select = True; tree.nodes.active = target
tree.links.new(emit.outputs["Emission"], out_node.inputs["Surface"])
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 4
scene.render.bake.margin = 16
bpy.ops.object.bake(type="EMIT")
png = os.path.splitext(out)[0] + "-albedo.png"
baked.filepath_raw = png; baked.file_format = "PNG"; baked.save()

# The exported material: the baked picture on the new UVs, no emission.
for n in list(tree.nodes):
    if n not in (bsdf, out_node, target):
        tree.nodes.remove(n)
uvnode = tree.nodes.new("ShaderNodeUVMap"); uvnode.uv_map = "UVMap"
tree.links.new(uvnode.outputs["UV"], target.inputs["Vector"])
tree.links.new(target.outputs["Color"], bsdf.inputs["Base Color"])
tree.links.new(bsdf.outputs["BSDF"], out_node.inputs["Surface"])
bsdf.inputs["Metallic"].default_value = 0.3
bsdf.inputs["Roughness"].default_value = 0.7
for obj in objects:
    obj.data.uv_layers.remove(obj.data.uv_layers["original"])
    for layer in [c.name for c in obj.data.color_attributes]:  # glTF viewers would tint the baked picture again
        obj.data.color_attributes.remove(obj.data.color_attributes[layer])
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_yup=True)
print("written", out, png, sum(len(o.data.polygons) for o in objects), "triangles")
