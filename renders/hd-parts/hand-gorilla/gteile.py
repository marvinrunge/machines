"""What the Gorilla's pieces share: the trunk's flowing surface (the original's flat faces, melted into each other), curved plates laid on it, domed plates, six-sided limbs."""
import sys, math
sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
from turm_teile import face, ring
import bmesh, bpy, numpy as np


class Trunk:
    """a surface round the axis (x 0, z Z0) along y: at(y, th) = points, th 0 in front, 90 above, 180 behind (degrees)"""
    Z0 = 2.5
    def __init__(s, pts, sharp=3., grow=.14):
        b = bmesh.new(); [b.verts.new(p) for p in pts]; bmesh.ops.convex_hull(b, input=b.verts); bmesh.ops.dissolve_limit(b, angle_limit=math.radians(3), verts=b.verts, edges=b.edges); c = sum((v.co for v in b.verts), V()) / len(b.verts); L = []
        for f in b.faces:
            n = f.normal.copy(); d = n.dot(f.calc_center_median()); L.append((n, d) if d - n.dot(c) > 0 else (-n, -d))
        b.free(); s.N = np.array([tuple(n) for n, _ in L]); s.D = np.array([d for _, d in L]) + grow; s.k = sharp
    def f(s, p):
        """below 0 inside; a saddle for the launchers' feet behind the brow, a soft hollow each side of the nose"""
        q = s.k * (p @ s.N.T - s.D); m = q.max(-1); x, y, z = p[..., 0], np.abs(p[..., 1]), p[..., 2]
        r = (m + np.log(np.exp(q - m[..., None]).sum(-1))) / s.k; up = 1 / (1 + np.exp(-(z - 4.2) / .25))
        r = r + .30 * np.exp(-((y - 2.8) / .85) ** 2) * up
        return r + .25 * np.exp(-((y - (.75 + .33 * np.clip(z - 1.5, 0, 4))) / .42) ** 2) / (1 + np.exp(-(x - .9) / .25)) * np.exp(-((z - 3.1) / 1.35) ** 2)
    def at(s, y, th):
        y, th = np.broadcast_arrays(np.asarray(y, float), np.radians(np.asarray(th, float))); a, b = np.zeros(y.shape), np.full(y.shape, 9.)
        P = lambda r: np.stack([r * np.cos(th), y, s.Z0 + r * np.sin(th)], -1)
        for _ in range(34): m = (a + b) / 2; g = s.f(P(m)) < 0; a, b = np.where(g, m, a), np.where(g, b, m)
        return P(a)
    def nor(s, p):
        e = 2e-3; g = np.stack([s.f(p + e * np.eye(3)[i]) - s.f(p - e * np.eye(3)[i]) for i in range(3)], -1); return g / np.linalg.norm(g, axis=-1, keepdims=True)
    def th(s, y, z, back=False):
        """the angle where the surface in front (or behind) has the height z"""
        y, z = np.broadcast_arrays(np.asarray(y, float), np.asarray(z, float)); a, b = np.full(y.shape, -50.), np.full(y.shape, 88.); w = lambda t: 180 - t if back else t
        for _ in range(26): m = (a + b) / 2; g = s.at(y, w(m))[..., 2] < z; a, b = np.where(g, m, a), np.where(g, b, m)
        return w(a)
    def frame(s, y, th):
        """a along y, b up along the surface"""
        p = s.at(y, th); n = V(s.nor(p)); u = V((0, 1, 0)); u = (u - n * u.dot(n)).normalized(); v = n.cross(u); d = V(s.at(y, th + 2) - s.at(y, th - 2)) * (1 if th < 90 else -1); return B.Frame(p, u, v if v.dot(d) > 0 else -v, n)


