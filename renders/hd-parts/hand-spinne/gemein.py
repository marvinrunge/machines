"""What the spider's pieces share: the kit, a turned space to model a leg in, ribbed hoses, windows with slats."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
from mathutils import Matrix


def turned(k):
    """k.T: every solid made from now on is turned by this matrix into the node's space"""
    old = k.solid; k.T = Matrix.Identity(3); k.solid = lambda pts, *a, **kw: old([k.T @ V(p) for p in pts], *a, **kw)


def along(d):
    """x along d (in the xz plane), y stays, z outwards"""
    d = V(d).normalized(); return Matrix(((d.x, 0, -d.z), (0, 1, 0), (d.z, 0, d.x)))


def fresh(k, v=.80):
    """the next solid gets a piece number that lack.py paints light: a clean plate"""
    while (k.n + 1) * 37 % 101 / 101 < v: k.n += 1


def zon(p, q, r, x, y):
    """the point of the plane through p, q, r above (x, y)"""
    n = (q - p).cross(r - p); return V((x, y, p.z - (n.x * (x - p.x) + n.y * (y - p.y)) / n.z))


def hose(k, path, r, mat="rubber", seg=5, n=6, ribs=22):
    """a ribbed hose along a bent line of three points; ribs in the fine mesh only"""
    a, c, b = (V(p) for p in path); P = lambda t: a * (1 - t) ** 2 + c * 2 * t * (1 - t) + b * t * t; D = lambda t: ((c - a) * (1 - t) + (b - c) * t).normalized(); s = (b - a).cross(c - a).normalized()
    ring = lambda t, q, m: [P(t) + (s * math.cos(2 * math.pi * i / m) + D(t).cross(s) * math.sin(2 * math.pi * i / m)) * q for i in range(m)]
    k.loft([ring(i / seg, r * 1.04, n) for i in range(seg + 1)], mat, cap0=False, cap1=False, high=False)
    R = []
    for i in range(ribs): R += [((i + .08) / ribs, .80), ((i + .22) / ribs, 1.), ((i + .68) / ribs, 1.), ((i + .84) / ribs, .80)]
    k.loft([ring(t, r * q, 14) for t, q in R], mat, low=False, wh=0)


def rev(k, F, prof, mat, n=16, **kw):
    """rings (h, r) round the normal of a frame"""
    k.loft([[F(math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r, h) for i in range(n)] for h, r in prof], mat, **kw)


def axis(o, d, up=(1, 0, 0)):
    d = V(d).normalized(); u = (V(up) - d * V(up).dot(d)).normalized(); return B.Frame(o, u, d.cross(u), d)


def window(k, F, a0, a1, b0, b1, n, h=.055, w=.028, top=None, frame="gun", mat="steel"):
    """slats deep in a frame; top: width factor of the upper edge"""
    t = top or 1; W = lambda a, b: a * (1 + (t - 1) * (b - b0) / (b1 - b0)); q = lambda x0, x1, y0, y1: [(W(x0, y0), y0), (W(x1, y0), y0), (W(x1, y1), y1), (W(x0, y1), y1)]
    k.plate(F, q(a0, a1, b0, b1), .034, "hole", low=False, wh=.002)
    for x0, x1, y0, y1 in ((a0 - w, a1 + w, b0 - w, b0), (a0 - w, a1 + w, b1, b1 + w), (a0 - w, a0, b0, b1), (a1, a1 + w, b0, b1)): k.plate(F, q(x0, x1, y0, y1), h, frame, h0=.0, low=False, wh=.006)
    p = (b1 - b0) / n
    for i in range(n): L = [F(x, y, z) for (x, y), z in zip(q(a0, a1, b0 + p * (i + .16), b0 + p * (i + .80)), (.050, .050, .036, .036))]; k.loft([[v - F.n * .012 for v in L], L], mat, low=False, wh=.003)


def on(a, b, c, d, out):
    """a frame on the face a b c d (a b below, d c above): origin its middle, b upwards; half height"""
    a, b, c, d = (V(p) for p in (a, b, c, d)); o = (a + b + c + d) / 4; v = (c + d) / 2 - (a + b) / 2; h = v.length / 2; v.normalize(); u = (b - a); u = (u - v * u.dot(v)).normalized(); return B.Frame(o, u, v, out), h
