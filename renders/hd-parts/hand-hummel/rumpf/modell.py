"""The bumblebee's hull: fat breast with a closed hump, eight yellow collar plates, round head, striped abdomen, four ribbed arms, closed weapon places. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-hummel")
from hummel import *
T = [egg(0, -.95, 2.60, 2.60, 2.72), egg(0, -.35, 2.88, 2.88, 2.98), egg(0, .95, 3.06, 3.06, 3.12), egg(-.12, 2.35, 2.80, 2.98, 2.98), egg(-.45, 3.75, 1.95, 2.62, 2.52), egg(-.95, 4.85, 1.15, 1.85, 1.80), egg(-1.25, 5.45, .45, .95, .95)]
A = [egg(0, -.75, 2.55, 2.55, 2.65), egg(0, -1.30, 2.98, 2.98, 3.06), egg(-.05, -2.40, 3.24, 3.24, 3.32), egg(-.02, -3.55, 3.20, 3.22, 3.28, 4), egg(.12, -4.68, 2.76, 2.84, 2.84, 12), egg(.42, -5.60, 2.10, 2.20, 2.20, 25), egg(.88, -6.22, 1.42, 1.46, 1.50, 45), egg(1.22, -6.45, .90, .90, .94, 70)]
ALL = range(12)


def seg(R, i, f, up=0.): return grow(at(R[i], R[i + 1], f), up)


def breast(a, z):
    """a point of the breast's skin at the angle a (degrees, 0 front, right positive) and height z, on the flat faces"""
    i = next(i for i in range(len(T) - 1) if T[i][0].z <= z <= T[i + 1][0].z); r = at(T[i], T[i + 1], (z - T[i][0].z) / (T[i + 1][0].z - T[i][0].z)); c = V((sum(p.x for p in r) / N, 0, z)); d = V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0))
    for p, q in zip(r, r[1:] + r[:1]):
        e = q - p; D = d.x * e.y - d.y * e.x; w = p - c
        if abs(D) < 1e-9: continue
        t, s = (w.x * e.y - w.y * e.x) / D, (w.x * d.y - w.y * d.x) / D
        if t > 0 and -1e-6 <= s <= 1 + 1e-6: return c + d * t