def sheet(k, P, us, vs, h, mat, h0=-.10, lift=None, fine=None, low=True, high=True, wh=.03):
    """a curved plate: P(U, V) -> points, normals (arrays); us, vs: the coarse grid; fine: (us, vs) of the fine one; lift(U, V): added height in the fine one (grooves)"""
    def make(us, vs, up, **kw):
        U, W = np.meshgrid(us, vs); p, n = P(U, W); H = h + (up(U, W) if up else 0); H = np.broadcast_to(np.asarray(H, float), U.shape)[..., None]; m = len(us); r = len(vs); top, bot = (p + n * H).reshape(-1, 3), (p + n * h0).reshape(-1, 3); c = m * r; i = lambda a, b: a * m + b
        F = [(i(a, b), i(a, b + 1), i(a + 1, b + 1), i(a + 1, b)) for a in range(r - 1) for b in range(m - 1)]; t = len(F); F += [tuple(q + c for q in f[::-1]) for f in F]; o = [i(0, b) for b in range(m)] + [i(a, m - 1) for a in range(1, r)] + [i(r - 1, b) for b in range(m - 2, -1, -1)] + [i(a, 0) for a in range(r - 2, 0, -1)]
        F += [(o[q], o[q - 1], o[q - 1] + c, o[q] + c) for q in range(len(o))]; k.solid(np.r_[top, bot], F, mat, hide=range(t, 2 * t), **kw)
    if low: make(us, vs, None, high=False)
    if high: a, b = fine or (dense(us, 4), dense(vs, 4)); make(a, b, lift, low=False, wh=wh, soft=lambda i, j: True, fold=0)


def dense(a, n): a = np.asarray(a, float); return np.r_[np.concatenate([np.linspace(p, q, n, endpoint=False) for p, q in zip(a, a[1:])]), a[-1]]


def with_groove(a, at, w):
    """the fine columns and, round every place in at, the profile of a groove w wide"""
    a = [x for x in a if all(abs(x - g) > w * 1.6 for g in at)]; return np.array(sorted(a + [g + d * w for g in at for d in (-1.3, -1, -.45, 0, .45, 1, 1.3)]))


def groove(x, at, w, deep): return sum(-deep * np.clip((1 - np.abs(x - g) / w) / .55, 0, 1) for g in at)


def dome(k, q, bulge, h, mat, inset=.04, n=(4, 4), out=None, h0=-.08, **kw):
    """a plate on the four-cornered face q (a, b, c, d in turn), swelling by bulge in the middle; returns the frame of its top: a along a-b, b towards d"""
    a, b, c, d = (V(p) for p in q); m = (a + b + c + d) / 4; N = ((b - a) + (c - d)).cross((d - a) + (c - b)).normalized(); N = -N if N.dot(V(out) if out else m - k.mid) < 0 else N; u, v = ((b - a) + (c - d)).normalized(), ((d - a) + (c - b)).normalized()
    i, j = inset / max(.1, ((b - a).length + (c - d).length) / 2), inset / max(.1, ((d - a).length + (c - b).length) / 2); a_, b_, c_, d_ = (np.array(p) for p in (a, b, c, d)); N_ = np.array(N)
    def P(U, W):
        U, W = (i + (1 - 2 * i) * U)[..., None], (j + (1 - 2 * j) * W)[..., None]; x, y = 2 * U - 1, 2 * W - 1
        p = a_ * (1 - U) * (1 - W) + b_ * U * (1 - W) + c_ * U * W + d_ * (1 - U) * W + N_ * bulge * (1 - x * x) * (1 - y * y); return p, np.broadcast_to(N_, p.shape)
    sheet(k, P, np.linspace(0, 1, n[0] + 1), np.linspace(0, 1, n[1] + 1), h, mat, h0=h0, **kw); return B.Frame(m + N * bulge, u, v, N)


