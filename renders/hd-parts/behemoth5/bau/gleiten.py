"""(args: <built.json> <out.png> [samples] [views az,el;az,el] [ortho scale] [target x,y,z in world])
The construct clip's slide, checked outside the game (the Studio does not play it): hull, rails and arms of the built export
posed at samples of the clip (every node its sample, the rest at rest), plain colours, seen from the front-left and from above.
    blender -b --factory-startup --python-exit-code 1 -P gleiten.py -- <built.json> <out.png> [samples, e.g. 0,10,20,30,40]"""
import bpy, json, sys, math, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; J, out = a[0], a[1]; picks = [int(x) for x in (a[2] if len(a) > 2 else "0,10,20,30,40").split(",")]
VIEWS = [tuple(map(float, v.split(","))) for v in (a[3] if len(a) > 3 else "35,15;0,89").split(";")]
SCALE = float(a[4]) if len(a) > 4 else 17; TGT = tuple(map(float, (a[5] if len(a) > 5 else "2.5,0,5").split(",")))
m = json.load(open(J)); N = m["rig"]["nodes"]; clip = m["rig"]["animations"]["construct"]["tracks"]


def M(t):
    q = np.eye(4); q[:3, 0], q[:3, 1], q[:3, 2], q[:3, 3] = t[0:3], t[3:6], t[6:9], t[9:12]; return q


COL = {"hip": (.5, .5, .5, 1), "arm02": (.8, .1, .1, 1), "arm03": (.9, .5, .1, 1), "claw": (.2, .6, .9, 1), "fplat": (1, 1, 0, 1)}
sc = bpy.context.scene
for eng in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
    try: sc.render.engine = eng; break
    except TypeError: pass
sc.render.resolution_x = sc.render.resolution_y = 700
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
sun = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); sun.data.energy = 3; sun.rotation_euler = (.6, .2, .8); sc.collection.objects.link(sun)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = SCALE
mats = {}
for k, c in COL.items():
    mt = bpy.data.materials.new(k); mt.use_nodes = True; next(n for n in mt.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = c; mats[k] = mt
tiles = []
for s in picks:
    for o in list(bpy.data.objects):
        if o.type == "MESH": bpy.data.objects.remove(o)
    W = []
    for i, n in enumerate(N):
        t = n["transform"]
        for tr in clip:
            if tr["node"] == i: t = tr["samples"][min(s, len(tr["samples"]) - 1)]
        W.append(M(t) if n["parent"] < 0 else W[n["parent"]] @ M(t))
    for i, n in enumerate(N):
        key = next((k for k in COL if k in n["name"]), None)
        if not key or not n["parts"]: continue
        P = np.concatenate([np.array(p["positions"], float).reshape(-1, 3) for p in n["parts"]]); P = (W[i][:3, :3] @ P.T).T + W[i][:3, 3]
        me = bpy.data.meshes.new(n["name"]); me.from_pydata(P.tolist(), [], [(j, j + 1, j + 2) for j in range(0, len(P), 3)]); me.materials.append(mats[key])
        ob = bpy.data.objects.new(n["name"], me); sc.collection.objects.link(ob)
    for view, (az, el) in ((f"v{k}", v) for k, v in enumerate(VIEWS)):
        d = Vector((math.cos(math.radians(el)) * math.cos(math.radians(az)), math.cos(math.radians(el)) * math.sin(math.radians(az)), math.sin(math.radians(el))))
        tgt = Vector(TGT); cam.location = tgt + d * 40; cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        f = bpy.path.abspath(f"//{s}{view}.png"); sc.render.filepath = out + f".{s}{view}.png"; bpy.ops.render.render(write_still=True); tiles.append(sc.render.filepath)
A = []
for p in tiles:
    i = bpy.data.images.load(p); ww, hh = i.size; A.append(np.array(i.pixels[:], np.float32).reshape(hh, ww, 4)[::-1])
nv = len(VIEWS); rows = [np.concatenate(A[r::nv], 1) for r in range(nv)]; T = np.concatenate(rows, 0); hh, ww = T.shape[:2]
i = bpy.data.images.new("t", ww, hh); i.pixels.foreach_set(T[::-1].astype(np.float32).ravel()); i.filepath_raw = out; i.file_format = "PNG"; i.save()
print("RESULT", out, "samples", picks)
