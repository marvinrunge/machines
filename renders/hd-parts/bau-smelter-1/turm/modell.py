"""Smelter 1, the furnace (node Chimney): red plates over a pyramid, dark ribbed corners, a banded head with the melt glowing in it; the sand-coloured feeder (Piston_Sup) and the sleeve that rises on it (piston)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_bergbau import *
ZT, ZK = 16.68, 18.95; hy = lambda z: 8.69 - .2743 * z; xh = lambda z: -6.23 + .2632 * z; xv = lambda z: 10.43 - .2632 * z


def build(k):
    k.group("turm", mirror=True); k.g["proben"] = 15
    R = Frame((-6.23, 0, 0), (0, 1, 0), V((.2632, 0, 1)).normalized(), (-1, 0, .26)); A = Frame((10.43, 0, 0), (0, 1, 0), V((-.2632, 0, 1)).normalized(), (1, 0, .26)); g = 1.0341; f = 1.0369
    q = lambda z0, z1: [(-hy(z0), z0 * g), (hy(z0), z0 * g), (hy(z1), z1 * g), (-hy(z1), z1 * g)]
    for F, u0 in ((R, 0), (A, 5.9)): k.fine = .3; face(k, [F(*p) for p in q(u0, ZT)], F.n); k.fine = 1.

    def dunkel(F, kante, s, u0, u1, gg):      # ribs beside a corner: kante(z) is the corner's place along the face, s the way inwards
        a = lambda z, d: (kante(z) + s * d, z * gg); armour(k, F, [a(u0, .1), a(u0, 1.75), a(u1 - .7, 1.75), a(u1, 1.15), a(u1, .1)], h=.10, mat="black", gap=.02)
        for d in (.50, .98, 1.44): k.plate(F, [a(u0 + .3, d - .15), a(u0 + .3, d + .15), a(u1 - .8, d + .15), a(u1 - .8, d - .15)], .30, "gun", h0=.0, wh=.05)
    ob = lambda u0, u1, e: [(-hy(u0) + e, u0 * g), (hy(u0) - e, u0 * g), (hy(u1) - e, u1 * g), (-hy(u1) + e, u1 * g)]
    courses(k, R, ob(.75, 12.0, .15), [[-2.9, 2.9], [-4.3, 0, 4.3], [-2.4, 2.4]], [.75 * g, 4.6 * g, 8.4 * g, 12.0 * g], h=.17, bolts=.09, bolt_in=.36); courses(k, R, ob(12.0, ZT - .1, 1.95), [[]], [12.0 * g, (ZT - .1) * g], h=.17, bolts=.09, bolt_in=.36)
    courses(k, A, ob(6.3, 12.0, .15), [[-3.1, 3.1], [-2.0, 2.0]], [6.3 * g, 9.2 * g, 12.0 * g], h=.17, bolts=.09, bolt_in=.36); courses(k, A, ob(12.0, ZT - .1, 1.95), [[]], [12.0 * g, (ZT - .1) * g], h=.17, bolts=.09, bolt_in=.36)
    for F in (R, A): vents(k, F, -1.1, 1.1, 12.9 * g, 15.3 * g, n=5, h=.28, upright=True)
    vents(k, R, -1.6, 1.6, 1.4 * g, 3.8 * g, n=6, h=.30); plinth(k, (-6.23, -8.7, 0), (-6.23, 8.7, 0), (-1, 0, 0), h=.75, t=.25)
    for s in (1, -1):
        S = Frame((0, s * 8.69, 0), (1, 0, 0), V((0, -s * .2743, 1)).normalized(), (0, s, .27)); k.fine = .3; face(k, [S(xh(5.8), 5.8 * f), S(xv(5.8), 5.8 * f), S(xv(ZT), ZT * f), S(xh(ZT), ZT * f)], S.n); face(k, [S(xh(0), 0), S(-2.6, 0), S(-.4, 5.8 * f), S(xh(5.8), 5.8 * f)], S.n); k.fine = 1.
        o = lambda u0, u1, e: [(xh(u0) + e, u0 * f), (xv(u0) - e, u0 * f), (xv(u1) - e, u1 * f), (xh(u1) + e, u1 * f)]
        armour(k, S, [(xh(.75) + .15, .75 * f), (-2.75, .75 * f), (-.7, 5.75 * f), (-.7, 6.0 * f), (xh(6.0) + .15, 6.0 * f)], h=.17, bolts=.09); courses(k, S, o(6.0, 12.0, .15), [[1.2], [3.4]], [6.0 * f, 9.2 * f, 12.0 * f], h=.17, bolts=.09, bolt_in=.36); courses(k, S, o(12.0, ZT - .1, 1.95), [[]], [12.0 * f, (ZT - .1) * f], h=.17, bolts=.09, bolt_in=.36)
        vents(k, S, 1.0, 3.2, 12.9 * f, 15.3 * f, n=5, h=.28, upright=True)
        for F, kante, w, gg in ((R, lambda z: s * hy(z), -s, g), (A, lambda z: s * hy(z), -s, g), (S, xh, 1, f), (S, xv, -1, f)): dunkel(F, kante, w, 12.1, ZT - .1, gg)
        for x, o_ in ((xh, -1), (xv, 1)): u0 = 0 if o_ < 0 else 5.9; edge_beam(k, P3(x(u0), s * hy(u0), u0), P3(x(ZT), s * hy(ZT), ZT), .24, "gun", out=(o_, s, .3), cap0=False, cap1=False, wh=.06)
        plinth(k, (-6.23, s * 8.69, 0), (-2.8, s * 8.69, 0), (0, s, 0), h=.75, t=.25)
        pipe(k, [S(-.1, 6.2 * f, .7), S(-.1, 10.4 * f, .7), S(-.1, 10.4 * f, -.1)], .34, "gun", n=10, bend=.6, rings=((0, .2), (0, .75)), cap=(False, False))
    # ---- the head: bands of red and iron, hollow, the melt deep in it
    r = lambda d, z: [P3(-1.84 - d, -4.115 - d, z), P3(6.04 + d, -4.115 - d, z), P3(6.04 + d, 4.115 + d, z), P3(-1.84 - d, 4.115 + d, z)]; 
    k.loft([r(-.1, 16.45), r(.30, 16.5), r(.30, 17.0), r(.14, 17.02), r(.14, 17.43), r(.30, 17.45), r(.30, 17.9), r(.14, 17.92), r(.14, 18.36)], "red", cap0=False, cap1=False, wh=.05)
    for a, b in ((17.02, 17.43), (17.92, 18.35)): k.loft([r(.17, a), r(.17, b)], "gun", cap0=False, cap1=False, wh=.02)
    k.loft([r(.12, 18.33), r(.34, 18.36), r(.34, 18.86), r(.25, ZK), r(-.50, ZK), r(-.60, 18.85)], "red", cap0=False, cap1=False, wh=.05); k.fine = .7; k.loft([r(-.58, 18.86), r(-.66, 16.6)], "black", cap0=False, cap1=False, wh=.02); k.fine = 1.
    # ---- the feeder on the long block (node Piston_Sup)
    k.group("schmelze"); schmelze(k, (2.1, 1.125, 16.75), lambda a: min(3.28 / max(1e-6, abs(math.cos(a))), 3.46 / max(1e-6, abs(math.sin(a)))), n=(6, 9), umriss=[(-3.3, -3.5), (3.3, -3.5), (3.3, 3.5), (-3.3, 3.5)])
    k.group("stuetze"); y0, y1 = 7.78, 10.47; zs = (7.43, 9.15, 10.87, 12.59, 14.2)
    for a, b in zip(zs, zs[1:]): k.loft([[P3(x, y, z) for x, y in ((20.25, y0), (21.29, y0), (21.29, y1), (20.25, y1))] for z in (a + .05, b - .05)], "extra", cap0=False, cap1=b > 14, wh=.09); k.loft([[P3(x, y, z) for x, y in ((20.33, y0 + .1), (21.21, y0 + .1), (21.21, y1 - .1), (20.33, y1 - .1))] for z in (a - .07, a + .07)], "gun", cap0=False, cap1=False, wh=.01)
    K_ = [(20.24, 13.53), (21.29, 14.27), (20.0, 15.56), (18.9, 15.56), (18.9, 13.53)]; k.loft([[P3(x, y, z) for x, z in K_] for y in (y0, y1)], "extra", wh=.09, hide=(3,)); K_ = [(18.8, 13.6), (18.8, 15.5), (18.02, 15.5), (16.61, 13.6)]; k.loft([[P3(x, y, z) for x, z in K_] for y in (y0 + .05, y1 - .05)], "red", wh=.09)
    k.tube((18.49, 9.19, 7.4), (18.49, 9.19, 13.6), .40, "steel", n=12, cap0=False, cap1=False, wh=.02); k.tube((18.49, 9.19, 7.42), (18.49, 9.19, 7.95), 1.12, "gun", n=14, r2=1.0, cap0=False, wh=.05); k.tube((18.49, 9.19, 13.62), (18.49, 9.19, 13.40), .72, "gun", n=14, cap0=False, wh=.03)
    F = Frame((21.29, 9.125, 0), (0, 1, 0), UP, (1, 0, 0)); vents(k, F, -.8, .8, 9.5, 10.5, n=4, h=.14, low=False, on=.0)
    k.group("huelse"); n = 14; Rr = []
    for i in range(10):
        for t, q_ in ((.0, .70), (.3, .84), (.8, .84)): z = -3.07 + 6.10 * (i + t) / 10; Rr.append([P3(math.cos(math.tau * j / n) * q_, math.sin(math.tau * j / n) * q_, z) for j in range(n)])
    k.loft(Rr, "gun", wh=.03, soft=lambda i, j: i % n == j % n)


haupt("smelter-1-furnace-hand", "bau-smelter-1/turm", build, boden=("turm",), dreh={"turm": (np.eye(3), (0, 1.125, 0))})
