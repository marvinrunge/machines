"""The Thresher's leg by hand after the Reaper's (hand-reaper/bein): half as thick again for its length, and its mark, two steel-rimmed shields on every shin (thresher-b.png). All four legs wear it.
x runs back towards the hip in both, the shin's x along the leg, its z outwards. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
sys.path.insert(0, W + "hand-reaper"); from rteile import vent
sys.path.insert(0, W + "hand-thresher"); from tteile import rimmed
TH = [(-.04, -.06, .12, .20, .14, .12, -.55), (-.90, -.12, .20, .34, .17, .16, -1.25), (-1.60, -.18, .36, .52, .18, .20, -1.46), (-1.92, -.20, .52, .68, .19, .20, -1.45), (-3.05, -.22, .76, .88, .20, .27, -1.20), (-3.25, -.28, .69, .80, .19, .26, -.98)]
SH = [(-.14, .54, .52, .64, .14, .24, -.06), (-.34, .62, .62, .74, .16, .28, -.28), (-1.37, .33, .50, .62, .16, .24, -.56), (-2.48, -.10, .28, .36, .12, .16, -.56)]


class Limb:
    """a six-sided limb: x, z of the top, half its width, half the width below the bevel, the bevel's drop, half the keel's width, the keel's z"""
    def __init__(s, R): s.R = R
    def v(s, x):
        R = s.R; i = next((i for i in range(len(R) - 1) if R[i][0] >= x >= R[i + 1][0]), 0); a, b = R[i], R[i + 1]; f = (x - a[0]) / (b[0] - a[0]); return [p + (q - p) * f for p, q in zip(a, b)]
    def ring(s, x): _, t, w, w2, d, k, b = s.v(x); return [V((x, *q)) for q in ((-w, t), (w, t), (w2, t - d), (k, b), (-k, b), (-w2, t - d))]
    def side(s, x, g, sy): r = s.ring(x); p = r[3].lerp(r[2], g); return V((p.x, sy * p.y, p.z))
    def frame(s, x0, x1, sy): a, b, c = s.side(x0, .5, sy), s.side(x1, .5, sy), s.side((x0 + x1) / 2, 1, sy); u = (b - a).normalized(); o = (a + b) / 2; n = u.cross(c - o).normalized(); return B.Frame(o, u, n.cross(u), (0, sy, -.2))
    def flat(s, F, sy, pts): return [((q - F.o).dot(F.u), (q - F.o).dot(F.v)) for q in (s.side(x, g, sy) for x, g in pts)]


def ribs(k, L, x0, x1, arch, n, sy, y_=.04):
    """the yellow window under a dark arch, dark ribs across it; arch: (part of the length, height) of its upper edge"""
    F = L.frame(x0, x1, sy); X = lambda f: x0 + (x1 - x0) * f; top = lambda f: next(a[1] + (b[1] - a[1]) * (f - a[0]) / (b[0] - a[0]) for a, b in zip(arch, arch[1:]) if a[0] <= f <= b[0])
    k.plate(F, L.flat(F, sy, [(X(0), .05)] + [(X(f), g) for f, g in arch] + [(X(1), .05)]), y_, "yellow", wh=.008, low=False)
    e = [(X(f), g) for f, g in arch]; o = [(X(f + (f - .5) * .10), g + .085) for f, g in arch]
    for i in range(len(e) - 1): k.plate(F, L.flat(F, sy, [e[i], e[i + 1], o[i + 1], o[i]]), .045, "gun", wh=.012, low=False)
    for i in range(n):
        f = (i + .5) / n; q = .17 / n; k.plate(F, L.flat(F, sy, [(X(f - q), -.02), (X(f + q), -.02), (X(min(f + q + .02, 1)), top(min(f + q, 1)) + .03), (X(f - q + .02), top(max(f - q, 0)) + .03)]), y_ + .055, "black", taper=.010, wh=.014)


def thigh(k):
    k.group("thigh", mirror=True); L = Limb(TH); r = [L.ring(q[0]) for q in TH]; k.loft(r, "black", cap0=False, wh=.034, fold=1.4)
    # one red shell over the back, folded over both edges, a dark vent let into it, a yellow band where it meets the root
    k.mid = V((-2.4, 0, -.7)); a, b = L.ring(-1.96), L.ring(-3.03); k.skin([[a[i], a[j], b[j], b[i]] for i, j in ((5, 0), (0, 1), (1, 2))], .065, "red", inset=.014, wh=.026)
    k.mid = V((-1.7, 0, -.7)); a, b = L.ring(-1.64), L.ring(-1.88); k.skin([[a[i], a[j], b[j], b[i]] for i, j in ((5, 0), (0, 1), (1, 2))], .045, "yellow", inset=.012, wh=.016, low=False)
    v = V((-.60, 0, L.v(-2.8)[1] - L.v(-2.2)[1])).normalized(); F = B.Frame((-2.48, 0, (L.v(-2.2)[1] + L.v(-2.8)[1]) / 2), (0, 1, 0), v, (0, 0, 1)); vent(k, F, -.17, .17, -.34, .34, 5, h=.090, mat="gun", w=.05)
    for s in (1, -1): k.bolts(F, [(s * .29, -.44), (s * .43, .44)], r=.034, h=.085)
    for s in (1, -1):
        F = L.frame(-.60, -1.55, s); k.plate(F, L.flat(F, s, [(-.62, .20), (-.95, .10), (-1.56, .08), (-1.56, .92), (-.80, .92)]), .050, "red", wh=.020); k.bolts(F, L.flat(F, s, [(-1.44, .18), (-1.44, .82), (-.92, .80), (-1.00, .22)]), r=.030, h=.070)
        ribs(k, L, -1.80, -2.74, [(0, .34), (.20, .74), (.60, .83), (1, .60)], 3, s, .045)
    k.plate(B.Frame((-3.22, 0, -.60), (0, 1, 0), (0, 0, 1), (-1, 0, -.1)), [(-.20, -.18), (.20, -.18), (.46, .10), (.40, .21), (-.40, .21), (-.46, .10)], .045, "red", wh=.018, low=False)
    # the knee: a round knuckle on the thigh, the shin's fork reaches round it and stays there at every angle
    c = V((-3.05, 0, -.94)); k.tube(c + V((0, -.36, 0)), c + V((0, .36, 0)), .39, "steel", n=10, wh=.022)


