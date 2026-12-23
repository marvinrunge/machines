"""Military Factory 1, chimney (nodes fam1chim1, fam1chim2; the same piece twice): red box, six courses of grey armour folded round its back, fins at the sides, hollow mouth.
The hot funnel inside stays the original's part (chimhot1), the game makes it glow while the factory works."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from bau_teile import *
Z1 = 12.9; X0, X1, Y0 = -11.16, -7.47, 4.26; F0, F1, Y1 = -2.64, -2.67, 2.41      # back, front, half width: at the ground and at the top


def at(z): t = z / Z1; return X0 + (X1 - X0) * t, F0 + (F1 - F0) * t, Y0 + (Y1 - Y0) * t


def build(k):
    k.group("schlot", mirror=True); P = lambda x, y, z: V((x, y, z))
    (b0, f0, y0), (b1, f1, y1) = at(0), at(Z1)
    face(k, [P(b0, -y0, 0), P(b0, y0, 0), P(b1, y1, Z1), P(b1, -y1, Z1)], (-1, 0, .2)); face(k, [P(f0, -y0, 0), P(f0, y0, 0), P(f1, y1, Z1), P(f1, -y1, Z1)], (1, 0, 0))
    for s in (1, -1): face(k, [P(b0, s * y0, 0), P(f0, s * y0, 0), P(f1, s * y1, Z1), P(b1, s * y1, Z1)], (0, s, .1))
    # six courses of armour round the back; each ends in a slanting edge on the sides
    rows = [0., 1.98, 3.92, 5.86, 7.80, 9.95, Z1 - .30]; ends = [(-6.35, -7.0), (-6.0, -6.6), (-5.75, -6.35), (-5.2, -5.8), (-4.9, -5.45), (-4.35, -5.25)]
    for i, (z0, z1) in enumerate(zip(rows, rows[1:])):
        z0, z1 = z0 + (.10 if i else 0), z1 - .10; (B0, _, Y_), (B1, _, Y2) = at(z0), at(z1); e0, e1 = ends[i]; q = [[P(e0, s * Y_, z0), P(B0, s * Y_, z0), P(B1, s * Y2, z1), P(e1, s * Y2, z1)] for s in (1, -1)]
        skin3(k, q, .32, BEULEN.get(i, ()))
        # a course's bolts, and on the second one the yellow marked plate at its front end (as the original has it)
        o, u = out3([q[0][0], q[0][1], q[1][1], q[1][0]], .32), out3([q[0][3], q[0][2], q[1][2], q[1][3]], .32 * .62)
        for s, a, b in ((1, 0, 1), (-1, 3, 2)):
            S, w, hh = flat_on(o[b], o[a], u[a], u[b], (0, s, 0)); hin, vor = [((p[0] + v[0]) / 2, hh / 2) for p, v in ((w[0], w[3]), (w[1], w[2]))]; d = 1 if hin[0] > vor[0] else -1
            if i == 1: armour(k, S, [w[1], (w[1][0] + d * 1.35, w[1][1]), (w[2][0] + d * 1.35, w[2][1]), w[2]], h=.07, mat="yellow", gap=.10, h0=-.04, wh=.03); bolt(k, S, vor[0] + d * .68, vor[1], .085, .07)
            else: bolt(k, S, vor[0] + d * .55, vor[1], .085, 0)
            bolt(k, S, hin[0] - d * .55, hin[1], .085, 0)
        S, w, hh = flat_on(o[1], o[2], u[2], u[1], (-1, 0, 0))
        for e in (-1, 1): bolt(k, S, e * ((w[1][0] + w[2][0]) / 2 - .55), hh / 2, .085, 0)
        if i == 3: patch = S
    # red armour in front of them
    for s in (1, -1):
        F, h0, h1, H = wall_frame(P(b0, s * y0, 0), P(f0, s * y0, 0), P(f1, s * y1, Z1), P(b1, s * y1, Z1), (0, s, .1)); m = (b0 + f0) / 2; X = lambda x: x - m; c = H / Z1
        area = [(X(-7.3), .0), (h0, .0), (X(F1), (Z1 - .3) * c), (X(-5.55), (Z1 - .3) * c)]; courses(k, F, area, [[], [], []], [0, 3.6 * c, 8.15 * c, (Z1 - .3) * c], h=.15, gap=.045, bolts=0)
        for x, z in ((-3.0, 8.6), (-3.0, 12.1), (-4.1, 12.1), (-3.0, 3.2), (-3.05, 7.7), (-3.0, .5)): bolt(k, F, X(x), z * c, .085, .15)
        # the fin: a box that leans on the wall, in five courses of the same armour
        fx0, fx1 = -4.46, -3.57; prof = [(4.26, 0.), (6.01, 0.), (4.70, 5.60), (3.27, 7.2)]
        k.loft([[P(x, s * y, z) for y, z in prof] for x in (fx0 + .10, fx1 - .10)], "black", wh=.02, hide=(3,)); lerp = lambda z: 6.01 + (4.70 - 6.01) * z / 5.6; zs = [0, 1.15, 2.30, 3.45, 4.55, 5.60]
        for i, (a, b) in enumerate(zip(zs, zs[1:])):
            a, b = a + (.05 if i else 0), b - .05; k.loft([[P(x, s * y, z) for x, y in ((fx0, lerp(z) - 1.2), (fx0, lerp(z) + .06), (fx1, lerp(z) + .06), (fx1, lerp(z) - 1.2))] for z in (a, b)], "extra", cap0=i > 0, wh=.05, hide=(3,))
        k.loft([[P(x, s * y, z) for y, z in ((4.76, 5.65), (3.25, 7.34), (3.05, 6.9), (4.4, 5.3))] for x in (fx0, fx1)], "extra", wh=.05, hide=(2,))
        # two pipes out of the ground into the wall, between the armour and the fin
        for x, z, r in ((-5.42, 5.0, .27), (-4.84, 3.7, .21)):
            yw = lambda z: at(z)[2]; pipe(k, [P(x, s * (y0 + .55), .04), P(x, s * (yw(z) + .62), z), P(x, s * (yw(z) - .2), z)], r, "gun", n=10, bend=.5, seg=3, rings=((0, .30), (0, .68), (1, .45)), cap=(False, False))
    # the mouth: a heavy collar, soot-dark inside
    T = lambda z, d: [P(f1 + d, -y1 - d, z), P(f1 + d, y1 + d, z), P(b1 - d, y1 + d, z), P(b1 - d, -y1 - d, z)]
    k.loft([T(Z1 - .42, .10), T(Z1 - .42, .26), T(Z1 - .02, .26), T(Z1 + .10, .14), T(Z1 + .10, -.30), T(Z1 - .02, -.44)], "gun", cap0=False, cap1=False, wh=.05); k.loft([T(Z1 + .02, -.42), T(Z1 - .95, -.50)], "hole", cap0=False, cap1=False, wh=.01); k.loft([T(Z1 - .95, -.60), T(Z1 + .02, -.52)], "hole", cap0=False, cap1=False, wh=.01, low=False)
    for s in (1, -1):
        for x in (-6.6, -5.1, -3.6): bolt(k, Frame((x, s * (y1 + .26), Z1 - .22), (1, 0, 0), (0, 0, 1), (0, s, 0)), 0, 0, .075, .0)
    # the front, a group of its own and not mirrored: one great calm plate for the emblem (the twin takes it unflipped); the wall below it stands behind the hall's roof
    k.group("flick"); q = [(-1.55, .34), (.05, .30), (.12, 1.38), (-1.20, 1.44), (-1.50, 1.16)]; k.plate(patch, q, .07, "gun", h0=-.05, wh=.025); [bolt(k, patch, a, b, .07, .07) for a, b in ((-1.32, .52), (-.14, .50), (-.10, 1.20), (-1.12, 1.24))]      # one patch on the back, not mirrored
    k.group("stirn")
    F, h0, h1, H = wall_frame(P(f0, -y0, 0), P(f0, y0, 0), P(f1, y1, Z1), P(f1, -y1, Z1), (1, 0, 0)); courses(k, F, [(-h0, 0), (h0, 0), (h1 + .04, Z1 - .3), (-h1 - .04, Z1 - .3)], [[0], [], []], [0, 4.2, 7.9, Z1 - .3], h=.15, gap=.045, bolts=.085)


N3 = [V((0, 1, .14)), V((-1, 1, .2)), V((-1, -1, .2)), V((0, -1, .14))]; out3 = lambda P, d: [p + v * d for p, v in zip(P, N3)]
# dents in the courses' lower edges, on the sides: a dent = (place along the side 0 front .. 1 back, half its width in m, how far it is bent up, in)
BEULEN = {1: ((.70, .42, .20, .13),), 3: ((.36, .30, .15, .10),), 4: ((.74, .36, .17, .12),)}


def flat_on(a, b, c, d, out):
    """wall() with its frame's normal turned to the side of out"""
    S, w, h = wall(a, b, c, d); return (S if S.n.dot(V(out)) > 0 else Frame(S.o, S.u, S.v, -S.n)), w, h


