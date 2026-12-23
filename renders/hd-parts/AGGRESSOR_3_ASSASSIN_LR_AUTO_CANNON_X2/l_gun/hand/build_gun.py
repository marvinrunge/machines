"""The Reaper 3's auto cannon built by hand on the old one's measures, after the Gemini redraw (l_gun/chosen.png):
six round barrels about a hub, each with a muzzle ring and a bore; a red housing with rounded corners over their back
two thirds; the round drum at the back on a rounded plate; two hinges on each side. The game turns the gun node about
its x axis as it fires (RigView.Fire, the old cannon turned whole), so the barrels, their hub and the lobed holder in
front of the housing are one object, "spin", for the gun node, and housing, plate, drum and hinges another, "fix", for
l_gun above it, which stays still. Each has its own material and UVs (Smart UV), so Tripo paints both keeping them.
Front along +x, the frame of piece.glb.
    blender -b --python-exit-code 1 -P build_gun.py -- <piece.glb> <out.glb>"""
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
H = (max(v.z for v in vs) - min(v.z for v in vs)) / 2
for o in list(bpy.context.scene.objects):
    bpy.data.objects.remove(o)

bm = fix = bmesh.new()
spin = bmesh.new()
SEG = 16


def cylinder(x0, x1, r, cy, cz, seg=SEG, cap0=True, cap1=True, bevel=0.0):
    """A cylinder along x; returns nothing, adds to bm."""
    m = Matrix.Translation((0, 0, 0))
    res = bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=x1 - x0)
    verts = res["verts"]
    rot = Matrix.Rotation(math.radians(90), 4, "Y")
    bmesh.ops.transform(bm, matrix=rot, verts=verts)
    bmesh.ops.translate(bm, vec=Vector(((x0 + x1) / 2, cy, cz)), verts=verts)
    if bevel:
        edges = list({e for v in verts for e in v.link_edges if all(abs(abs(w.co.x - (x0 + x1) / 2) - (x1 - x0) / 2) < 1e-5 for w in e.verts)
                      and len(e.link_faces) == 2 and abs(e.link_faces[0].normal.dot(e.link_faces[1].normal)) < 0.5})
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)
    if not cap0 or not cap1:
        for f in list({f for v in verts for f in v.link_faces}):
            if abs(f.normal.x) > 0.99 and ((f.normal.x < 0 and not cap0) or (f.normal.x > 0 and not cap1)):
                bm.faces.remove(f)


def rounded_square(half, radius, steps=3):
    """Corners of a square with rounded corners in the y-z plane, anticlockwise."""
    pts = []
    for cy, cz, a0 in ((half - radius, half - radius, 0), (-(half - radius), half - radius, 90),
                       (-(half - radius), -(half - radius), 180), (half - radius, -(half - radius), 270)):
        for k in range(steps + 1):
            t = math.radians(a0 + 90 * k / steps)
            pts.append((cy + radius * math.cos(t), cz + radius * math.sin(t)))
    return pts


def prism(x0, x1, outline, bevel=0.0):
    """An outline (y, z about the centre) swept from x0 to x1, closed at both ends."""
    v0 = [bm.verts.new((x0, YC + y, ZC + z)) for y, z in outline]
    v1 = [bm.verts.new((x1, YC + y, ZC + z)) for y, z in outline]
    n = len(outline)
    side = [bm.faces.new((v0[k], v0[(k + 1) % n], v1[(k + 1) % n], v1[k])) for k in range(n)]
    back = bm.faces.new(list(reversed(v0)))
    front = bm.faces.new(v1)
    if bevel:
        rims = [e for f in (back, front) for e in f.edges]
        bmesh.ops.bevel(bm, geom=rims, offset=bevel, segments=1, affect="EDGES", clamp_overlap=True)


