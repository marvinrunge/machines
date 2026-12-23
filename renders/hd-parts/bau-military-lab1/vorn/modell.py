"""Military Lab 1 (node lam1e): the front with the gate, the roof between the two high sides, the back. Olive and grey plates (olive = "extra"), red below."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_militaer import *
HALF, TOP, C, YI, YA = 3.43, 4.60, .42, 5.08, 7.02      # the gate; the high sides reach from YI to YA
ZR = 6.85      # the roof


def build(k):
    k.stripe = ((.001, 1, 1), .62); k.group("vorn", mirror=True); P = lambda x, y, z: V((x, y, z)); fx = lambda y, z: (10.21 - .5 * (y - 3.43) / 3.59) * (1 - z / 4.61) + (9.14 - .39 * (y - 3.43) / 3.59) * z / 4.61
    lab_door(k, 8.29, 10.2, 6.75, HALF, TOP, C); G = Frame((10.24, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)); door_frame(k, G, HALF, TOP, w=.58, h=.14, depth=.3, corner=C)
    O = [(HALF + .52, 0), (HALF + .52, TOP - .1), (HALF - C + .26, TOP + .52), (-HALF + C - .26, TOP + .52)]
    for s in (1, -1):
        for a, b, n in ((O[0], O[1], (0, s, 0)), (O[1], O[2], (0, s, 1))): face(k, [(10.22, s * a[0], a[1]), (10.22, s * b[0], b[1]), (8.3, s * b[0], b[1]), (8.3, s * a[0], a[1])], n, "gun", t=.2)
        # the wall beside the gate: red, a post at the corner
        a0, a1 = 3.43, YA; q = [P(fx(a0, 0), s * a0, 0), P(fx(a1, 0), s * a1, 0), P(fx(a1, 4.22), s * a1, 4.22), P(fx(a0, 4.61), s * a0, 4.61)]; face(k, q, (1, 0, .2)); F, w, H = wall(*q, (1, 0, .2)); d = 1 if F.u.y * s > 0 else -1; A = lambda y: d * (y - (a0 + a1) / 2) * 1.008
        r = sorted((A(4.0), A(5.75))); armour(k, F, [(r[0], .60), (r[1], .60), (r[1], H - .28), (r[0], H - .28)], h=.18, bolts=.08); r = sorted((A(5.80), A(6.98))); post(k, F, r[0], r[1], .60, H - .28); plinth(k, q[0], q[1], (1, 0, 0), h=.62, t=.30)
        # the slope above it: olive and grey
        c0, c1, c2, c3 = P(9.14, s * 3.43, 4.61), P(8.75, s * 7.02, 4.22), P(7.25, s * YI, ZR), P(9.14, 0, 4.61); face(k, [c0, c1, c2], (1, 0, 1)); k.mid = V((0, 0, 0)); k.skin([[c0, c1, c2]], .20, "black", inset=.06, wh=.045); edge_beam(k, c0 + V((.05, 0, -.02)), c1 + V((.05, 0, -.02)), .15, "gun", out=(1, 0, .3))
    face(k, [P(9.14, -3.43, 4.61), P(9.14, 3.43, 4.61), P(7.25, YI, ZR), P(7.25, -YI, ZR)], (1, 0, 1)); face(k, [(10.22, -O[2][0], O[2][1]), (10.22, O[2][0], O[2][1]), (8.3, O[2][0], O[2][1]), (8.3, -O[2][0], O[2][1])], (0, 0, 1), "gun", t=.2)
    F, q, H = wall(P(9.14, -3.43, 4.61), P(9.14, 3.43, 4.61), P(7.25, YI, ZR), P(7.25, -YI, ZR), (1, 0, 1)); e = lambda b: 3.43 + (YI - 3.43) * b / H
    armour(k, F, [(-2.3, .75), (2.3, .75), (2.3, H - .06), (-2.3, H - .06)], h=.24, mat="extra", bolts=.085)
    for s in (1, -1): armour(k, F, [(s * 2.3, .1), (s * e(.1), .1), (s * e(1.5), 1.5), (s * 2.3, 1.5)], h=.18, mat="black"); armour(k, F, [(s * 2.3, 1.5), (s * e(1.5), 1.5), (s * e(H - .06), H - .06), (s * 2.3, H - .06)], h=.18, mat="extra", bolts=.075, bolt_in=.28)
    # ---- the roof: slabs, a hatch with slats and lights, two pipes to the sides
    face(k, [P(-7.25, -YI, ZR), P(7.25, -YI, ZR), P(7.25, YI, ZR), P(-7.25, YI, ZR)], (0, 0, 1)); R = Frame((0, 0, ZR), (1, 0, 0), (0, 1, 0), (0, 0, 1)); r = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    edge_beam(k, P(7.22, -YI, ZR + .04), P(7.22, YI, ZR + .04), .19, "gun"); edge_beam(k, P(-7.22, -YI, ZR + .04), P(-7.22, YI, ZR + .04), .19, "gun")
    for s in (1, -1):
        for x0, x1, m in ((3.0, 7.0, "extra"), (-3.2, 3.0, "gun"), (-7.0, -3.2, "extra")): armour(k, R, r(x0, x1, *sorted((s * 2.4, s * (YI - .02)))), h=.12, mat=m, bolts=.08)
    armour(k, R, r(3.0, 7.0, -2.4, 2.4), h=.12, mat="black", bolts=.08); armour(k, R, r(-7.0, -3.2, -2.4, 2.4), h=.12, mat="black", bolts=.08); B = lambda d, z: [R(x, y, z) for x, y in ((-3.1 + d, -2.3 + d), (2.9 - d, -2.3 + d), (2.9 - d, 2.3 - d), (-3.1 + d, 2.3 - d))]
    k.loft([B(0, 0), B(0, .55), B(.28, .80)], "red", cap0=False, wh=.05); U = Frame(R(-.1, 0, .80), (1, 0, 0), (0, 1, 0), (0, 0, 1)); vents(k, U, -2.1, .5, -1.5, 1.5, n=7, h=.22)
    for s in (1, -1): lamp_strip(k, U, 1.15, 2.2, *sorted((s * .35, s * 1.45)), h=.12, low=False); [pipe(k, [R(x, s * 2.2, .42), R(x, s * 3.7, .42), R(x, s * 5.2, .42)], .20, "gun", n=8, rings=((0, .8), (1, .55)), cap=(False, False)) for x in (-1.9, -1.1)]
    # ---- the back: posts and red plates below, olive plates on the slope
    for s in (1, -1):
        q = [P(-10.19, 0, 0), P(-9.71, s * YA, 0), P(-8.75, s * YA, 4.22), P(-9.19, 0, 4.42)]; face(k, q, (-1, 0, .2)); F, w, H = wall(*q, (-1, 0, .2)); d = 1 if F.u.y * s > 0 else -1; A = lambda y: d * (y - YA / 2) * 1.002; t = H - .12
        r = sorted((A(.04), A(2.0))); armour(k, F, [(r[0], .60), (r[1], .60), (r[1], t), (r[0], t)], h=.18, bolts=.08); r = sorted((A(2.05), A(3.25))); post(k, F, *r, .60, t); r = sorted((A(3.3), A(5.75))); armour(k, F, [(r[0], .60), (r[1], .60), (r[1], t), (r[0], t)], h=.18, bolts=.08); r = sorted((A(5.80), A(6.98))); post(k, F, *r, .60, t); plinth(k, q[0], q[1], (-1, 0, 0), h=.62, t=.30, ends=(False, True))
        c = [P(-9.19, 0, 4.42), P(-8.75, s * YA, 4.22), P(-7.25, s * YI, ZR), P(-7.25, 0, ZR)]; face(k, [c[0], c[2], c[3]], (-1, 0, 1)); face(k, c[:3], (-1, 0, 1)); L = lambda i, j, u: c[i].lerp(c[j], u)
        k.skin([[c[0], L(0, 1, .52), L(3, 2, .60)], [c[0], L(3, 2, .60), c[3]]], .20, "extra", inset=.05, wh=.045); k.skin([[L(0, 1, .52), c[1], c[2]], [L(0, 1, .52), c[2], L(3, 2, .60)]], .20, "black", inset=.05, wh=.045); edge_beam(k, c[0] + V((-.06, 0, 0)), c[1] + V((-.06, 0, 0)), .15, "gun", out=(-1, 0, .3))
        F, w, H = wall(L(0, 3, .28).lerp(L(1, 2, .28), .18), L(0, 3, .28).lerp(L(1, 2, .28), .42), L(0, 3, .75).lerp(L(1, 2, .75), .42), L(0, 3, .75).lerp(L(1, 2, .75), .18), (-1, 0, 1)); vents(k, F, -.65, .65, .1, H - .1, n=4, h=.36)


main("military-lab-1-front-hand", "bau-military-lab1/vorn", build)