def skin3(k, q, h, dents=()):
    """a course of armour folded round the back, thicker at its lower edge, as roof tiles lie; the piece is mirrored, so dents lie on the sides only, where one never sees both"""
    o = [q[0][0], q[0][1], q[1][1], q[1][0]]; u = [q[0][3], q[0][2], q[1][2], q[1][3]]; R = [out3(o, -.05), out3(o, h), out3(u, h * .62), out3(u, -.05)]; st = [(0, 0., 0., 0.)]      # the points round the course: its four corners, and four for every dent
    for i, D in ((0, dents), (1, ()), (2, [(1 - t, *r) for t, *r in dents])):
        l = (o[i + 1] - o[i]).length; e = 1 if i == 0 else -1
        for t, w, up, ein in sorted(D): st += [(i, t - w / l, 0., 0.), *sorted([(i, t - e * .25 * w / l, up, ein), (i, t + e * .35 * w / l, up * .8, ein * .8)]), (i, t + w / l, 0., 0.)]
        st.append((i, 1., 0., 0.))
    pts = []
    for j, r in enumerate(R):
        for i, t, up, ein in st: p = r[i].lerp(r[i + 1], t) + (V((0, 0, up)) if j < 2 else V()) - (N3[i].lerp(N3[i + 1], t) * ein if j == 1 else V()); pts.append(V((p.x, p.y, max(p.z, 0.))))
    n = len(st); f = [(r * n + i, r * n + i + 1, (r + 1) % 4 * n + i + 1, (r + 1) % 4 * n + i) for r in range(4) for i in range(n - 1)] + [(0, n, 2 * n, 3 * n), (n - 1, 2 * n - 1, 3 * n - 1, 4 * n - 1)]
    k.solid(pts, f, "extra", hide=range(3 * (n - 1), 4 * (n - 1)), wh=.055, fold=0)


main("military-factory-1-chimney-hand", "bau-military-factory/schlot", build)
