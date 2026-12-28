"""Bunker, roof: riveted steel rim round a sunken red roof of four plates, the small red housing with louvres and two aerials (behind, +y), the steel vent (behind, -y)."""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/bau-teile", "C:/Projekte/machines/renders/hd-parts/bau-bunker"]; from masse import *
D = "bau-bunker/dach"; ZB, Z1 = 8.30, 8.66


def build(k):
    k.group("dach"); w = -.75; Q = lambda z, o, h=None: [V((x, y, z if h is None else h)) for x, y in ((XB(z, o), -Y(z, o)), (XF(z, o), -Y(z, o)), (XF(z, o), Y(z, o)), (XB(z, o), Y(z, o)))]
    P = [Q(8.02, .05), Q(8.02, .30), Q(Z1 - .06, .30), Q(Z1, .24), Q(Z1, w + .08), Q(Z1, w, Z1 - .06), Q(Z1, w, ZB - .1)]
    for i in range(4): k.loft([[p[j] + V((0, 0, .006 * (i % 2))) for p in P] for j in (i, (i + 1) % 4)], "extra", cap0=False, cap1=False, hide=(6,), wh=.05)
    R = Frame((0, 0, ZB), (1, 0, 0), (0, 1, 0), UP); x0, x1, y1 = XB(Z1, w), XF(Z1, w), Y(Z1, w); g = .03; leib(k, [(x0 - g, -y1 - g, ZB), (x1 + g, -y1 - g, ZB), (x1 + g, y1 + g, ZB), (x0 - g, y1 + g, ZB)], UP)
    for a, b, c, d in ((x0, -.9, -y1, .6), (x0, -.9, .6, y1), (-.9, x1, -y1, -1.6), (-.9, x1, -1.6, y1)): armour(k, R, [(a, c), (b, c), (b, d), (a, d)], h=.08, gap=.05, bolts=.09, bolt_in=.42)
    T = Frame((0, 0, Z1), (1, 0, 0), (0, 1, 0), UP); m = -.27; xa, xb, y = XB(Z1, m), XF(Z1, m), Y(Z1, m)
    [niet(k, T, xa + i * (xb - xa) / 8, s * y, .14) for i in range(9) for s in (1, -1)]; [niet(k, T, x, -y + i * y / 4, .14) for x in (xa, xb) for i in range(1, 8)]
    # ---- the housing: a red box with a sloped face of louvres to the front
    a = [(-6.75, 2.35), (-3.55, 2.35), (-3.55, 5.35), (-6.75, 5.35)]; b = [(-6.65, 2.45), (-4.35, 2.45), (-4.35, 5.25), (-6.65, 5.25)]; k.loft([[V((*p, z)) for p in P] for P, z in ((a, ZB), (b, 9.80))], "red", cap0=False, wh=.05)
    G, *_ = wall_frame((-3.55, 2.35, ZB), (-3.55, 5.35, ZB), (-4.35, 5.25, 9.80), (-4.35, 2.45, 9.80), (1, 0, .3)); vents(k, G, -1.02, 1.02, .42, 1.42, n=6, h=.18, frame="gun"); [bolt(k, G, s * 1.30, v, .06, 0) for s in (1, -1) for v in (.25, .9, 1.52)]
    H = Frame((0, 0, 9.80), (1, 0, 0), (0, 1, 0), UP); [bolt(k, H, x, y, .06, 0) for x in (-6.4, -4.6) for y in (2.7, 5.0)]
    for x, y, h in ((-6.05, 4.55, 11.0), (-5.45, 3.75, 10.45)): k.tube((x, y, 9.75), (x, y, 10.08), .17, "gun", n=8, cap0=False, wh=.02); k.tube((x, y, 10.05), (x, y, h - .25), .09, "steel", n=6, cap0=False, cap1=False, wh=.01); k.tube((x, y, h - .32), (x, y, h), .12, "gun", n=8, wh=.015)
    # ---- the vent: a low steel hood with a grate on top
    a = [(-6.75, -5.35), (-4.35, -5.35), (-4.35, -2.75), (-6.75, -2.75)]; b = [(-6.45, -5.05), (-4.65, -5.05), (-4.65, -3.05), (-6.45, -3.05)]; k.loft([[V((*p, z)) for p in P] for P, z in ((a, ZB), (b, 9.12))], "extra", cap0=False, wh=.05)
    H = Frame((0, 0, 9.12), (0, 1, 0), (1, 0, 0), UP); vents(k, H, -4.80, -3.30, -6.2, -4.9, n=6, h=.18, frame="extra")


main("bunker-roof-hand", D, build)