def oval(k, F, a, b, ra, rb, bars=3, h=.09, low=True, power=2.6, lean=0.):
    """the original's dark oval with glowing bars: a raised rim, a black field sunk in it, lit bars between dark ribs; lean widens it towards b"""
    n = 14
    def P(q, z, e=0.):
        o = []
        for i in range(n):
            t = 2 * math.pi * (i + .5) / n; c, s = math.cos(t), math.sin(t); r = (abs(c) ** power + abs(s) ** power) ** (-1 / power); y = s * r * (rb * q - e); o.append(F(a + c * r * (ra * q - e) * (1 + lean * y / rb), b + y, z))
        return o
    if low: k.loft([P(1, 0), P(1, h + .02), P(1, h + .02, .15), P(1, h * .3, .19)], "gun", cap0=False, high=False)
    n = 42; k.loft([P(1, -.05), P(1, h), P(1, h + .03, .05), P(1, h + .03, .14), P(1, h * .25, .20)], "gun", cap0=False, cap1=False, wh=.012, low=False, soft=lambda i, j: i // n == j // n); k.loft([P(1, -.04, .16), P(1, h * .3, .16)], "black", cap0=False, wh=.004, low=False, soft=lambda i, j: i // n == j // n)
    y0, y1 = -rb + .30, rb - .30; p = (y1 - y0) / bars; w = lambda y: ra * (1 - min(.98, abs(y) / rb) ** power) ** (1 / power) * (1 + lean * y / rb) - .27
    for i in range(bars):
        y = y0 + p * (i + .5); e = p * .30; x0, x1 = w(y - e), w(y + e); c = e * .75; k.plate(F, [(a - x0 + c * .5, b + y - e), (a + x0 - c * .5, b + y - e), (a + x0, b + y - e + c * .5), (a + x1, b + y + e - c * .5), (a + x1 - c * .5, b + y + e), (a - x1 + c * .5, b + y + e), (a - x1, b + y + e - c * .5), (a - x0, b + y - e + c * .5)], h * .85, "lamp", h0=0, low=False, wh=.02)
        if i: y = y0 + p * i; x0 = w(y) + .10; k.plate(F, [(a - x0, b + y - p * .09), (a + x0, b + y - p * .09), (a + x0, b + y + p * .09), (a - x0, b + y + p * .09)], h + .02, "gun", h0=0, low=False, wh=.012)


def six(z, x0, x1, x2, x3, y0, y1, y2):
    """a limb's section at height z: x0..x3 the corners from front to back; y0 inner, y1 where front and back stand, y2 outer side;  corners: 0 front, 1 outer front, 2 outer back, 3 back, 4 inner back, 5 inner front"""
    return [V(p) for p in ((x0, y1, z), (x1, y2, z), (x2, y2, z), (x3, y1, z), (x2, y0, z), (x1, y0, z))]


def vent(k, F, a0, a1, b0, b1, n, h=.12, w=.09, low=True):
    """slats sunk into a steel frame with cut corners"""
    k.rect(F, a0 - w, a1 + w, b0 - w, b1 + w, h, "gun", h0=-.03, cut=w * 1.2, wh=.018, low=low); k.rect(F, a0, a1, b0, b1, h + .004, "hole", h0=0, low=False, wh=.002); p = (b1 - b0) / n
    for i in range(n): b = b0 + p * (i + .14); k.loft([[F(a0, b, h * .3), F(a1, b, h * .3), F(a1, b + p * .62, h * .3), F(a0, b + p * .62, h * .3)], [F(a0, b, h + .045), F(a1, b, h + .045), F(a1, b + p * .45, h + .01), F(a0, b + p * .45, h + .01)]], "steel", low=False, wh=.010)


def main(name, folder, build, edge=.022, ao=.25, ext=.15, dist=.32):
    """as grunt_kit.main, with rays long enough for this machine's thick plates and what stands on them"""
    a = sys.argv[sys.argv.index("--") + 1:]; k = B.Kit(name, W + folder + "/bau/"); k.mid = V((0, 0, 0)); build(k); k.run(int(a[0]), ext=ext, dist=dist, ao=ao, edge=edge)
