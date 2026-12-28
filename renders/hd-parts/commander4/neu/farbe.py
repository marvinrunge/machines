# The launcher's paint (w-fertig.glb -> w-farbe.glb): Meshy's pinkish red to the pods' red, its pale yellow to the
# flaps' yellow, and the back grilles' slats out of the pure black, shaded by the fine model's own relief (hoehe.npz).
import bpy, numpy as np, colorsys
P = "C:/Projekte/machines/"; W = P + "renders/hd-parts/commander4/neu/"
bpy.ops.wm.read_factory_settings(use_empty=True)


def load(path):
    i = bpy.data.images.load(path); w, h = i.size; a = np.array(i.pixels[:], np.float32).reshape(h, w, 4)[..., :3]; return a


def hsv(a):
    mx, mn = a.max(-1), a.min(-1); d = mx - mn; r, g, b = a[..., 0], a[..., 1], a[..., 2]; q = np.maximum(d, 1e-6)
    h = np.where(mx == r, ((g - b) / q) % 6, np.where(mx == g, (b - r) / q + 2, (r - g) / q + 4)) * 60
    return h, d / np.maximum(mx, 1e-6), mx


red = lambda h, s, v: ((h < 22) | (h > 335)) & (s > .45) & (v > .3)
yellow = lambda h, s, v: (h > 35) & (h < 70) & (s > .3) & (v > .55)
import json, os
pod = json.load(open(P + "classic/built/models/red/AGGRESSOR_4_KNIGHT_LR_MULTI_LAUNCHER3_X2.json"))["rig"]["nodes"]
tex = lambda k: load(P + "classic/" + pod[k]["parts"][0]["maps"]["albedo"])
A = tex(6); goal_r = np.median(A[red(*hsv(A))], 0); A = tex(10); goal_y = np.median(A[yellow(*hsv(A))], 0)
bpy.ops.import_scene.gltf(filepath=W + "w-fertig.glb"); o = next(x for x in bpy.data.objects if x.type == "MESH")
img = next(n for n in o.data.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and any(l.to_socket.name == "Base Color" for l in n.outputs[0].links)).image
w, h = img.size; c = np.array(img.pixels[:], np.float32).reshape(h, w, 4); a = c[..., :3].copy(); H, S, V = hsv(a)
mr, my = red(H, S, V), yellow(H, S, V); is_r, is_y = np.median(a[mr], 0), np.median(a[my], 0)
print("RESULT red", is_r.round(2), "->", goal_r.round(2), "yellow", is_y.round(2), "->", goal_y.round(2), mr.mean().round(3), my.mean().round(3))
# one curve per paint: each channel's gamma takes the median to its goal and leaves black black and white white; the
# paints fade into the steel by saturation, so chips keep their grey
gam = lambda i, g: np.log(np.clip(g, .02, .98)) / np.log(np.clip(i, .02, .98))
# the rusty plates' brown (hue 15 to 40, darker) stays as it is
for near, i, g in ((np.clip((16 - np.minimum(H, 360 - H)) / 5, 0, 1), is_r, goal_r), (np.clip((H - 36) / 8, 0, 1) * (H < 75) * np.clip((V - .5) / .2, 0, 1), is_y, goal_y)):
    k = (np.clip((S - .15) / .3, 0, 1) * near)[..., None]; a = a * (1 - k) + np.clip(a, 0, 1) ** gam(i, g) * k
# back grilles
D = np.load(W + "hoehe.npz"); T, lo, hi = np.nan_to_num(D["hinten"], nan=.05), D["lo"], D["hi"]; N = T.shape[0]
o.data.transform(o.matrix_world); uv = o.data.uv_layers.active.data; n = 0
for f in o.data.polygons:
    if f.normal.y < .9 or f.center.y < .88: continue
    q = np.array([uv[l].uv[:] for l in f.loop_indices]) * (w, h); X = np.array([o.data.vertices[i].co[:] for i in f.vertices])
    x0, y0 = np.floor(q.min(0)).astype(int) - 2; x1, y1 = np.ceil(q.max(0)).astype(int) + 2
    gx, gy = np.meshgrid(np.arange(max(x0, 0), min(x1, w)), np.arange(max(y0, 0), min(y1, h))); M = np.linalg.inv(np.c_[q, np.ones(3)])
    B = np.stack([gx + .5, gy + .5, np.ones_like(gx)], -1) @ M; m = B.min(-1) > -.02
    if not m.any(): continue
    p = B[m] @ X; i = np.clip(((p[:, 2] - lo[2]) / (hi[2] - lo[2]) * N).astype(int), 0, N - 1); j = np.clip(((p[:, 0] - lo[0]) / (hi[0] - lo[0]) * N).astype(int), 0, N - 1)
    d = T[i, j]; tone = np.where(d < .02, .15, np.interp(d, (.022, .042), (.25, .035))); wear = a[gy[m], gx[m]].mean(1)
    a[gy[m], gx[m]] = (tone + wear * .25)[:, None] * (1, .99, .97); n += 1
