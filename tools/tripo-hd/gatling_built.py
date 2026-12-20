"""The Reaper 3's auto cannon with more body (user 2026-12-17: "die Gatling sieht mir noch zu platt aus, der Zylinder in
der Mitte soll auch weg und die Läufe ein bisschen weniger kantig"), built straight into an export in place of the
Overhauled-like one of 2026-12-08: no hub between the barrels, twelve smooth sides to each instead of eight flat ones, a
tapered socket where it leaves the drum, a stepped drum, a neck into the arm. The measures outside stay the old ones.
    blender -b --factory-startup --python-exit-code 1 -P gatling_built.py -- <built.json in> <built.json out> <texture folder> <base albedo.png>
The base albedo is plain gunmetal with baked occlusion; repaint_views.py puts the paint over it. Its own UVs: a barrel is
one unrolled strip, its muzzle a disc."""
import json, math, os, sys
import bpy
import numpy as np

source, target, name, base = sys.argv[sys.argv.index("--") + 1:]
CANVAS, SIZE = 4.1, 2048
RING, BARREL, CAP, BORE = 0.3535, 0.150, 0.168, 0.092
tris, tone = [], []  # corners (point, normal, uv); the base's grey


def add(points, normals, uvs, grey):
    a, b, c = (np.array(p) for p in points)
    n = np.cross(b - a, c - a)
    if np.linalg.norm(n) < 1e-9:
        return
    if n @ np.sum(normals, 0) < 0:
        points, normals, uvs = points[::-1], normals[::-1], uvs[::-1]
    tris.append([np.r_[p, n, np.array(u) / CANVAS] for p, n, u in zip(points, normals, uvs)])
    tone.append(grey)


def lathe(profile, centre, sides, corner, width, greys, inward=False):
    """Bands about an axis along x, smooth around it, crisp from band to band; the strip lies at corner, along v."""
    v = corner[1]
    for (x0, r0), (x1, r1), grey in zip(profile, profile[1:], greys):
        length = math.hypot(x1 - x0, r1 - r0)
        nx, nr = -(r1 - r0) / length, (x1 - x0) / length
        for s in range(sides):
            quad = []
            for k, (x, r, w) in ((s, (x0, r0, v)), (s + 1, (x0, r0, v)), (s + 1, (x1, r1, v + length)), (s, (x1, r1, v + length))):
                t = 2 * math.pi * k / sides
                quad.append(((x, centre[0] + r * math.cos(t), centre[1] + r * math.sin(t)),
                             (nx, nr * math.cos(t), nr * math.sin(t)), (corner[0] + width * k / sides, w)))
            for pick in ((0, 1, 2), (0, 2, 3)):
                add(*[[quad[i][j] for i in pick] for j in range(3)], grey)
        v += length


def disc(x, r, centre, sides, at, look, grey, inner=None, tip=None, dark=0.02):
    """A flat face looking along x, drawn as seen; with inner a ring, with tip a bore running to a point behind it."""
    spot = lambda q, k: (q * math.cos(2 * math.pi * k / sides), q * math.sin(2 * math.pi * k / sides))
    put = lambda xx, p: (xx, centre[0] + p[0], centre[1] + p[1])
    uv = lambda p: (at[0] + p[0], at[1] - p[1])
    n = (look, 0, 0)
    if inner is None:
        for k in range(1, sides - 1):
            ps = [spot(r, 0), spot(r, k), spot(r, k + 1)]
            add([put(x, p) for p in ps], [n] * 3, [uv(p) for p in ps], grey)
        return
    for k in range(sides):
        a, b, c, d = spot(r, k), spot(r, k + 1), spot(inner, k + 1), spot(inner, k)
        add([put(x, p) for p in (a, b, c)], [n] * 3, [uv(p) for p in (a, b, c)], grey)
        add([put(x, p) for p in (a, c, d)], [n] * 3, [uv(p) for p in (a, c, d)], grey)
        into = lambda p: (0.3 * look, -p[0] / inner, -p[1] / inner)
        add([put(x, d), put(x, c), put(tip, (0, 0))], [into(d), into(c), n], [uv(d), uv(c), uv((0, 0))], dark)


