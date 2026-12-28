"""Template sheets (2048 square, four views). Hull: emblem and markings painted out, green to yellow-orange or black. Launcher: the rest as rendered."""
import bpy, numpy as np, colorsys
W = "C:/Projekte/machines/renders/hd-parts/ballista3/"
def load(n):
    i = bpy.data.images.load(W + n + ".png"); i.scale(1024, 1024); a = np.empty(1024 * 1024 * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(1024, 1024, 4)[::-1].copy()
def save(a, n):
    h, w = a.shape[:2]; i = bpy.data.images.new("x", w, h); i.pixels.foreach_set(np.ascontiguousarray(a[::-1]).astype(np.float32).ravel()); i.filepath_raw = W + n + ".png"; i.file_format = "PNG"; i.save()
def white(a):
    r = a[..., :3]; k = (r.min(2) > .9)[..., None]; a[..., :3] = np.where(k, 1, r); a[..., 3] = 1; return a
def zoom(a, f):
    """the content centred and enlarged by f (nearest is enough at this size, sampled bilinear)"""
    m = a[..., :3].min(2) < .85; y, x = np.where(m); cy, cx = (y.min() + y.max()) / 2, (x.min() + x.max()) / 2
    g = (np.arange(1024) - 512) / f; Y, X = np.clip(g + cy, 0, 1022.9), np.clip(g + cx, 0, 1022.9); y0, x0 = Y.astype(int), X.astype(int); fy, fx = (Y - y0)[:, None, None], (X - x0)[None, :, None]
    s = lambda yy, xx: a[yy][:, xx]
    out = (s(y0, x0) * (1 - fx) + s(y0, x0 + 1) * fx) * (1 - fy) + (s(y0 + 1, x0) * (1 - fx) + s(y0 + 1, x0 + 1) * fx) * fy
    b = (g + cy < 0) | (g + cy > 1023); out[b] = 1; b = (g + cx < 0) | (g + cx > 1023); out[:, b] = 1; return out
def size(a):
    m = a[..., :3].min(2) < .85; y, x = np.where(m); return max(np.ptp(y), np.ptp(x))
def degreen(a, view):
    r = a[..., :3]; g = r[..., 1] - np.maximum(r[..., 0], r[..., 2]); m = g > .02; v = r.max(2)
    hi = m & (v > .42); lo = m & ~hi
    r[hi] = np.stack([v[hi] * 1.25, v[hi] * .83, v[hi] * .1], 1).clip(0, 1); r[lo] = (r[lo].mean(1) * .5)[:, None] + .03
    return a
def disc(a, cx, cy, rx, ry):
    """paints a round badge over with the paint left and right of it"""
    cx, cy, rx, ry = int(cx), int(cy), int(rx), int(ry)
    Y, X = np.mgrid[:1024, :1024]; m = ((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2 <= 1
    for y in np.unique(np.where(m)[0]):
        x = np.where(m[y])[0]; p, q = a[y, x[0] - 4:x[0], :3].mean(0), a[y, x[-1] + 1:x[-1] + 5, :3].mean(0); t = np.linspace(0, 1, len(x))[:, None]; a[y, x, :3] = p * (1 - t) + q * t
    return a
def sheet(cells): return np.vstack([np.hstack(cells[:2]), np.hstack(cells[2:])])
V = ("35_25", "215_20", "0_0", "90_0")
import os
if os.environ.get("ONLY", "hull") in ("hull", "all"):
    c = [degreen(white(load("s-hull-" + v)), v) for v in V]; save(sheet(c), "roh-hull")
    import sys; sys.path.insert(0, W); from badge import badges
    for x in c:
        for b in badges(x): print("badge", [int(v) for v in b]); disc(x, *b)
    save(sheet(c), "vorlage-hull")
for k, n, f in (() if os.environ.get("ONLY") == "hull" else (("wheel", "n-wheel-VORTEX-", .8), ("vortex", "s-gun-", 1.1), ("launcher", "n-gun-MULTI_LAUNCHER1-", .95))):
    c = [white(load(n + v)) for v in V]; print(k, [int(size(x)) for x in c]); save(sheet([zoom(x, f) for x in c]), "vorlage-" + k)
