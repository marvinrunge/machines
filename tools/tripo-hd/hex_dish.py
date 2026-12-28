"""The Overseer 3's hip dish as an exact hexagon with six leg sockets (user 2026-12-21: "der Rumpf muss sechseckig sein",
"statt der Stahlplatten ... ein bisschen nach innen gehen, weil die Beine da ja dann reinreichen"). Meshy made seven
sides of the drawing, so the shape is built on the original's six corners and wears the drawing's views from above and
below.
    blender -b --factory-startup --python-exit-code 1 -P hex_dish.py -- <piece.glb with the original's hip> <views folder> <out.glb>
The views are the drawing's cells: 1-front (slanted from above, for the rim), 3-back (straight from above), 4-other
(straight from below), made with an orthographic camera 2.15 x the hip's radius wide, up being -x above and +x below."""
import bpy, bmesh, sys, math, os, tempfile
import numpy as np
src, views, dst = sys.argv[sys.argv.index("--") + 1:][:3]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
hip = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.split(".")[0] == "hip")
P = np.array([hip.matrix_world @ v.co for v in hip.data.vertices])
lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; R = np.linalg.norm(P - c, axis=1).max()
top = hi[2]; apex = P[P[:, 2].argmin()].copy()
wide = P[P[:, 2] > lo[2] + .6 * (hi[2] - lo[2])]
corner = []
for k in range(6):  # the outermost point in each corner's direction
    d = np.array([math.cos(math.radians(60 * k)), math.sin(math.radians(60 * k))])
    corner.append(wide[((wide[:, :2] - apex[:2]) @ d).argmax()][:2])
C = np.array(corner); mid = np.array([(C[:, 0].min() + C[:, 0].max()) / 2, (C[:, 1].min() + C[:, 1].max()) / 2])
C = (C - C[[3, 4, 5, 0, 1, 2]]) / 2 + mid  # opposite corners alike
apex[:2] = mid
H = hi[2] - lo[2]
RIM, LIP, STEP = .115 * H / 1.2, .06, .025
zr = top - RIM
print("RESULT corners", C.round(2).tolist(), "top", round(top, 2), "apex", apex.round(2).tolist())

N = 1024; scale = N / (2.15 * R)


def load(n):
    i = bpy.data.images.load(os.path.join(views, n)); w, h = i.size
    return np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3].copy()


A, up_, dn = load("1-front.png"), load("3-back.png"), load("4-other.png")
assert A.shape[0] == N
atlas = np.concatenate([up_, dn], 1)
# The rim: the front rim face of the slanted view, straightened into a strip in the blank border over the hexagon.
q = np.array([[277, 533], [672, 528], [667, 549], [286, 560]], float) * 2048 / 1932
U, V = np.meshgrid(np.linspace(0, 1, 1000), np.linspace(0, 1, 40))
xy = ((1 - U) * (1 - V))[..., None] * q[0] + (U * (1 - V))[..., None] * q[1] + (U * V)[..., None] * q[2] + ((1 - U) * V)[..., None] * q[3]
atlas[8:48, 12:1012] = A[xy[..., 1].round().astype(int), xy[..., 0].round().astype(int)]
s = atlas.mean(-1)
for ax in (0, 1):
    s = (np.roll(s, 1, ax) + 2 * s + np.roll(s, -1, ax)) / 4
gx, gy = (np.roll(s, -1, 1) - np.roll(s, 1, 1)) * 1.6, (np.roll(s, -1, 0) - np.roll(s, 1, 0)) * 1.6
n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); n = n * .5 + .5
orm = np.ones_like(atlas) * np.array([1, .74, .2], np.float32)

mat = bpy.data.materials.new("dish"); mat.use_nodes = True; tr = mat.node_tree
bs = next(x for x in tr.nodes if x.type == "BSDF_PRINCIPLED"); work = tempfile.mkdtemp()


def tex(name, a, data):
    h, w = a.shape[:2]; i = bpy.data.images.new(name, w, h)
    if data:
        i.colorspace_settings.name = "Non-Color"
    i.pixels.foreach_set(np.dstack([a, np.ones((h, w))])[::-1].astype(np.float32).ravel())
    i.filepath_raw = os.path.join(work, name + ".png"); i.file_format = "PNG"; i.save()
    x = tr.nodes.new("ShaderNodeTexImage"); x.image = i
    return x


tr.links.new(tex("albedo", atlas, False).outputs[0], bs.inputs["Base Color"])
sep = tr.nodes.new("ShaderNodeSeparateColor"); tr.links.new(tex("orm", orm, True).outputs[0], sep.inputs[0])
tr.links.new(sep.outputs[1], bs.inputs["Roughness"]); tr.links.new(sep.outputs[2], bs.inputs["Metallic"])
nm = tr.nodes.new("ShaderNodeNormalMap"); tr.links.new(tex("normal", n, True).outputs[0], nm.inputs["Color"])
tr.links.new(nm.outputs[0], bs.inputs["Normal"])

IN = .985  # the paint is taken a little inside the outline, clear of the white around it


def uv_top(p):
    d = (p[:2] - c[:2]) * IN
    return ((N / 2 + d[1] * scale) / (2 * N), 1 - (N / 2 + d[0] * scale) / N)


