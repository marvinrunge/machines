"""What the hulls of the Behemoth 4 and 5 share: the body with the open cave in its face, the folded plates, the rails the arms ride on."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-bau")
from bau_kit import *


class Body:
    """Q: corners of the side y > 0. A front top, F I front at the cave's roof (outer, inner), B G front widest, C J front bottom, I1 G1 J1 the cave's back, P peak, X rear top, M rear widest, K rear foot, R rear ridge"""
    def __init__(s, k, A, B, C, P, X, M, K, R, z0, yi, yj, xb):
        lin = lambda a, b, z: V(a).lerp(V(b), (z - a[2]) / (b[2] - a[2])); s.k, s.Q = k, dict(A=A, B=B, C=C, P=P, X=X, M=M, K=K, R=R); F = lin(A, B, z0); g = yi + (yj - yi) * (z0 - B[2]) / (z0 - C[2])
        s.Q.update(F=tuple(F), I=(F.x, yi, z0), G=(B[0], g, B[2]), J=(C[0], yj, C[2]), I1=(xb, yi - .05, z0 - .02), G1=(xb, g - .05, B[2]), J1=(xb, yj - .05, C[2])); s.mid = V((-.3, 0, -.2)); s.z0 = z0
        n = list(s.Q); i = lambda a, t: n.index(a) + (len(n) if t < 0 else 0)
        S = [[i(a, t) for a in f] for t in (1, -1) for f in (("A", "X", "P"), ("A", "F", "B", "M"), ("A", "M", "X"), ("B", "C", "K", "M"), ("X", "M", "R"), ("R", "M", "K"), ("F", "I", "G", "B"), ("B", "G", "J", "C"), ("I", "I1", "G1", "G"), ("G", "G1", "J1", "J"))]
        S += [[i(a, 1), i(a, -1), i(b, -1), i(b, 1)] for a, b in (("A", "P"), ("P", "X"), ("X", "R"), ("R", "K"), ("I", "I1"), ("I1", "G1"), ("G1", "J1"))] + [[i(a, t) for a, t in (("A", 1), ("A", -1), ("F", -1), ("I", -1), ("I", 1), ("F", 1))], [i(a, t) for a, t in (("C", 1), ("J", 1), ("J1", 1), ("J1", -1), ("J", -1), ("C", -1), ("K", -1), ("K", 1))]]
        k.solid([V((x, y * t, z)) for t in (1, -1) for x, y, z in s.Q.values()], S, "black", wh=.018); k.mid = s.mid

    def q(s, n, t=1): x, y, z = s.Q[n]; return V((x, y * t, z))
    def g(s, a, b, f, t=1): return s.q(a, t).lerp(s.q(b, t), f)
    def skin(s, F, mat, h=.055, inset=.040, **kw): s.k.mid = s.mid; s.k.skin(F, h, mat, inset=inset, **{"wh": .022, **kw})


def bar(k, y, xc, w, z0, z1, xt, zt, xb, zb, black, bands, tip):
    """a rail: an upright bar, bent back into roof and foot, steel corners with a point; bands: its coloured stretches [(z0, z1)...]"""
    c = w * .30; oc = [(w, w - c), (w - c, w), (-w + c, w), (-w, w - c), (-w, -w + c), (-w + c, -w), (w - c, -w), (w, -w + c)]; up = lambda z, f=1.: [V((xc + a * f, y + b * f, z)) for a, b in oc]
    k.loft([up(z0), up(z1)], black, cap0=False, cap1=False, wh=.018)
    for a, b in bands: k.loft([up(a, 1.0), up(a + .012, 1.07), up(b - .012, 1.07), up(b, 1.0)], "yellow", cap0=False, cap1=False, low=False, wh=.006)
    sq = ((1, 1), (-1, 1), (-1, -1), (1, -1))
    for z, d, xe, ze in ((z1, 1, xt, zt), (z0, -1, xb, zb)):      # the corner: a steel shoe, its point beyond the bend, and the leg back into the hull
        W = w * 1.18; box = lambda z_, f=1., s=0.: [V((xc + s + a * W * f, y + b * W * f, z_)) for a, b in sq]
        k.loft([box(z - d * w * 1.5), box(z + d * w * .7), box(z + d * (w * .7 + tip), .14, w * .55)], "steel", cap0=False, wh=.022)
        r = lambda x, z_: [V((x, y + a * w * .82, z_ + b * w * .72)) for a, b in sq]; k.loft([r(xc, z), r(xe, ze)], "steel", cap0=False, cap1=False, wh=.018)
        k.bolts(B.Frame((xc + W, y, z - d * w * .45), (0, 1, 0), (0, 0, 1), (1, 0, 0)), [(-w * .6, 0), (w * .6, 0)], r=.032, h=.026)


def dome(k, F, r, h, mat, n=16, rings=((1., 0.), (.93, .40), (.74, .72), (.42, .93), (.12, 1.)), **kw):
    """a cap on a frame"""
    k.loft([[F(math.cos(2 * math.pi * i / n) * r * q, math.sin(2 * math.pi * i / n) * r * q, z * h) for i in range(n)] for q, z in rings], mat, cap0=False, soft=lambda i, j: True, **kw)


def turbine(k, x, z, y0, y1, r, s, ring, spokes, d=.14, hub="steel"):
    """the round machine in a flank: a housing out of the hull, a coloured ring, a dark hole d deep with blades and a hub (the hull's plates must lie deeper than d)"""
    n = 16; P = lambda q, y: [V((x + math.cos(2 * math.pi * i / n) * q, s * y, z + math.sin(2 * math.pi * i / n) * q)) for i in range(n)]
    k.loft([P(r, y0), P(r * .985, y1), P(r * .86, y1), P(r * .84, y1 - d - .06)], "gun", cap0=False, cap1=False, wh=.020); k.loft([P(r * .875, y1 - d - .05), P(r * .870, y1 + .035), P(r * .77, y1 + .035), P(r * .75, y1 - d - .05)], ring, cap0=False, cap1=False, wh=.018)
    k.loft([P(r * .80, y1 - d - .10), P(r * .80, y1 - d)], "hole", cap0=False, wh=.004); F = B.Frame((x, s * (y1 - d), z), (1, 0, 0), (0, 0, 1), (0, s, 0))
    for i in range(spokes):
        t = 2 * math.pi * i / spokes; e = lambda q, a, h: F(math.cos(t + a) * q, math.sin(t + a) * q, h); w = math.pi / spokes; o = [e(r * .24, -w * .8, .048), e(r * .24, w * .5, .012), e(r * .75, w * .40, .012), e(r * .75, -w * .50, .048)]
        k.loft([[p - F.n * .03 for p in o], o], "steel", cap0=False, low=False, wh=.012)
    disc(k, F, 0, 0, r * .29, d * 1.25, "black", n=12, r1=r * .26, wh=.016); disc(k, F, 0, 0, r * .19, d * 1.25 + .06, hub, h0=d, n=10, r1=r * .16, wh=.016); k.bolts(F, [(math.cos(i * math.pi / 3) * r * .225, math.sin(i * math.pi / 3) * r * .225) for i in range(6)], r=.028, h=d * 1.25 + .025)
    k.bolts(B.Frame((x, s * y1, z), (1, 0, 0), (0, 0, 1), (0, s, 0)), [(math.cos(i * math.pi / 5 + .2) * r * .925, math.sin(i * math.pi / 5 + .2) * r * .925) for i in range(10)], r=.030, h=.024)


def up(F, h): return B.Frame(F.o + F.n * h, F.u, F.v, F.n)


def slot(k, F, a, b, l, w, mat="steel"):
    """a long hatch: gun plate, a bar in a dark slit"""
    k.rect(F, a - l, a + l, b - w, b + w, .085, "gun", cut=w * .45, wh=.014); k.rect(F, a - l * .86, a + l * .86, b - w * .52, b + w * .52, .093, "hole", h0=.05, cut=w * .2, low=False, wh=.004); k.rect(F, a - l * .80, a + l * .80, b - w * .22, b + w * .22, .120, mat, h0=.05, cut=w * .1, low=False, wh=.010)
