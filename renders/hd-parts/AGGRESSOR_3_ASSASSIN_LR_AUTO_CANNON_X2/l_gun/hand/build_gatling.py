"""The Reaper 3's auto cannon after the Overhauled one, not after the Gemini redraw (user 2026-12-08: the housing
version was "Müll, orientiere dich mehr am original overhaul"): six open round barrels about a hub, each with a muzzle
cap (a ring with four lugs and a deep bore, painted on a flat plate in the original), and the flanged drum at the back
with a chamfered rim. Measures from the old mesh (piece.glb). The old cannon turned whole as it fired, so this one is
all one object, "spin", for the gun node. Own UVs (Smart UV) for Tripo to paint. Front along +x, piece.glb's frame.
    blender -b --python-exit-code 1 -P build_gatling.py -- <piece.glb> <out.glb>"""
import math, sys
import bpy, bmesh
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index("--") + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
old = [o for o in bpy.context.scene.objects if o.type == "MESH"][0]
vs = [old.matrix_world @ v.co for v in old.data.vertices]
X0, X1 = min(v.x for v in vs), max(v.x for v in vs)
YC = (min(v.y for v in vs) + max(v.y for v in vs)) / 2
ZC = (min(v.z for v in vs) + max(v.z for v in vs)) / 2
H = (max(v.z for v in vs) - min(v.z for v in vs)) / 2  # 0.592, the drum's radius
for o in list(bpy.context.scene.objects):
    bpy.data.objects.remove(o)

bm = bmesh.new()


def ring_verts(x, r, cy, cz, seg, phase=0.0):
    return [bm.verts.new((x, cy + r * math.cos(phase + 2 * math.pi * s / seg), cz + r * math.sin(phase + 2 * math.pi * s / seg)))
            for s in range(seg)]


def bridge(r0, r1):
    n = len(r0)
    for s in range(n):
        bm.faces.new((r0[s], r0[(s + 1) % n], r1[(s + 1) % n], r1[s]))


def lathe(profile, cy, cz, seg, cap0=False, cap1=False, phase=0.0):
    """A body of turn about an axis along x: profile is [(x, r), ...] from back to front."""
    rings = [ring_verts(x, r, cy, cz, seg, phase) for x, r in profile]
    for r0, r1 in zip(rings, rings[1:]):
        bridge(r0, r1)
    if cap0:
        bm.faces.new(list(reversed(rings[0])))
    if cap1:
        bm.faces.new(rings[-1])
    return rings


def box(centre, size, rot=None):
    res = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=res["verts"])
    if rot is not None:
        bmesh.ops.transform(bm, matrix=rot, verts=res["verts"])
    bmesh.ops.translate(bm, vec=Vector(centre), verts=res["verts"])


L = X1 - X0
# The old barrels: radius 0.171 about centres 0.3535 off the axis, from 1.039 to the front; the drum 0.786..1.023.
# LEAN (a third argument "lean"): the 8,000-triangle machine (user 2026-12-08); fewer sides, lugs and clamp bands left
# to the normal map baked from the full one (tools/tripo-hd/reduce_piece.py with a coarse mesh given).
LEAN = len(a) > 2 and a[2] == "lean"
RB, RING, SEG = 0.168, 0.3535, (8 if LEAN else 12)
DRUM0, DRUM1 = X0, X0 + 0.165 * L
B0 = DRUM1 - 0.02

# The drum: a round flanged disc, chamfered; a boss on its back.
TEETH = 16 if LEAN else 32  # vertices round the rim
rim = [H] * TEETH
outer = []
for x, scale in ((DRUM0 + 0.03, 0.94), (DRUM0 + 0.06, 1.0), (DRUM1 - 0.06, 1.0), (DRUM1 - 0.03, 0.94)):
    outer.append([bm.verts.new((x, YC + rim[k] * scale * math.cos(2 * math.pi * (k + 0.5) / TEETH),
                                ZC + rim[k] * scale * math.sin(2 * math.pi * (k + 0.5) / TEETH))) for k in range(TEETH)])
