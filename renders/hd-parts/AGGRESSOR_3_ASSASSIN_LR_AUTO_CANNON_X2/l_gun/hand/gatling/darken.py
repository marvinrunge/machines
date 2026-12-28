"""The painted Gatling's bright details toned down (user 2026-12-08: "zu helle Details"): in the albedo every value
above a knee is pressed towards it, so the bare steel of caps, bands and rims reads as worn dark metal and not as
white; with --metal the metallic channel of the ORM map is scaled too (bright metal mirrors the sky in the game).
    blender -b --python-exit-code 1 -P darken.py -- <in.glb> <out.glb> [knee 0.30] [keep 0.35] [--metal 0.7]"""
import sys
import bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
metal = None
if "--metal" in a:
    k = a.index("--metal")
    metal = float(a[k + 1])
    del a[k:k + 2]
src, out = a[0], a[1]
knee = float(a[2]) if len(a) > 2 else 0.30
keep = float(a[3]) if len(a) > 3 else 0.35
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
mat = next(o for o in bpy.context.scene.objects if o.type == "MESH").active_material
nodes = mat.node_tree.nodes
bsdf = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")


def image_into(socket):
    for link in socket.links:
        n = link.from_node
        while n.type != "TEX_IMAGE":
            n = n.inputs[0].links[0].from_node if n.inputs and n.inputs[0].links else None
            if n is None:
                return None
        return n.image
    return None


albedo = image_into(bsdf.inputs["Base Color"])
w, h = albedo.size
px = np.array(albedo.pixels[:], dtype=np.float32).reshape(-1, 4)
rgb = px[:, :3]
lum = rgb @ np.array([0.2126, 0.7152, 0.0722], np.float32)
new = np.where(lum > knee, knee + (lum - knee) * keep, lum)
rgb *= (new / np.maximum(lum, 1e-6))[:, None]
print(f"albedo {w}x{h}: luminance mean {lum.mean():.3f} -> {new.mean():.3f}, max {lum.max():.3f} -> {new.max():.3f}")
albedo.pixels[:] = px.reshape(-1)
albedo.pack()
if metal is not None:
    orm = image_into(bsdf.inputs["Metallic"])
    if orm is not None:
        q = np.array(orm.pixels[:], dtype=np.float32).reshape(-1, 4)
        print(f"metallic mean {q[:, 2].mean():.3f} -> {q[:, 2].mean() * metal:.3f}")
        q[:, 2] *= metal
        orm.pixels[:] = q.reshape(-1)
        orm.pack()
for o in bpy.context.scene.objects:
    o.select_set(o.type == "MESH")
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True)
print("wrote", out)
