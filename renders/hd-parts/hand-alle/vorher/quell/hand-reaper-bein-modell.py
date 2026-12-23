"""The Reaper's leg by hand, thigh and shin; all four legs wear it (it is even left and right). x runs back towards the hip in both, the shin's x along the leg, its z outwards. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
sys.path.insert(0, W + "hand-reaper"); from rteile import vent
TH = [(-.04, -.10, .05, .09, .08, .05, -.34), (-.62, -.16, .08, .14, .10, .07, -.82), (-1.10, -.23, .14, .21, .10, .08, -.86), (-1.32, -.24, .21, .28, .10, .08, -.855), (-2.24, -.27, .36, .41, .10, .13, -.82), (-2.35, -.30, .31, .36, .10, .12, -.70)]
SH = [(-.10, .47, .27, .32, .08, .10, -.02), (-.22, .53, .34, .40, .10, .12, -.10), (-.95, .29, .25, .31, .09, .10, -.135), (-1.72, .035, .14, .18, .07, .07, -.17)]


class Limb:
    """a six-sided limb: x, z of the top, half its width, half the width below the bevel, the bevel's drop, half the keel's width, the keel's z"""
    def __init__(s, R): s.R = R
    def v(s, x):
        R = s.R; i = next((i for i in range(len(R) - 1) if R[i][0] >= x >= R[i + 1][0]), 0); a, b = R[i], R[i + 1]; f = (x - a[0]) / (b[0] - a[0]); return [p + (q - p) * f for p, q in zip(a, b)]
    def ring(s, x): _, t, w, w2, d, k, b = s.v(x); return [V((x, *q)) for q in ((-w, t), (w, t), (w2, t - d), (k, b), (-k, b), (-w2, t - d))]
    def side(s, x, g, sy): r = s.ring(x); p = r[3].lerp(r[2], g); return V((p.x, sy * p.y, p.z))
    def frame(s, x0, x1, sy): a, b, c = s.side(x0, .5, sy), s.side(x1, .5, sy), s.side((x0 + x1) / 2, 1, sy); u = (b - a).normalized(); o = (a + b) / 2; n = u.cross(c - o).normalized(); return B.Frame(o, u, n.cross(u), (0, sy, -.2))
    def flat(s, F, sy, pts): return [((q - F.o).dot(F.u), (q - F.o).dot(F.v)) for q in (s.side(x, g, sy) for x, g in pts)]


def ribs(k, L, x0, x1, arch, n, sy, y_=.028):
    """the original's yellow window, dark ribs across it; arch: (part of the length, height) of its upper edge"""
    F = L.frame(x0, x1, sy); X = lambda f: x0 + (x1 - x0) * f; top = lambda f: next(a[1] + (b[1] - a[1]) * (f - a[0]) / (b[0] - a[0]) for a, b in zip(arch, arch[1:]) if a[0] <= f <= b[0])
    k.plate(F, L.flat(F, sy, [(X(0), .05)] + [(X(f), g) for f, g in arch] + [(X(1), .05)]), y_, "yellow", wh=.006, low=y_ > .04)
    e = [(X(f), g) for f, g in arch]; o = [(X(f + (f - .5) * .10), g + .085) for f, g in arch]
    for i in range(len(e) - 1): k.plate(F, L.flat(F, sy, [e[i], e[i + 1], o[i + 1], o[i]]), .040, "gun", wh=.010, low=False)
    for i in range(n):
        f = (i + .5) / n; q = .175 / n; k.plate(F, L.flat(F, sy, [(X(f - q), -.02), (X(f + q), -.02), (X(min(f + q + .02, 1)), top(min(f + q, 1)) + .03), (X(f - q + .02), top(max(f - q, 0)) + .03)]), y_ + .028, "black", taper=.006, wh=.010)


