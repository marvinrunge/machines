"""Wide soft shade, every moving part by itself (parts turn, and Wired puts machines together from parts), baked into its own unwrap (weit.npy, read by baukasten.paint):
weit_ao.py -- <model.json> <reach in metres> <folder>:<part of the texture name>=<node,node>...
with=<node+node...>: these nodes never move against each other and shade each other"""
import bpy, sys, json, numpy as np
R = "C:/Projekte/machines/renders/hd-parts/"; A = sys.argv[sys.argv.index("--") + 1:]; fam = [x for a in A if a.startswith("with=") for x in a[5:].split("+")]; A = [a for a in A if not a.startswith("with=")]; want = {n: f.split(":") for a in A[2:] for f, ns in [a.split("=")] for n in ns.split(",")}
S = 1024; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc = bpy.context.scene; world = []; bins = {}; low = {f: 9 for f, _ in want.values()}
for n in json.load(open(A[0], encoding="utf8"))["rig"]["nodes"]:
    t = np.array(n["transform"], float)      # turned nodes do not matter, every part is baked alone
    n["name"] in fam and print("RESULT family", n["name"], "turned" if np.abs(t[:9].reshape(3, 3) - np.eye(3)).max() > 1e-3 else "straight"); world.append(t[9:] + (world[n["parent"]] if n["parent"] >= 0 else 0))
    for p in n.get("parts") or []:
        i = np.array(p["indices"], int)
        if n["name"] not in want and n["name"] not in fam: continue
        if not len(i): continue
        q = (np.array(p["positions"], float).reshape(-1, 3)[i] + world[-1]).reshape(-1, 3, 3)
        if not p.get("maps") and np.ptp(q[..., 2]) < .02: print("RESULT left out, flat", n["name"], len(q)); continue      # the painted shadow plate
        m = np.array(p["normals"], float).reshape(-1, 3)[i].reshape(-1, 3, 3); u = np.array(p["uvs"], float).reshape(-1, 2)[i].reshape(-1, 3, 2) * [1, -1] + [0, 1]
        turn = (np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) * m.sum(1)).sum(1) < 0; q[turn] = q[turn][:, ::-1]; u[turn] = u[turn][:, ::-1]
        f, x = want.get(n["name"], (None, "")); f = f if x in ((p.get("maps") or {}).get("albedo") or "-") else None
        if f or n["name"] in fam: bins.setdefault((f, n["name"]), []).append((q, u)); print("RESULT", n["name"], f, len(q))
sc.render.engine = "CYCLES"
try:
    pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); sc.cycles.device = "GPU"
    for d in pr.devices: d.use = d.type == "OPTIX"
except Exception as e: print("RESULT on the processor", e); sc.cycles.device = "CPU"
sc.render.threads_mode = "FIXED"; sc.render.threads = 6; sc.cycles.samples = 96
mt = bpy.data.materials.new("ao"); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); N = nt.nodes.new; a = N("ShaderNodeAmbientOcclusion"); a.samples = 8; a.inputs["Distance"].default_value = float(A[1]); e = N("ShaderNodeEmission"); nt.links.new(a.outputs["AO"], e.inputs[0]); nt.links.new(e.outputs[0], N("ShaderNodeOutputMaterial").inputs[0]); tn = N("ShaderNodeTexImage"); nt.nodes.active = tn
obs = {}; names = {}
for f, l in bins.items():
    q = np.concatenate([x[0] for x in l]).reshape(-1, 3); u = np.concatenate([x[1] for x in l]).reshape(-1, 2); me = bpy.data.meshes.new(str(f)); me.from_pydata(q.tolist(), [], np.arange(len(q)).reshape(-1, 3).tolist()); me.uv_layers.new().data.foreach_set("uv", u.ravel()); me.materials.append(mt); o = obs[f] = bpy.data.objects.new(str(f), me); sc.collection.objects.link(o); names[o.name] = f[1]
for f in low:
  im = bpy.data.images.new(f, S, S, float_buffer=True, is_data=True); im.pixels.foreach_set(np.full(S * S * 4, -1, np.float32)); im.update(); tn.image = im
  for (g, _), o in obs.items():
    if g != f: continue
    for x in obs.values(): x.hide_render = x is not o and not (_ in fam and names[x.name] in fam)
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    sc.render.bake.margin = 8; sc.render.bake.use_clear = False; bpy.ops.object.bake(type="EMIT")
  v = np.empty(S * S * 4, np.float32); im.pixels.foreach_get(v); v = v.reshape(S, S, 4)[..., 0]
  ok = v >= 0; w = np.where(ok, v, 0); c = ok * 1.; k = 5      # soft over a few texels, only from painted ones
  for ax in (0, 1): w = sum(np.roll(w, d, ax) for d in range(-k, k + 1)); c = sum(np.roll(c, d, ax) for d in range(-k, k + 1))
  v = np.where(ok, w / np.maximum(c, 1e-6), 1).astype(np.float32); np.save(R + f + "/bau/weit.npy", v); print("RESULT weit", f, "covered", round(ok.mean(), 2), "spread", np.percentile(v[ok], [5, 25, 50, 75, 95]).round(2))
