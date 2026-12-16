"""Takes the gloss off a fitted piece's paint: Tripo's roughness maps make the red shine like wet plastic, the remake's
paint is matt (user 2026-12-17 on the Grunt 3; style/rules.txt: matt, worn paint). Coloured paint gets at least <paint>
roughness, everything else (gunmetal, bare steel) at least <metal>; what is rougher already stays.
    blender -b --factory-startup --python-exit-code 1 -P matt_paint.py -- <texture folder> ... [--paint 0.8] [--metal 0.5]
Reads albedo and orm in each folder and rewrites orm in place; running it twice changes nothing more. fit_piece.py
writes the maps anew, so run it again after that."""
import glob, os, sys
import bpy
import numpy as np

args = sys.argv[sys.argv.index("--") + 1:]
value = lambda flag, default: float(args[args.index(flag) + 1]) if flag in args else default
paint, metal = value("--paint", 0.8), value("--metal", 0.5)
folders = [a for i, a in enumerate(args) if not a.startswith("--") and (i == 0 or args[i - 1] not in ("--paint", "--metal"))]
for folder in folders:
    find = lambda key: next(p for p in glob.glob(os.path.join(os.path.abspath(folder), key + ".*")) if p.endswith((".png", ".jpg")))
    colour = bpy.data.images.load(find("albedo"))
    orm = bpy.data.images.load(find("orm"))
    orm.colorspace_settings.name = "Non-Color"
    if colour.size[:] != orm.size[:]:
        colour.scale(*orm.size)
    w, h = orm.size
    c = np.array(colour.pixels[:], np.float32).reshape(h, w, 4)[..., :3]
    px = np.array(orm.pixels[:], np.float32).reshape(h, w, 4)
    high = c.max(-1)
    share = np.clip(((high - c.min(-1)) / np.maximum(high, 1e-3) - 0.35) / 0.2, 0, 1) * np.clip((high - 0.12) / 0.1, 0, 1)
    for _ in range(2):
        share = (share + np.roll(share, 1, 0) + np.roll(share, -1, 0) + np.roll(share, 1, 1) + np.roll(share, -1, 1)) / 5
    old = px[..., 1].copy()
    px[..., 1] = np.maximum(old, metal + (paint - metal) * share)
    orm.pixels[:] = px.ravel()
    path = orm.filepath_raw = find("orm")
    orm.file_format = "PNG" if path.endswith(".png") else "JPEG"
    orm.save(quality=94) if path.endswith(".jpg") else orm.save()
    print(f"{os.path.basename(folder)}: {100 * (share > 0.5).mean():.0f} % paint, roughness {old.mean():.2f} -> {px[..., 1].mean():.2f}")