def build(k):
    k.group("thigh", mirror=True); L = Limb(TH); r = [L.ring(q[0]) for q in TH]; k.loft(r, "black", wh=.024, fold=1.4)
    # one red shell over the back, folded over both edges, a dark vent let into it, a yellow band where it meets the root
    k.mid = V((-1.7, 0, -.5)); a, b = L.ring(-1.36), L.ring(-2.22); k.skin([[a[i], a[j], b[j], b[i]] for i, j in ((5, 0), (0, 1), (1, 2))], .045, "red", inset=.010, wh=.018)
    k.mid = V((-1.2, 0, -.5)); a, b = L.ring(-1.13), L.ring(-1.31); k.skin([[a[i], a[j], b[j], b[i]] for i, j in ((5, 0), (0, 1), (1, 2))], .035, "yellow", inset=.008, wh=.012)
    v = V((-.40, 0, L.v(-2.0)[1] - L.v(-1.60)[1])).normalized(); F = B.Frame((-1.80, 0, (L.v(-1.60)[1] + L.v(-2.0)[1]) / 2), (0, 1, 0), v, (0, 0, 1)); vent(k, F, -.10, .10, -.27, .27, 5, h=.062, mat="gun", w=.035)
    for s in (1, -1): k.bolts(F, [(s * .20, -.36), (s * .27, .34)], r=.024, h=.060)
    for s in (1, -1):
        F = L.frame(-.40, -1.06, s); k.plate(F, L.flat(F, s, [(-.42, .22), (-.64, .10), (-1.07, .08), (-1.07, .92), (-.55, .92)]), .035, "red", wh=.014); k.bolts(F, L.flat(F, s, [(-.99, .18), (-.99, .82), (-.62, .80), (-.68, .22)]), r=.022, h=.050)
        ribs(k, L, -1.27, -1.93, [(0, .36), (.20, .75), (.60, .83), (1, .58)], 4, s, .050)
    k.plate(B.Frame((-2.35, 0, -.52), (0, 1, 0), (0, 0, 1), (-1, 0, 0)), [(-.13, -.13), (.13, -.13), (.27, .12), (.23, .18), (-.23, .18), (-.27, .12)], .035, "red", wh=.012)
    # the knee: a round knuckle on the thigh, the shin's fork reaches round it and stays there at every angle
    c = V((-2.116, 0, -.78)); k.tube(c + V((0, -.15, 0)), c + V((0, .15, 0)), .185, "steel", n=10, wh=.014); k.hull([V((x, s * .13, z)) for x, z in ((-1.92, -.80), (-2.30, -.68), (-2.02, -.93), (-2.26, -.86)) for s in (1, -1)], "gun", wh=.014)

    k.group("shin", mirror=True); L = Limb(SH); r = [L.ring(q[0]) for q in SH]; k.loft(r, "black", cap1=False, wh=.022, fold=1.4); k.mid = V((-.8, 0, .1))
    for s in (1, -1):      # the fork
        o = [(.19 * math.cos(t), .19 * math.sin(t)) for t in (math.radians(v) for v in (-140, -95, -50, -5, 45))] + [(-.10, .36), (-.34, .34), (-.36, -.02)]
        k.loft([[V((x, s * .165, z)) for x, z in o], [V((x, s * .255, z)) for x, z in o]], "gun", wh=.014); k.tube((0, s * .24, 0), (0, s * .285, 0), .095, "steel", n=8, cap0=False, wh=.010); k.tube((0, s * .28, 0), (0, s * .295, 0), .05, "hole", n=6, low=False, wh=.004)
    # the outer face: three red scales one below the other, yellow chevrons in the joints
    d = V((-1, 0, -.331)).normalized(); F = B.Frame((-.22, 0, .53), (0, 1, 0), d, (.3, 0, 1)); w = lambda b: .335 - .128 * b; v_ = .15; J = ((.02, .50), (.63, 1.00), (1.13, 1.53))
    for s in (1, -1):
        for i, (b0, b1) in enumerate(J):
            h0 = b0 + (v_ if i else 0); vb = v_ if i < 2 else 0; k.plate(F, [(s * .010, h0), (s * w(b0), b0), (s * w(b1), b1), (s * .010, b1 + vb)], .045, "red", wh=.014); k.bolts(F, [(s * (w(b0) - .07), b0 + .08), (s * (w(b1) - .06), b1 - .05)], r=.022, h=.060)
            if i < 2: k.plate(F, [(s * .0, b1 + v_ + .035), (s * w(b1), b1 + .035), (s * w(b1 + .09), b1 + .095), (s * .0, b1 + v_ + .095)], .025, "yellow", wh=.008, low=False)
        ribs(k, L, -.30, -1.28, [(0, .60), (.22, .80), (.55, .78), (1, .28)], 5, s)
        F2 = L.frame(-1.33, -1.62, s); k.plate(F2, L.flat(F2, s, [(-1.36, .10), (-1.62, .08), (-1.62, .92), (-1.12, .92)]), .028, "red", wh=.010, low=False)
    F3 = B.Frame((-.16, 0, .475), (0, 1, 0), V((-.12, 0, .11)).normalized(), (1, 0, 1)); k.rect(F3, -.24, .24, -.06, .05, .03, "gun", wh=.010)
    # the claw: a dark steel shoe over the shin's end, a worn point
    Z = lambda x, h, z0, z1, c: [V((x, y, z)) for y, z in ((-h + c, z1), (h - c, z1), (h, z1 - c), (h * .75, z0), (-h * .75, z0), (-h, z1 - c))]
    k.loft([Z(-1.60, .185, -.21, .115, .05), Z(-1.66, .205, -.235, .125, .06), Z(-1.80, .19, -.235, .07, .06)], "black", wh=.012); k.loft([Z(-1.74, .165, -.225, .06, .05), Z(-2.28, .085, -.225, -.10, .025), Z(-2.36, .035, -.20, -.135, .01)], "gun", cap0=False, wh=.012)


main("aggressor-3-assassin-leg-hand", "hand-reaper/bein", build, edge=.024, ao=.26)
