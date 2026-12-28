"""BOSS 2 (torso; the Boss 1's engine again with fewer triangles, big and small). One Boss piece made light: Meshy's own low mesh welded, cut (see below), thinned and unwrapped anew, the fine model's surface
baked onto it. Everything in the original's axes (x forward, y right, z up) and metres, in the machine's (torso) or the node's own
space. Writes <piece>.npz and the texture folder.     blender -b -P backen.py -- <piece>"""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Matrix
R = "C:/Projekte/machines/"; W = R + "renders/hd-parts/boss2/"; piece = sys.argv[sys.argv.index("--") + 1]
front = np.array([[0, -1, 0], [-1, 0, 0], [0, 0, 1.]]); side = np.array([[1, 0, 0], [0, -1, 0], [0, 0, 1.]])
#        folder, texture name, axes, triangles, texture size
PIECES = {"rumpf2": ("m-rumpf", "torso", front, 2700, 2048), "gross": ("../boss/m-triebwerk2", "engine", front, 1000, 1024), "klein": ("../boss/m-triebwerk2", "engine-small", front, 600, 1024),
          "rumpf": ("m-rumpf2", "torso", front, 3000, 2048), "triebwerk": ("m-triebwerk2", "engine", front, 1350, 2048),
          "licht": ("m-stachel-licht", "light-sting", front, 760, 1024), "metall": ("m-stachel-metall", "metal-sting", side, 900, 1024)}
folder, tex, axes, goal, size = PIECES[piece]; T = R + f"classic/meshy/textures/administrator-2-boss-{tex}/"; os.makedirs(T, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(f):
    bpy.ops.import_scene.gltf(filepath=W + folder + "/" + f); o = [o for o in bpy.context.selected_objects if o.type == "MESH"][0]
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); return o


def pts(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", a); return a.reshape(-1, 3)


high, low = load("model.glb"), load("low_poly_glb.glb"); h = pts(high) @ axes.T; lo, hi = h.min(0), h.max(0); mid = (lo + hi) / 2
if piece == "rumpf":
    k = 6.80 / (hi[2] - lo[2]); shift = np.array([-3.13 - lo[0] * k, -mid[1] * k, 1.29 - hi[2] * k])
elif piece == "rumpf2":
    k = 12.09 / (hi[2] - lo[2]); shift = np.array([-5.48 - lo[0] * k, -mid[1] * k, 6.75 - hi[2] * k])
elif piece in ("gross", "klein"):
    k = 3.34 / (hi[2] - lo[2]); ring = h[h[:, 2] > hi[2] - .02]; c = (ring.min(0) + ring.max(0)) / 2; shift = np.array([-c[0] * k, -.13 - c[1] * k, 1.55 - hi[2] * k])
elif piece == "licht":
    k = 1.87 / (hi[0] - lo[0]); shift = np.array([-.46 - lo[0] * k, -mid[1] * k, -mid[2] * k])
else:
    k = 2.64 / (hi[0] - lo[0]); shift = np.array([1.41 - hi[0] * k, -mid[1] * k, -mid[2] * k])
print("RESULT", piece, "scale", round(k, 3), "box", (lo * k + shift).round(2), (hi * k + shift).round(2))
M = Matrix.Identity(4)
for i in range(3):
    for j in range(3): M[i][j] = float(axes[i][j] * k)
    M[i][3] = float(shift[i])
for o in (high, low):
    o.data.transform(M)
    if np.linalg.det(axes) < 0: o.data.flip_normals()
bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)


def parts():
    seen = set(); out = []
    for f in bm.faces:
        if f in seen: continue
        st = [f]; seen.add(f); c = []
        while st:
            q = st.pop(); c.append(q)
            for e in q.edges:
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        out.append(c)
    return sorted(out, key=len, reverse=True)


