"""blender -b -P apc4-b.py : APC 4, drawing B. The flanks of b.png differed from view to view; the finished flanks of a3.png (same cameras) take their place, the yellow V becomes a straight bar."""
import bpy, numpy as np
W = "C:/Projekte/machines/renders/hd-parts/apc4/"
def load(p): i = bpy.data.images.load(p); w, h = i.size; return np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1].copy()
b, a = load(W + "b.png"), load(W + "a3.png"); Y, X = np.mgrid[:2048, :2048].astype(np.float32)
def poly(q, off=(0, 0), s=2):  # smooth mask of a polygon in the coordinates of a doubled crop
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
TL, TR, S, F = (80, 240), (1110, 300), (1060, 1360), (60, 1310)
# a3's red is paler: bring its armour to b's
def red(p): return (p[..., 0] > .35) & (p[..., 1] < p[..., 0] * .5) & (p[..., 2] < p[..., 0] * .5)
z = (X > 1100) & (Y > 1370) & (Y < 1545); g = np.median(b[red(b) & z][:, :3], 0) / np.median(a[red(a) & z][:, :3], 0); print("gain", g); k = np.clip((a[..., 0] - np.maximum(a[..., 1], a[..., 2])) * 4, 0, 1)[..., None]; w = np.clip((a[..., 1] - a[..., 2]) * 6, 0, 1)[..., None]
a[..., :3] = np.clip(a[..., :3] * (1 + (g - 1) * k * (1 - w)), 0, 1)
def put(m): b[..., :3] = b[..., :3] * (1 - m) + a[..., :3] * m
put(poly([(-160, -480), (435, -480), (435, 196), (592, 276), (622, 330), (782, 690), (868, 852), (882, 868), (886, 995), (886, 1500), (-160, 1500)], TL))
put(poly([(-172, -600), (-172, 1448), (798, 1448), (798, 625), (745, 596), (740, 232), (704, 228), (545, 164), (270, 206), (92, 236), (72, 232), (80, 208), (268, 172), (268, -600)], TR))
put(poly([(1226, 118), (1350, 222), (1526, 384), (1484, 588), (1860, 588), (1860, 118)], TR))
put(poly([(-72, -672), (612, -672), (612, 46), (880, 58), (1062, 122), (1130, 152), (1300, 216), (1580, 302), (1812, 386), (1862, 400), (1970, 400), (1970, 1370), (-72, 1370)], S))
m = poly([(76, 236), (95, 230), (270, 198), (270, 213), (60, 249)], TR); b[..., :3] = b[..., :3] * (1 - m) + np.array([.17, .17, .18]) * m
# front: what stood out of the old flanks beside the rails
for q in ([(-120, 40), (522, 52), (440, 108), (330, 210), (110, 392), (74, 512), (100, 760), (-120, 760)],):
    put(poly(q, F)); put(poly([(1811 - x, y) for x, y in q], F))
def fill(q, off, c): m = poly(q, off); b[..., :3] = b[..., :3] * (1 - m) + np.array(c, np.float32) * m
def bar(p, q, half, off):  # a bevelled glowing yellow-orange bar in a dark frame
    p, q = np.array(p, float) / 2 + off, np.array(q, float) / 2 + off; half /= 2; L = np.hypot(*(q - p)); d = (q - p) / L; u = (X - p[0]) * d[0] + (Y - p[1]) * d[1]; v = (Y - p[1]) * d[0] - (X - p[0]) * d[1]
    e = np.maximum(np.abs(v) - half, np.maximum(-u, u - L)); glow = np.exp(-np.clip(e, 0, None) / (half * 1.6)) * .35 * (e > 0)
    b[..., :3] = np.clip(b[..., :3] + glow[..., None] * np.array([1, .5, .05]) * (b[..., :3].max(-1, keepdims=True) < .3), 0, 1)
    f = np.clip(half * .45 + .5 - e, 0, 1)[..., None]; b[..., :3] = b[..., :3] * (1 - f) + np.array([.16, .15, .15]) * f
    t = np.clip(1 - np.abs(v) / half, 0, 1)[..., None]; c = np.array([.86, .38, .04]) * (1 - t) + np.array([1, .86, .3]) * t; f = np.clip(.5 - e, 0, 1)[..., None]; b[..., :3] = b[..., :3] * (1 - f) + c * f
fill([(556, 574), (1250, 574), (1250, 698), (556, 698)], F, (.012, .012, .014)); bar((640, 640), (1171, 640), 17, F)
fill([(1112, 806), (1456, 700), (1456, 748), (1285, 840), (1112, 838)], TL, (.012, .012, .014)); bar((1160, 836), (1430, 750), 13, TL)
# lamps: the marks on the glass go
for q in ([(166, 592), (352, 592), (356, 655), (182, 655)], [(1645, 592), (1459, 592), (1455, 655), (1629, 655)]):
    m = poly(q, F); c = np.array(q, float).mean(0) / 2 + F; r = np.clip(np.hypot((X - c[0]) / 48, (Y - c[1]) / 20), 0, 1)[..., None]; b[..., :3] = b[..., :3] * (1 - m) + (np.array([1, .95, .62]) * (1 - r) + np.array([.95, .66, .1]) * r) * m
# lane, slanted front view: the letter-like marks become plain slats
for q in ([(866, 334), (906, 334), (976, 446), (936, 446)], [(984, 300), (1022, 300), (1084, 396), (1046, 396)]):
    fill(q, TL, (.17, .175, .185)); q = np.array(q, float)
    for n in range(5):
        t0, t1 = (n + .2) / 5, (n + .65) / 5; l, r = q[0] + (q[3] - q[0]) * t0, q[1] + (q[2] - q[1]) * t0; r2, l2 = q[1] + (q[2] - q[1]) * t1, q[0] + (q[3] - q[0]) * t1; i = .12
        fill([l + (r - l) * i, r + (l - r) * i, r2 + (l2 - r2) * i, l2 + (r2 - l2) * i], TL, (.33, .34, .355))
b[..., 3] = 1; o = bpy.data.images.new("o", 2048, 2048); o.pixels.foreach_set(b[::-1].ravel()); o.filepath_raw = W + "b-flick.png"; o.file_format = "PNG"; o.save()
