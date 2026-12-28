"""The round side opening of drawing A back into the two slanted views of drawing B: blender -b -P paste.py"""
import bpy, numpy as np
W = "C:/Projekte/machines/renders/hd-parts/behemoth5/"
def load(p):
    i = bpy.data.images.load(W + p); w, h = i.size; return np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1]
a, b = load("a.png"), load("b.png"); y, x = np.mgrid[0:2048, 0:2048] / 1.06
def inside(poly):
    m = np.zeros(x.shape, bool); n = len(poly)
    for i in range(n):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % n]
        if y1 == y2: continue
        m ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1) + x1)
    return m
for p in ([(130, 412), (145, 370), (170, 344), (200, 340), (235, 360), (262, 405), (280, 460), (290, 530), (288, 590), (272, 612), (240, 606), (205, 585), (174, 578)],
          [(1242, 610), (1250, 570), (1280, 543), (1330, 533), (1385, 541), (1425, 568), (1448, 610), (1456, 660), (1450, 740), (1435, 782), (1405, 798), (1360, 790), (1310, 760), (1270, 715), (1248, 660)]):
    m = inside(p); b[m] = a[m]
i = bpy.data.images.new("o", 2048, 2048); i.pixels.foreach_set(b[::-1].ravel()); i.filepath_raw = W + "b-flick.png"; i.file_format = "PNG"; i.save()
