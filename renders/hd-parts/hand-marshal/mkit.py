"""What the Marshal's pieces share. Everything is modelled in the Commander 5's metres and stands a quarter bigger in the machine (setzen.py), as tools/wired-models makes it."""
import sys; H = "C:/Projekte/machines/renders/hd-parts/"; sys.path[:0] = [H + "hand-sarge", H + "hand-commander"]
from kitc import *
from skit import hose, curve3
TOP = (-.10, 2.55, 1.53)      # the roof mount's collar on each hood: middle and upper edge; the machine's left one carries the weapon (setzen.py)
FAMILY = "hand-marshal/"; m = lambda p, s: V((p[0], s * p[1], p[2])); bk = lambda p: V((-p[0], p[1], p[2]))


def crown(k, a, b, wide, out, w, t, mat, foot=.55, tip=.14, f0=.07, f1=.86):
    """one of the crown's thick flat blades from a to b: a ridge down its outer face, drawn in at the foot, pointed above"""
    a, b = V(a), V(b); d = (b - a).normalized(); u = V(wide); u = (u - d * u.dot(d)).normalized(); v = d.cross(u); v = v if v.dot(V(out)) > 0 else -v
    k.loft([[a.lerp(b, f) + u * (x * w / 2 * q) + v * (y * t / 2 * (.6 + .4 * q)) for x, y in ((-1, -.6), (1, -.6), (1, .25), (0, 1), (-1, .25))] for f, q in ((0, foot), (f0, 1), (f1, 1), (1, tip))], mat, wh=.018, fold=0)


def up(F, h): return B.Frame(F.o + F.n * h, F.u, F.v, F.n)      # the same frame on top of a plate, so that a vent's dark floor lies above the paint
