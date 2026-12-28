"""What the Knights 4 and 5 share: planes read by their own coordinates, the diamond hip, windows let into a plate."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
from turm_teile import face, prism, fold
FAMILY = "hand-knights45/"


def main(name, folder, build, edge=.036, ao=.34, ext=.09, dist=.20):
    """as grunt_kit's, with a longer reach: these plates stand up to 14 cm over their body"""
    a = sys.argv[sys.argv.index("--") + 1:]; k = B.Kit(name, W + folder + "/bau/"); k.mid = V((0, 0, 0)); build(k); k.run(int(a[0]), ext=ext, dist=dist, ao=ao, edge=edge)


def plane(p, q, r, out):
    """a frame on the plane through three points in which (a, b) are simply (y, z)"""
    p, q, r = map(V, (p, q, r)); n = (q - p).cross(r - p); f = lambda y, z: V((p.x - (n.y * (y - p.y) + n.z * (z - p.z)) / n.x, y, z)); o = f(0, 0); return B.Frame(o, f(1, 0) - o, f(0, 1) - o, out)


def shrink(P, f, g=None):
    c = [sum(t) / len(P) for t in zip(*P)]; return [(c[0] + (a - c[0]) * f, c[1] + (b - c[1]) * (g or f)) for a, b in P]


def dia(w, c, z, wy=None):
    """a diamond with cut corners, corners on the axes; sides: 0 front, 1 front right, 2 right, 3 back right, 4 back, 5, 6 left, 7"""
    y = wy or w; return [V(p) for p in ((w, -c, z), (w, c, z), (c, y, z), (-c, y, z), (-w, c, z), (-w, -c, z), (-c, -y, z), (c, -y, z))]


def hip(k, top, bottom, zs, r):
    """an upturned pyramid, closed above under a steel turning ring; one red plate folded round the front edge and one round the back, a yellow collar, a dark foot"""
    k.loft([bottom, top], "black", wl=.02, wh=.035); k.mid = V((0, 0, 0)); z = top[0].z
    k.tube((0, 0, z - .04), (0, 0, z + zs), r, "steel", n=16, wh=.018, cap0=False); k.tube((0, 0, z - .04), (0, 0, z + zs * .5), r + .07, "gun", n=16, wh=.014, cap0=False)
    wrap(k, at(bottom, top, .84), at(bottom, top, .965), range(8), .05, "yellow", inset=0, wh=.016)
    for s in ((7, 0, 1), (3, 4, 5)):
        b, t_ = at(bottom, top, .20), at(bottom, top, .79); wrap(k, b, t_, s, .06, "red", inset=.03, wh=.024); F, w0, w1, h = face(b, t_, s[1]); T.lamp(k, F, -.045, .045, -h * .1, h * .52, h=.10, w=.035)
        for i in (s[0], s[2]): F, w0, w1, h = face(b, t_, i); k.bolts(F, [(t * (w1 - .13), h - .12) for t in (1, -1)] + [(0, -h + .14)], r=.026, h=.08)
    wrap(k, at(bottom, top, .02), at(bottom, top, .15), range(8), .045, "gun", inset=0, wh=.014)


def window(k, F, P, bars, axis, mat="yellow", h=.085):
    """a dark frame with a hole and bars that shine in it; axis 0: the bars run along a, 1: along b"""
    k.plate(F, P, h, "gun", h0=.02, taper=.012, wh=.014); Q = shrink(P, .80, .84); k.plate(F, Q, h + .006, "hole", h0=.03, low=False, wh=.004); a, b, c, d = [V((*q, 0)) for q in Q]
    for i in range(bars):
        u, v = (i + .22) / bars, (i + .78) / bars
        q = [a.lerp(b, u), a.lerp(b, v), d.lerp(c, v), d.lerp(c, u)] if axis else [a.lerp(d, u), b.lerp(c, u), b.lerp(c, v), a.lerp(d, v)]
        k.plate(F, [(t.x, t.y) for t in q], h + .022, mat, h0=.04, low=False, wh=.010)