def body(k):
    k.group("body", mirror=True); k.loft(T, "black", cap0=False, wh=.03, fold=0); k.mid = V((0, 0, 1.5))
    # breast: a dark waist with steel ribs, a red skirt, big calm plates between dark seams
    wrap(k, seg(T, 0, .05), seg(T, 0, .97), ALL, .045, "gun", inset=0, low=False, wh=.014)
    for i in (10, 11, 0, 4, 5, 6):
        F, a, b, h = face(seg(T, 0, .1), seg(T, 0, .9), i); [k.rect(F, -a * .8, a * .8, -h * .75 + j * h * .55, -h * .45 + j * h * .55, .066, "steel", h0=.03, low=False, wh=.010) for j in range(3)]
    for S_ in ((10, 11, 0), (1, 2, 3), (4, 5, 6), (7, 8, 9)): wrap(k, seg(T, 1, .03), seg(T, 1, .97), S_, .060, "red", inset=.028, low=False, wh=.020)
    for S_ in ((10, 11, 0), (1, 2, 3), (7, 8, 9)): wrap(k, seg(T, 2, .02), seg(T, 2, .97), S_, .060, "red", inset=.028, low=False, wh=.020)
    wrap(k, seg(T, 3, .02), seg(T, 3, .95), (9, 10, 11, 0, 1), .045, "gun", inset=.02, low=False, wh=.016)
    # the closed hump: two thick scales that overlap downwards, a yellow edge on each, a dark spine with steel ribs; its rim stands up behind the head
    H = (2, 3, 4, 5, 6, 7, 8); quads = lambda *r: [[a[j], a[(j + 1) % N], b[(j + 1) % N], b[j]] for a, b in zip(r, r[1:]) for j in H]
    k.skin(quads(seg(T, 2, .10, .20), seg(T, 2, .99, .16), seg(T, 3, .40, .13)), .10, "red", inset=.02, h0=-.30, wh=.030); k.skin(quads(seg(T, 3, .26, .30), seg(T, 3, .99, .24), seg(T, 4, .97, .20), seg(T, 5, .97, .16)), .10, "red", inset=.02, h0=-.30, wh=.030)
    k.loft([seg(T, 5, .88, .20), seg(T, 5, 1.0, .20), seg(T, 5, 1.24, .06)], "red", cap0=False, wh=.03, fold=0)      # its crown
    for j in (1, 9): r = [seg(T, 4, .02, .20), seg(T, 4, .97, .20), seg(T, 5, .97, .16)]; k.skin([[a[j], a[(j + 1) % N], b[(j + 1) % N], b[j]] for a, b in zip(r, r[1:])], .10, "red", inset=.02, h0=-.30, wh=.030)      # and round the head's sides
    k.skin(quads(seg(T, 3, .29, .30), seg(T, 3, .39, .288)), .135, "yellow", inset=.03, h0=.05, low=False, wh=.006); k.skin(quads(seg(T, 2, .13, .20), seg(T, 2, .22, .195)), .135, "yellow", inset=.03, h0=.05, low=False, wh=.006)
    F, a, b, h = face(seg(T, 2, .25, .30), seg(T, 2, .95, .26), 5); louvre(k, F, -a * .55, a * .55, -h * .55, h * .35, 5, .0, h=.05, w=.07)
    for i, f0, f1 in ((3, .45, .95), (4, .08, .90)):
        F, a, b, h = face(seg(T, i, f0, .37), seg(T, i, f1, .31), 5); k.rect(F, -.24, .24, -h, h, .014, "gun", h0=-.03, low=False, wh=.008); [k.rect(F, -.17, .17, -h + .06 + j * .27, -h + .22 + j * .27, .036, "steel", h0=-.02, low=False, wh=.010) for j in range(int((2 * h - .1) / .27))]
    for j in (3, 7):      # bolts beside the arms, a small light in each flank
        F, a, b, h = face(seg(T, 2, .25, .30), seg(T, 2, .95, .26), j); k.bolts(F, [(x, y) for x in (-a * .74, a * .74) for y in (-h * .72, h * .72)], r=.045, h=.04); k.rect(F, -.34, .34, -.09, .09, .020, "gun", h0=-.02, low=False, wh=.008); k.rect(F, -.27, .27, -.045, .045, .034, "lamp", h0=0, low=False, wh=.006)
    for j in (1, 9, 3, 7): F, a, b, h = face(seg(T, 1, .03, .05), seg(T, 1, .97, .05), j); k.bolts(F, [(x, y) for x in (-a * .78, a * .78) for y in (-h * .78, h * .78)], r=.045, h=.05)
    # the collar: eight great plates, each standing off at its lower end
    hi = lambda a: 2.10 + 1.30 * (abs(a) / 66) ** 1.8; P = lambda a, z, up: (lambda p: p + V((p.x + .3, p.y, 0)).normalized() * up)(breast(a, z))
    for i in range(8):
        t = (i - 3.5) * 18.8; q = [P(t - 8.7, hi(t) - 1.30, .30), P(t + 8.7, hi(t) - 1.30, .30), P(t + 8.1, hi(t), .14), P(t - 8.1, hi(t), .14)]; c = sum(q, V()) / 4; v = (q[2] + q[3] - q[0] - q[1]) / 2; a, b, h = (q[1] - q[0]).length / 2, (q[2] - q[3]).length / 2, v.length / 2
        F = B.Frame(c, (q[1] - q[0]).normalized(), v.normalized(), c - V((-.5, 0, 1.5))); k.plate(F, [(-a, -h), (a, -h), (b, h), (-b, h)], .10, "yellow", h0=-.10, taper=.02, wh=.026); k.bolts(F, [(-a * .78, -h * .82), (a * .78, -h * .82), (-b * .74, h * .80), (b * .74, h * .80)], r=.046, h=.125)
    for s in (1, -1):
        g = same if s > 0 else m; mount(k, g(GUN), X, .52, .95)      # the places of the cannons in the breast
        # arms: a dark octagon with a yellow ring on the shoulder, a thick ribbed hose, the round hub the engine turns on
        for name, p, r, f, n, y in (("r_turbine", ((.62, 2.40, .72), (1.15, 3.75, 1.00), (2.0, 2.90, -.9), (2.0, 3.85, -.9)), .86, .10, 9, 3.55), ("r_wing", ((-1.15, 1.95, 2.75), (-1.40, 3.00, 3.05), (-2.05, 2.75, 3.15), (-2.05, 3.70, 3.15)), .92, .06, 7, 3.42)):
            p = [V(q) for q in p]; d = (p[1] - p[0]).normalized(); o = curve3(p, f); u = lambda q, x: [g(v) for v in ax8(o, d, r * q, x)]
            k.loft([u(1.0, -.35), u(1.0, .16), u(.90, .24), u(.72, .24), u(.68, .10)], "gun", cap0=False, cap1=False, wh=.020, fold=0); k.loft([u(.91, .20), u(.91, .268), u(.76, .268), u(.76, .20)], "yellow", cap0=False, cap1=False, low=False, wh=.010, fold=0); k.loft([u(.74, .06), u(.74, .12)], "hole", cap0=False, hide=range(8), wh=.003)
            ribbed(k, [g(q) for q in p], .50, .60, n, seg=n - 2); c = PODS[name]; w = lambda q, y_: [g(V((c.x + q * math.cos(2 * math.pi * i / 12), y_, c.z + q * math.sin(2 * math.pi * i / 12)))) for i in range(12)]
            k.loft([w(.66, y), w(.80, y + .07), w(.80, y + .31), w(.74, y + .38), w(.74, y + .57)], "gun", cap0=False, cap1=False, wh=.020); k.loft([w(.79, y + .11), w(.84, y + .13), w(.84, y + .23), w(.79, y + .25)], "steel", cap0=False, cap1=False, low=False, wh=.010)


