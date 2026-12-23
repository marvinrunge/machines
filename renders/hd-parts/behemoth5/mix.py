"""Drawing B2 with the rear slanted view (top right cell) of drawing B put back: blender -b -P mix.py"""
import bpy, numpy as np
W = "C:/Projekte/machines/renders/hd-parts/behemoth5/"
def load(p):
    i = bpy.data.images.load(W + p); w, h = i.size; return np.array(i.pixels[:], np.float32).reshape(h, w, 4)[::-1]
a, b = load("b2.png"), load("b.png"); a[:1024, 1024:] = b[:1024, 1024:]
i = bpy.data.images.new("o", 2048, 2048); i.pixels.foreach_set(a[::-1].ravel()); i.filepath_raw = W + "b2-mix.png"; i.file_format = "PNG"; i.save()