def cut(co, no, fill=True):
    g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_outer=True, dist=1e-5)
    if fill:
        e = [x for x in g["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]; bmesh.ops.holes_fill(bm, edges=e, sides=0)


if piece == "rumpf":
    for q in parts()[1:]: bmesh.ops.delete(bm, geom=q, context="FACES")  # the loose plate before the tail: the sting's block sits there
    for v in bm.verts:  # the arm stubs end inside the engines' inner wall, clear of the open shaft
        if abs(v.co.y) > 2.55: v.co.y = math.copysign(2.55, v.co.y)
    cut((0, 0, 0), (0, -1, 0), fill=False)  # the right half alone, mirrored at the end
if piece in ("gross", "klein"):
    cut((0, -1.42, 0), (0, -1, 0))  # the arm goes: everything inside the engine's inner wall, the hole closed flat
bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(low.data); bm.free()
want = goal // 2 if piece == "rumpf2" else goal; n = len(low.data.polygons); print("RESULT before", n)
bpy.context.view_layer.objects.active = low
d = low.modifiers.new("d", "DECIMATE"); d.ratio = want / n; d.use_collapse_triangulate = True
for o in bpy.data.objects: o.select_set(o == low)
bpy.ops.object.modifier_apply(modifier="d")
if piece == "rumpf2":  # the middle seam back onto the middle
    for v in low.data.vertices:
        if abs(v.co.y) < .012: v.co.y = 0
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.004, area_weight=.3); bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
# chains of soft edges can turn a corner's normal almost square to its face, and the shading flips dark there: such corners take the face's
me = low.data; cn = [c.vector.copy() for c in me.corner_normals]; off = 0
for f in me.polygons:
    for l in f.loop_indices:
        if cn[l].dot(f.normal) < math.cos(math.radians(38)): cn[l] = f.normal.copy(); off += 1
me.normals_split_custom_set(cn); print("RESULT corners set flat", off, "of", len(cn))
print("RESULT after", len(low.data.polygons), "high", len(high.data.polygons))
# --- bake
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; b = sc.render.bake
b.use_selected_to_active = True; b.cage_extrusion = .05 if piece == "rumpf2" else .06; b.max_ray_distance = .2 if piece == "rumpf2" else .16; b.margin = 8
mat = high.data.materials[0]; nt = mat.node_tree; om = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL")
p = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); surf = om.inputs["Surface"].links[0].from_socket
em = nt.nodes.new("ShaderNodeEmission"); geo = nt.nodes.new("ShaderNodeNewGeometry")
SOURCES = {"C": p.inputs["Base Color"].links[0].from_socket, "R": p.inputs["Roughness"].links[0].from_socket,
           "M": p.inputs["Metallic"].links[0].from_socket, "P": geo.outputs["Position"], "W": geo.outputs["Normal"]}
low.data.materials.clear(); lm = bpy.data.materials.new("low"); lm.use_nodes = True; low.data.materials.append(lm)
tn = lm.node_tree.nodes.new("ShaderNodeTexImage"); lm.node_tree.nodes.active = tn
high.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low


def bake(kind):
    im = bpy.data.images.new(kind, size, size, float_buffer=True, is_data=True); tn.image = im
    if kind == "N":
        nt.links.new(surf, om.inputs["Surface"]); sc.cycles.samples = 4; bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT")
    else:
        for l in list(em.inputs["Color"].links): nt.links.remove(l)
        nt.links.new(SOURCES[kind], em.inputs["Color"]); nt.links.new(em.outputs[0], om.inputs["Surface"]); sc.cycles.samples = 1; bpy.ops.object.bake(type="EMIT")
    a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(size, size, 4)


C, Rr, Mm, P, Nn, Wn = (bake(q) for q in "CRMPNW")
C[..., :3] = np.clip(np.where(C[..., :3] <= .0031308, C[..., :3] * 12.92, 1.055 * np.maximum(C[..., :3], 0) ** (1 / 2.4) - .055), 0, 1)
np.savez_compressed(W + piece + "-karten.npz", c=C[..., :3], p=P[..., :3], w=Wn[..., :3])


def save(q, name):
    a = np.ones((size, size, 4), np.float32); a[..., :3] = q; j = bpy.data.images.new(name, size, size)
    j.colorspace_settings.name = "Non-Color" if name != "albedo" else "sRGB"; j.pixels.foreach_set(a.ravel())
    j.filepath_raw = T + name + ".jpg"; j.file_format = "JPEG"; j.save(quality=94)


save(C[..., :3], "albedo"); save(np.stack([np.ones((size, size)), Rr[..., 0], Mm[..., 0]], -1), "orm"); save(Nn[..., :3], "normal")
# --- out
me = low.data; me.calc_loop_triangles(); uvl = me.uv_layers.active.data; cn = me.corner_normals; V = []; N = []; U = []
for t in me.loop_triangles:
    for l in t.loops: V.append(me.vertices[me.loops[l].vertex_index].co[:]); N.append(cn[l].vector[:]); U.append((uvl[l].uv[0], 1 - uvl[l].uv[1]))
V, N, U = map(np.array, (V, N, U))
if piece == "rumpf2": q = np.array([1, -1, 1.]); V, N, U = np.r_[V, V * q], np.r_[N, N * q], np.r_[U, U]
np.savez(W + piece + ".npz", p=V, n=N, uv=U); print("RESULT out", len(V) // 3, "box", V.min(0).round(2), V.max(0).round(2))
