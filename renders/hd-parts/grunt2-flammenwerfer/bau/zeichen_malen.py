# The original's flame sign (mach_b's square under the diamond, zeichen-oben.png) painted onto the diamond plate's
# front of the baked weapon: back.glb -> farbe.glb. The plate's paint is the plate's own baked orange, flat, times the
# sign's light and dark; its normal map flat there. -- [flip]  (flip mirrors the sign across its vertical)
import bpy, numpy as np, sys
W = "C:/Projekte/machines/renders/hd-parts/grunt2-flammenwerfer/bau/"; FLIP = "flip" in sys.argv
DY, DZ, H = .234, -.032, .19
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.data.images.load(W + "zeichen-oben.png"); sw, sh = s.size; S = np.array(s.pixels[:], np.float32).reshape(sh, sw, 4)[::-1, :, :3].mean(-1)  # row 0 = top
S = (S - S.min()) / (np.percentile(S, 95) - S.min()); S = np.clip(S, 0, 1)
bpy.ops.import_scene.gltf(filepath=W + "back.glb"); o = next(x for x in bpy.data.objects if x.type == "MESH")
nodes = o.data.materials[0].node_tree.nodes
def img_of(socket_name, node_type="BSDF_PRINCIPLED"):
    for n in nodes:
        if n.type == "TEX_IMAGE":
            for l in n.outputs[0].links:
                t = l.to_node
                if (t.type == node_type and l.to_socket.name == socket_name) or (t.type == "NORMAL_MAP" and socket_name == "Normal"): return n.image
alb, nor = img_of("Base Color"), img_of("Normal"); print("RESULT images", alb.name if alb else None, nor.name if nor else None)
w, h = alb.size; A = np.array(alb.pixels[:], np.float32).reshape(h, w, 4)
N = np.array(nor.pixels[:], np.float32).reshape(nor.size[1], nor.size[0], 4) if nor else None
o.data.transform(o.matrix_world); uv = o.data.uv_layers.active.data; got = []
for f in o.data.polygons:
    X = np.array([o.data.vertices[i].co[:] for i in f.vertices])
    if f.normal.x < .95 or X[:, 0].min() < .92: continue
    q = np.array([uv[l].uv[:] for l in f.loop_indices]) * (w, h); Q = np.c_[q, np.ones(3)]
    x0, y0 = np.floor(q.min(0)).astype(int) - 2; x1, y1 = np.ceil(q.max(0)).astype(int) + 2
    gx, gy = np.meshgrid(np.arange(max(x0, 0), min(x1, w)), np.arange(max(y0, 0), min(y1, h)))
    P = np.stack([gx + .5, gy + .5, np.ones_like(gx)], -1) @ np.linalg.inv(Q); m = (P > -.02).all(-1); p = P[m] @ X
    # diamond (y, z) -> sign square: top corner (u0, v0), right (+y) corner (u1, v0)... per the original's UVs
    a = (p[:, 1] - DY) / H; b = (p[:, 2] - DZ) / H
    u = (1 + a - b) / 2; v = (1 - a - b) / 2   # top (b=1): u0 v0; +y (a=1): u1 v0; bottom: u1 v1; -y: u0 v1
    if FLIP: u = 1 - u
    lum = S[np.clip((v * sh).astype(int), 0, sh - 1), np.clip((u * sw).astype(int), 0, sw - 1)]
    got.append((gy[m], gx[m], lum))
ys = np.concatenate([g[0] for g in got]); xs = np.concatenate([g[1] for g in got]); L = np.concatenate([g[2] for g in got])
base = A[ys, xs, :3]; med = np.median(base, 0); print("RESULT plate texels", len(ys), "baked median", med.round(3))
orange = np.array([.80, .16, .02]) * (.9 + .2 * np.clip(base.mean(-1) / max(med.mean(), 1e-3), 0, 2)[:, None] - .1)
A[ys, xs, :3] = np.clip(orange * (.08 + .92 * L[:, None]), 0, 1)
alb.pixels.foreach_set(A.ravel()); alb.update(); alb.pack()
if N is not None:
    N[ys, xs, :3] = (.5, .5, 1); nor.pixels.foreach_set(N.ravel()); nor.update(); nor.pack()
bpy.ops.object.select_all(action="SELECT"); bpy.ops.export_scene.gltf(filepath=W + "farbe.glb", export_image_format="AUTO")