def ab(k):
    k.group("ab", mirror=True); R = [[p - AB for p in r] for r in A]; k.mid = V((0, 0, -2)); k.loft(R, "black", cap0=False, cap1=False, wh=.03, fold=0)
    for i, f0, f1, mat, h in ((0, .05, .95, "red", .055), (1, .04, .90, "gun", .040), (2, .0, .93, "yellow", .065), (3, .0, .94, "gun", .040), (4, .0, .96, "red", .090), (5, .02, .40, "gun", .080), (5, .48, .94, "yellow", .095), (6, .02, .90, "gun", .110)):
        if mat == "red": [wrap(k, seg(R, i, f0), seg(R, i, f1), S_, h, mat, inset=.026, low=False, wh=.020) for S_ in ((10, 11, 0), (1, 2, 3), (4, 5, 6), (7, 8, 9))]
        else: wrap(k, seg(R, i, f0), seg(R, i, f1), ALL, h, mat, inset=0, low=False, wh=.018)
    for j in range(12):
        F, a, b, h = face(seg(R, 2, .0), seg(R, 2, .93), j); k.bolts(F, [(0, h * .80), (0, -h * .80)], r=.040, h=.085); F, a, b, h = face(seg(R, 4, .0), seg(R, 4, .96), j); k.bolts(F, [(0, h * .80)], r=.040, h=.112)
    for j in (4, 6): F, a, b, h = face(seg(R, 1, .04), seg(R, 1, .90), j); louvre(k, F, -a * .55, a * .55, -h * .45, h * .45, 4, .042, h=.034, w=.06)
    F, a, b, h = face(seg(R, 3, .0), seg(R, 3, .94), 5); k.rect(F, -.36, .36, -.12, .12, .056, "steel", h0=.02, low=False, wh=.012); k.rect(F, -.28, .28, -.055, .055, .068, "lamp", h0=.03, low=False, wh=.006)
    # places at both sides: an octagonal seat, its lid upwards, on a dark bracket out of the black band
    for s in (1, -1):
        g = same if s > 0 else m; o = AUTO - AB; mount(k, g(o), Z, .56, .52); q = lambda y, w, z0, z1: [g(V((o.x + a * w, y, o.z + b))) for a, b in ((-1, z0), (1, z0), (1, z1), (-1, z1))]
        k.loft([q(2.75, .66, -1.45, -.10), q(3.84, .44, -.60, -.12)], "gun", cap0=False, wh=.020, fold=0); k.loft([q(3.36, .58, -1.02, -.05), q(3.50, .55, -.92, -.05)], "yellow", cap0=False, low=False, wh=.010)
    # the sting's seat
    o = STING - AB; k.mid = o - X * .5; q = lambda f, x: ax8(o, X, f, x); k.loft([q(.70, -1.05), q(.86, -.55), q(.86, -.30), q(.84, -.10), q(.74, .0), q(.52, .0), q(.50, -.14)], "gun", cap0=False, cap1=False, wh=.020, fold=0); k.loft([q(.54, -.20), q(.54, -.115)], "hole", cap0=False, wh=.003)
    k.loft([q(.83, -.28), q(.875, -.26), q(.875, -.15), q(.83, -.13)], "yellow", cap0=False, cap1=False, low=False, wh=.010); k.bolts(B.Frame(o, Y, Z, X), [(.63 * math.cos(math.pi * (i + .5) / 4), .63 * math.sin(math.pi * (i + .5) / 4)) for i in range(8)], r=.036, h=.02); hoop(k, B.Frame(o - X * .13, Y, Z, X), 0, 0, .18, .32, .05, "steel", n=20, low=False, wh=.010)


