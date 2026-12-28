"""Second templates for the Carriers 4 and 5: blender -b -P flicken.py
Carrier 5: the first drawing lost its slanted views; the drawn walls are laid onto the original's slanted views. Both: some red becomes gunmetal."""
import bpy, numpy as np
W = "C:/Projekte/machines/renders/hd-parts/"; K = 2048 / 1932
def load(p):
    i = bpy.data.images.load(W + p); w, h = i.size; return np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1].copy()
def save(a, p):
    i = bpy.data.images.new("o", 2048, 2048); i.pixels.foreach_set(a[::-1].astype(np.float32).ravel()); i.filepath_raw = W + p; i.file_format = "PNG"; i.save()
Y, X = np.mgrid[0:2048, 0:2048] / K
def inside(poly):
    m = np.zeros(X.shape, bool)
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if y1 != y2: m ^= ((y1 > Y) != (y2 > Y)) & (X < (x2 - x1) * (Y - y1) / (y2 - y1) + x1)
    return m
def warp(dst, src, to, fro):
    """The quad fro of src laid into the quad to of dst."""
    A = []; b = []
    for (x, y), (u, v) in zip(to, fro): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    h = np.append(np.linalg.solve(A, b), 1); m = inside(to); x, y = X[m], Y[m]; d = h[6] * x + h[7] * y + 1
    u = np.clip((h[0] * x + h[1] * y + h[2]) / d * K, 0, 2046); v = np.clip((h[3] * x + h[4] * y + h[5]) / d * K, 0, 2046)
    i, j = u.astype(int), v.astype(int); f, g = (u - i)[:, None], (v - j)[:, None]
    dst[m] = (src[j, i] * (1 - f) + src[j, i + 1] * f) * (1 - g) + (src[j + 1, i] * (1 - f) + src[j + 1, i + 1] * f) * g
def grey(a, poly):
    """Red within the polygon becomes dark gunmetal, everything else in it stays."""
    p = a[..., :3]; k = np.clip((p[..., 0] - np.maximum(p[..., 1], p[..., 2]) * 1.15) * 5, 0, 1) * inside(poly)
    l = (p.max(2) * .28 + .03)[..., None] * np.array([1, 1.02, 1.08]); a[..., :3] = p * (1 - k[..., None]) + l * k[..., None]

# Carrier 5
a, o = load("carrier5/a1.png"), load("carrier5/vorlage.png")
front = [(200, 1135), (765, 1135), (924, 1623), (42, 1623)]; side = [(1128, 1199), (1768, 1199), (1890, 1587), (1006, 1587)]; rear = [(1178, 200), (1718, 200), (1867, 670), (1027, 670)]
for p in ([(180, 1170), (188, 1170), (178, 1576), (42, 1590)], [(775, 1170), (790, 1170), (925, 1590), (795, 1576)],
          [(1110, 1235), (1150, 1235), (1142, 1586), (1000, 1586)], [(1758, 1235), (1790, 1235), (1892, 1586), (1762, 1586)],
          [(1150, 240), (1165, 240), (1155, 625), (1020, 640)], [(1730, 240), (1745, 240), (1870, 640), (1742, 625)],
          [(1040, 1590), (1860, 1590), (1860, 1690), (1040, 1690)]): grey(a, p)
t = o.copy(); t[1024:] = a[1024:]
warp(t, a, [(483, 438), (780, 350), (882, 632), (463, 786)], front)
warp(t, a, [(208, 272), (483, 438), (463, 786), (113, 528)], side)
warp(t, a, [(1450, 402), (1743, 332), (1850, 627), (1430, 752)], rear)
warp(t, a, [(1174, 274), (1450, 402), (1430, 752), (1080, 540)], [side[1], side[0], side[3], side[2]])
save(t, "carrier5/vorlage2.png")

# Carrier 4: bonnet alike left and right, lower band and the strip before the yellow ribs in gunmetal
a = load("carrier4/a1.png"); c = round(483 * K); y0, y1 = round(1262 * K), round(1448 * K); w = round(150 * K)
a[y0:y1, c:c + w] = a[y0:y1, c - w:c][:, ::-1]
warp(a, a.copy(), [(585, 488), (770, 432), (822, 600), (676, 640)], [(326, 1262), (641, 1262), (622, 1446), (345, 1446)])
for p in ([(160, 497), (448, 708), (640, 752), (890, 655), (890, 695), (625, 784), (465, 780), (190, 580)], [(1080, 482), (1390, 640), (1395, 700), (1115, 548)],
          [(105, 1548), (328, 1543), (345, 1622), (622, 1622), (640, 1543), (860, 1550), (826, 1650), (142, 1650)], [(1085, 1527), (1870, 1524), (1785, 1599), (1130, 1604)],
          [(385, 372), (572, 316), (640, 344), (436, 404)], [(1310, 312), (1482, 282), (1562, 303), (1342, 344)]): grey(a, p)
save(a, "carrier4/vorlage2.png")