def shin(k):
    k.group("shin", mirror=True); L = Limb(SH); r = [L.ring(q[0]) for q in SH]; k.loft(r, "black", cap1=False, wh=.032, fold=1.4); k.mid = V((-1.2, 0, .1))
    for s in (1, -1):      # the fork
        o = [(.40 * math.cos(t), .40 * math.sin(t)) for t in (math.radians(v) for v in (-140, -95, -50, -5, 45))] + [(-.10, .46), (-.52, .46), (-.60, -.06)]
        k.loft([[V((x, s * .375, z)) for x, z in o], [V((x, s * .575, z)) for x, z in o]], "gun", cap0=False, wh=.022); k.tube((0, s * .55, 0), (0, s * .635, 0), .21, "steel", n=6, cap0=False, wh=.014); k.tube((0, s * .62, 0), (0, s * .65, 0), .11, "hole", n=6, low=False, wh=.006)
    d = V((-1, 0, -.385)).normalized(); F = B.Frame((-1.45, 0, L.v(-1.45)[1]), (0, 1, 0), d, (.385, 0, 1)); k.plate(F, [(-.42, -.24), (.42, -.24), (.35, .22), (-.35, .22)], .040, "red", wh=.014, low=False)
    for s in (1, -1):
        ribs(k, L, -.46, -1.85, [(0, .58), (.22, .80), (.55, .78), (1, .28)], 3, s)
    # the claw: a dark worn point over the shin's end
    Z = lambda x, h, z0, z1, c: [V((x, y, z)) for y, z in ((-h + c, z1), (h - c, z1), (h, z1 - c), (h * .75, z0), (-h * .75, z0), (-h, z1 - c))]
    k.loft([Z(-2.40, .39, -.62, -.03, .12), Z(-3.26, .19, -.60, -.31, .06), Z(-3.39, .08, -.55, -.39, .02)], "gun", cap0=False, wh=.018)
    # the shields' mounts: blocks out of the shin
    for x0, x1, h, z0, z1, m in ((-.52, -.14, .30, .45, .86, .2), (-1.18, -.86, .30, .28, .72, .2), (-1.98, -1.72, .20, .02, .35, .37), (-2.42, -2.20, .17, -.18, .17, .37)):
        k.loft([[V((x, y, z + (m * (x - x1) if e == 0 else 0))) for x, y in ((x0 - e, -h - e), (x1 + e, -h - e), (x1 + e, h + e), (x0 - e, h + e))] for z, e in ((z0, .05), (z1, 0))], "gun", cap0=False, cap1=False, wh=.018)


def shields(k):
    """not mirrored: the warning stripes run through"""
    k.group("schild"); up = (0, 0, 1); k.stripe = ((.72, .69, 0), .33)
    z = lambda x, y, c, e, d: .75 + .20 * (x + 1.30) - d * max(0, abs(y) - c) / (e - c); q = lambda x, y: V((x, y, z(x, y, .46, .94, .35)))
    f = rimmed(k, [[q(.32, -.92), q(.66, -.48), q(.66, .48), q(.32, .92)], [q(-.98, -.80), q(-1.34, -.42), q(-1.34, .42), q(-.98, .80)]], up, rim=.130, h=.062, th=.17, wh=.024)
    bolt = lambda F: (disc(k, F, 0, 0, .078, .012, "steel", n=12, r1=.072, low=False, wh=.004), k.bolts(F, [(0, 0)], r=.054, h=.044))
    for a, b in ((.10, 1.12), (.10, 1.88), (.90, 1.14), (.90, 1.86), (.85, .34), (.85, 2.66)): bolt(f(a, b))
    z2 = lambda x, y: .475 + .37 * (x + 1.62) - .17 * max(0, abs(y) - .32) / .28; p = lambda x, y: V((x, y, z2(x, y)))
    g = rimmed(k, [[p(-1.70, -.70), p(-1.64, -.35), p(-1.64, .35), p(-1.70, .70)], [p(-2.30, -.59), p(-2.32, -.32), p(-2.32, .32), p(-2.30, .59)], [p(-2.54, -.53), p(-2.76, -.28), p(-2.76, .28), p(-2.54, .53)]], up, rim=.100, h=.052, th=.14, mats=["stripe", "red"], wh=.020)
    for a, b in ((.13, 1.1), (.13, 1.9), (.15, .30), (.15, 2.70), (1.62, 1.5), (1.45, .5), (1.45, 2.5)): F = g(a, b); disc(k, F, 0, 0, .056, .010, "steel", n=12, r1=.052, low=False, wh=.003); k.bolts(F, [(0, 0)], r=.040, h=.036)
    for x, h in ((.40, .50), (.12, .60), (-.64, .55)): m = z(x, 0, .46, .94, 0); k.box((x - .05, -h, m - .21), (x + .05, h, m - .15), "gun", low=False, wh=.012)      # ribs on the back of the big one


def build(k): thigh(k); shin(k); shields(k)


main("aggressor-4-assassin-leg-hand", "hand-thresher/bein", build, edge=.034, ao=.36)
