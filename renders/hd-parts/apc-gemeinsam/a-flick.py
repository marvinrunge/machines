"""blender -b -P a-flick.py : last hand touches on the A drawings of APC 5 (striped plates the same in all views) and APC 2 (middle box symmetrical)."""
import bpy, numpy as np
W = "C:/Projekte/machines/renders/hd-parts/"
def load(p): i = bpy.data.images.load(p); w, h = i.size; return np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1].copy()
def save(a, p): a[..., 3] = 1; i = bpy.data.images.new("o", a.shape[1], a.shape[0]); i.pixels.foreach_set(a[::-1].ravel()); i.filepath_raw = p; i.file_format = "PNG"; i.save()
Y, X = np.mgrid[:2048, :2048].astype(np.float32)
def poly(q, off, s=2):
    m = np.zeros((2048, 2048), np.float32); q = np.array(q, float) / s + np.array(off)
    for dy in (-.33, 0, .33):
        for dx in (-.33, 0, .33):
            t = np.zeros((2048, 2048), bool); j = len(q) - 1
            for k in range(len(q)):
                (x0, y0), (x1, y1) = q[k], q[j]
                if y0 != y1: t ^= ((y0 > Y + dy) != (y1 > Y + dy)) & (X + dx < (x1 - x0) * (Y + dy - y0) / (y1 - y0) + x0)
                j = k
            m += t / 9
    return m[..., None]
a, v = load(W + "apc5/a2.png"), load(W + "apc5/vorlage.png")
rng = np.random.default_rng(3); n = np.zeros((2048, 2048), np.float32)
for s, w in ((64, .5), (16, .3), (4, .2)):  # dirt
    g = rng.random((2048 // s + 2, 2048 // s + 2)); y, x = Y / s, X / s; y0, x0 = y.astype(int), x.astype(int); fy, fx = y - y0, x - x0
    n += w * ((g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx) * (1 - fy) + (g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx) * fy)
dirt = np.clip(.45 + n * .75, 0, .95)[..., None]
TL, TR = (90, 240), (1460, 320)
for off, qs in ((TL, [[(290, 176), (508, 122), (555, 167), (303, 230)], [(546, 101), (755, 52), (795, 109), (556, 165)], [(120, 204), (163, 151), (300, 237), (210, 338)], [(12, 333), (53, 283), (206, 346), (125, 445)], [(122, 465), (262, 632), (157, 657), (84, 575)]]),
                (TR, [[(637, 81), (795, 30), (845, 98), (741, 219)], [(742, 222), (908, 158), (956, 226), (838, 359)], [(840, 378), (876, 478), (793, 528), (680, 485)], [(36, 187), (117, 197), (115, 370), (36, 275)], [(68, 372), (106, 380), (105, 560), (68, 470)], [(120, 190), (152, 150), (397, 97), (383, 130)], [(420, 118), (655, 60), (628, 82)]])):
    for q in qs: m = poly(q, off) * (v[..., :3].min(-1, keepdims=True) < .93); a[..., :3] = a[..., :3] * (1 - m) + v[..., :3] * dirt * m
m = poly([(396, 488), (452, 484), (452, 514), (396, 518)], TR); a[..., :3] = a[..., :3] * (1 - m) + np.array([.12, .115, .115]) * m
save(a, W + "apc5/A.png")
b = load(W + "apc2/a2.png"); c = 514.5; y0, y1 = 1606, 1744; k = np.arange(515, 690); b[y0:y1, k] = b[y0:y1, (2 * c - k).astype(int)]
save(b, W + "apc2/A.png")
