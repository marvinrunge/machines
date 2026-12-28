"""BALLISTA 4 (hull, launcher), after the Boss 2's backen.py: Meshy's own low mesh welded, cut in half (mirrored at the end),
thinned and unwrapped anew, the fine model's surface baked onto it. Original axes (x forward, y right... as the rig), metres,
in the node's own space. Writes <piece>.npz, <piece>-karten.npz and the texture folder.   blender -b -P backen.py -- <piece>"""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Matrix
R = "C:/Projekte/machines/"; W = R + "renders/hd-parts/ballista4/bau/"; piece = sys.argv[sys.argv.index("--") + 1]
front = np.array([[0, -1, 0], [-1, 0, 0], [0, 0, 1.]]); turned = np.array([[-1, 0, 0], [0, 1, 0], [0, 0, 1.]])  # Meshy laid the launcher on its side: its front looks along -x
#        folder, texture name, axes, triangles (whole, both halves), texture size, box (lo, hi) of the original
PIECES = {"rumpf": ("m-rumpf", "hull", front, 2500, 2048, ((-3.69, -3.57, .13), (6.31, 3.57, 8.0))),
          "werfer": ("m-werfer", "launcher", turned, 1150, 2048, ((-2.99, -1.98, .74), (1.15, 1.98, 2.80)))}
folder, tex, axes, goal, size, BOX = PIECES[piece]; T = R + f"classic/meshy/textures/aggressor-4-ballista-{tex}/"; os.makedirs(T, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
def load(f):
    bpy.ops.import_scene.gltf(filepath=W + folder + "/" + f); o = [o for o in bpy.context.selected_objects if o.type == "MESH"][0]
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); return o


def pts(o):
    a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", a); return a.reshape(-1, 3)


high, low = load("model.glb"), load("low_poly_glb.glb"); h = pts(high) @ axes.T; lo, hi = h.min(0), h.max(0)
L, H = np.array(BOX[0]), np.array(BOX[1]); k = (H - L) / (hi - lo)
print("RESULT", piece, "meshy box", (hi - lo).round(3), "per-axis scale", k.round(3), "uniform would be", round(float(k.mean()), 3))
K = np.diag(k) @ axes; shift = L - lo * k
M = Matrix.Identity(4)
for i in range(3):
    for j in range(3): M[i][j] = float(K[i][j])
    M[i][3] = float(shift[i])
for o in (high, low):
    o.data.transform(M)
    if np.linalg.det(K) < 0: o.data.flip_normals()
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


cut((0, 0, 0), (0, -1, 0), fill=False)  # the right half (y > 0) alone, mirrored at the end
bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(low.data); bm.free()
want = goal // 2; n = len(low.data.polygons); print("RESULT before", n)
bpy.context.view_layer.objects.active = low
d = low.modifiers.new("d", "DECIMATE"); d.ratio = want / n; d.use_collapse_triangulate = True
for o in bpy.data.objects: o.select_set(o == low)
bpy.ops.object.modifier_apply(modifier="d")
if True:  # the middle seam back onto the middle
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
b.use_selected_to_active = True; b.cage_extrusion = .06 if piece == "rumpf" else .03; b.max_ray_distance = .2 if piece == "rumpf" else .08; b.margin = 8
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
q = np.array([1, -1, 1.]); V, N, U = np.r_[V, V * q], np.r_[N, N * q], np.r_[U, U]
np.savez(W + piece + ".npz", p=V, n=N, uv=U); print("RESULT out", len(V) // 3, "box", V.min(0).round(2), V.max(0).round(2))
