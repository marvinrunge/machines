"""Pictures made smaller as JPEGs, for the review page (review.py): each <in> scaled to fit <px> and written to <out>.
    blender -b --factory-startup -P to_jpeg.py -- <px> <in> <out> [<in> <out> ...]"""
import os, sys
import bpy

args = sys.argv[sys.argv.index("--") + 1:]
px = int(args[0])
scene = bpy.context.scene
scene.view_settings.view_transform = "Standard"  # the pictures as they are, no film look laid over them
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 88
for source, out in zip(args[1::2], args[2::2]):
    image = bpy.data.images.load(os.path.abspath(source))
    w, h = image.size
    scale = min(1.0, px / max(w, h))
    image.scale(max(1, round(w * scale)), max(1, round(h * scale)))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    image.save_render(os.path.abspath(out), scene=scene)
    print("written", out)
