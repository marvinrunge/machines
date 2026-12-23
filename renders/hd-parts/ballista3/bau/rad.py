"""Ballista 3's wheel, built by hand: a round tyre with chequered block tread (real blocks), sidewall, steel rim with the yellow-orange
ring and a hub, symmetric in y (both faces the same, one mesh for all six wheels). Painted from rad.png: its side view projected onto
sidewall and rim, the tread from its rubber and dust colours, with much less dust. Writes rad.npz and classic/meshy/textures/wheel-hd/.
blender -b --factory-startup -P rad.py"""
import bpy, bmesh, math, os, numpy as np
R = "C:/Projekte/machines/"; W = R + "renders/hd-parts/ballista3/bau/"; T = R + "classic/meshy/textures/wheel-hd/"; os.makedirs(T, exist_ok=True)
S = 16; COLS = 4; HALF = .40; HI, LO = .60, .555; size = 1024
bpy.ops.wm.read_factory_settings(use_empty=True)
bm = bmesh.new()
def P(r, a, y): return (r * math.cos(a), y, r * math.sin(a))
ang = [2 * math.pi * k / S for k in range(S + 1)]
ys = np.linspace(-HALF, HALF, COLS + 1)
V = {}
def v(r, k, y):
    key = (round(r, 4), k % S, round(y, 4))
    if key not in V: V[key] = bm.verts.new(P(r, ang[k % S], y))
    return V[key]
def quad(a, b, c, d):
    try: bm.faces.new((a, b, c, d))
    except ValueError: pass
hi = lambda k, j: (k + j) % 2 == 0   # chequer
for k in range(S):
    for j in range(COLS):
        r = HI if hi(k, j) else LO
        quad(v(r, k, ys[j]), v(r, k, ys[j + 1]), v(r, k + 1, ys[j + 1]), v(r, k + 1, ys[j]))
        if hi(k, j):  # walls of the raised block
            for (k0, y0), (k1, y1) in (((k, ys[j]), (k + 1, ys[j])), ((k + 1, ys[j + 1]), (k, ys[j + 1]))):  # across walls (y sides)
                quad(v(LO, k0, y0), v(LO, k1, y1), v(HI, k1, y1), v(HI, k0, y0))
            for kk in (k, k + 1):  # walls along the rolling direction
                quad(v(LO, kk, ys[j]), v(HI, kk, ys[j]), v(HI, kk, ys[j + 1]), v(LO, kk, ys[j + 1]))
# side profile (r, |y|) from the tread's edge inwards, both faces
prof = [(LO, HALF), (.50, .455), (.37, .43), (.355, .44), (.21, .425), (.19, .40), (.12, .42)]
inner = [(LO, HALF), (.50, .455), (.37, .43), (.30, .40)]
for s in (1, -1):
    pr = prof if s > 0 else inner; cr = .12 if s > 0 else .30; cz = .435 if s > 0 else .40
    for k in range(S):
        for (r0, y0), (r1, y1) in zip(pr, pr[1:]):
            quad(v(r0, k, s * y0), v(r0, k + 1, s * y0), v(r1, k + 1, s * y1), v(r1, k, s * y1))
        c = bm.verts.new((0, s * cz, 0)) if k == 0 else c
        bm.faces.new((v(cr, k, s * pr[-1][1]), v(cr, k + 1, s * pr[-1][1]), c))
    # the raised outer blocks of the edge columns need their outside wall down to the shoulder
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
bmesh.ops.triangulate(bm, faces=bm.faces)
me = bpy.data.meshes.new("rad"); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new("rad", me); bpy.context.scene.collection.objects.link(ob)
bpy.context.view_layer.objects.active = ob; ob.select_set(True)
# outward normals check: most faces should point away from the axle
c = np.array([f.center[:] for f in me.polygons]); n = np.array([f.normal[:] for f in me.polygons]); out = (np.c_[c[:, 0], c[:, 1] * 2, c[:, 2]] * n).sum(1)
print("RESULT tris", len(me.polygons), "inward", (out < 0).sum())
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(50), island_margin=.006, area_weight=.3); bpy.ops.object.mode_set(mode="OBJECT")
bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
# --- bake position and normal into the UV layout
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 1; sc.render.bake.margin = 6
mat = bpy.data.materials.new("m"); mat.use_nodes = True; me.materials.append(mat); nt = mat.node_tree
om = next(x for x in nt.nodes if x.type == "OUTPUT_MATERIAL"); em = nt.nodes.new("ShaderNodeEmission"); geo = nt.nodes.new("ShaderNodeNewGeometry")
nt.links.new(em.outputs[0], om.inputs["Surface"]); tn = nt.nodes.new("ShaderNodeTexImage"); nt.nodes.active = tn
def bake(sock):
    im = bpy.data.images.new("b", size, size, float_buffer=True, is_data=True); tn.image = im
    for l in list(em.inputs["Color"].links): nt.links.remove(l)
    nt.links.new(sock, em.inputs["Color"]); bpy.ops.object.bake(type="EMIT")
    a = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(size, size, 4)
