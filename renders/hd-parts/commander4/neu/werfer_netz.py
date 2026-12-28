"""The Commander 4's own launcher as a clean coarse mesh on the measures of its Meshy 7.5 model (read off hoehe.png,
500 pixels a side): box with bevelled rims, organ pipes, slanted plate, ring sign, roof ribs, back grilles, six tubes
with real depth. The fine model is baked onto it with reduce_piece.py; --bores then blackens the tubes' insides.
    blender -b -P werfer_netz.py -- <coarse.glb>  |  -- --bores <baked.glb> <out.glb>"""
import bpy, bmesh, math, sys, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]
LO, HI = Vector((-.644, -.953, -.899)), Vector((.644, .952, .897)); L = HI - LO
bpy.ops.wm.read_factory_settings(use_empty=True)


def save(o, p):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.export_scene.gltf(filepath=p, use_selection=True, export_image_format="JPEG", export_jpeg_quality=92)


if a[0] == "--bores":
    bpy.ops.import_scene.gltf(filepath=a[1]); o = next(x for x in bpy.data.objects if x.type == "MESH")
    o.data.transform(o.matrix_world); o.matrix_world.identity()
    im = next(n for n in o.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and any(l.to_socket.name == "Base Color" for l in n.outputs[0].links)).image
    w, h = im.size; p = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[..., :3].max(2)
    uv = o.data.uv_layers.active.data; best = (9, None); n = 0
    for f in o.data.polygons:  # the darkest paint of the back's frame: matt black, not the atlas's empty ground
        if f.center.y > .9 and f.normal.y > .9:
            k = np.mean([uv[l].uv[:] for l in f.loop_indices], 0); v = p[min(int(k[1] * h), h - 1), min(int(k[0] * w), w - 1)]
            if .003 < v < best[0]: best = (float(v), k)
    for f in o.data.polygons:
        c = f.center
        if -.93 < c.y < -.6 and abs(c.x) < .55 and abs(c.z) < .8 and min(math.hypot(c.x - LO.x - u / 500 * L.x, c.z - HI.z + v / 500 * L.z) for u in (129, 361) for v in (86, 249, 413)) < .165:
            n += 1
            for l in f.loop_indices: uv[l].uv = best[1]
    print("RESULT bores", n, best); save(o, a[2]); sys.exit()

bm = bmesh.new()


def face(pts, out):
    f = bm.faces.new([bm.verts.new(p) for p in pts]); f.normal_update()
    if f.normal.dot(out) < 0: f.normal_flip()


V = lambda x, y, z: Vector((x, y, z))
SIDES = {"r": lambda u, v, d: V(HI.x - d, LO.y + u / 500 * L.y, HI.z - v / 500 * L.z),
         "l": lambda u, v, d: V(LO.x + d, LO.y + u / 500 * L.y, HI.z - v / 500 * L.z),
         "t": lambda u, v, d: V(LO.x + u / 500 * L.x, HI.y - v / 500 * L.y, HI.z - d),
         "f": lambda u, v, d: V(LO.x + u / 500 * L.x, LO.y + d, HI.z - v / 500 * L.z),
         "b": lambda u, v, d: V(LO.x + u / 500 * L.x, HI.y - d, HI.z - v / 500 * L.z)}
OUT = {"r": V(1, 0, 0), "l": V(-1, 0, 0), "t": V(0, 0, 1), "f": V(0, -1, 0), "b": V(0, 1, 0)}


def prism(s, poly, d, base, skip=()):
    m, o = SIDES[s], OUT[s]; top = [m(u, v, d) for u, v in poly]; bot = [m(u, v, base) for u, v in poly]
    c = sum(top, Vector()) / len(top); face(top, o)
    for k in range(len(poly)):
        if k in skip: continue
        j = (k + 1) % len(poly); face([top[k], top[j], bot[j], bot[k]], (top[k] + top[j]) / 2 - c)