def uv_dn(p):
    d = (p[:2] - c[:2]) * IN
    return ((N + N / 2 + d[1] * scale) / (2 * N), 1 - (N / 2 - d[0] * scale) / N)


verts, faces, uvs = [], [], []


def face(pts, uv, out):
    """One flat face, its front towards out."""
    pts, uv = [np.asarray(p, float) for p in pts], list(uv)
    nn = sum(np.cross(pts[i] - pts[0], pts[i + 1] - pts[0]) for i in range(1, len(pts) - 1))
    if nn @ out < 0:
        pts, uv = pts[::-1], uv[::-1]
    faces.append(list(range(len(verts), len(verts) + len(pts)))); verts.extend(pts); uvs.extend(uv)


def flat(p, z):
    return np.array([p[0], p[1], z])


Z = np.array([0, 0, 1.])
ringp = lambda f: [mid + (C[k] - mid) * f for k in range(6)]
lip, plate = ringp(1 - LIP), ringp(1 - LIP - .012)
CAP, RAISE, DEEP = .17, .014, -.27 * H / 1.2
# A sloping face in its own measure: s from the point (0) to the rim (1), t across, the corners' lines at t = -s and s.
hole = [(.335, -.10), (.335, .10), (.85, .665), (.905, .60), (.905, -.60), (.85, -.665)]
frame = [(.285, -.14), (.285, .14), (.865, .745), (.94, .655), (.94, -.655), (.865, -.745)]
cs = float(np.mean([p[0] for p in hole]))
grow = lambda p, f: (cs + (p[0] - cs) * f, p[1] * f)
floor = [(cs + .02 + (s_ - cs) * .62, t * .62) for s_, t in hole]
for k in range(6):
    j = (k + 1) % 6; m2 = (C[k] + C[j]) / 2 - mid; out = np.array([*m2, 0]) / np.linalg.norm(m2); half = (C[j] - C[k]) / 2
    f = [flat(C[k], top), flat(C[j], top), flat(lip[j], top), flat(lip[k], top)]; face(f, map(uv_top, f), Z)
    f = [flat(lip[k], top), flat(lip[j], top), flat(plate[j], top - STEP), flat(plate[k], top - STEP)]; face(f, map(uv_top, f), Z)
    f = [flat(plate[k], top - STEP), flat(plate[j], top - STEP), flat(mid, top - STEP)]; face(f, map(uv_top, f), Z)
    u0, u1, v0, v1 = 14 / 2048, 1010 / 2048, 1 - 10 / N, 1 - 46 / N
    face([flat(C[k], top), flat(C[j], top), flat(C[j], zr), flat(C[k], zr)], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], out)
    nrm = np.cross(np.append(m2, zr - apex[2]), np.append(half, 0)); nrm /= np.linalg.norm(nrm)
    if nrm[2] > 0:
        nrm = -nrm

    def at(p, lift=0.0):
        return np.append(mid + m2 * p[0] + half * p[1], apex[2] + (zr - apex[2]) * p[0]) + nrm * lift

    # the face round the frame
    for p, r, a, b in (((CAP, -CAP), (CAP, CAP), 1, 0), ((CAP, CAP), (1, 1), 2, 1), ((1, 1), (1, -1), 4, 3), ((1, -1), (CAP, -CAP), 0, 5)):
        f = [at(p), at(r), at(frame[a]), at(frame[b])]; face(f, map(uv_dn, f), nrm)
    for p, a, b in (((1, 1), 2, 3), ((1, -1), 4, 5)):
        f = [at(p), at(frame[a]), at(frame[b])]; face(f, map(uv_dn, f), nrm)
    for i in range(6):
        g = (i + 1) % 6
        f0, f1 = [at(frame[i]), at(frame[g])], [at(frame[i], RAISE), at(frame[g], RAISE)]
        h1, w1 = [at(hole[i], RAISE), at(hole[g], RAISE)], [at(floor[i], DEEP), at(floor[g], DEEP)]
        way = (f0[0] + f0[1]) / 2 - at((cs, 0))
        face([*f0, f1[1], f1[0]], [uv_dn(x) for x in (*f0, at(grow(frame[g], .97)), at(grow(frame[i], .97)))], way)
        face([*f1, h1[1], h1[0]], [uv_dn(x) for x in (*f0, at(hole[g]), at(hole[i]))], nrm)
        face([*h1, w1[1], w1[0]], [uv_dn(x) for x in (at(grow(hole[i], .97)), at(grow(hole[g], .97)), at(floor[g]), at(floor[i]))], -way)
    face([at(x, DEEP) for x in floor], [uv_dn(at(x)) for x in floor], nrm)
    f = [at((CAP, -CAP)), at((CAP, CAP)), apex]; face(f, map(uv_dn, f), nrm)
me = bpy.data.meshes.new("hip"); me.from_pydata([tuple(v) for v in verts], [], faces); me.materials.append(mat)
layer = me.uv_layers.new(name="UVMap")
for poly in me.polygons:
    for li in poly.loop_indices:
        layer.data[li].uv = uvs[me.loops[li].vertex_index]
bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces[:], ngon_method="EAR_CLIP"); bm.to_mesh(me); bm.free()
for x in list(bpy.data.objects):
    bpy.data.objects.remove(x)
bpy.context.scene.collection.objects.link(bpy.data.objects.new("hip", me))
print("RESULT triangles", len(me.polygons))
bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB")
