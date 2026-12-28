"""The Commander 5's pulse cannon built by hand from the old one (user 2026-12-08: "erstelle du das mesh anhand des
alten", after Meshy turned the open cage into a second block of slats). The frame (rig node l_gun: the finned block and
the two rails) stays the old mesh. The core (rig node recoil, a hexagonal box, 1.78 m long) becomes an open cage with
real ribs in its old outline: a ring at the back, eight ribs, a bevelled hexagonal ring at the muzzle, a bar along
the top and one along the bottom holding them; inside it a narrower hexagonal core that glows (painted by
glow_core.py), its front end the lens.
    blender -b --factory-startup --python-exit-code 1 -P build_cannon.py -- <piece.glb> <out.glb>
<piece.glb> is the cannon as part_sheets.py exports it (l_gun and recoil, Blender's frame: front along +x)."""
import sys
import bpy
import bmesh
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1:]
source, out = args[0], args[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=source)
objs = {o.name: o for o in bpy.context.scene.objects if o.type == "MESH"}
old = objs["recoil"]
co = [old.matrix_world @ v.co for v in old.data.vertices]
lo = Vector([min(p[i] for p in co) for i in range(3)]); hi = Vector([max(p[i] for p in co) for i in range(3)])
bpy.data.objects.remove(old)

# The old core's section, from its corners: flat at the top and bottom, widest half way up (y 1.99 to 2.87, z 3.84
# to 5.36). A hexagon of that box: the top and bottom flats as wide as the old ones.
cy, cz = (lo.y + hi.y) / 2, (lo.z + hi.z) / 2
half_w, half_h, flat = (hi.y - lo.y) / 2, (hi.z - lo.z) / 2, 0.144
HEX = [(flat, -half_h), (half_w, 0.0), (flat, half_h), (-flat, half_h), (-half_w, 0.0), (-flat, -half_h)]
BACK, FRONT = max(lo.x, 0.0), hi.x  # the old box runs from the block's face (x 0) to its lens (x 1.775)


def loop(x, k):
    return [Vector((x, cy + k * dy, cz + k * dz)) for dy, dz in HEX]


bm = bmesh.new()


def ring(x0, x1, k0, k1, inner):
    """A closed ring: outer side from scale k0 at x0 to k1 at x1, its opening at scale `inner`."""
    loops = [loop(x0, k0), loop(x1, k1), loop(x1, inner), loop(x0, inner)]
    verts = [[bm.verts.new(p) for p in l] for l in loops]
    n = len(HEX)
    for a in range(4):
        b = (a + 1) % 4
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((verts[a][i], verts[a][j], verts[b][j], verts[b][i]))


def box(x0, x1, y0, y1, z0, z1):
    v = [bm.verts.new((x, y, z)) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
        bm.faces.new([v[i] for i in f])


RIB, INNER, RIBS = 0.07, 0.82, 8
MUZZLE = FRONT - 0.175  # the muzzle ring's back, where the old box steps in to its lens
ring(BACK, BACK + RIB, 1.0, 1.0, INNER)  # against the block
gap = (MUZZLE - BACK - RIB - RIBS * RIB) / (RIBS + 1)
for k in range(RIBS):
    x0 = BACK + RIB + gap * (k + 1) + RIB * k
    ring(x0, x0 + RIB, 1.0, 1.0, INNER)
ring(MUZZLE, FRONT - 0.075, 1.0, 1.0, 0.7)  # the muzzle ring, bevelled to its front face
ring(FRONT - 0.075, FRONT, 1.0, 0.86, 0.7)
for sign in (1, -1):  # the bars along the top and the bottom, inside the ribs' outer face
    z0, z1 = sorted((cz + sign * half_h * 0.88, cz + sign * half_h * 0.985))
    box(BACK + 0.02, MUZZLE + 0.02, cy - 0.07, cy + 0.07, z0, z1)
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bmesh.ops.triangulate(bm, faces=bm.faces)
cage = bpy.data.meshes.new("recoil")
bm.to_mesh(cage)
bm.free()
bpy.context.scene.collection.objects.link(bpy.data.objects.new("recoil", cage))

# The core: a narrower hexagonal prism, open at the back (hidden in the back ring), its front face the lens.
CORE = 0.74
bm = bmesh.new()
back, front = [bm.verts.new(p) for p in loop(BACK + 0.03, CORE)], [bm.verts.new(p) for p in loop(FRONT - 0.11, CORE)]
n = len(HEX)
for i in range(n):
    j = (i + 1) % n
    bm.faces.new((back[i], back[j], front[j], front[i]))
bm.faces.new(front)
for f in bm.faces:  # outwards: the sides away from the axis, the lens forwards
    f.normal_update()
    centre = f.calc_center_median()
    away = Vector((1, 0, 0)) if len(f.verts) == n else centre - Vector((centre.x, cy, cz))
    if f.normal.dot(away) < 0:
        f.normal_flip()
bmesh.ops.triangulate(bm, faces=bm.faces)
core = bpy.data.meshes.new("core")
bm.to_mesh(core)
bm.free()
bpy.context.scene.collection.objects.link(bpy.data.objects.new("core", core))

count = {}
for o in bpy.context.scene.objects:
    if o.type == "MESH":
        o.data.calc_loop_triangles()
        count[o.name] = len(o.data.loop_triangles)
print("triangles", count, "total", sum(count.values()))
print("section", [tuple(round(v, 3) for v in p) for p in HEX], "centre", round(cy, 3), round(cz, 3), "x", round(BACK, 3), round(FRONT, 3))
bpy.ops.export_scene.gltf(filepath=out, export_format="GLB")
print("written", out)
