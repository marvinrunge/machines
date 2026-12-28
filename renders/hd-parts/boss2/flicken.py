"""b2.png with the abdomen of the template sheet (bogen.png) back in the two right-hand views: b2-flick.png"""
import bpy, numpy as np
W = "C:/Projekte/machines/renders/hd-parts/boss2/"
def load(n):
    i = bpy.data.images.load(W + n); i.colorspace_settings.name = "Non-Color"
    if i.size[0] != 2048: i.scale(2048, 2048)
    a = np.empty(2048 * 2048 * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(2048, 2048, 4)[::-1].copy()
a, o = load("b2.png"), load("bogen.png"); y, x = np.mgrid[:2048, :2048] * 1932 / 2048
below = lambda x0, y0, x1, y1: y > y0 + (x - x0) * (y1 - y0) / (x1 - x0)
m = (x > 1306) & (y < 960) & below(1308, 505, 1700, 392) | (x < 1357) & (x > 970) & (y > 1200) & below(1165, 1316, 1370, 1424)
o[..., :3] = o[..., :3] * o[..., 3:] + 1 - o[..., 3:]; a[m] = o[m]; a[..., 3] = 1
j = bpy.data.images.new("x", 2048, 2048); j.colorspace_settings.name = "Non-Color"; j.pixels.foreach_set(a[::-1].ravel()); j.filepath_raw = W + "b2-flick.png"; j.file_format = "PNG"; j.save()
