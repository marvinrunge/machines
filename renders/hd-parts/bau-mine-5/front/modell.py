"""Mine 5, the front face and the two open corners: a ribbed drill shaft in a dark recess, a red hood with two collars over it, a trough below."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-mine-5"); from mass import *


def build(k):
    k.group("front", mirror=True); k.g["proben"] = 15; F = VF
    half = [(bn(Z0), fv(Z0)), (bn(11), fv(11)), (bn(15), fv(15)), (bn(ZK), fv(ZK)), (bc(ZK), fv(ZK)), (bc(30.82), fv(30.82))]; ganz = half + [(-b, v) for b, v in reversed(half)]
    k.fine = .3; face(k, [F(b, v) for b, v in ganz], F.n); k.fine = 1.
    r = [fv(z) for z in (4.3, 9.4, 15, 20.2, 25.4, 30.72)]; q = dict(h=.17, bolts=.09, bolt_in=.38); courses(k, F, ganz, [[-3.2, 3.2], [-3.2, 3.2]], r[:3], **q); courses(k, F, ganz, [[-4.4, 4.4], [-5.2, 5.2]], r[3:], **q); courses(k, F, ganz, [[-6.0, -3.2, 3.2, 6.0]], [r[2], fv(18.75)], **q); courses(k, F, ganz, [[-6.0, -3.2, 3.2, 6.0]], [fv(18.75), r[3]], h=.17, bolts=0)
    # ---- in the middle: a box at the foot, two pipes up into a hood, a cabinet with lights above it
    kasten(k, F, [(.05, -.1), (.05, 1.75), (1.9, 1.75), (2.5, 1.15), (2.5, -.1)], -2.3, 2.3, hide=(4,)); G = Frame(F(0, 0, 1.75), F.u, F.v, F.n); vents(k, G, -1.7, 1.7, .42, 1.5, n=4, h=.18, low=False)
    for s in (1, -1): pipe(k, [F(s * .95, 2.3, .62), F(s * .95, 7.0, .62)], .46, "gun", n=8, rings=((0, .16), (0, .55)), cap=(False, False))
    kasten(k, F, [(6.3, -.1), (6.3, 1.05), (7.0, 1.55), (8.3, 1.55), (9.2, .5), (9.2, -.1)], -2.1, 2.1, hide=(5,)); G = Frame(F(0, 0, 1.55), F.u, F.v, F.n); lamp_strip(k, G, -.8, .8, 7.45, 7.85, h=.12)
    kasten(k, F, [(10.3, -.1), (10.3, .62), (13.6, .62), (14.0, .3), (14.0, -.1)], -1.75, 1.75, "gun", hide=(4,)); G = Frame(F(0, 0, .62), F.u, F.v, F.n)
    for s in (1, -1): a, b = sorted((s * .25, s * 1.4)); k.rect(G, a, b, 12.3, 13.2, .10, "red", h0=-.03, cut=.12, wh=.04); vents(k, G, a + .06, b - .06, 10.7, 11.9, n=5, h=.12, low=False)
    for s in (1, -1):      # tall slots beside the great plate
        a, b = sorted((s * 4.15, s * 5.35)); vents(k, F, a, b, fv(16.2), fv(19.1), n=8, h=.27, low=False)
        # ---- the recess: two dark walls into the corner, ribbed panels on them
        lv = (4.2, 11, 15, 20.6); I = lambda z: P3(ay(z) - .92 * w(z), s * (bc(z) - .92 * w(z)), z); E1 = lambda z: P3(ay(z), s * bn(z), z); E2 = lambda z: P3(an(z), s * bc(z), z)
        for a, b in zip(lv, lv[1:]):
            for E, out in ((E1, (0, s, 0)), (E2, (1, 0, 0))):
                k.fine = .3; face(k, [I(a), E(a), E(b), I(b)], out, "black"); W_, q, H = wall(I(a), E(a), E(b), I(b), out); q = shrink(q, .22); n = 5 if b == 11 else 3; ys = [p[1] for p in q]; y0, y1 = min(ys), max(ys); k.fine = .5
                for i in range(n): c = cut(q, 1, y0 + (y1 - y0) * i / n + .09, y0 + (y1 - y0) * (i + 1) / n - .09); k.plate(W_, c, .11, "gun", low=False, wh=.03, h0=-.02)
            k.fine = .9
            for E, n in ((E1, (1, s * .6, 0)), (E2, (.6, s, 0))): edge_beam(k, E(a) + V(n) * .06, E(b) + V(n) * .06, .24, "gun", out=n, cap0=False, cap1=False)
        # ---- the shaft: ribs like a worm's, thinner towards the top
        c = lambda z: P3(ay(z) - .43 * w(z), s * (bc(z) - .43 * w(z)), z); rad = lambda z: .40 * w(z); n = 10; za, zb, m = 4.7, 20.9, 12; R = []; k.fine = .8
        for i in range(m):
            z0, p = za + (zb - za) * i / m, (zb - za) / m
            for t, f in ((0., .84), (.24, 1.), (.76, 1.)): z = z0 + p * t; R.append([c(z) + P3(math.cos(math.tau * j / n), s * math.sin(math.tau * j / n), 0) * rad(z) * f for j in range(n)])
        weg = [j for j in range(n) if math.cos(math.tau * (j + .5) / n - math.pi / 4) < -.30]; k.loft(R, "gun", cap0=False, cap1=False, hide=[i * n + j for i in range(len(R) - 1) for j in weg], wh=.03, soft=lambda i, j: i % n == j % n); k.fine = 1.
        # ---- hood and collars: five-cornered blocks round the corner
        def ring(z, o, l, e=1.25): A, B_ = ay(z), bc(z); return [P3(A - l, s * (B_ - l), z), P3(A - l, s * (B_ + o), z), P3(A + o - e, s * (B_ + o), z), P3(A + o, s * (B_ + o - e), z), P3(A + o, s * (B_ - l), z)]
        k.loft([ring(18.7, .75, 4.3, .95), ring(18.95, 1.0, 4.5), ring(20.05, 1.0, 4.5), ring(20.3, .75, 4.3, .95)], "red", wh=.08)
        k.loft([ring(20.2, .55, 4.1, .5), ring(21.1, .55, 4.1, .5)], "black", cap0=False, cap1=False, wh=.02)
        k.loft([ring(20.95, .75, 4.4, .95), ring(21.2, 1.05, 4.6), ring(22.35, 1.05, 4.6), ring(22.6, .8, 4.3, 1.0)], "red", cap0=True, wh=.08)
        k.loft([ring(22.4, .70, 3.9), ring(26.6, .70, 3.5), ring(29.6, .30, 2.0, .35)], "red", cap0=False, wh=.10)
        for z in (23.4, 25.6):
            for q, u, n_ in ((P3(ay(z) + .70, s * (bc(z) - 2.4), z), (0, 1, 0), (1, 0, 0)), (P3(ay(z) - 2.4, s * (bc(z) + .70), z), (1, 0, 0), (0, s, 0))): bolt(k, Frame(q, u, UP, n_), 0, 0, .10, 0)
        # ---- the trough below
        T = [ring(4.12, .55, 6.5, 1.5), ring(5.55, .55, 6.5, 1.5), ring(5.8, .32, 6.3, 1.4)]; k.loft(T + [ring(5.8, -.25, 6.3, 1.1), ring(5.0, -.35, 6.3, 1.1)], "red", hide=(5, 9, 10, 14, 15, 19), cap0=False, cap1=False, wh=.08); k.loft([ring(4.9, -.30, 6.0, 1.1), ring(5.02, -.30, 6.0, 1.1)], "black", cap0=False, hide=range(5), wh=.01)
        for d, u in ((V((1, 0, 0)), (0, 1, 0)), (V((0, s, 0)), (1, 0, 0))): p = P3(ay(4.9) + .55, s * (bc(4.9) - 3.6), 4.9) if d.x else P3(ay(4.9) - 3.6, s * (bc(4.9) + .55), 4.9); G = Frame(p, u, UP, d); lamp_strip(k, G, -.65, .65, -.14, .14, h=.08, w=.10)


haupt("mine-5-front-hand", "bau-mine-5/front", build, dreh={"front": (M, SH)})
