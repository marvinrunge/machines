"""The Phantom's lower half: one thruster (group duese, node r_hv, the left one by :flip) and one plate of the cloak (group blatt, nine times round the shoulders and the back, setzen.py stands them).   -- <size>
blatt: origin at its hinge, x across, y outwards, z along it (it hangs down to -5.15, close at first, flaring below)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
sys.path.insert(0, W + "hand-thresher"); from tteile import rimmed
HV = V((0, 0, 3.168)); O = [HV]


def okt(hx, hy, c, z, x=0., y=0.): return [V((x + a, y + b, z)) for a, b in ((hx, hy - c), (hx - c, hy), (-hx + c, hy), (-hx, hy - c), (-hx, -hy + c), (-hx + c, -hy), (hx - c, -hy), (hx, -hy + c))]


def thruster(k):
    k.group("duese"); Y = .80; X = .10; q = lambda hx, hy, c, z: okt(hx, hy, c, z, X, Y)
    a, b, c = q(.40, .28, .14, 4.02), q(.50, .36, .17, 3.82), q(.66, .47, .20, 2.84); k.loft([a, b, c], "black", wh=.026, cap1=False); k.mid = V((X, Y, 3.4))
    for i, h, m in (((6, 7, 8), .06, "red"), ((1,), .05, "red"), ((2, 3, 4), .06, "red")): wrap(k, at(c, b, .05), at(c, b, .96), i, h, m, inset=.03, wh=.018)
    wrap(k, at(c, b, .05), at(c, b, .96), (5,), .04, "gun", inset=.04, wh=.014, low=False)
    F, h = slope((X + .66, 2.84), (X + .50, 3.82), (1, 0, 0), Y); k.bolts(F, [(s * .19, -h + .14) for s in (-1, 1)] + [(s * .12, h - .13) for s in (-1, 1)], r=.034, h=.085)
    for i in range(3): z = 2.84 - i * .115; f = 1.10 - i * .035; k.loft([q(.66 * f, .47 * f, .2, z), q(.68 * f, .49 * f, .2, z - .03), q(.68 * f, .49 * f, .2, z - .075), q(.62 * f, .43 * f, .19, z - .115)], ("gun", "steel", "gun")[i], cap0=i == 0, cap1=False, wh=.012, fold=0)
    # the nozzle: a lip with warning stripes, under it a shell open to the front, the flame in a frame on its back wall
    k.loft([q(.64, .46, .18, 2.52), q(.66, .48, .18, 2.48), q(.64, .47, .18, 2.28), q(.56, .39, .16, 2.28), q(.54, .37, .15, 2.46)], "steel", cap0=False, wh=.012, fold=0)
    r0, r1 = q(.645, .47, .18, 2.30), q(.665, .485, .18, 2.48); k.mid = V((X, Y, 2.4))
    for i in ((6, 7, 8), (1,), (3,), (5,)): wrap(k, r0, r1, i, .018, "stripe", inset=.012, wh=.006, low=False)
    n = 6; m = V((X, Y, 1.7)); A = q(.62, .45, .17, 2.35)[1:7]; D = [V((X - .02 + (p.x - X) * .92, Y + (p.y - Y) * .92, z)) for p, z in zip(q(.56, .42, .15, 0)[1:7], (1.50, 1.12, 1.02, 1.02, 1.12, 1.50))]
    inn = lambda P: [V((X + (p.x - X) * .86, Y + (p.y - Y) * .84, p.z)) for p in P]; Ai, Di = inn(A), inn(D); ix = lambda g, i: g * n + i; fs = []
    for i in range(n - 1):
        for g0, g1 in ((0, 1), (3, 2), (1, 3), (2, 0)): fs.append((ix(g0, i), ix(g0, i + 1), ix(g1, i + 1), ix(g1, i)))
    k.solid(A + D + Ai + Di, fs + [(ix(0, 0), ix(1, 0), ix(3, 0), ix(2, 0)), (ix(1, 5), ix(0, 5), ix(2, 5), ix(3, 5))], "gun", wh=.012, fold=0)
    for i, mt in ((0, "stripe"), (4, "stripe"), (2, "red")): P = [A[i], A[i + 1], D[i + 1], D[i]]; k.panel(P, mt, inset=.045, h=.018, out=(P[0] + P[2]) / 2 - m, low=False, wh=.006)
    p, r = (Ai[2] + Ai[3]) / 2, (Di[2] + Di[3]) / 2; F = B.Frame((p + r) / 2, (0, 1, 0), (p - r).normalized(), (1, 0, 0)); h = (p - r).length / 2; w = .19
    k.rect(F, -w, w, -h + .05, h, .010, "hole", h0=-.01, low=False, wh=.003); k.plate(F, [(-.17, h), (-.18, h * .45), (-.12, -h * .15), (0, -h + .16), (.12, -h * .15), (.18, h * .45), (.17, h)], .022, "lamp", h0=0, low=False, wh=.006)
    for s in (-1, 1): k.rect(F, s * (w + .02) - .02, s * (w + .02) + .02, -h + .04, h, .03, "steel", low=False, wh=.006)
    k.loft([q(.52, .35, .14, 2.40), q(.52, .35, .14, 2.35)], "lamp", cap0=False, wh=.006, fold=0)      # the glow in the throat, seen from below


def blade(k):
    k.group("blatt"); O[0] = V((0, 0, 0)); k.mid = V((0, -1, -2)); bar = lambda x, y0, y1, z: [V((a, b, z)) for a, b in ((-x, y0), (x, y0), (x, y1), (-x, y1))]; R = lambda *r: [[V((x, r[0][2] + (r[1][2] - r[0][2]) * (z - m(r[0])) / (m(r[1]) - m(r[0])) if i == 0 else y if i == 1 else r[1][2] + (y - r[1][2]) * (z - m(r[1])) / (m(r[2]) - m(r[1])), z)) for x, z in ((x0, z0), (x1, z1))] for i, (x0, x1, y, z0, z1) in enumerate(r)]; m = lambda q: (q[3] + q[4]) / 2      # flat cells: a twisted one bakes with holes
    k.loft([bar(.12, .40, .50, -2.35), bar(.12, .15, .25, -1.30), bar(.12, -.16, -.06, .04)], "gun", wh=.016); k.loft([bar(.13, -.32, .09, -.26), bar(.13, -.32, .09, .12)], "black", wh=.02)      # the bar behind it and its hinge
    f = rimmed(k, R((-.37, .37, 0, -.06, -.06), (-.48, .50, .30, -1.30, -1.30), (-.62, .68, .66, -2.70, -2.36)), (0, 1, 0), mats=["gun", "gun"], rim=.060, h=.030, th=.07, wh=.014, seam=.010)
    g = rimmed(k, R((-.60, .66, .57, -2.55, -2.22), (-.80, .88, 1.28, -3.82, -3.82), (-.34, .52, 1.96, -5.15, -4.86)), (0, 1, 0), rim=.064, h=.030, th=.07, wh=.014, seam=.010)
    for F in (f(.10, .2), f(.10, .8), f(1.8, .1), f(1.8, .9), g(.25, .1), g(.25, .9), g(1.8, .2), g(1.8, .85)): k.bolts(F, [(0, 0)], r=.034, h=.030)
    for F, x, l, m in ((g(.58, .40), .055, .38, "yellow"), (f(1.45, .24), .035, .36, "hole")):
        if m == "yellow": k.rect(F, -x - .035, x + .035, -l - .035, l + .035, .010, "hole", h0=-.01, cut=.03, low=False, wh=.004)
        k.rect(F, -x, x, -l, l, .028 if m == "yellow" else .012, m, h0=-.01, cut=.03, low=False, wh=.005)
    G = f(.55, .5)
    for y in (-.14, 0, .14): k.rect(G, -.20, .20, y - .035, y + .035, .012, "hole", h0=-.01, cut=.02, low=False, wh=.004)      # three slots in the upper plate


def build(k):
    s = k.solid; k.solid = lambda pts, *a, **kw: s([V(p) - O[0] for p in pts], *a, **kw); k.stripe = ((0, 1, 1), .26); thruster(k); blade(k)


main("spy-locator-6-cloak-hand", "hand-phantom/mantel", build, edge=.028, ao=.30)
