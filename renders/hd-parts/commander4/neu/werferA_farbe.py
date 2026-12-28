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
bpy.ops.import_scene.gltf(filepath=W + "wA-back.glb"); o = next(x for x in bpy.data.objects if x.type == "MESH")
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
# the black steel of louvres and slots lifted to gunmetal, its darkest seams kept
l_ = a.mean(-1); grey = np.clip((.35 - (a.max(-1) - a.min(-1)) / np.maximum(a.max(-1), .02)) / .15, 0, 1) * (l_ < .3)
gain = 1 + 1.1 * grey * np.clip((l_ - .06) / .05, 0, 1) * np.clip((.3 - l_) / .1, 0, 1); print("RESULT dark steel", grey.mean().round(3), np.percentile(l_[grey > .5], (5, 50, 95)).round(3)); a = a * gain[..., None]
# bores: steel lip, black inside; the floor of the bore darkest
o.data.transform(o.matrix_world); uv = o.data.uv_layers.active.data; n = 0
for f in o.data.polygons:
    X = np.array([o.data.vertices[i].co[:] for i in f.vertices]); cx = .245 * np.sign(X[:, 0].mean()); cz = min((.56, .037, -.495), key=lambda z: abs(z - X[:, 2].mean()))
    R = np.hypot(X[:, 0] - cx, X[:, 2] - cz)
    if R.max() > .16 or X[:, 1].min() < -.75 or X[:, 1].max() > -.34: continue
    q = np.array([uv[l].uv[:] for l in f.loop_indices]) * (w, h); x0, y0 = np.floor(q.min(0)).astype(int) - 3; x1, y1 = np.ceil(q.max(0)).astype(int) + 3; Q = np.c_[q, np.ones(3)]
    if abs(np.linalg.det(Q)) < 1e-3: continue
    gx, gy = np.meshgrid(np.arange(max(x0, 0), min(x1, w)), np.arange(max(y0, 0), min(y1, h))); P2 = np.stack([gx + .5, gy + .5, np.ones_like(gx)], -1) @ np.linalg.inv(Q)
    d = 2.5 * np.array([np.linalg.norm(q[(i + 1) % 3] - q[(i + 2) % 3]) for i in range(3)]) / abs(np.linalg.det(Q)); m = (P2 > -d).all(-1)
    y = np.clip((P2[m] @ X)[:, 1], -.743, -.35); tone = np.interp(y, (-.743, -.735, -.70, -.60, -.37), (.42, .33, .13, .05, .02)); a[gy[m], gx[m]] = tone[:, None] * (1, .98, .95); n += 1
print("RESULT bores", n)
# rear louvres: two gunmetal blades in each, as drawn, lit towards their lower edge
rng = np.random.default_rng(3); n = 0; G = rng.random((40, 200))
for f in o.data.polygons:
    X = np.array([o.data.vertices[i].co[:] for i in f.vertices])
    if X[:, 1].min() < .4 or abs(X[:, 0]).max() > .56: continue
    q = np.array([uv[l].uv[:] for l in f.loop_indices]) * (w, h); x0, y0 = np.floor(q.min(0)).astype(int) - 3; x1, y1 = np.ceil(q.max(0)).astype(int) + 3; Q = np.c_[q, np.ones(3)]
    if abs(np.linalg.det(Q)) < 1e-3: continue
    gx, gy = np.meshgrid(np.arange(max(x0, 0), min(x1, w)), np.arange(max(y0, 0), min(y1, h))); P2 = np.stack([gx + .5, gy + .5, np.ones_like(gx)], -1) @ np.linalg.inv(Q)
    d = 2.5 * np.array([np.linalg.norm(q[(i + 1) % 3] - q[(i + 2) % 3]) for i in range(3)]) / abs(np.linalg.det(Q)); m = (P2 > -d).all(-1); p = P2[m] @ X
    dark = a[gy[m], gx[m]].mean(-1) < .22; col = a[gy[m], gx[m]].copy()
    for top, bot in ((.78, .345), (.235, -.205), (-.31, -.75)):
        s = (top - p[:, 2]) / (top - bot) * 2; k = (s > 0) & (s < 2) & (abs(p[:, 0]) < .44) & dark; b = s % 1
        tone = np.interp(b, (0, .12, .8, .93, .97, 1), (.045, .10, .21, .27, .42, .05)); tone *= .85 + .3 * G[(b * 39).astype(int) % 40, ((p[:, 0] + .5) * 199).astype(int) % 200] * (b > .6)
        side = np.clip((.44 - abs(p[:, 0])) / .06, .35, 1); col[k] = (tone * side)[k, None] * (1, .99, 1.03); n += int(k.sum())
    a[gy[m], gx[m]] = col
print("RESULT louvre texels", n)
c[..., :3] = np.clip(a, 0, 1); img.pixels.foreach_set(c.ravel()); img.update(); img.pack()
bpy.ops.object.select_all(action="SELECT"); bpy.ops.export_scene.gltf(filepath=W + "wA-farbe.glb", export_image_format="JPEG", export_jpeg_quality=93)
