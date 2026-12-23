"""Which weapon or machine textures have light the shader takes for the machine's energy (LackShader's amber mask): share of the lit texels, mean colour."""
import glob, os, sys, numpy as np, bpy
X = "C:/Projekte/machines/classic/meshy/textures/"
for f in sorted(glob.glob(X + "*/emission.png")):
    d = os.path.dirname(f)
    if not os.path.exists(d + "/lack.png"): continue
    im = bpy.data.images.load(f); im.colorspace_settings.name = "Non-Color"; a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4)[:, :3]; bpy.data.images.remove(im)
    l = np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); b = l.max(1); lit = b > .02
    if not lit.any(): print("RESULT", os.path.basename(d), "DARK"); continue
    m = (l[:, 1] <= l[:, 0] * .9) & (l[:, 2] <= l[:, 1] * .9) & lit; print("RESULT", os.path.basename(d), "lit", int(lit.sum()), "amber", round(float(m.sum() / lit.sum()), 2), "mean", a[lit].mean(0).round(2))