for k in range(6):
    t = math.radians(90 + 60 * k)
    centre = (RING * math.cos(t), RING * math.sin(t))
    lathe([(1.095, CAP), (1.18, BARREL), (2.02, BARREL), (2.035, CAP), (2.20, CAP), (2.222, 0.152)], centre, 12,
          (0.02 + (k % 3) * 1.06, 0.02 + (k // 3) * 1.25), 1.02, (0.34, 0.15, 0.36, 0.36, 0.4))
    disc(2.222, 0.152, centre, 12, (3.38 + (k % 2) * 0.36, 0.18 + (k // 2) * 0.36), 1, 0.36, BORE, 1.85)
axis = (0.0, 0.0)
lathe([(0.815, 0.43), (0.786, 0.465), (0.796, 0.555), (0.826, 0.58), (0.925, 0.58), (0.955, 0.535), (1.085, 0.535), (1.105, 0.51)], axis, 18,
      (0.02, 2.53), 3.6, (0.3, 0.3, 0.36, 0.26, 0.36, 0.2, 0.3))
disc(1.105, 0.51, axis, 18, (1.46, 3.55), 1, 0.14)
baked = len(tris)


def neck(profile, sides, strips):
    """The neck from the drum into the arm (user 2026-12-17: "die Gatling ist noch schwebend und nicht ganz am Arm dran":
    20 cm of air lay between them, with a thin stub that ended short of the arm). It ends inside the arm and is round,
    as the whole gun turns on at each shot. It wears paint that is there already: per band (corner, width, start, length) of a
    lathe's strip above, or (centre, radius, radius) of the drum's old back plate with its ribs and screws, which the
    atlas still holds. It stays out of the bake."""
    for (x0, r0), (x1, r1), look in zip(profile, profile[1:], strips):
        length = math.hypot(x1 - x0, r1 - r0)
        nx, nr = (r1 - r0) / length, (x0 - x1) / length
        for s in range(sides):
            quad = []
            for k, x, r, end in ((s, x0, r0, 0), (s + 1, x0, r0, 0), (s + 1, x1, r1, 1), (s, x1, r1, 1)):
                t = 2 * math.pi * k / sides
                if len(look) == 3:
                    uv = (look[0][0] + look[1 + end] * math.cos(t), look[0][1] - look[1 + end] * math.sin(t))
                else:
                    uv = (look[0][0] + look[1] * k / sides, look[0][1] + look[2] + look[3] * end)
                quad.append(((x, r * math.cos(t), r * math.sin(t)), (nx, nr * math.cos(t), nr * math.sin(t)), uv))
            for pick in ((0, 1, 2), (0, 2, 3)):
                add(*[[quad[i][j] for i in pick] for j in range(3)], 0)


drum = ((0.02, 2.53), 3.6)
neck([(0.806, 0.455), (0.705, 0.41), (0.605, 0.255), (0.40, 0.215)], 14,
     [(*drum, 0.180, 0.090), ((0.47, 3.53), 0.425, 0.21), (*drum, 0.180, 0.090)])

corners = np.array(tris).reshape(-1, 8)
assert corners[:, 6:].min() >= 0 and corners[:, 6:].max() <= 1
part = {"diffuse": [1, 1, 1, 1], "ambient": [1, 1, 1], "emissive": [0, 0, 0], "texture": "",
        "positions": np.round(corners[:, :3], 5).ravel().tolist(), "normals": np.round(corners[:, 3:6], 4).ravel().tolist(),
        "uvs": np.round(corners[:, 6:], 6).ravel().tolist(), "indices": list(range(len(corners))),
        "maps": {k: f"meshy/textures/{name}/{k}.jpg" for k in ("albedo", "orm", "normal")}}
data = json.load(open(source, encoding="utf-8"))
for node in data["rig"]["nodes"]:
    if node["name"] == "gun":
        node["parts"] = [part]
json.dump(data, open(target, "w", encoding="utf-8"), separators=(",", ":"))
print(len(tris), "triangles a gun; the machine", sum(len(p["positions"]) // 9 for n in data["rig"]["nodes"] for p in n.get("parts") or []))

# The base: grey by part, times the occlusion Cycles bakes.
corners, tone = corners[:baked * 3], tone[:baked]
bpy.ops.wm.read_factory_settings(use_empty=True)
mesh = bpy.data.meshes.new("gun")
mesh.from_pydata(corners[:, :3].tolist(), [], np.arange(len(corners)).reshape(-1, 3).tolist())
layer = mesh.uv_layers.new(name="UVMap")
layer.data.foreach_set("uv", (corners[:, 6:] * [1, -1] + [0, 1]).ravel())
attribute = mesh.color_attributes.new("tone", "FLOAT_COLOR", "CORNER")
attribute.data.foreach_set("color", np.c_[np.repeat(np.repeat(tone, 3)[:, None], 3, 1), np.ones(len(corners))].ravel())
obj = bpy.data.objects.new("gun", mesh)
bpy.context.scene.collection.objects.link(obj)
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
material = bpy.data.materials.new("gun")
material.use_nodes = True
tree = material.node_tree
mesh.materials.append(material)
picture = tree.nodes.new("ShaderNodeTexImage")
tree.nodes.active = picture
read = tree.nodes.new("ShaderNodeVertexColor")
read.layer_name = "tone"
glow = tree.nodes.new("ShaderNodeEmission")
tree.links.new(read.outputs["Color"], glow.inputs["Color"])
tree.links.new(glow.outputs[0], next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 96
bpy.context.scene.world = bpy.data.worlds.new("w")
bpy.context.scene.world.light_settings.distance = 0.6
got = {}
for kind in ("EMIT", "AO"):
    picture.image = bpy.data.images.new(kind, SIZE, SIZE, float_buffer=True)
    bpy.ops.object.bake(type=kind, margin=12)
    got[kind] = np.array(picture.image.pixels[:], np.float32).reshape(SIZE, SIZE, 4)[..., :3]
out = bpy.data.images.new("out", SIZE, SIZE)
grain = np.random.default_rng(3).normal(0, 1, (SIZE // 8, SIZE // 8)).repeat(8, 0).repeat(8, 1)[..., None]
result = got["EMIT"] * (0.25 + 0.75 * got["AO"]) * (1 + 0.03 * grain)
out.pixels[:] = np.dstack([np.clip(result, 0, 1), np.ones((SIZE, SIZE), np.float32)]).astype(np.float32).ravel()
out.filepath_raw = os.path.abspath(base)
out.file_format = "PNG"
out.save()
