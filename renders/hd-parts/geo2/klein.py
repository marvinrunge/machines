"""Scale a square picture: blender -b -P klein.py -- <in> <out> <size>"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]; i = bpy.data.images.load(a[0]); i.scale(int(a[2]), int(a[2])); i.filepath_raw = a[1]; i.file_format = "PNG"; i.save()
