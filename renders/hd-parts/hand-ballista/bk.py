"""What the pieces of the two Ballistas share."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
import numpy as np


class Face:
    """a face with the corners a b c d (3D): f(u, v) = its point, f.F(u, v) = a frame there (first axis along u, second up v, unit); inside = a point inside the body"""
    def __init__(s, a, b, c, d, inside): s.c = [V(p) for p in (a, b, c, d)]; s.i = V(inside)
    def __call__(s, u, v): a, b, c, d = s.c; return a.lerp(b, u).lerp(d.lerp(c, u), v)
    def F(s, u=.5, v=.5, h=0.):
        o = s(u, v); x = (s(min(1, u + .05), v) - s(max(0, u - .05), v)).normalized(); y = s(u, min(1, v + .05)) - s(u, max(0, v - .05)); y = (y - x * y.dot(x)).normalized(); F = B.Frame(o, x, y, o - s.i); F.o = o + F.n * h; return F
    def poly(s, *p): return [s(u, v) for u, v in p]


def sq(x, hy, cz, hz, cy=0., n=24):
    """a square ring in the plane x = const, its points at the angles of a circle's (n = 8 m, corners hit)"""
    o = []
    for i in range(n):
        t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); m = max(abs(c), abs(s)); o.append(V((x, cy + hy * c / m, cz + hz * s / m)))
    return o


def rect4(x, y, z0, z1): return [V((x, -y, z0)), V((x, y, z0)), V((x, y, z1)), V((x, -y, z1))]


def eight(r, z): return [V((r * math.cos(t), r * math.sin(t), z)) for t in [math.pi / 8 + i * math.pi / 4 for i in range(8)]]


def housing(k, rings, cy, cz, r, deep, mat="black", n=24):
    """the box of a launcher through rings (x, half width, half height), with a tube at every cy: the game's mesh gets four flat sides, the fine one a true hole"""
    k.loft([rect4(x, y, cz - z, cz + z) for x, y, z in rings], mat, cap1=False, high=False)
    for c in cy:
        k.loft([sq(x, y / len(cy), cz, z, (c > 0) - (c < 0) and math.copysign(y / 2, c), n) for x, y, z in rings] + [ringx(r, rings[-1][0], c, cz, n), ringx(r, rings[-1][0] - deep, c, cz, n)], mat, low=False, wh=0); o = k.high[-1]; o.modifiers.clear(); o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))


def torus(k, rings, mat, skip=(), **kw):
    """a ring whose section closes on itself (no caps, so what lies inside stays open); skip: bands the low mesh leaves out"""
    n, m = len(rings[0]), len(rings); k.solid([p for r in rings for p in r], [(i * n + j, i * n + (j + 1) % n, (i + 1) % m * n + (j + 1) % n, (i + 1) % m * n + j) for i in range(m) for j in range(n)], mat, hide={i * n + j for i in skip for j in range(n)}, soft=lambda i, j: i % n == j % n or i // n == j // n, **kw)


def cutsq(x, cy, cz, h, cut, n=24):
    """a square ring with cut corners (cut: share of the half side), its points near the angles of a circle's; n = 24"""
    o = []
    for i in range(n):
        t = 2 * math.pi * i / n; c, s = math.cos(t), math.sin(t); m = max(abs(c), abs(s)); a, b = c / m, s / m
        if i % 6 in (2, 4): a, b = [math.copysign(1 if abs(v) > .99 else 1 - cut, v) for v in (a, b)]
        elif i % 6 == 3: a, b = [math.copysign(1 - cut / 2, v) for v in (a, b)]
        o.append(V((x, cy + h * a, cz + h * b)))
    return o


def mouth(k, x, hy, cy, cz, hz, h, r, end, n=24):
    """a hollow launch tube: a dark face plate (half side h, cut corners, bolts) on the end of the housing (plane x, half sides hy, hz), a thick steel rim (outer radius r) out to x = end, a smaller second step inside, deep and empty"""
    m = 16; R = lambda f, e: ringx(r * f, end + r * e, cy, cz, m); p = h * .055; k.loft([sq(x - .10, hy, cz, hz, cy, n), sq(x, hy, cz, hz, cy, n), cutsq(x, cy, cz, h * .98, .28)], "black", cap0=False, cap1=False, hide=range(n), high=False)
    torus(k, [cutsq(x - .01, cy, cz, h, .28), cutsq(x + p, cy, cz, h, .28), ringx(r * .95, x + p, cy, cz, n), ringx(r * .95, x - .01, cy, cz, n)], "gun", skip=(2, 3), wh=h * .014)
    k.bolts(B.Frame((x + p, cy, cz), (0, 1, 0), (0, 0, 1), (1, 0, 0)), [(s * h * .80, t * h * .80) for s in (1, -1) for t in (1, -1)], r=h * .055, h=h * .04)
    b = (x - end) / r; torus(k, [R(1, b), R(1, -.07), R(.93, 0), R(.80, 0), R(.75, -.05), R(.75, -.40), R(.90, -.40)], "steel", skip=(5, 6), wh=r * .018)
    torus(k, [R(.80, -.36), R(.64, -.36), R(.64, -1.85), R(.80, -1.85)], "gun", skip=(2, 3), wh=r * .015)
    k.loft([R(.70, -1.86), R(.70, -1.80)], "hole", cap0=False, hide=range(m), wh=0)


def run(name, piece, build, ext=.05, dist=.11, ao=.25, edge=.022):
    a = sys.argv[sys.argv.index("--") + 1:]; k = B.Kit(name, W + "hand-ballista/" + piece + "/bau/"); k.mid = V((0, 0, 0)); build(k); k.run(int(a[0]), ext=ext, dist=dist, ao=ao, edge=edge)