def head(k):
    k.group("head", mirror=True); t = math.radians(21); D, U = V((math.cos(t), 0, -math.sin(t))), V((math.sin(t), 0, math.cos(t))); PR = ((0, 1.), (.62, .86), (1., .28), (.95, -.36), (.56, -.82), (0, -.90), (-.56, -.82), (-.95, -.36), (-1., .28), (-.62, .86))
    S = [[D * d + U * (u + hz * b) + Y * (hy * a) for a, b in PR] for d, u, hy, hz in ((-1.9, .0, 1.45, 1.15), (-.95, .06, 1.92, 1.48), (.35, .0, 1.90, 1.36), (1.32, -.16, 1.42, 1.02), (1.98, -.34, .82, .62))]
    k.loft(S, "black", cap0=False, wh=.026, fold=0); k.mid = V((0, 0, 0))
    def G(i, s, v): n = min(int(s), 3); a, b = S[n][i].lerp(S[n + 1][i], s - n), S[n][(i + 1) % 10].lerp(S[n + 1][(i + 1) % 10], s - n); return a.lerp(b, v)      # side i, s along the head (0..4), v across the side
    def strip(i, Q, h, mat, fl, **kw): k.skin([[G(i, a[0], fl(a[1])), G(i, b[0], fl(b[1])), G(i, b[0], fl(b[2])), G(i, a[0], fl(a[2]))] for a, b in zip(Q, Q[1:])], h, mat, low=False, **kw)      # Q: (s, v on one edge, v on the other)
    # the crown runs over both halves in three great plates with narrow seams, a yellow edge behind
    for s0, s1, mat in ((.10, .92, "yellow"), (1.0, 2.55, "red"), (2.62, 3.95, "red")): c = [s0] + [q for q in (1., 2., 3.) if s0 < q < s1] + [s1]; k.skin([[G(i, a, 0), G(i, b, 0), G(i, b, 1), G(i, a, 1)] for i in (9, 0) for a, b in zip(c, c[1:])], .055, mat, inset=.014, low=False, wh=.022)
    up, dn = (lambda v: v), (lambda v: 1 - v)
    for i, fl in ((1, up), (8, dn)):
        strip(i, [(.10, .02, .98), (.92, .02, .98)], .050, "yellow", fl, inset=.012, wh=.016); strip(i, [(1.0, .02, .98), (2., .02, .98), (3., .02, .98), (3.95, .02, .98)], .050, "red", fl, inset=.012, wh=.022)
        # the glowing eye falls towards the nose, a narrow stripe above it; both in dark beds
        strip(i, [(1.30, .30, .62), (2., .47, .90), (3., .72, .985), (3.62, .90, .985)], .058, "gun", fl, inset=0, wh=.008); strip(i, [(1.44, .40, .60), (2., .54, .84), (3., .77, .94), (3.46, .89, .945)], .070, "lamp", fl, inset=0, h0=.02, wh=.008)
        strip(i, [(1.62, .10, .26), (2., .16, .33), (3., .38, .56), (3.12, .42, .56)], .058, "hole", fl, inset=0, wh=.008); strip(i, [(1.74, .15, .25), (2., .19, .295), (2.95, .40, .50)], .070, "lamp", fl, inset=0, h0=.02, wh=.006)
    for i, fl in ((2, up), (7, dn)):      # cheeks
        strip(i, [(.10, .03, .97), (.92, .03, .97)], .045, "gun", fl, inset=.012, wh=.016); strip(i, [(1.0, .03, .97), (2., .03, .97), (2.55, .03, .97)], .055, "red", fl, inset=.012, wh=.022); strip(i, [(2.62, .03, .97), (3., .03, .97), (3.95, .03, .97)], .055, "red", fl, inset=.012, wh=.022)
        for s_ in (1.12, 2.44, 2.74, 3.80):
            for v in (.18, .82): p = G(i, s_, fl(v)); n = (G(i, s_ + .05, .5) - G(i, s_, .5)).cross(G(i, s_, 1) - G(i, s_, 0)).normalized(); n = n if n.dot(p) > 0 else -n; k.tube(p, p + n * .075, .036, "steel", n=6, r2=.032, low=False, wh=.006)
    for i, fl in ((3, up), (6, dn)): strip(i, [(.15, .03, .97), (1., .03, .97), (1.45, .03, .97)], .045, "gun", fl, inset=.012, wh=.016); strip(i, [(1.55, .03, .97), (2., .03, .97), (3., .03, .97), (3.95, .03, .97)], .045, "gun", fl, inset=.012, wh=.016)
    # the snout: a steel grille; the family's eye box stands on it; below it the place of the automatic gun
    F = B.Frame(sum(S[4], V()) / 10, Y, U, D); k.plate(F, [(a * .74, b * .56) for a, b in PR], .035, "gun", h0=-.02, low=False, wh=.014); [k.rect(F, -.50, .50, -.44 + j * .13, -.37 + j * .13, .060, "steel", h0=.02, low=False, wh=.010) for j in range(3)]
    mount(k, CHIN - HEAD, X, .46, 1.25)


def build(k): body(k); ab(k); head(k)


k = B.Kit("administrator-4-boss-hand", W + "hand-hummel/rumpf/bau/"); k.mid = V((0, 0, 0)); build(k); k.run(int(sys.argv[sys.argv.index("--") + 1]), ext=.13, dist=.24, ao=.42, edge=.036)
