"""Behemoth 4 hull (hip), after the Boss 2's backen.py: Meshy's own low mesh welded, laid on the original hull's box (x forward,
y right, z up, metres, world), the sides held to the original's width, thinned and unwrapped anew, the fine model baked onto it.
The two guide rails are cut away here (built by hand in bauen.py). Writes rumpf.npz (world coordinates) and the texture folder.
    blender -b -P backen.py -- [triangles]"""
import bpy, bmesh, math, os, sys, numpy as np
from mathutils import Matrix
R = "C:/Projekte/machines/"; W = R + "renders/hd-parts/behemoth4/bau/"; a = sys.argv[sys.argv.index("--") + 1:]
GOAL = int(a[0]) if a else 2400; SIZE = 2048; FOLDER = W + "m-rumpf/"
T = R + "classic/meshy/textures/constructor-4-behemoth-hull/"; os.makedirs(T, exist_ok=True)
front = np.array([[1, 0, 0], [0, -1, 0], [0, 0, 1.]])  # Meshy: forward +x, right -y
# the original hull without its rails (behs1, beht1, cob3b1), world: x -9.11 .. 1.34, y +-3.12, z 1.16 .. 7.97
BOX = np.array([[-9.11, -3.12, 1.16], [1.34, 3.12, 7.97]]); HALF = 3.12
exec(open(W + "fit.py").read()) if os.path.exists(W + "fit.py") else None   # FIT(h) -> (k3, shift), CUT(bm) from the look at the mesh
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(f):
    bpy.ops.import_scene.gltf(filepath=FOLDER + f); o = [o for o in bpy.context.selected_objects if o.type == "MESH"][0]
    m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix(); return o


def pts(o):
    q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", q); return q.reshape(-1, 3)


high, low = load("model.glb"), load("low_poly_glb.glb"); h = pts(high) @ front.T
k3, shift = FIT(h)
print("RESULT scale", np.round(k3, 3), "box", (h.min(0) * k3 + shift).round(2), (h.max(0) * k3 + shift).round(2))
M = Matrix.Identity(4)
for i in range(3):
    for j in range(3): M[i][j] = float(front[i][j] * k3[i])
    M[i][3] = float(shift[i])
for o in (high, low): o.data.transform(M); o.data.flip_normals()
for o in (high, low):  # the sides no further out than the original's
    for v in o.data.vertices:
        if abs(v.co.y) > HALF: v.co.y = math.copysign(HALF, v.co.y)
bm = bmesh.new(); bm.from_mesh(low.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
CUT(bm)
bmesh.ops.triangulate(bm, faces=bm.faces); bm.to_mesh(low.data); bm.free()
n = len(low.data.polygons); print("RESULT before", n)
if n > GOAL // 2:
    bpy.context.view_layer.objects.active = low; d = low.modifiers.new("d", "DECIMATE"); d.ratio = GOAL / 2 / n; d.use_collapse_triangulate = True
    for o in bpy.data.objects: o.select_set(o == low)
    bpy.ops.object.modifier_apply(modifier="d")
for v in low.data.vertices:  # the middle seam back onto the middle
    if abs(v.co.y) < .012: v.co.y = 0
rail = RAILS(); bpy.ops.object.select_all(action="DESELECT"); rail.select_set(True); low.select_set(True)
bpy.context.view_layer.objects.active = low; bpy.ops.object.join()
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.004, area_weight=.3); bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32))
me = low.data; cn = [c.vector.copy() for c in me.corner_normals]; off = 0
for f in me.polygons:
    for l in f.loop_indices:
        if cn[l].dot(f.normal) < math.cos(math.radians(38)): cn[l] = f.normal.copy(); off += 1