box = lambda u0, v0, u1, v1: [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
R, RT, DF, DB = .046, .026, .016, .045   # recess depths: sides, roof, front plates, back grilles
# the core, at the bottom of every recess; its underside is the launcher's plain bottom
x0, x1, y0, y1, z0, z1 = LO.x + R, HI.x - R, LO.y + DF, HI.y - DB, LO.z, HI.z - RT
face([V(x0, y0, z0), V(x0, y1, z0), V(x0, y1, z1), V(x0, y0, z1)], V(-1, 0, 0))
face([V(x1, y0, z0), V(x1, y1, z0), V(x1, y1, z1), V(x1, y0, z1)], V(1, 0, 0))
face([V(x0, y0, z1), V(x1, y0, z1), V(x1, y1, z1), V(x0, y1, z1)], V(0, 0, 1))
e, f_, b_ = .006, LO.y + .05, HI.y - .05
face([V(LO.x + e, f_, z0 + e), V(HI.x - e, f_, z0 + e), V(HI.x - e, b_, z0 + e), V(LO.x + e, b_, z0 + e)], V(0, 0, -1))
# bevelled rims at the front and the back; inside them the back grilles' ground (the front's follows with its holes)
for yf, yi, s, ground in ((LO.y, LO.y + .072, -1, LO.y + DF), (HI.y, HI.y - .072, 1, HI.y - DB)):
    ring = lambda ix, iz, y: [V(LO.x + ix, y, LO.z + iz), V(HI.x - ix, y, LO.z + iz), V(HI.x - ix, y, HI.z - iz), V(LO.x + ix, y, HI.z - iz)]
    inner, outer, back = ring(.058, .05, ground if s < 0 else yf - .008), ring(e, e, yi), ring(e, e, yi - s * .02)
    low = ring(R, e + .02, yi - s * .02)
    for k in range(4):
        j = (k + 1) % 4; c = (outer[k] + outer[j]) / 2; o = V(c.x, 0, c.z).normalized()
        face([inner[k], inner[j], outer[j], outer[k]], o + V(0, s, 0)); face([outer[k], outer[j], back[j], back[k]], o)
        face([back[k], back[j], low[j], low[k]], V(0, -s, 0))
    if s > 0: face(ring(.058, .05, ground), V(0, 1, 0))
for s in "rl":
    prism(s, box(22, 8, 128, 498), .014, R, (3,))
    prism(s, box(128, 4, 425, 20), .005, R)
    prism(s, [(128, 20), (153, 20), (153, 383), (128, 393)], .007, R, (0,)); prism(s, [(398, 20), (425, 20), (425, 266), (398, 277)], .007, R, (0,))
    for u0, u1, v0, v1 in ((187, 211, 370, 360), (235, 262, 349, 339), (290, 316, 326, 316), (345, 371, 302, 292)):
        prism(s, [(u0, 20), (u1, 20), (u1, v1), (u0, v0)], .018, R, (0,))
    for u0, u1, v0, v1 in ((153, 166, 20, 278), (211, 222, 30, 278), (262, 275, 28, 272), (316, 331, 25, 281), (380, 392, 28, 282)):
        prism(s, box(u0, v0, u1, v1), .008, R)
    prism(s, [(126, 403), (447, 273), (447, 499), (126, 499)], .007, R, (2,)); prism(s, box(449, 22, 473, 499), .003, R, (2,))
    m, o, N = SIDES[s], OUT[s], 12
    P = lambda k, r, q, d: m(73 + r * math.cos(2 * math.pi * k / N), 90 + q * math.sin(2 * math.pi * k / N), d)
    for k in range(N):
        w = P(k, 41, 61, 0) + P(k + 1, 41, 61, 0) - 2 * m(73, 90, 0)
        face([P(k, 41, 61, .001), P(k + 1, 41, 61, .001), P(k + 1, 28, 46, .001), P(k, 28, 46, .001)], o)
        face([P(k, 41, 61, .001), P(k + 1, 41, 61, .001), P(k + 1, 41, 61, .015), P(k, 41, 61, .015)], w)
        face([P(k, 28, 46, .001), P(k + 1, 28, 46, .001), P(k + 1, 28, 46, .015), P(k, 28, 46, .015)], -w)
g = [102 + 24.15 * k for k in range(11)]
prism("t", box(10, 22, 490, 55), .014, RT); prism("t", box(8, 72, 492, g[0] - 4), .002, RT)
for k in range(10): prism("t", box(8, g[k] + 4, 492, g[k + 1] - 4), .002, RT)
prism("t", box(8, g[10] + 4, 492, 370), .002, RT); prism("t", box(10, 371, 490, 432), .015, RT)
prism("t", box(82, 384, 414, 403), .002, .015); prism("t", box(12, 439, 488, 482), .003, RT)
for u0, u1 in ((22, 40), (232, 264), (456, 478)): prism("b", box(u0, 13.5, u1, 486.5), 0, DB)      # the back grilles' frame
for v0, v1 in ((13.5, 24), (161, 187), (320, 347), (480, 486.5)):
    for u0, u1 in ((40, 232), (264, 456)): prism("b", box(u0, v0, u1, v1), 0, DB, (1, 3))
N, y, yg, yb = 12, LO.y - .018, LO.y + DF, LO.y + .3   # tubes: rings standing proud, bores 0.3 deep
us = [LO.x + .058, SIDES["f"](245, 0, 0).x, HI.x - .058]
vs = [LO.z + .05, SIDES["f"](0, 331, 0).z, SIDES["f"](0, 167.5, 0).z, HI.z - .05]
for i, cu in enumerate((129, 361)):
    for j, cv in enumerate((413, 249, 86)):
        c = SIDES["f"](cu, cv, 0); q = lambda k, r, d: V(c.x + r * math.cos(2 * math.pi * k / N), d, c.z + r * math.sin(2 * math.pi * k / N))
        for k in range(N):
            w = q(k, 1, 0) + q(k + 1, 1, 0) - 2 * V(c.x, 0, c.z)
            face([q(k, .218, y), q(k + 1, .218, y), q(k + 1, .162, y), q(k, .162, y)], V(0, -1, 0))
            face([q(k, .218, y), q(k + 1, .218, y), q(k + 1, .226, yg), q(k, .226, yg)], w)
            face([q(k, .162, y), q(k + 1, .162, y), q(k + 1, .150, yb), q(k, .150, yb)], -w)
        face([q(k, .150, yb) for k in range(N)], V(0, -1, 0))
        cor = [V(us[i + 1], yg, vs[j + 1]), V(us[i], yg, vs[j + 1]), V(us[i], yg, vs[j]), V(us[i + 1], yg, vs[j])]  # its plate, with a hole
        for t in range(4):
            r = [q(3 * t + n, .2, yg) for n in range(4)]
            for tri in ((r[0], r[1]), (r[1], r[2]), (r[2], r[3]), (r[3], cor[(t + 1) % 4])): face([cor[t], *tri], V(0, -1, 0))
bmesh.ops.triangulate(bm, faces=bm.faces)
me = bpy.data.meshes.new("werfer"); bm.to_mesh(me); o = bpy.data.objects.new("werfer", me); bpy.context.scene.collection.objects.link(o)
print("RESULT triangles", len(me.polygons)); save(o, a[0])
