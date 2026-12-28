"""soft shade of the whole room into the building's own sheet (weit.npy, read by bau_lack.py), after bau_ao.py: every piece shades every other, the kit's pieces only cast (their sheet is shared by all buildings). schatten.py -- <building>"""
import bpy, sys, json, numpy as np
I = "C:/Projekte/machines/renders/hd-parts/innen/"; b = sys.argv[sys.argv.index("--") + 1]; D = I + b + "/"; E = json.load(open(D + "bau.json", encoding="utf8")); S = 1024; plan = json.load(open(D + "plan.json")); parts = next(n for n in json.load(open(D + "roh.json"))["rig"]["nodes"] if n["name"] == "interior")["parts"]
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc = bpy.context.scene; mt = bpy.data.materials.new("ao"); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); Q = nt.nodes.new
a = Q("ShaderNodeAmbientOcclusion"); a.samples = 8; a.inputs["Distance"].default_value = float(E.get("weite", 3.)); e = Q("ShaderNodeEmission"); nt.links.new(a.outputs["AO"], e.inputs[0]); nt.links.new(e.outputs[0], Q("ShaderNodeOutputMaterial").inputs[0]); tn = Q("ShaderNodeTexImage"); nt.nodes.active = tn; obs = []; rest = []


def netz(P, U, name): me = bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1, 3).tolist(), [], np.arange(len(P) * 3).reshape(-1, 3).tolist()); me.uv_layers.new().data.foreach_set("uv", U.ravel()); me.materials.append(mt); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


for g, q in zip(plan, parts):
    P = np.array(q["positions"], float).reshape(-1, 3, 3); K = np.array(q["normals"], float).reshape(-1, 3, 3); U = np.array(q["uvs"], float).reshape(-1, 3, 2) * [1, -1] + [0, 1]; f = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * K.sum(1)).sum(1) < 0; P[f] = P[f][:, ::-1]; U[f] = U[f][:, ::-1]
    if g.startswith("kit/"): rest.append((P, U))
    else: obs.append((netz(P, U, g), g))
if rest: netz(np.concatenate([p for p, u in rest]), np.concatenate([u for p, u in rest]), "kit")
sc.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); sc.cycles.device = "GPU"
    for d in pr.devices: d.use = d.type == "OPTIX"
except Exception as x: print("RESULT on the processor", x); sc.cycles.device = "CPU"
sc.render.threads_mode = "FIXED"; sc.render.threads = 6; sc.cycles.samples = 96
for t in E["teile"]:
    layers = []; done = {}
    for o, g in obs:
        if g.split("/")[0] != t: continue
        n = done[g] = done.get(g, -1) + 1
        if n == len(layers): im = bpy.data.images.new(t, S, S, float_buffer=True, is_data=True); im.pixels.foreach_set(np.full(S * S * 4, -1, np.float32)); im.update(); layers.append(im)
        tn.image = layers[n]; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; bpy.ops.object.bake(type="EMIT")
    v = np.full((S, S), -1, np.float32); alle = []
    for im in layers: q = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(q); q = q.reshape(S, S, 4)[..., 0]; alle.append(q.copy()); v = np.maximum(v, q)
    if E.get("schatten") == "mitte": a_ = np.stack(alle); a_ = np.where(a_ >= 0, a_, np.nan); v = np.where((v >= 0), np.nanmedian(a_, 0), -1).astype(np.float32)      # where the brightest one of many equal pieces would draw stripes
    ok = v >= 0; w = np.where(ok, v, 0); c = ok * 1.
    for ax in (0, 1): w = sum(np.roll(w, d, ax) for d in range(-2, 3)); c = sum(np.roll(c, d, ax) for d in range(-2, 3))
    np.save(D + t + "/bau/weit.npy", np.where(ok, w / np.maximum(c, 1e-6), 1).astype(np.float32)); print("RESULT shade", t, "covered", round(ok.mean(), 2), "spread", np.percentile(v[ok], [5, 25, 50, 75, 95]).round(2))