me.normals_split_custom_set(cn); print("RESULT corners set flat", off, "of", len(cn))
print("RESULT after", len(low.data.polygons), "high", len(high.data.polygons))
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; b = sc.render.bake
b.use_selected_to_active = True; b.cage_extrusion = .08; b.max_ray_distance = .3; b.margin = 8
mat = high.data.materials[0]; nt = mat.node_tree; om = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL")
p = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED"); surf = om.inputs["Surface"].links[0].from_socket
em = nt.nodes.new("ShaderNodeEmission"); geo = nt.nodes.new("ShaderNodeNewGeometry")
SOURCES = {"C": p.inputs["Base Color"].links[0].from_socket, "R": p.inputs["Roughness"].links[0].from_socket,
           "M": p.inputs["Metallic"].links[0].from_socket, "P": geo.outputs["Position"], "W": geo.outputs["Normal"]}
low.data.materials.clear(); lm = bpy.data.materials.new("low"); lm.use_nodes = True; low.data.materials.append(lm)
tn = lm.node_tree.nodes.new("ShaderNodeTexImage"); lm.node_tree.nodes.active = tn
high.select_set(True); low.select_set(True); bpy.context.view_layer.objects.active = low


def bake(kind):
    im = bpy.data.images.new(kind, SIZE, SIZE, float_buffer=True, is_data=True); tn.image = im
    if kind == "N":
        nt.links.new(surf, om.inputs["Surface"]); sc.cycles.samples = 4; bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT")
    else:
        for l in list(em.inputs["Color"].links): nt.links.remove(l)
        nt.links.new(SOURCES[kind], em.inputs["Color"]); nt.links.new(em.outputs[0], om.inputs["Surface"]); sc.cycles.samples = 1; bpy.ops.object.bake(type="EMIT")
    q = np.empty(SIZE * SIZE * 4, np.float32); im.pixels.foreach_get(q); return q.reshape(SIZE, SIZE, 4)


C, Rr, Mm, P, Nn, Wn = (bake(q) for q in "CRMPNW")
C[..., :3] = np.clip(np.where(C[..., :3] <= .0031308, C[..., :3] * 12.92, 1.055 * np.maximum(C[..., :3], 0) ** (1 / 2.4) - .055), 0, 1)
np.savez_compressed(W + "rumpf-karten.npz", c=C[..., :3], p=P[..., :3], w=Wn[..., :3])


def save(q, name):
    o = np.ones((SIZE, SIZE, 4), np.float32); o[..., :3] = q; j = bpy.data.images.new(name, SIZE, SIZE)
    j.colorspace_settings.name = "Non-Color" if name != "albedo" else "sRGB"; j.pixels.foreach_set(o.ravel())
    j.filepath_raw = T + name + ".jpg"; j.file_format = "JPEG"; j.save(quality=94)


save(C[..., :3], "albedo"); save(np.stack([np.ones((SIZE, SIZE)), Rr[..., 0], Mm[..., 0]], -1), "orm"); save(Nn[..., :3], "normal")
me = low.data; me.calc_loop_triangles(); uvl = me.uv_layers.active.data; cn = me.corner_normals; V = []; N = []; U = []; RL = []
ra = [0] * len(me.polygons); me.attributes["rail"].data.foreach_get("value", ra)
for t in me.loop_triangles:
    RL.append(ra[t.polygon_index])
    for l in t.loops: V.append(me.vertices[me.loops[l].vertex_index].co[:]); N.append(cn[l].vector[:]); U.append((uvl[l].uv[0], 1 - uvl[l].uv[1]))
V, N, U, RL = map(np.array, (V, N, U, RL))
q = np.array([1, -1, 1.]); V, N, U, RL = np.r_[V, V * q], np.r_[N, N * q], np.r_[U, U], np.r_[RL, RL]   # the right half mirrored onto the left
np.savez(W + "rumpf.npz", p=V, n=N, uv=U, rail=RL); print("RESULT out", len(V) // 3, "box", V.min(0).round(2), V.max(0).round(2))
if C[..., :3].mean() < .02: print("RESULT Error: the colour bake came out black (run again)"); sys.exit(1)
