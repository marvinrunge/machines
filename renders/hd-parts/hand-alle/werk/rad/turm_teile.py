"""What the hand-built emplacements share: octagon rings, folded plates over them, the finish (the Commander 5's, approved 2026-12-22)."""
import math, sys
from mathutils import Vector
import baukasten as B, teile as T, teile_mehr as M
from c5_farbe import FINISH
W = "C:/Projekte/machines/renders/hd-parts/"


def ring(w, z, cx=0., cy=0., corner=False):
    """eight corners; w: half width over the flats, or with corner the distance of the corners, which then lie on the axes"""
    r, a0 = (w, 0) if corner else (w / math.cos(math.pi / 8), math.pi / 8)
    return [Vector((cx + r * math.cos(a0 + i * math.pi / 4), cy + r * math.sin(a0 + i * math.pi / 4), z)) for i in range(8)]


def cross(rx, rz, y, cx=0., cz=0., n=8):
    """a ring round the y axis"""
    t = math.pi / n; return [Vector((cx + rx / math.cos(t) * math.cos(t + 2 * math.pi * i / n), y, cz + rz / math.cos(t) * math.sin(t + 2 * math.pi * i / n))) for i in range(n)]


def at(r0, r1, f): return [a.lerp(b, f) for a, b in zip(r0, r1)]


def wrap(k, r0, r1, sides, h, mat, inset=.02, **kw):
    """one plate folded over neighbouring sides of the body between two rings (side i lies between the corners i and i + 1)"""
    n = len(r0); mid = k.mid; k.mid = sum(r0 + r1, Vector()) / (2 * n); k.skin([[r0[i % n], r0[(i + 1) % n], r1[(i + 1) % n], r1[i % n]] for i in sides], h, mat, inset=inset, **kw); k.mid = mid


def face(r0, r1, i):
    """the frame of a side: a runs along it, b up, in metres from its middle; and its half widths below and above, its half height"""
    n = len(r0); a, b, c, d = r0[i % n], r0[(i + 1) % n], r1[(i + 1) % n], r1[i % n]; o = (a + b + c + d) / 4; u = (b - a).normalized(); v = ((c + d) / 2 - (a + b) / 2); L = v.length; v.normalize()
    return B.Frame(o, u, v, o - sum(r0 + r1, Vector()) / (2 * n)), (b - a).length / 2, (c - d).length / 2, L / 2


def prism(k, prof, y0, y1, mat, **kw):
    """the outline (x, z) drawn along y"""
    k.loft([[(x, y, z) for x, z in prof] for y in (y0, y1)], mat, **kw)


def fold(k, prof, seg, y0, y1, h, mat, inset=.015, **kw):
    """a plate folded over the outline's segments (i to i + 1) between y0 and y1"""
    n = len(prof); p = lambda i, y: Vector((prof[i % n][0], y, prof[i % n][1])); mid = k.mid; k.mid = sum((p(i, (y0 + y1) / 2) for i in range(n)), Vector()) / n
    k.skin([[p(i, y0), p(i + 1, y0), p(i + 1, y1), p(i, y1)] for i in seg], h, mat, inset=inset, **kw); k.mid = mid


def turnx(prof, x0, x1): return [[Vector((x, y, z)) for y, z in prof] for x in (x0, x1)]


def finish(name, out, **look):
    f = dict(FINISH); f["look"] = {**f["look"], "extra": ((.10, .13, .24), .40, .2), **look}; B.paint(name, out, **f)


def main(name, folder, build, ext=.07, dist=.15, ao=.30, edge=.034, look={}, show=(), views=((35, 25), (215, 25))):
    out = W + folder + "/bau/"; a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["1024"]
    if a[0] != "paint": k = B.Kit(name, out); k.mid = Vector((0, 0, 0)); build(k); k.run(int(a[0]), ext=ext, dist=dist, ao=ao, edge=edge)
    finish(name, out, **look); B.preview(name, out, [(g, p) for g, p in show], out + "sicht.png", list(views), size=800)
