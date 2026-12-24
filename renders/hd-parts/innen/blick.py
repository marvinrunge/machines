"""blick.py -- <model.json> <out prefix> <x,y,z,tx,ty,tz>... [grad=78] [nurohne=<n>]   an interior alone, seen from inside, lit by its rig's lights (as bau_sicht.py draws, left-handed); original textures from classic/hd"""
import bpy, sys, json, math, os, numpy as np
from mathutils import Vector
R = "C:/Projekte/machines/classic/"; J, OUT, *A = sys.argv[sys.argv.index("--") + 1:]; kw = dict(a.split("=") for a in A if "=" in a); eyes = [[float(v) for v in a.split(",")] for a in A if "=" not in a]
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc = bpy.context.scene; rig = json.load(open(J))["rig"]; mats = {}


def material(q):
    M = q.get("maps") or {}; tx = (q.get("texture") or "").split("/")[-1].split(".")[0]; key = M.get("albedo") or str(q["diffuse"]) + tx + str(q["emissive"])
    if key in mats: return mats[key]
    m = mats[key] = bpy.data.materials.new("m"); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); m.use_backface_culling = True

    def img(f, col): t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f, check_existing=True); t.image.colorspace_settings.name = "sRGB" if col else "Non-Color"; return t.outputs[0]
    if M:
        nt.links.new(img(R + M["albedo"], 1), b.inputs["Base Color"]); s = nt.nodes.new("ShaderNodeSeparateColor"); nt.links.new(img(R + M["orm"], 0), s.inputs[0]); r = nt.nodes.new("ShaderNodeMath"); r.operation = "MULTIPLY"; r.inputs[1].default_value = 1.7; r.use_clamp = True; nt.links.new(s.outputs[1], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Roughness"]); mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = .6; nt.links.new(s.outputs[2], mm.inputs[0]); nt.links.new(mm.outputs[0], b.inputs["Metallic"])
        n = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(img(R + M["normal"], 0), n.inputs["Color"]); nt.links.new(n.outputs[0], b.inputs["Normal"])
        if M.get("emission"): nt.links.new(img(R + M["emission"], 1), b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.6
        return m
    b.inputs["Roughness"].default_value = .8; f = R + "hd/models/texture4/" + tx + ".png"
    if tx and os.path.exists(f):
        o = img(f, 1); nt.links.new(o, b.inputs["Base Color"])
        if sum(q["emissive"][:3]) > 0 or tx == "scrn1": nt.links.new(o, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 1.
        t = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
        if tx.endswith("_bt"): nt.links.new(t.outputs[1], b.inputs["Alpha"])
    else: b.inputs["Base Color"].default_value = (*q["diffuse"][:3], 1); b.inputs["Emission Color"].default_value = (*q["emissive"][:3], 1); b.inputs["Emission Strength"].default_value = 1
    return m


n = next(x for x in rig["nodes"] if x["name"] == "interior")
for q in n["parts"]:
    ix = np.array(q["indices"]); P = np.array(q["positions"], float).reshape(-1, 3)[ix].reshape(-1, 3, 3); K = np.array(q["normals"], float).reshape(-1, 3)[ix].reshape(-1, 3, 3); U = np.array(q["uvs"], float).reshape(-1, 2)[ix].reshape(-1, 3, 2) * [1, -1] + [0, 1]
    f = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * K.sum(1)).sum(1) < 0; P[f] = P[f][:, ::-1]; U[f] = U[f][:, ::-1]; K[f] = K[f][:, ::-1]
    me = bpy.data.meshes.new("x"); me.from_pydata(P.reshape(-1, 3).tolist(), [], np.arange(len(P) * 3).reshape(-1, 3).tolist()); me.uv_layers.new().data.foreach_set("uv", U.ravel()); me.polygons.foreach_set("use_smooth", [True] * len(P)); me.normals_split_custom_set(K.reshape(-1, 3).tolist()); me.materials.append(material(q)); sc.collection.objects.link(bpy.data.objects.new("x", me))
for l in rig["lights"]:
    s = max(l["colour"]); o = bpy.data.objects.new("p", bpy.data.lights.new("p", "POINT")); o.location = l["position"]; o.data.color = [c / s for c in l["colour"]]; o.data.energy = 26 * l["range"] * math.sqrt(s); o.data.shadow_soft_size = .6; o.data.use_shadow = False; sc.collection.objects.link(o)
for e in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: sc.render.engine = e; break
    except TypeError: pass
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.9, .93, 1, 1); b.inputs[1].default_value = .22
sc.render.resolution_x, sc.render.resolution_y = 1600, 1000; sc.view_settings.view_transform = "AgX"; cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.angle = math.radians(float(kw.get("grad", 78))); cam.data.clip_start = .05; os.makedirs(os.path.dirname(OUT), exist_ok=True)
for i, e in enumerate(eyes):
    c, t = Vector(e[:3]), Vector(e[3:]); cam.location = c; cam.rotation_euler = (t - c).to_track_quat("-Z", "Y").to_euler(); f = f"{OUT}-{i}.png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(f, check_existing=False); x = np.empty(1600 * 1000 * 4, np.float32); im.pixels.foreach_get(x); im.pixels.foreach_set(x.reshape(1000, 1600, 4)[:, ::-1].ravel()); im.filepath_raw = f; im.file_format = "PNG"; im.save(); print("RESULT", f)
