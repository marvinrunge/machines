"""Close-ups of the trial model in Blender: bau_sicht.py -- <folder> [<shot>...]      bau.json "sicht": {"tor": [[camera x, y, z], [target x, y, z], lens degrees]}, metres in the building's space
-> <folder>/sicht/<shot>.png, drawn as the game shows it (left-handed), with a plain sun; a building not yet painted shows grey"""
import bpy, sys, json, math, os, numpy as np
from mathutils import Vector, Matrix
R = "C:/Projekte/machines/"; H = R + "renders/hd-parts/"; fam, *only = sys.argv[sys.argv.index("--") + 1:]; E = json.load(open(H + fam + "/bau.json", encoding="utf8")); src = H + "probe-hand/" + E["id"] + ".json"; os.makedirs(H + fam + "/sicht", exist_ok=True)
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc = bpy.context.scene; N = json.load(open(src))["rig"]["nodes"]; mats = {}


def world(i):
    t = np.array(N[i]["transform"], float); A, p = t[:9].reshape(3, 3).T, t[9:]
    if N[i]["parent"] < 0: return A, p
    B, b = world(N[i]["parent"]); return B @ A, B @ p + b


def material(q):
    M = q.get("maps") or {}; key = M.get("albedo", "") or str(q["diffuse"]) + str(q.get("texture"))
    if key in mats: return mats[key]
    m = mats[key] = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if not M: c = (.02, .9, .05, 1) if "scrn" in (q.get("texture") or "") else (*q["diffuse"][:3], 1); b.inputs["Base Color"].default_value = c; b.inputs["Emission Color"].default_value = c; b.inputs["Emission Strength"].default_value = .8 if "scrn" in (q.get("texture") or "") else 0; return m
    def img(k, col): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(R + "classic/" + M[k], check_existing=True); t.image.colorspace_settings.name = "sRGB" if col else "Non-Color"; return t.outputs[0]
    nt.links.new(img("albedo", 1), b.inputs["Base Color"]); s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(img("orm", 0), s.inputs[0]); r = nt.nodes.new("ShaderNodeMath"); r.operation = "MULTIPLY"; r.inputs[1].default_value = 1.7; r.use_clamp = True; nt.links.new(s.outputs[1], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Roughness"]); nt.links.new(s.outputs[2], b.inputs["Metallic"])
    n = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(img("normal", 0), n.inputs["Color"]); nt.links.new(n.outputs[0], b.inputs["Normal"])
    if M.get("emission"): nt.links.new(img("emission", 1), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.6
    return m


for i, n in enumerate(N):
    if n["name"] not in E["knoten"]: continue
    A, p = world(i)
    for q in n["parts"]:
        ix = np.array(q["indices"]); P = (np.array(q["positions"], float).reshape(-1, 3) @ A.T + p)[ix].reshape(-1, 3, 3); K = (np.array(q["normals"], float).reshape(-1, 3) @ A.T)[ix].reshape(-1, 3, 3) if q.get("normals") else np.zeros_like(P) + [0, 0, 1]; U = np.array(q["uvs"], float).reshape(-1, 2)[ix].reshape(-1, 3, 2) * [1, -1] + [0, 1]
        f = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * K.sum(1)).sum(1) < 0; P[f] = P[f][:, ::-1]; U[f] = U[f][:, ::-1]; K[f] = K[f][:, ::-1]
        me = bpy.data.meshes.new("x"); me.from_pydata(P.reshape(-1, 3).tolist(), [], np.arange(len(P) * 3).reshape(-1, 3).tolist()); me.uv_layers.new().data.foreach_set("uv", U.ravel()); me.polygons.foreach_set("use_smooth", [True] * len(P)); me.normals_split_custom_set(K.reshape(-1, 3).tolist()); me.materials.append(material(q)); sc.collection.objects.link(bpy.data.objects.new("x", me))
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, -.01)); g = bpy.data.materials.new("g"); g.use_nodes = True; next(n for n in g.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.30, .27, .23, 1); bpy.context.object.data.materials.append(g)
sc.render.engine = "CYCLES"; sc.cycles.samples = 48; sc.cycles.use_denoising = False; sc.render.resolution_x, sc.render.resolution_y = 1600, 1000; sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except TypeError: pass
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); sc.cycles.device = "GPU"
    for d in pr.devices: d.use = d.type == "OPTIX"
except Exception as x: print("RESULT on the processor", x)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.82, .88, 1, 1); b.inputs[1].default_value = .9
l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = 3.6; l.data.angle = .03; l.rotation_euler = Vector((-.55, .45, -.75)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(l); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam
for name, (c, t, deg) in E["sicht"].items():
    if only and name not in only: continue
    cam.data.angle = math.radians(deg); cam.location = c; cam.rotation_euler = (Vector(t) - Vector(c)).to_track_quat("-Z", "Y").to_euler(); f = H + fam + "/sicht/" + name + ".png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(f, check_existing=False); x = np.empty(1600 * 1000 * 4, np.float32); i.pixels.foreach_get(x); i.pixels.foreach_set(x.reshape(1000, 1600, 4)[:, ::-1].ravel()); i.filepath_raw = f; i.file_format = "PNG"; i.save(); print("RESULT shot", f)
