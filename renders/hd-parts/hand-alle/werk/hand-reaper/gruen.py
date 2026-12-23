"""the plasma rifle's lamps green in place of lack.py's orange (emission, fixed colours); after every 'lack'"""
import bpy, sys, numpy as np
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-alle/werk/rad"); from zutaten import png
T = "C:/Projekte/machines/renders/hd-parts/hand-alle/stufe/plasma-rifle-hand/"


def get(f): j = bpy.data.images.load(T + f); j.colorspace_settings.name = "Non-Color"; s = j.size[0]; a = np.empty(s * s * 4, np.float32); j.pixels.foreach_get(a); return a.reshape(s, s, 4)[..., :3].copy()


e = get("emission.png"); e = e.max(-1, keepdims=True) * np.array([.22, 1., .16], np.float32); z = np.load("C:/Projekte/machines/renders/hd-parts/hand-reaper/plasma/bau/karten.npz")["id"]; free = z < 0
for _ in range(10):      # the light runs on over the seams, into empty texels only
    m = np.max([np.roll(e, d, x) for x in (0, 1) for d in (-1, 1)], 0); w = free & (e.max(-1) < .02); e[w] = m[w]
png(T + "emission.png", e)
T2 = T.replace("plasma-rifle-hand", "aggressor-3-assassin-hand"); j = bpy.data.images.load(T2 + "emission.png"); j.colorspace_settings.name = "Non-Color"; s = j.size[0]; a = np.empty(s * s * 4, np.float32); j.pixels.foreach_get(a); a = a.reshape(s, s, 4)[..., :3].copy()
P = np.load("C:/Projekte/machines/renders/hd-parts/hand-reaper/rumpf/bau/karten.npz")["p"]; far = ~((P[..., 0] < -.7) & (np.abs(P[..., 1]) < .16) & (P[..., 2] > .85) & (P[..., 2] < 1.15)); print("RESULT stray light taken out", int((far & (a.max(-1) > .1)).sum())); a[far] = 0; png(T2 + "emission.png", a)      # single texels at seams glowed
f = get("fest.png"); q = (f[..., 0] > .28) & (f[..., 1] < .55 * f[..., 0]) & (f[..., 2] < .3 * f[..., 0]); f[q] = (.05, .36, .05); png(T + "fest.png", f); print("RESULT lamps green", round(float(q.mean()), 3))
