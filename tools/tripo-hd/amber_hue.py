"""Moves a map's orange paint to the house amber (hue 43), so that race-recolour.ps1 takes it whole for the red race's
second colour: it turns hues from 35 degrees up and fades out to 28, and the Reaper 2's antenna, painted at about 35,
came out half blue, half brown on the yellow race (2026-12-17). Red paint and steel stay. Running it twice changes nothing.
    blender -b --factory-startup --python-exit-code 1 -P amber_hue.py -- <albedo.jpg> ..."""
import os, sys
import bpy
import numpy as np

LOW, FULL, AMBER = 16.0, 22.0, 43.0
for path in sys.argv[sys.argv.index("--") + 1:]:
    image = bpy.data.images.load(os.path.abspath(path))
    w, h = image.size
    px = np.array(image.pixels[:], np.float32)
    c = px.reshape(-1, 4)
    r, g, b = c[:, 0], c[:, 1], c[:, 2]
    high, low = c[:, :3].max(1), c[:, :3].min(1)
    chroma = np.maximum(high - low, 1e-6)
    hue = np.where(r >= high, 60 * (g - b) / chroma, 180)  # red is the strongest from 0 to 60
    share = np.clip((hue - LOW) / (FULL - LOW), 0, 1) * (hue < AMBER) * np.clip((chroma / np.maximum(high, 1e-3) - 0.3) / 0.15, 0, 1)
    new = hue + (AMBER - hue) * share
    c[:, 1] = np.where(share > 0, low + chroma * new / 60, g)
    print(f"{path}: {100 * (share > 0.5).mean():.0f} % moved, from a mean hue of {hue[share > 0.5].mean():.1f}")
    out = bpy.data.images.new("out", w, h)
    out.pixels[:] = px
    out.filepath_raw = os.path.abspath(path)
    out.file_format = "PNG" if path.lower().endswith(".png") else "JPEG"
    out.save(quality=95)
