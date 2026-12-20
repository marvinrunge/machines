"""Cuts one cell out of a 2x2 sheet: 1 top left, 2 top right, 3 bottom left, 4 bottom right. part_sheets.py hands a
part's redraw one view of the finished hull this way, not the hull's whole sheet, which Gemini took for the layout to
draw (a leg's fourth view came out as the hull).
    blender -b --factory-startup -P cell_png.py -- <sheet.png> <out.png> <cell>"""
import os, sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
source, out, cell = os.path.abspath(args[0]), os.path.abspath(args[1]), int(args[2])
image = bpy.data.images.load(source)
w, h = image.size
px = np.array(image.pixels[:], np.float32).reshape(h, w, 4)
row, col = divmod(cell - 1, 2)
cut = px[(1 - row) * (h // 2):(2 - row) * (h // 2), col * (w // 2):(col + 1) * (w // 2)]  # pixels start bottom left
result = bpy.data.images.new("cell", w // 2, h // 2)
result.pixels[:] = cut.reshape(-1)
result.filepath_raw = out; result.file_format = "PNG"; result.save()
print("written", out)
