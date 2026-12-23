"""Soft shade of a whole building into each piece's own unwrap (weit.npy, read by bau_lack.py): everything that never moves shades everything else and stands on the ground;
doors (bau.json "tueren") and pads are shaded by themselves.   bau_ao.py -- <folder> [<piece>...]"""
import bpy, sys, json, os, numpy as np
H = "C:/Projekte/machines/renders/hd-parts/"; fam, *only = sys.argv[sys.argv.index("--") + 1:]; E = json.load(open(H + fam + "/bau.json", encoding="utf8")); S = 1024; reach = float(E.get("weite", 4.))
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc = bpy.context.scene; N = json.load(open(H + "probe-hand/" + E["id"] + ".json"))["rig"]["nodes"]


def world(i):
    t = np.array(N[i]["transform"], float); R, p = t[:9].reshape(3, 3).T, t[9:]
    if N[i]["parent"] < 0: return R, p
    A, b = world(N[i]["parent"]); return A @ R, A @ p + b


obs = []
mt = bpy.data.materials.new("ao"); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); Q = nt.nodes.new; a = Q("ShaderNodeAmbientOcclusion"); a.samples = 8; a.inputs["Distance"].default_value = reach; e = Q("ShaderNodeEmission"); nt.links.new(a.outputs["AO"], e.inputs[0]); nt.links.new(e.outputs[0], Q("ShaderNodeOutputMaterial").inputs[0]); tn = Q("ShaderNodeTexImage"); nt.nodes.active = tn
for i, n in enumerate(N):
    if n["name"] not in E["knoten"]: continue
    alone = n["name"] in E.get("tueren", {}) or n["name"] == "fpad" or n["name"].startswith("pad"); R, p = world(i)
    for spec, q in zip(E["knoten"][n["name"]], n["parts"]):
        g = spec.split(":")[0]; P = (np.array(q["positions"], float).reshape(-1, 3) @ R.T + p).reshape(-1, 3, 3); K = (np.array(q["normals"], float).reshape(-1, 3) @ R.T).reshape(-1, 3, 3); U = np.array(q["uvs"], float).reshape(-1, 3, 2) * [1, -1] + [0, 1]
        f = (np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) * K.sum(1)).sum(1) < 0; P[f] = P[f][:, ::-1]; U[f] = U[f][:, ::-1]
        me = bpy.data.meshes.new(g); me.from_pydata(P.reshape(-1, 3).tolist(), [], np.arange(len(P) * 3).reshape(-1, 3).tolist()); me.uv_layers.new().data.foreach_set("uv", U.ravel()); me.materials.append(mt); o = bpy.data.objects.new(g, me); sc.collection.objects.link(o); obs.append((o, g, alone))
bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, -.02)); ground = bpy.context.object
sc.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); sc.cycles.device = "GPU"
    for d in pr.devices: d.use = d.type == "OPTIX"
except Exception as x: print("RESULT on the processor", x); sc.cycles.device = "CPU"
sc.render.threads_mode = "FIXED"; sc.render.threads = 6; sc.cycles.samples = 128
for t in E["teile"]:
    if only and t not in only: continue
    layers = []; done = {}
    for o, g, alone in obs:
        if g.split("/")[0] != t: continue
        gb = g.split("@")[0]; n = done[gb] = done.get(gb, -1) + 1      # twins (also the copies <group>@<name>) share their texels: each is baked by itself, and only the shade both have stays
        if n == len(layers): im = bpy.data.images.new(t, S, S, float_buffer=True, is_data=True); im.pixels.foreach_set(np.full(S * S * 4, -1, np.float32)); im.update(); layers.append(im)
        tn.image = layers[n]
        for x, _, al in obs: x.hide_render = x is not o and (alone or al)
        ground.hide_render = alone; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o; sc.render.bake.margin = 6; sc.render.bake.use_clear = False; bpy.ops.object.bake(type="EMIT")
    if not layers: continue
    v = np.full((S, S), -1, np.float32)
    for im in layers: q = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(q); v = np.maximum(v, q.reshape(S, S, 4)[..., 0])
    ok = v >= 0
    if not ok.any(): continue
    w = np.where(ok, v, 0); c = ok * 1.; k = 2
    for ax in (0, 1): w = sum(np.roll(w, d, ax) for d in range(-k, k + 1)); c = sum(np.roll(c, d, ax) for d in range(-k, k + 1))
    v = np.where(ok, w / np.maximum(c, 1e-6), 1).astype(np.float32); np.save(H + fam + "/" + t + "/bau/weit.npy", v); print("RESULT shade", t, "covered", round(ok.mean(), 2), "spread", np.percentile(v[ok], [5, 25, 50, 75, 95]).round(2))