for r0, r1 in zip(outer, outer[1:]):
    bridge(r0, r1)
back_face = ring_verts(DRUM0, H * 0.80, YC, ZC, TEETH, math.pi / TEETH)
front_face = ring_verts(DRUM1, H * 0.80, YC, ZC, TEETH, math.pi / TEETH)
bridge(back_face, outer[0])
bridge(outer[-1], front_face)
bm.faces.new(list(reversed(back_face)))
bm.faces.new(front_face)
lathe([(DRUM0 - 0.06, H * 0.26), (DRUM0 - 0.02, H * 0.30), (DRUM0 + 0.01, H * 0.30)], YC, ZC, SEG, cap0=True)  # boss
lathe([(DRUM1 - 0.01, H * 0.62), (DRUM1 + 0.04, H * 0.62)], YC, ZC, TEETH if LEAN else 24, cap1=True)  # collar the barrels sit in

# The hub between the barrels: a rod with a cap a little behind the muzzles.
lathe([(DRUM1, RING - RB * 0.95), (X1 - 0.16, RING - RB * 0.95), (X1 - 0.13, RING - RB * 1.1), (X1 - 0.10, RING - RB * 1.1),
       (X1 - 0.08, RING - RB * 0.8)], YC, ZC, SEG, cap1=True)

# The barrels, corners of the hexagon at top and bottom, with their muzzle caps.
for k in range(6):
    t = math.radians(90 + 60 * k)
    cy, cz = YC + RING * math.cos(t), ZC + RING * math.sin(t)
    rc = RB * 1.0  # the cap stands as wide as the barrel: they touch their neighbours
    rings = lathe([(B0, RB * 0.92), (X1 - 0.14, RB * 0.92), (X1 - 0.13, rc), (X1 - 0.01, rc), (X1, rc * 0.94)],
                  cy, cz, SEG)
    bore_front = ring_verts(X1, RB * 0.50, cy, cz, SEG)
    bore_back = ring_verts(X1 - 0.20, RB * 0.50, cy, cz, SEG)
    bridge(bore_front, rings[-1])  # the cap's face
    bridge(bore_back, bore_front)
    bm.faces.new(list(reversed(bore_back)))
    # four lugs on the cap's face, as painted on the original's muzzles
    for q in range(0 if LEAN else 4):
        u = t + math.radians(45 + 90 * q)
        r = RB * 0.73
        box((X1 + 0.012, cy + r * math.cos(u), cz + r * math.sin(u)), (0.03, 0.035, 0.05),
            Matrix.Rotation(u, 4, "X"))
    # a clamp band round each barrel near the drum
    for xb in (() if LEAN else (B0 + 0.12,)):
        lathe([(xb - 0.03, RB * 0.92), (xb - 0.02, RB * 0.99), (xb + 0.02, RB * 0.99), (xb + 0.03, RB * 0.92)], cy, cz, SEG)

bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bmesh.ops.triangulate(bm, faces=bm.faces)
me = bpy.data.meshes.new("spin")
bm.to_mesh(me)
bm.free()
ob = bpy.data.objects.new("spin", me)
bpy.context.scene.collection.objects.link(ob)
mat = bpy.data.materials.new("gun_spin")
mat.diffuse_color = (0.35, 0.35, 0.37, 1)
mat.use_nodes = True
next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (0.35, 0.35, 0.37, 1)
me.materials.append(mat)
bpy.context.view_layer.objects.active = ob
ob.select_set(True)
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))  # round barrels, crisp rims
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.01)
bpy.ops.object.mode_set(mode="OBJECT")
print("spin", len(me.polygons), "triangles; length", round(L, 3), "half", round(H, 3))
bpy.ops.export_scene.gltf(filepath=a[1], export_format="GLB", use_selection=True)