L = X1 - X0
# the drum at the back and the plate it sits on
DRUM0, DRUM1 = X0, X0 + 0.11 * L
cylinder(DRUM0, DRUM1, H * 0.92, YC, ZC, seg=24, bevel=0.025)
cylinder(DRUM0 - 0.04, DRUM0 + 0.01, H * 0.32, YC, ZC, seg=16)            # the hub on its back
PLATE0, PLATE1 = DRUM1, DRUM1 + 0.06 * L
prism(PLATE0, PLATE1, rounded_square(H * 0.98, H * 0.25), bevel=0.02)
# the housing over the back two thirds of the barrels
HOUSE0, HOUSE1 = PLATE1, X0 + 0.80 * L
prism(HOUSE0, HOUSE1, rounded_square(H * 0.93, H * 0.30, steps=4), bevel=0.03)
bm = spin
# the barrels about the hub: a hexagon with corners at top and bottom
RB, RING = H * 0.24, H * 0.52  # inside the housing (0.93 H) with their muzzle rings
for k in range(6):
    t = math.radians(90 + 60 * k)
    cy, cz = YC + RING * math.cos(t), ZC + RING * math.sin(t)
    cylinder(HOUSE0 + 0.05, X1 - 0.06, RB, cy, cz, cap1=False)
    # muzzle ring and bore
    res = bmesh.ops.create_cone(bm, cap_ends=False, segments=SEG, radius1=RB * 1.12, radius2=RB * 1.12, depth=0.08)
    bmesh.ops.transform(bm, matrix=Matrix.Rotation(math.radians(90), 4, "Y"), verts=res["verts"])
    bmesh.ops.translate(bm, vec=Vector((X1 - 0.04, cy, cz)), verts=res["verts"])
    outer = [bm.verts.new((X1, cy + RB * 1.12 * math.cos(2 * math.pi * s / SEG), cz + RB * 1.12 * math.sin(2 * math.pi * s / SEG))) for s in range(SEG)]
    inner = [bm.verts.new((X1, cy + RB * 0.55 * math.cos(2 * math.pi * s / SEG), cz + RB * 0.55 * math.sin(2 * math.pi * s / SEG))) for s in range(SEG)]
    deep = [bm.verts.new((X1 - 0.18, cy + RB * 0.55 * math.cos(2 * math.pi * s / SEG), cz + RB * 0.55 * math.sin(2 * math.pi * s / SEG))) for s in range(SEG)]
    for s in range(SEG):
        n = (s + 1) % SEG
        bm.faces.new((outer[s], outer[n], inner[n], inner[s]))
        bm.faces.new((inner[s], inner[n], deep[n], deep[s]))
    bm.faces.new(list(reversed(deep)))
# the hub between the barrels, a little shorter
cylinder(HOUSE1 - 0.02, X1 - 0.10, RB * 0.95, YC, ZC, bevel=0.015)
# the holder the barrels turn in, in front of the housing: six lobes about them
RMAX, RMIN = RING + RB * 1.25, RING * 0.92
lobes = [((RMAX + RMIN) / 2 + (RMAX - RMIN) / 2 * math.cos(6 * (t - math.pi / 2)), t)
         for t in (2 * math.pi * k / 48 for k in range(48))]
prism(HOUSE1 - 0.03, HOUSE1 + 0.05 * L, [(r * math.cos(t), r * math.sin(t)) for r, t in lobes], bevel=0.012)
bm = fix
# hinges, two on each side of the housing, near its back
for side in (-1, 1):
    for dz in (-0.28, 0.28):
        y = YC + side * H * 0.93
        x = HOUSE0 + 0.10 * L
        res = bmesh.ops.create_cube(bm, size=1.0)
        bmesh.ops.scale(bm, vec=Vector((0.16 * L, 0.08, 0.20)), verts=res["verts"])
        bmesh.ops.translate(bm, vec=Vector((x, y + side * 0.02, ZC + dz * H)), verts=res["verts"])
        cylinder(x - 0.09 * L, x + 0.09 * L, 0.045, y + side * 0.07, ZC + dz * H, seg=8)

bpy.ops.object.select_all(action="DESELECT")
for name, b, grey in (("fix", fix, 0.45), ("spin", spin, 0.30)):
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    bmesh.ops.triangulate(b, faces=b.faces)
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    mat = bpy.data.materials.new("gun_" + name)
    mat.diffuse_color = (grey, grey, grey + 0.02, 1)
    mat.use_nodes = True
    next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (grey, grey, grey + 0.02, 1)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = False
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = ob
    ob.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=0.01)
    bpy.ops.object.mode_set(mode="OBJECT")
    print(name, len(me.polygons), "triangles")
print("length", round(L, 3), "half", round(H, 3), "axis y", round(YC, 4), "z", round(ZC, 4))
for o in bpy.context.scene.objects:
    o.select_set(True)
bpy.ops.export_scene.gltf(filepath=a[1], export_format="GLB", use_selection=True)
