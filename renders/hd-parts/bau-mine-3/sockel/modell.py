"""Mine 3, the ground works (node mn3e): the two great blocks (one built, the other its mirror image) and the tall machine house between them."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_bergbau import *
X0, X1, Y0 = -5.50, 2.59, 4.22; YE = lambda z: 16.40 - 1.42 * min(z, 3.23) / 3.23 - .41 * max(0, z - 3.23) / .89; ZT = 3.98      # the dark core; plates stand .13 out of it


def build(k):
    k.group("block", mirror=True); k.stripe = ((1, 1, 1), 1.25)
    for s in (1, -1):
        zs = (0, 3.23, ZT); T = ebene(0, 0, ZT); front = [(s * Y0, 0), (s * YE(0), 0), (s * YE(3.23), 3.23), (s * YE(ZT), ZT), (s * Y0, ZT)]
        for x, n in ((X1, 1), (X0, -1)):
            k.fine = .35; face(k, [(x, a, b) for a, b in front], (n, 0, 0)); k.fine = 1. if n > 0 else .8; F = Frame((x, 0, 0), (0, 1, 0), UP, (n, 0, 0)); rand = lambda b: s * YE(b)
            q = lambda y0, y1, z0, z1: [(s * y0, z0), (s * min(y1, YE(z0)), z0), (s * min(y1, YE(z1)), z1), (s * y0, z1)]
            plinth(k, (x, s * Y0, 0), (x, s * YE(0), 0), (n, 0, 0), h=.52, t=.20)
            armour(k, F, q(Y0, 7.35, .52, 3.10), h=.13, bolts=.075); armour(k, F, q(11.25, 20, .52, 3.10), h=.13, bolts=.075); armour(k, F, q(7.35, 11.25, 2.45, 3.10), h=.13); armour(k, F, q(7.35, 11.25, .52, 2.45), h=.13, mat="black"); a, b = sorted((s * 7.75, s * 10.85)); vents(k, F, a, b, .85, 2.15, n=5, h=.24)
            for y0, y1 in ((Y0, 9.4), (9.4, 20)): k.plate(F, shrink(q(y0, y1, 3.12, 3.86), .05), .13, "stripe", h0=-.03, wh=.04)
            if n > 0: a, b = sorted((s * 12.1, s * 13.3)); lamp_strip(k, F, a, b, 1.95, 2.27, h=.24)
        # the sloping end
        e = lambda x, z: P3(x, s * YE(z), z); k.fine = .35; face(k, [e(X0, 0), e(X1, 0), e(X1, 3.23), e(X0, 3.23)], (0, s, .4)); face(k, [e(X0, 3.23), e(X1, 3.23), e(X1, ZT), e(X0, ZT)], (0, s, .4)); k.fine = 1.
        F, q, H = wall(e(X0, 0), e(X1, 0), e(X1, 3.23), e(X0, 3.23), (0, s, .4)); plinth(k, e(X0, 0), e(X1, 0), (0, s, 0), h=.52, t=.20)
        armour(k, F, cut(cut(q, 0, None, -1.9), 1, .55, H - .12), h=.13, bolts=.075); armour(k, F, cut(cut(q, 0, 1.9, None), 1, .55, H - .12), h=.13, bolts=.075); armour(k, F, [(-1.9, .55), (1.9, .55), (1.9, 2.55), (-1.9, 2.55)], h=.13, mat="black"); armour(k, F, [(-1.9, 2.55), (1.9, 2.55), (1.9, H - .12), (-1.9, H - .12)], h=.13); vents(k, F, -1.5, 1.5, .90, 2.2, n=5, h=.24)
        F, q, H = wall(e(X0, 3.12), e(X1, 3.12), e(X1, 3.86), e(X0, 3.86), (0, s, .4)); h0 = q[1][0]
        for a, b in ((-h0, 0), (0, h0)): k.plate(F, [(a + .05, .05), (b - .05, .05), (b - .05, H - .03), (a + .05, H - .03)], .13, "stripe", h0=-.03, wh=.04)
        # the inner end, half behind the middle works
        k.fine = .6; face(k, [(X0, s * Y0, 0), (X1, s * Y0, 0), (X1, s * Y0, ZT), (X0, s * Y0, ZT)], (0, -s, 0)); F = Frame((0, s * Y0, 0), (1, 0, 0), UP, (0, -s, 0)); k.plate(F, [(X0 + .05, 3.12), (X1 - .05, 3.12), (X1 - .05, 3.86), (X0 + .05, 3.86)], .13, "stripe", h0=-.03, wh=.04)
        armour(k, F, [(X0, .1), (-4.25, .1), (-4.25, 3.1), (X0, 3.1)], h=.13); armour(k, F, [(.78, .1), (X1, .1), (X1, 3.1), (.78, 3.1)], h=.13); k.fine = 1.
        # ---- the deck
        ye = YE(ZT); k.fine = .35; face(k, [(X0, s * Y0, ZT), (X1, s * Y0, ZT), (X1, s * ye, ZT), (X0, s * ye, ZT)], UP); k.fine = 1.; R = [P3(X0, s * Y0, ZT), P3(X1, s * Y0, ZT), P3(X1, s * ye, ZT), P3(X0, s * ye, ZT)]
        for a, b in zip(R, R[1:] + R[:1]): edge_beam(k, a, b, .15, "gun", out=UP)
        p = lambda x0, x1, y0, y1: [(x0, s * y0), (x1, s * y0), (x1, s * y1), (x0, s * y1)]; m = (X0 + X1) / 2; i0, i1, ya, yb = X0 + .12, X1 - .12, Y0 + .12, ye - .12
        armour(k, T, p(i0, m, ya, 7.45), h=.13, bolts=.08); armour(k, T, p(m, i1, ya, 7.45), h=.13, bolts=.08); armour(k, T, p(i0, -3.75, 7.45, 11.4), h=.13, bolts=.08); armour(k, T, p(.15, i1, 7.45, 11.4), h=.13, bolts=.08); armour(k, T, p(i0, i1, 11.4, yb), h=.13, bolts=.08)
        a, b = sorted((s * 7.85, s * 11.0)); vents(k, T, -3.45, -.15, a, b, n=9, h=.22)
    # ---- the machine house, the first mine's grown tall, with grey clasps on its corners
    k.group("haus"); k.fine = .9; kiste(k, 1.49, 5.03, -3.11, .42, (5.60, 6.21), 7.90, licht="vorn", gitter=("vorn", "rechts"), klammern=6, sockel=.32, streifen=.80, r=1.28)


haupt("mine-3-base-hand", "bau-mine-3/sockel", build)
