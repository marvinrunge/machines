"""Bring a Tripo model down to a game budget: decimate (collapse), unwrap the coarse model afresh and bake the fine
one onto it: Colour, ORM (occlusion, roughness, metal) and its shading normal (geometry and Tripo's own normal map)
as a tangent-space normal map, so plates, rivets and edges still catch the light.
    blender -b --factory-startup --python-exit-code 1 -P reduce_piece.py -- <in.glb> <out.glb> <triangles | coarse.glb> [px 2048] [planar degrees 1] [object name]"""
import bpy, sys, os, math
args = sys.argv[sys.argv.index("--") + 1:]
src, out = args[0], args[1]
# <triangles> may instead be a coarse GLB already built to the budget (build_gatling.py lean): then only the bake runs.
COARSE = args[2] if args[2].lower().endswith(".glb") else None
target = 0 if COARSE else int(args[2])
PX = int(args[3]) if len(args) > 3 else 2048
PLANAR = float(args[4]) if len(args) > 4 else 1.0   # degrees within which faces count as one plane
NAME = args[5] if len(args) > 5 else "piece"   # the object's name in the GLB (fit_gun.py looks for "spin")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
bpy.ops.object.select_all(action="DESELECT")
for o in meshes: o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes) > 1: bpy.ops.object.join()
hi = bpy.context.view_layer.objects.active
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
def tris(o):
    o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
n0 = tris(hi)
lo = hi.copy(); lo.data = hi.data.copy(); lo.name = hi.name + "_lo"; bpy.context.scene.collection.objects.link(lo)
if COARSE:
    bpy.data.objects.remove(lo)
    before = set(bpy.context.scene.objects)
    bpy.ops.import_scene.gltf(filepath=COARSE)
    parts = [o for o in bpy.context.scene.objects if o not in before and o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = lo = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
else:
    bpy.context.view_layer.objects.active = lo
    bpy.ops.object.select_all(action="DESELECT"); lo.select_set(True)
    # Tripo's vertices are split along its UV seams; welded first, the collapse no longer treats every seam as an edge
    # to keep (or to tear). Then the triangles lying in one plane are merged, which costs the outline nothing: Tripo
    # spends thousands on flat plates. Only what is still over the budget is collapsed.
    import bmesh
    bm = bmesh.new(); bm.from_mesh(lo.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=max(lo.dimensions) * 1e-5)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(PLANAR), verts=bm.verts, edges=bm.edges,
                             delimit={"NORMAL"})
    bmesh.ops.triangulate(bm, faces=bm.faces, quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(lo.data); bm.free(); lo.data.update()
    n_planar = tris(lo)
    if n_planar > target:
        m = lo.modifiers.new("dec", "DECIMATE"); m.decimate_type = "COLLAPSE"; m.ratio = target / n_planar
        m.use_collapse_triangulate = True
        bpy.ops.object.modifier_apply(modifier="dec")
    print("RESULT planar", n_planar)
n1 = tris(lo)
# Smoothed before the bake: the tangent-space normals are taken against the coarse model's own shading (a coarse
# model given keeps the smoothing it was built with).
if not COARSE: bpy.ops.object.shade_smooth_by_angle(angle=0.6)
# Collapsing pulls triangles across the seams of Tripo's UV atlas (white cracks), so the coarse model is unwrapped
# afresh and everything is baked onto it from the fine one: Colour and ORM through an emission shader, the shading
# normal (geometry and Tripo's normal map) in tangent space.
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=0.004, area_weight=0.0, scale_to_bounds=True)
bpy.ops.object.mode_set(mode="OBJECT")
mat = hi.data.materials[0]; nt = mat.node_tree
# The maps are told by where they lead, not by their names (Tripo's say Color_/ORM_/NormalGL_, re-exported ones don't).
src_img = {}
for n in nt.nodes:
    if n.type != "TEX_IMAGE" or not n.image: continue
    to = [l.to_node for l in n.outputs["Color"].links]
    if any(t.type == "NORMAL_MAP" for t in to): src_img["Normal"] = n
    elif any(t.type == "BSDF_PRINCIPLED" and l.to_socket.name == "Base Color"
             for l in n.outputs["Color"].links for t in [l.to_node]): src_img["Color"] = n
    elif any(t.type in ("SEPRGB", "SEPARATE_COLOR", "SEPARATE_RGB") for t in to): src_img["ORM"] = n
out_node = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
surf_link = out_node.inputs["Surface"].links[0].from_socket
emit = nt.nodes.new("ShaderNodeEmission")
lomat = bpy.data.materials.new("piece"); lomat.use_nodes = True; lo.data.materials.clear(); lo.data.materials.append(lomat)
ln = lomat.node_tree.nodes; ll = lomat.node_tree.links
bsdf = next(n for n in ln if n.type == "BSDF_PRINCIPLED")
sc = bpy.context.scene
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.render.bake.use_selected_to_active = True
dim = max(hi.dimensions); sc.render.bake.cage_extrusion = dim * 0.015; sc.render.bake.max_ray_distance = dim * 0.04
sc.render.bake.margin = 6
def target(name, colour):
    img = bpy.data.images.new(name, PX, PX, alpha=False); img.colorspace_settings.name = colour
    t = ln.new("ShaderNodeTexImage"); t.image = img; ln.active = t
    for n in ln: n.select = False
    t.select = True
    return t
def bake(kind, **kw):
    bpy.ops.object.select_all(action="DESELECT"); hi.select_set(True); lo.select_set(True)
    bpy.context.view_layer.objects.active = lo
    bpy.ops.object.bake(type=kind, **kw)
baked = {}
for key, colour in (("Color", "sRGB"), ("ORM", "Non-Color")):
    if key not in src_img: continue
    t = target(key + "_baked", colour)
    nt.links.new(src_img[key].outputs["Color"], emit.inputs["Color"])
    nt.links.new(emit.outputs[0], out_node.inputs["Surface"])
    sc.cycles.samples = 1
    bake("EMIT"); baked[key] = t
nt.links.new(surf_link, out_node.inputs["Surface"])
t = target("Normal_baked", "Non-Color"); sc.cycles.samples = 4
bake("NORMAL", normal_space="TANGENT"); baked["Normal"] = t
for t in baked.values(): t.image.pack()
ll.new(baked["Color"].outputs["Color"], bsdf.inputs["Base Color"])
if "ORM" in baked:
    sep = ln.new("ShaderNodeSeparateColor"); ll.new(baked["ORM"].outputs["Color"], sep.inputs[0])
    ll.new(sep.outputs[1], bsdf.inputs["Roughness"]); ll.new(sep.outputs[2], bsdf.inputs["Metallic"])
nm = ln.new("ShaderNodeNormalMap"); ll.new(baked["Normal"].outputs["Color"], nm.inputs["Color"]); ll.new(nm.outputs[0], bsdf.inputs["Normal"])
bpy.data.objects.remove(hi)
lo.name = NAME
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", export_image_format="JPEG", export_jpeg_quality=92)
print("RESULT", n0, "->", n1, "tris", PX, "px", os.path.getsize(out) // 1024, "KB")
