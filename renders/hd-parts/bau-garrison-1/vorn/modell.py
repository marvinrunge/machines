"""Garrison 1, front with the great gate (node ga1e, its middle y = -.26) and a door leaf (nodes l_d, r_d = its mirror image)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-garrison-1/vorn"; CX, Z = 1.19, 10.54; X0, X1 = 15.58 + CX, 15.03 + CX; GX, HALF, TOP, C, W_ = 16.45, 5.95, 8.10, .5, 1.10


def build(k):
    k.group("front", mirror=True); k.stripe = ((.001, 1, 1), .85); F, h0, h1, H = wall_frame((X0, -9.5, 0), (X0, 9.5, 0), (X1, 9.5, Z), (X1, -9.5, Z), (1, 0, .1)); fx = lambda z: X0 + (X1 - X0) * z / Z
    for s in (1, -1):
        leib(k, [(X0, s * (HALF + .5), 0), (X0, s * 9.5, 0), (X1, s * 9.5, Z), (X1, s * (HALF + .5), Z)], (1, 0, .1)); x0, x1 = sorted((s * (HALF + W_ - .05), s * 9.38))
        for b0, b1 in ((.1, 3.2), (3.2, 6.6), (6.6, 9.3)): armour(k, F, [(x0, b0), (x1, b0), (x1, b1), (x0, b1)], h=.13, mat="gun", gap=.045, bolts=.085, bolt_in=.35)
        pipe(k, [F(s * 8.75, .02, .42), F(s * 8.75, 9.0, .42), F(s * 8.75, 9.0, -.1)], .24, "gun", n=8, bend=.5, seg=2, cap=(False, False), rings=((0, .15), (0, .5), (0, .82))); G = Frame(F(0, 0, .11), F.u, F.v, F.n); lamp_strip(k, G, *sorted((s * 7.45, s * 7.95)), 4.1, 5.7, h=.09, low=False)
        # the way in: jamb, the dark pocket the door slides into, jamb
        k.fine = .7
        for a, b in ((GX, 15.60), (14.08, 13.40)): face(k, [(a, s * HALF, 0), (b, s * HALF, 0), (b, s * HALF, TOP - C), (a, s * HALF, TOP - C)], (0, -s, 0), "gun")
        k.fine = .4; face(k, [(GX, s * HALF, TOP - C), (13.4, s * HALF, TOP - C), (13.4, s * (HALF - C), TOP), (GX, s * (HALF - C), TOP)], (0, -s, -1), "gun"); k.fine = .08; face(k, [(14.08, s * HALF, 0), (14.08, s * 9.4, 0), (14.08, s * 9.4, TOP), (14.08, s * HALF, TOP)], (1, 0, 0), "hole"); face(k, [(14.08, s * 9.4, 0), (15.6, s * 9.4, 0), (15.6, s * 9.4, TOP), (14.08, s * 9.4, TOP)], (0, -s, 0), "hole"); k.fine = 1.
        Q = Frame((16.02, s * HALF, 0), (1, 0, 0), (0, 0, 1), (0, -s, 0)); k.rect(Q, -.26, .26, 1.6, 6.3, .07, "red", cut=.1, wh=.03, low=False)
    k.fine = .4; face(k, [(GX, -HALF + C, TOP), (GX, HALF - C, TOP), (13.4, HALF - C, TOP), (13.4, -HALF + C, TOP)], (0, 0, -1), "gun"); k.fine = .08; face(k, [(13.4, -HALF, 0), (13.4, HALF, 0), (13.4, HALF, TOP), (13.4, -HALF, TOP)], (1, 0, 0), "hole"); k.fine = 1.
    leib(k, [(fx(8.4), -HALF - .5, 8.4), (fx(8.4), HALF + .5, 8.4), (X1, HALF + .5, Z), (X1, -HALF - .5, Z)], (1, 0, .1))
    G = Frame((GX, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); door_frame(k, G, HALF, TOP, w=W_, h=.55, depth=.4, corner=C, mat="extra"); armour(k, F, [(-9.38, 9.3), (9.38, 9.3), (9.38, 10.3), (-9.38, 10.3)], h=.13, mat="gun", gap=.045); [bolt(k, F, a, 9.8, .10, .13) for a in (-8.6, -6.9, -5.2, -3.45, -1.7, 0, 1.7, 3.45, 5.2, 6.9, 8.6)]
    [bolt(k, G, s * (HALF + W_ / 2), b, .10, .55) for s in (1, -1) for b in (8.65,)]
    # ---- a leaf: 6.26 wide, slides sideways into the wall
    k.group("tuer"); k.stripe = ((.001, 1, 1), .80); y0, y1, z0, z1 = -3.19, 3.07, -3.98, 4.27; k.loft([[V((x, y, z)) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))] for x in (-1.25, -.26)], "gun", wh=.05, hide=(2,)); F = Frame((-.26, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    k.rect(F, y0 + .07, y1 - .07, z0 + .06, -2.72, .15, "extra", h0=-.02, wh=.03); k.rect(F, y0 + .2, y1 - .2, z0 + .2, -2.88, .17, "stripe", h0=.1, wh=.01, low=False)
    armour(k, F, [(y0, -2.68), (y1, -2.68), (y1, .3), (y0, .3)], h=.17, gap=.06, h0=-.02, bolts=.09, bolt_in=.36); armour(k, F, [(y0, .3), (y1, .3), (y1, z1), (y0, z1)], h=.17, gap=.06, h0=-.02, bolts=.09, bolt_in=.36)
    k.rect(F, -2.0, 1.9, -2.15, -.25, .21, "gun", h0=.1, cut=.25, wh=.03, low=False); vents(k, Frame(F(0, 0, .165), F.u, F.v, F.n), -1.75, 1.6, 1.05, 3.05, n=9, h=.10, upright=True, low=False); k.rect(F, 2.42, 2.72, -1.4, .0, .235, "steel", h0=.1, wh=.04, low=False)


main("garrison-1-front-hand", D, build)
stellen(D, "front", "v", 0, (0, -.26, 0))
