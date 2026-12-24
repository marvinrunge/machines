"""Bunker, side wall (seite, +y, set again mirrored) with its corner shoes and plinth, and the back (hinten, mirrored half)."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/bau-teile", "C:/Projekte/machines/renders/hd-parts/bau-bunker"]; from masse import *
D = "bau-bunker/wand"


def reihen(k, F, e, unten, oben):
    for b0, b1, c in ((.42, 4.35, unten), (4.35, 8.45, oben)):
        x = [None, *c, None]
        for p, q in zip(x, x[1:]): armour(k, F, [(-e(b0) if p is None else p, b0), (e(b0) if q is None else q, b0), (e(b1) if q is None else q, b1), (-e(b1) if p is None else p, b1)], **RED)


def build(k):
    k.group("seite"); F, *_ = SIDE(); leib(k, [corner(-1, 0), corner(1, 0), corner(1, ZT), corner(-1, ZT)], (0, 1, 0)); reihen(k, F, edge(9.59), (-4.7, .1, 4.9), (-2.5, 2.7))
    k.loft([[corner(s, z, o) for o, z in PL] for s in (-1, 1)], "extra", cap0=False, cap1=False, wh=.04)
    G = Frame((0, Y1 + .62, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0)); [bolt(k, G, x, .2, .07, 0) for x in (-8.6, -5.6, -2.5, .5, 3.6, 6.6)]
    for s in (-1, 1):      # a shoe folded round each corner
        a, b = corner(s, .40), corner(s, 2.75); ix, iy = V((-s, 0, 0)), V((0, -1, 0))
        k.skin([[a + ix * 2.15, a, b, b + ix * 1.45], [a, a + iy * 2.15, b + iy * 1.45, b]], .30, "extra", inset=0., h0=.0, out=(s, 1, 0), wh=.05)
        e = edge(9.5); [niet(k, F, s * (e(z * S) - d), z * S, .12, .30) for z, d in ((.80, 1.65), (2.40, 1.20), (.80, .35), (2.40, .35))]
        Q = FRONT(s)[0]; e = edge(9.); [niet(k, Q, e(z * S) - d, z * S, .12, .30) for z, d in ((.80, 1.65), (2.40, 1.20), (.80, .35), (2.40, .35))]
    k.group("hinten", mirror=True); F, *_ = FRONT(-1); leib(k, [corner(-1, 0) * FLIP, corner(-1, 0), corner(-1, ZT), corner(-1, ZT) * FLIP], (-1, 0, .1)); reihen(k, F, edge(9.09), (-4.5, 0, 4.5), (-2.6, 2.6))
    k.loft([[corner(-1, z, o) * V((1, s, 1)) for o, z in PL] for s in (-1, 1)], "extra", cap0=False, cap1=False, wh=.04)
    G = Frame((X0 - .62, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); [bolt(k, G, y, .2, .07, 0) for y in (-7.5, -4.5, -1.5, 1.5, 4.5, 7.5)]
    vents(k, Frame(F(0, 0, .14), F.u, F.v, F.n), -1.55, 1.55, 5.35, 7.3, n=7, h=.20, frame="extra")


main("bunker-wall-hand", D, build); stellen(D, "seite", "r"); stellen(D, "seite", "l", flip=True)
