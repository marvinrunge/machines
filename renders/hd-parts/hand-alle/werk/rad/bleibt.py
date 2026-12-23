"""Which pixels keep the red race's colour in every race: the kit's warning stripes and lamps -> tools/tripo-hd/style/keep/<texture>.png (white), read by tools/race-recolour.ps1. Run with Blender."""
import bpy, numpy as np, re, glob, os
H = "C:/Projekte/machines/renders/hd-parts/"; K = "C:/Projekte/machines/tools/tripo-hd/style/keep/"; os.makedirs(K, exist_ok=True)
names = {"spy3": "spy-locator-3-hull", "spy5": "spy-locator-5-hull"}
for f in sorted(glob.glob(H + "*/bau/karten.npz")):
    d = f.replace("\\", "/").split("/")[-3]; n = names.get(d) or re.search(r'NAME = "([^"]+)"', open(H + d + "/bau/modell.py", encoding="utf-8").read()).group(1)
    I = np.load(f)["id"]; s = I.shape[0]; m = np.isin(I, [5, 6]).astype(np.float32); print("RESULT", d, n, round(float(m.mean()), 4), os.path.isfile(f"C:/Projekte/machines/renders/hd-parts/hand-alle/stufe/{n}/albedo.jpg"))
    if not m.any(): continue
    j = bpy.data.images.new(n, s, s); j.colorspace_settings.name = "Non-Color"; o = np.ones((s, s, 4), np.float32); o[..., :3] = m[..., None]; j.pixels.foreach_set(o.ravel()); bpy.context.scene.render.image_settings.color_mode = "BW"; j.filepath_raw = K + n + ".png"; j.file_format = "PNG"; j.save()