Pm, Nm = bake(geo.outputs["Position"]), bake(geo.outputs["Normal"]); cov = Pm[..., 3] > 0
p, nn = Pm[..., :3], Nm[..., :3]
# --- paint
i = bpy.data.images.load(R + "renders/hd-parts/ballista3/rad.png"); w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a)
a = a.reshape(h, w, 4)[::-1, :, :3]; side = a[h // 2:, w // 2:]; cx, cy, Ri = 512, 512, 366
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.clip(np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 0) ** (1 / 2.4) - .055), 0, 1)
side = lin(side)  # work linear
rr_img = np.hypot(*np.mgrid[:1024, :1024][::-1] - np.array([cx, cy])[:, None, None]) / Ri
tyre_px = side[(rr_img > .66) & (rr_img < .95)]; lum = tyre_px.mean(1)
rubber = np.median(tyre_px[lum < np.percentile(lum, 35)], 0); brown = tyre_px[(tyre_px[:, 0] - tyre_px[:, 2] > .02) & (lum > np.percentile(lum, 70))]
dust = np.median(brown, 0) if len(brown) else rubber * 1.6
print("RESULT rubber", srgb(rubber).round(3), "dust", srgb(dust).round(3))
r = np.hypot(p[..., 0], p[..., 2]); face = np.abs(nn[..., 1]) > .55
ix = np.clip((cx + p[..., 0] / HI * Ri).astype(int), 0, 1023); iy = np.clip((cy - p[..., 2] / HI * Ri).astype(int), 0, 1023)
img = side[iy, ix]
rng = np.random.default_rng(3)
def noise(f, seed):  # smooth noise from the position, no seams at the islands
    g = np.random.default_rng(seed); q = np.zeros(p.shape[:2])
    for _ in range(6):
        d = g.normal(size=3); d /= np.linalg.norm(d); q += np.sin((p @ d) * f * g.uniform(.7, 1.4) + g.uniform(0, 6.3))
    return (q / 6 * 1.6 + 1) / 2
n1, n2 = np.clip(noise(9, 1), 0, 1), np.clip(noise(40, 2), 0, 1)
var = (.85 + .3 * n2)[..., None]
dmask = np.clip((n1 - .55) * 3, 0, 1)[..., None] * .35   # light dust, in patches
col = rubber * var
# tread: groove floor gets a bit of dust, block tops a little worn, walls darker
groove = (~face) & (r < LO + .01) & (r > .45); tops = (~face) & (r > HI - .01)
col = np.where(groove[..., None], rubber * var * .62 * (1 - dmask) + dust * dmask, col)
col = np.where(tops[..., None], rubber * var * 1.25 * (1 - dmask * .5) + dust * dmask * .5, col)
# faces: the drawing's side view, the tyre part pulled to clean rubber (much less dust)
tyre = face & (r > .36); rim = (r <= .36)
clean = rubber * var * (1 - dmask * .6) + dust * dmask * .6
col = np.where(tyre[..., None], img * .35 + clean * .65, col)
col = np.where(rim[..., None], img, col)
col[~cov] = rubber
rough = np.where(rim, .45, .88) + (n2 - .5) * .08
yel = rim & (img[..., 0] - img[..., 2] > .12)
metal = np.where(rim & ~yel & (img.mean(-1) > .05), .65, 0.)
rough = np.where(yel, .6, rough)
print("RESULT texels face", face[cov].mean().round(2), "rim", rim[cov].mean().round(3), "yellow", yel.sum())
def save(q, name, colour):
    o = np.ones((size, size, 4), np.float32); o[..., :3] = q; j = bpy.data.images.new(name, size, size)
    j.colorspace_settings.name = "sRGB" if colour else "Non-Color"; j.pixels.foreach_set(o.ravel()); j.filepath_raw = T + name + ".jpg"; j.file_format = "JPEG"; j.save(quality=94)
save(srgb(col), "albedo", True); save(np.stack([np.ones_like(r), np.clip(rough, 0, 1), metal], -1), "orm", False); save(np.tile([.5, .5, 1.], (size, size, 1)), "normal", False)
# --- out (x forward, y axle, z up, the wheel's centre at 0)
me.calc_loop_triangles(); uvl = me.uv_layers.active.data; cn = me.corner_normals; Vv, Nn, U = [], [], []
for t in me.loop_triangles:
    for l in t.loops: Vv.append(me.vertices[me.loops[l].vertex_index].co[:]); Nn.append(cn[l].vector[:]); U.append((uvl[l].uv[0], 1 - uvl[l].uv[1]))
np.savez(W + "rad.npz", p=np.array(Vv), n=np.array(Nn), uv=np.array(U)); print("RESULT out", len(Vv) // 3, np.array(Vv).min(0).round(3), np.array(Vv).max(0).round(3))
bpy.ops.export_scene.gltf(filepath=W + "rad.glb", use_selection=False)