print("RESULT back faces", n)
# yellow baked onto the walls round the back grilles: black
n = 0; H, S, V = hsv(np.clip(a, 0, 1)); yel_ = (H > 25) & (H < 75) & (S > .2) & (V > .12)
for f in o.data.polygons:
    X = np.array([o.data.vertices[i].co[:] for i in f.vertices])
    if X[:, 1].min() < .8 or .2 < abs(f.normal.y) < .95 or abs(X[:, 0]).max() > .63 or abs(X[:, 2]).max() > .88: continue
    q = np.array([uv[l].uv[:] for l in f.loop_indices]) * (w, h); x0, y0 = np.floor(q.min(0)).astype(int) - 3; x1, y1 = np.ceil(q.max(0)).astype(int) + 3
    gx, gy = np.meshgrid(np.arange(max(x0, 0), min(x1, w)), np.arange(max(y0, 0), min(y1, h))); Q = np.c_[q, np.ones(3)]
    if abs(np.linalg.det(Q)) < 1e-3: continue
    P2 = np.stack([gx + .5, gy + .5, np.ones_like(gx)], -1) @ np.linalg.inv(Q); d = 3 * np.array([np.linalg.norm(q[(i + 1) % 3] - q[(i + 2) % 3]) for i in range(3)]) / abs(np.linalg.det(Q))
    m = (P2 > -d).all(-1) & yel_[gy, gx]; a[gy[m], gx[m]] = (.04, .04, .042); n += int(m.sum())
print("RESULT walls", n, "texels")
# the bevels' warning stripes: crisp diagonal bands, chipped a little
rng = np.random.default_rng(4); G = rng.random((64, 64)); n = 0
def noise(u, v):
    x, y = (u * 1) % 63, (v * 1) % 63; i, j = x.astype(int), y.astype(int); fx, fy = x - i, y - j
    return (G[i, j] * (1 - fx) + G[i + 1, j] * fx) * (1 - fy) + (G[i, j + 1] * (1 - fx) + G[i + 1, j + 1] * fx) * fy
for f in o.data.polygons:
    y = f.center.y; nn = f.normal
    if abs(y) < .875 or not .2 < abs(nn.y) < .95 or max(abs(o.data.vertices[i].co.y) for i in f.vertices) < .93: continue
    if min(abs(abs(f.center.x) - .62), abs(abs(f.center.z) - .87)) > .06: continue
    q = np.array([uv[l].uv[:] for l in f.loop_indices]) * (w, h); X = np.array([o.data.vertices[i].co[:] for i in f.vertices])
    x0, y0 = np.floor(q.min(0)).astype(int) - 3; x1, y1 = np.ceil(q.max(0)).astype(int) + 3
    gx, gy = np.meshgrid(np.arange(max(x0, 0), min(x1, w)), np.arange(max(y0, 0), min(y1, h))); M = np.linalg.inv(np.c_[q, np.ones(3)])
    B = np.stack([gx + .5, gy + .5, np.ones_like(gx)], -1) @ M; m = B.min(-1) > -.06
    p = B[m] @ X; k = p[:, 2] if abs(nn.x) > abs(nn.z) else p[:, 0]; s = ((k + abs(p[:, 1])) / .2) % 1
    chip = noise(k * 45 + 7, p[:, 1] * 60 + 20) * .6 + noise(k * 140, p[:, 1] * 150) * .4
    col = np.where((s < .5)[:, None], goal_y * (.85 + .25 * chip[:, None]), np.array([.035, .035, .037])); col = np.where((chip > .74)[:, None], np.array([.3, .29, .28]), col)
    a[gy[m], gx[m]] = col; n += 1
print("RESULT stripes", n)
c[..., :3] = np.clip(a, 0, 1); img.pixels.foreach_set(c.ravel()); img.update(); img.pack()
bpy.ops.object.select_all(action="SELECT"); bpy.ops.export_scene.gltf(filepath=W + "w-farbe.glb", export_image_format="JPEG", export_jpeg_quality=93)
