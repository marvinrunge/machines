"""The Widow's abdomen by hand (widow-c.png): a truly round body on a collar, few large curved plates on it, two raised steel bands, the yellow hourglass on both flanks (the machine's own mark). In the body's space. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
XC, ZC, AX, RY, RZ, T0 = -3.32, 1.24, 2.12, 1.86, 1.76, .40      # the egg's middle, half axes, where the collar cuts it in front (angle from the front pole)
PL = .055      # the plates stand this far above the dark body


def Q(t, a, h=0.):
    """a point of the skin: t from the front pole (0) to the back (pi), a round it in degrees (0 to the right, 90 on top), h above it"""
    a = math.radians(a); p = V((math.cos(t) * AX, math.sin(t) * math.cos(a) * RY, math.sin(t) * math.sin(a) * RZ)); n = V((p.x / AX ** 2, p.y / RY ** 2, p.z / RZ ** 2)).normalized(); p.z += .10 * math.sin(t) ** 2 * 0; return V((XC, 0, ZC)) + p + n * h


def patch(k, t0, t1, a0, a1, h, mat, da=6., dt=.075, wh=.016, edge=None):
    """a curved plate between the angles; edge(f) moves its two ends round the body, f along its length"""
    nt, na = max(2, math.ceil((t1 - t0) / dt)), max(2, math.ceil((a1 - a0) / da)); full = a1 - a0 >= 359.9; m = na if full else na + 1; g = lambda i, j, z: Q(t0 + (t1 - t0) * i / nt, a0 + (a1 - a0) * j / na, z)
    pts = [g(i, j, z) for z in (h, -.05) for i in range(nt + 1) for j in range(m)]; n = (nt + 1) * m; v = lambda i, j: i * m + j % m; F = []
    for i in range(nt):
        for j in range(na): q = (v(i, j), v(i, j + 1), v(i + 1, j + 1), v(i + 1, j)); F += [q, tuple(x + n for x in q[::-1])]
    rim = [((0, j), (0, j + 1)) for j in range(na)] + [((nt, j + 1), (nt, j)) for j in range(na)] + ([] if full else [((i + 1, 0), (i, 0)) for i in range(nt)] + [((i, na), (i + 1, na)) for i in range(nt)])
    for a, b in rim: a, b = v(*a), v(*b); F.append((b, a, a + n, b + n))
    k.solid(pts, F, mat, low=False, wh=wh, soft=lambda a, b: True)


def mark(k, t, a, w, h, z, mat, s0=0., s1=1., wide=0., n=10):
    """one half of an hourglass on the skin, its tip at (t, a), h high (metres, up or down by its sign), w half its width at the end; from s0 to s1 of its height"""
    r = math.sin(t) * (RY + RZ) / 2; f = lambda s: (w * s + wide); pts = []; m = 4
    for lay in (z, -.02):
        for i in range(n + 1):
            s = s0 + (s1 - s0) * i / n
            for j in range(m + 1): pts.append(Q(t + (2 * j / m - 1) * f(s) / AX, a + math.degrees(h * s / r), lay))
    N = (n + 1) * (m + 1); v = lambda i, j: i * (m + 1) + j; F = []
    for i in range(n):
        for j in range(m): q = (v(i, j), v(i, j + 1), v(i + 1, j + 1), v(i + 1, j)); F += [q, tuple(x + N for x in q[::-1])]
    for a_, b_ in [((0, j), (0, j + 1)) for j in range(m)] + [((n, j + 1), (n, j)) for j in range(m)] + [((i + 1, 0), (i, 0)) for i in range(n)] + [((i, m), (i + 1, m)) for i in range(n)]: a_, b_ = v(*a_), v(*b_); F.append((b_, a_, a_ + N, b_ + N))
    k.solid(pts, F, mat, low=False, wh=.006, soft=lambda a, b: True)


T1, T2 = 1.02, 2.28      # the two steel bands
TE = 2.78                # where the tail's ring sits


def build(k):
    k.group("leib", mirror=True); R = lambda t, h, n: [Q(t, 360 * i / n, h) for i in range(n)]; n = 26; b = .052
    # the game's mesh: one round skin at the plates' height, the bands raised on it
    L = [(T0, -.02), (T0 + .02, PL)] + [(t, PL) for t in (.58, .78)] + [(T1 - b, PL), (T1 - b + .015, PL + .035), (T1 + b - .015, PL + .035), (T1 + b, PL)] + [(t, PL) for t in (1.38, 1.65, 1.92)] + [(T2 - b, PL), (T2 - b + .015, PL + .035), (T2 + b - .015, PL + .035), (T2 + b, PL)] + [(2.46, PL), (2.62, PL), (TE, PL)]
    k.loft([R(t, h + .012, n) for t, h in L], "black", cap0=False, high=False)
    # the fine one: a dark round body, the plates on it
    k.loft([R(T0 + (TE - T0) * i / 36, 0, 72) for i in range(37)], "black", cap0=False, low=False, soft=lambda a, b: True, wh=.004)
    g = .020; d = 1.6
    patch(k, T0 + .01, T1 - b - g, 0 + d, 180 - d, PL, "red"); patch(k, T0 + .01, T1 - b - g, 180 + d, 360 - d, PL, "gun")      # the front ring: red above, dark below
    for t in (T1, T2): patch(k, t - b, t + b, 0, 360, PL + .035, "steel", da=5., dt=.05, wh=.018)
    for a0, a1, m in ((62, 118, "red"), (-32, 58, "red"), (122, 212, "red"), (216, 324, "gun")): patch(k, T1 + b + g, T2 - b - g, a0, a1, PL, m)      # the middle: one plate on the back, a big one on each flank, the dark belly
    patch(k, T1 + b + g + .10, T2 - b - g - .10, 86.5, 93.5, PL + .014, "gun", da=3.5)
    patch(k, T2 + b + g, TE - .03, 0 + d, 180 - d, PL, "red"); patch(k, T2 + b + g, TE - .03, 180 + d, 360 - d, PL, "gun")
    for t in (T1, T2):      # bolts on the bands
        for a in range(15, 360, 30): p, q = Q(t, a, PL + .025), Q(t, a, PL + .058); k.tube(p, q, .030, "steel", n=6, r2=.026, low=False, wh=.005)
    for t0, t1, l in ((T1 + b + g + .07, T2 - b - g - .07, (66, 114, -27, 53, 127, 207)), (T0 + .10, T1 - b - g - .07, (8, 172)), (T2 + b + g + .07, TE - .12, (10, 170))):
        for a in l:
            for t in (t0, t1): k.tube(Q(t, a, PL - .01), Q(t, a, PL + .024), .032, "steel", n=6, r2=.027, low=False, wh=.005)
    # the hourglass on both flanks: a dark ground a little wider, the yellow glass on it
    tm, am = (T1 + T2) / 2 - .01, 14
    for a, s in ((am, 1), (180 - am, -1)):
        for h in (.78, -.78): mark(k, tm, a, .47, s * h, PL + .005, "black", 0, 1.10, wide=.085); mark(k, tm, a, .47, s * h, PL + .014, "yellow", .0, 1.0, wide=.030)
    # the tail: a steel hoop, a dark cone with three spinnerets
    c = sum(R(TE, 0, 24), V()) / 24; F = B.Frame(c, (0, 1, 0), (0, 0, 1), (-1, 0, 0)); r0 = math.sin(TE) * (RY + RZ) / 2
    for lo, n_ in ((True, 16), (False, 48)): hoop(k, F, 0, 0, r0 * .62, r0 * 1.10, .15, "steel", h0=-.05, n=n_, low=lo, high=not lo, wh=.020); disc(k, F, 0, 0, r0 * .68, .10, "gun", h0=-.02, n=n_, low=lo, high=not lo, wh=.010)
    for i in range(3): t = math.radians(90 + 120 * i); o = F(math.cos(t) * .20, math.sin(t) * .20, .08); k.tube(o, o + V((-.24, 0, 0)), .115, "steel", n=8, r2=.075, cap0=False, wh=.012); q = o + V((-.245, 0, 0)); k.tube(q, q + V((-.004, 0, 0)), .046, "hole", n=12, low=False, wh=.001)
    # the collar in front, round the bellows
    C = [Q(T0 - .02, 360 * i / 24, 0) for i in range(24)]; c = sum(C, V()) / 24; r1 = math.sin(T0) * (RY + RZ) / 2; K_ = lambda n, x, r: [c + V((x, math.cos(2 * math.pi * i / n) * r, math.sin(2 * math.pi * i / n) * r)) for i in range(n)]
    for lo, n_ in ((True, 24), (False, 72)): k.loft([K_(n_, x, r1 * f) for x, f in (((-.10, 1.14), (.15, 1.14), (.15, .96)) if lo else ((-.10, 1.12), (.06, 1.16), (.16, 1.10), (.16, .98), (.02, .94)))], "steel", cap0=False, cap1=False, low=lo, high=not lo, wh=.018)
    k.loft([K_(24, .0, r1 * .97), K_(24, .03, r1 * .97)], "black", cap0=False, wh=.004)


# as grunt_kit.main, with a longer reach: the round skin stands further from the flat faces of the game's mesh
k = B.Kit("aggressor-6-assassin-abdomen-hand", W + "hand-harvester/wleib/bau/"); k.mid = V((XC, 0, ZC)); build(k); k.run(int(sys.argv[sys.argv.index("--") + 1]), ext=.085, dist=.17, ao=.34, edge=.030)
