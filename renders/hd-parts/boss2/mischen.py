"""rumpf-vorlage.png: b4.png with the bare template wherever engines, bomb or eye box covered the body."""
import bpy, numpy as np
W = "C:/Projekte/machines/renders/hd-parts/boss2/"
def load(n):
    i = bpy.data.images.load(W + n); i.colorspace_settings.name = "Non-Color"
    if i.size[0] != 2048: i.scale(2048, 2048)
    a = np.empty(2048 * 2048 * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(2048, 2048, 4)[::-1].copy(); a[..., :3] = a[..., :3] * a[..., 3:] + 1 - a[..., 3:]; return a[..., :3]
def save(a, n):
    q = np.ones((*a.shape[:2], 4), np.float32); q[..., :3] = a; j = bpy.data.images.new("x", a.shape[1], a.shape[0]); j.colorspace_settings.name = "Non-Color"; j.pixels.foreach_set(q[::-1].ravel()); j.filepath_raw = W + n; j.file_format = "PNG"; j.save()
b, full, bare = load("b4.png"), load("bogen.png"), load("nackt.png"); m = (np.abs(full - bare).max(2) > .04)
for _ in range(9): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
np.save(W + "maske.npy", m); b[m] = bare[m]; save(b, "rumpf-vorlage.png"); print("RESULT masked", round(float(m.mean()), 3))
