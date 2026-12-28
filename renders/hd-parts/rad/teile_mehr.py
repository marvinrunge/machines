"""More shared details for the hand-modelled machines (Kit k)."""
import math
from mathutils import Vector


def blade(k, pts, th=.03, mat="red", inlay=None):
    """a thin solid blade with this outline; inlay: material of a strip let into both faces"""
    P = [Vector(p) for p in pts]; c = sum(P, Vector()) / len(P); n = Vector()
    for i, p in enumerate(P): n += (p - c).cross(P[(i + 1) % len(P)] - c)
    n.normalize(); k.loft([[p - n * th / 2 for p in P], [p + n * th / 2 for p in P]], mat, wh=th * .3)
    if inlay:
        q = [c.lerp(p, .62) for p in P]; k.loft([[p - n * th * .68 for p in q], [p + n * th * .68 for p in q]], inlay, wh=th * .15, low=False)


def six(ax, ay, c=0., cy=0.):
    """rings with six corners: flat ends along x (half width c of the flat), points at +-y"""
    return lambda f, z: [(ax * f, cy - c * f, z), (ax * f, cy + c * f, z), (0, cy + ay * f, z), (-ax * f, cy + c * f, z), (-ax * f, cy - c * f, z), (0, cy - ay * f, z)]


def curve(path, n=8):
    """closed outline of bent edges: path = [(corner), (control), (corner), (control)...]"""
    o = []
    for i in range(0, len(path), 2):
        a, c, b = path[i], path[i + 1], path[(i + 2) % len(path)]
        for k in range(n): t = k / n; o.append(tuple(a[j] * (1 - t) ** 2 + 2 * c[j] * t * (1 - t) + b[j] * t * t for j in (0, 1)))
    return o
