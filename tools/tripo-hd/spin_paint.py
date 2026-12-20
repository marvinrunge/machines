"""The spinners of a machine in classic/built (the blades or antennas the game turns to face the camera, drawn with an
old texture such as models/texture4/mach_b.bmp) painted with a strip of a new colour map instead, so they match a
retextured part beside them (2026-12-08, Reaper 3: the two blades on its new eye box still bore the old blurred
red, and stayed red in every race while the box took the race's colour).
    blender -b --factory-startup --python-exit-code 1 -P spin_paint.py -- <classic> <id> <albedo, relative to classic>
        <u0> <v0> <u1> <v1> [name blade]
The strip (u0, v0)-(u1, v1) of the map (0..1, v down the picture) is cut out as <name>.bmp beside the map, and as
<name>-<race>.bmp from each albedo-<race>.jpg there (race-recolour.ps1 paints those): the game loads a spinner's
texture as a BMP only. Each spinner's triangle is laid onto the strip by its own corners, along its axis down the
strip, across it to the side, at one scale for all, so every blade shows the strip at its own size. The rig's nodes
carry the spinners the game draws on a moving part, the model a copy; both are painted. Their diffuse becomes white,
so the map's colour shows as it is. Only the red export is changed; race_built.py then gives the other races
<name>-<race>.bmp. A built export started anew (deleted, then fit_piece.py) has the old spinners again: run this after
it once more."""
import json, os, sys
import bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
classic, model_id, albedo = os.path.abspath(a[0]), a[1], a[2]
u0, v0, u1, v1 = (float(x) for x in a[3:7])
name = a[7] if len(a) > 7 else "blade"
folder = os.path.dirname(albedo)


def cut(source, target):
    image = bpy.data.images.load(os.path.join(classic, source))
    w, h = image.size
    px = np.array(image.pixels[:], dtype=np.float32).reshape(h, w, 4)  # rows bottom-up
    x0, x1 = int(u0 * w), int(u1 * w)
    y0, y1 = h - int(v1 * h), h - int(v0 * h)
    strip = px[y0:y1, x0:x1].copy()
    strip[..., 3] = 1.0
    out = bpy.data.images.new(name, x1 - x0, y1 - y0, alpha=False)
    out.pixels = strip.ravel()
    out.filepath_raw = os.path.join(classic, target)
    out.file_format = "BMP"
    out.save()
    print("cut", target, x1 - x0, "x", y1 - y0)


base = os.path.splitext(albedo)[0]
texture = f"{folder}/{name}.bmp"
cut(albedo, texture)
for race in ("blue", "green", "yellow"):
    if os.path.exists(os.path.join(classic, f"{base}-{race}.jpg")):
        cut(f"{base}-{race}.jpg", f"{folder}/{name}-{race}.bmp")

path = os.path.join(classic, "built", "models", "red", model_id + ".json")
model = json.load(open(path))
spinners = [s for owner in [model, *model["rig"]["nodes"]] for s in owner.get("spinners", [])]
# One scale for all: the longest blade fills the strip's height (with a margin), its width follows the strip's shape.
reach = max(abs(c) for s in spinners for c in s["corners"][0::2]) or 1.0
along = 0.45 / reach                                   # strip heights per metre
across = along * (v1 - v0) / (u1 - u0)                # strip widths per metre, so the picture is not stretched
for spinner in spinners:
    c = spinner["corners"]
    spinner["uvs"] = [round(x, 6) for i in range(0, len(c), 2) for x in (0.5 + c[i + 1] * across, 0.5 - c[i] * along)]
    spinner["texture"] = texture
    spinner["diffuse"] = [1, 1, 1, spinner["diffuse"][3]]
    print("spinner at", spinner["base"], "->", spinner["uvs"])
json.dump(model, open(path, "w"), separators=(",", ":"))
print("written", path)
