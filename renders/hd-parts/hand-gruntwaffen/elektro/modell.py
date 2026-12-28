"""The electric charge of Grunt 1 and 2 by hand, round its node: a three-sided housing, a barrel of glowing coils, three prongs round a glowing core. x forward. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *


def sec(x, zt, w, zb, c=.08):
    """the housing's section: a triangle with cut corners; sides: 0 right slope, 1 its lower edge, 2 bottom, 3, 4 left slope, 5 ridge"""
    P = [(c * .8, zt), (w, zb + c), (w - c * .8, zb)]; return [V((x, y, z)) for y, z in P + [(-y, z) for y, z in reversed(P)]]


def build(k):
    k.group("gun", mirror=True); g = lambda p, q, f: V(p).lerp(V(q), f); Z0 = -.045
    R = [sec(-.88, .13, .17, -.19), sec(-.62, .44, .44, -.32), sec(.34, .21, .25, -.21), sec(.42, .13, .18, -.17)]; k.loft(R, "black", cap1=False, wh=.018)
    A, C = R[1], R[2]
    for i, s in ((0, 1), (4, -1)):      # the pale side plates with the original's two racks
        n = [A[i], A[(i + 1) % 6], C[(i + 1) % 6], C[i]]; top0, bot0, bot1, top1 = n if s > 0 else (n[1], n[0], n[3], n[2]); P = lambda u, v: g(g(bot0, bot1, u), g(top0, top1, u), v); N = (P(1, 0) - P(0, 0)).cross(P(0, 1) - P(0, 0)).normalized(); N = N if N.y * s > 0 else -N
        def bar(u0, u1, v0, v1, h0, h, mat, **kw): q = [P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)]; k.loft([[p + N * h0 for p in q], [p + N * h for p in q]], mat, **{"cap0": False, "low": False, "wh": .005, **kw})
        bar(.015, .985, .02, .98, -.02, .040, "steel", low=True, wh=.012)
        bar(.07, .385, .46, .93, .02, .044, "hole", wh=.003); bar(.385, .89, .80, .93, .02, .044, "hole", wh=.003); bar(.06, .375, .08, .36, .02, .048, "gun", wh=.008)      # they step round the arm's seat
        for j in range(7): u = .085 + j * .112; bar(u, u + .066, .50 if j < 3 else .83, .955, .02, .062, "steel", low=True, wh=.007)
        for j in range(4): u = .085 + j * .072; bar(u, u + .036, .12, .32, .04, .060, "steel", wh=.005)
        for u, v in ((.045, .43), (.955, .43), (.955, .10), (.955, .88)): p = P(u, v); k.tube(p + N * .02, p + N * .056, .017, "steel", n=6, low=False, wh=.003)
    wrap(k, at(A, C, .02), at(A, C, .98), (1, 2, 3), .032, "gun", inset=.008, wh=.012); wrap(k, at(A, C, .02), at(A, C, .98), (5,), .036, "gun", inset=.004, wh=.010); wrap(k, R[0], R[1], range(6), .026, "gun", inset=.014, wh=.012)
    F = B.Frame((-.88, 0, -.06), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); disc(k, F, 0, -.01, .095, .045, "steel", n=12, wh=.010); disc(k, F, 0, -.01, .055, .055, "hole", n=12, low=False, wh=.002)
    for y in (-.345, .345): k.loft([octo(-.215, .225, -.23, .17, y * .2, .07), octo(-.215, .225, -.23, .17, y, .07)], "gun", cap0=False, wl=.014, wh=.014)      # the seat of the arm, on both sides
    for s in (1, -1): F = B.Frame((.005, s * .345, -.03), (1, 0, 0), (0, 0, 1), (0, s, 0)); hoop(k, F, 0, 0, .095, .145, .024, "steel", n=20, wh=.006); disc(k, F, 0, 0, .10, .010, "black", n=20, low=False, wh=.003); disc(k, F, 0, 0, .045, .030, "steel", n=10, low=False, wh=.006)

    # barrel: glowing core in a cage of rings and rails
    r = lambda q, x: ringx(q, x, 0, Z0, 12); k.loft([r(.165, .40), r(.165, .47), r(.142, .53)], "steel", cap0=False, wh=.010); k.loft([r(.098, .50), r(.098, .92)], "lamp", cap0=False, cap1=False, wh=.003)
    for i in range(4): x = .555 + i * .088; k.loft([r(.095, x), r(.143, x + .006), r(.143, x + .048), r(.095, x + .054)], "extra", cap0=False, cap1=False, wh=.006); [k.loft([r(.137, x + .010 + j * .014), r(.151, x + .012 + j * .014), r(.151, x + .018 + j * .014), r(.137, x + .020 + j * .014)], "extra", cap0=False, cap1=False, low=False, wh=.003) for j in range(3)]
    for a in (90, 210, 330):
        d, e = V((0, math.cos(math.radians(a)), math.sin(math.radians(a)))), V((0, -math.sin(math.radians(a)), math.cos(math.radians(a)))); O = V((0, 0, Z0)); k.loft([[O + V((x, 0, 0)) + d * q + e * w for q, w in ((.08, -.026), (.158, -.026), (.158, .026), (.08, .026))] for x in (.50, .93)], "black", cap0=False, cap1=False, wh=.006)
    k.loft([r(.13, .89), r(.170, .905), r(.170, .985), r(.115, 1.03)], "steel", cap0=False, wh=.010)

    # prongs: dark three-sided claws with pale outer plates, glowing bars through them, their inside alight
    O = V((0, 0, Z0))
    for a in (30, 150, 270):
        d, e = V((0, math.cos(math.radians(a)), math.sin(math.radians(a)))), V((0, -math.sin(math.radians(a)), math.cos(math.radians(a)))); p = lambda x, q, w: O + V((x, 0, 0)) + d * q + e * w
        L = ((.93, .135, .085, .075), (1.29, .290, .205, .060), (1.63, .125, .030, .040)); k.loft([[p(x, q, -w), p(x, q, w), p(x + (.03 if i == 0 else 0), q - t, w * .86), p(x + (.03 if i == 0 else 0), q - t, -w * .86)] for i, (x, q, w, t) in enumerate(L)], "black", wh=.010)
        a0, b0, a1, b1, a2, b2 = (p(x, q, s * w) for x, q, w, t in L for s in (-1, 1)); k.skin([[a0, b0, b1, a1], [a1, b1, b2, a2]], .024, "steel", inset=.012, out=d, wh=.009)
        for (u0, v0), (u1, v1), n in (((a0, b0), (a1, b1), 3), ((a1, b1), (a2, b2), 3)):
            m = (v0 - u0).cross(u1 - u0).normalized(); m = m if m.dot(d) > 0 else -m
            for i in range(n):
                f0, f1 = .16 + i * .27, .30 + i * .27; q = [g(g(u0, u1, f), g(v0, v1, f), t) for f, t in ((f0, .20), (f0, .80), (f1, .80), (f1, .20))]; k.loft([[c - m * .01 for c in q], [c + m * .030 for c in q]], "lamp", cap0=False, low=False, wh=.004)
        for (x0, q0, w0, t0), (x1, q1, w1, t1) in zip(L, L[1:]):      # the inside
            q = [p(x0, q0 - t0, -w0 * .86), p(x0, q0 - t0, w0 * .86), p(x1, q1 - t1, w1 * .86), p(x1, q1 - t1, -w1 * .86)]; c = sum(q, V()) / 4; m = (q[1] - q[0]).cross(q[3] - q[0]).normalized(); m = -m if m.dot(d) > 0 else m; q = [c + (v - c) * .84 for v in q]; k.loft([[v - m * .015 for v in q], [v + m * .004 for v in q]], "hole", cap0=False, low=False, wh=.003)
            for j in range(4): f0, f1 = .03 + j * .25, .19 + j * .25; b = [g(q[0], q[3], f0), g(q[1], q[2], f0), g(q[1], q[2], f1), g(q[0], q[3], f1)]; k.loft([[v - m * .015 for v in b], [v + m * .012 for v in b]], "lamp", cap0=False, low=False, wh=.003)      # rungs of light on black
    k.loft([r(.060, 1.02), r(.060, 1.10), r(.085, 1.16), r(.085, 1.24), r(.040, 1.32)], "lamp", cap0=False, wh=.006); k.loft([r(.066, 1.06), r(.084, 1.07), r(.084, 1.10), r(.066, 1.11)], "gun", cap0=False, cap1=False, wh=.004)


main("grunt-electric-hand", "hand-gruntwaffen/elektro", build, edge=.020, ao=.22)
