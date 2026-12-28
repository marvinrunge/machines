"""The Widow's leg by hand (widow-c.png): a slender thigh with yellow ribs underneath, the shin one long needle with three red scales. All eight legs wear it, so every triangle counts eight times.
x runs back towards the hip in both, the shin's x along the leg, its z outwards. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/rad")
from grunt_kit import *
sys.path.insert(0, W + "hand-harvester"); from hteile import Limb, ribs, block, shell
TH = [(-.05, -.10, .06, .09, .06, .05, -.32), (-1.02, -.17, .09, .12, .09, .055, -.56), (-1.42, -.20, .13, .175, .10, .08, -.78), (-3.46, -.40, .20, .26, .11, .09, -.94), (-3.70, -.50, .16, .21, .10, .08, -.90)]
SH = [(0.42, 0.36, 0.132, 0.158, 0.06, 0.07, 0.16), (0.2, 0.46, 0.176, 0.22, 0.09, 0.088, 0.1), (-0.42, 0.43, 0.202, 0.246, 0.1, 0.088, -0.12), (-1.7, 0.22, 0.128, 0.154, 0.07, 0.053, -0.16), (-2.95, 0.045, 0.066, 0.079, 0.035, 0.031, -0.14)]


def thigh(k):
    k.group("thigh", mirror=True); L = Limb(TH); r = [L.ring(q[0]) for q in TH]; k.loft(r, "black", cap0=False, wh=.018, fold=1.4)
    k.mid = V((-2.5, 0, -.6)); a, b = L.ring(-1.62), L.ring(-3.44); k.skin([[a[i], a[j], b[j], b[i]] for i, j in ((5, 0), (0, 1), (1, 2))], .040, "red", inset=.008, wh=.014)      # the red back in one long plate, a yellow band where it begins
    a, b = L.ring(-1.36), L.ring(-1.55); k.mid = V((-1.45, 0, -.5)); k.skin([[a[i], a[j], b[j], b[i]] for i, j in ((5, 0), (0, 1), (1, 2))], .030, "yellow", inset=.006, wh=.010, low=False)
    F = L.top(-1.95, -2.75); v = lambda b, h0: [(-.10, b), (0, b + .11), (.10, b), (.10, b + .035), (0, b + .145), (-.10, b + .035)]
    for b in (-.30, -.12, .06): k.plate(F, [(-.105, b), (0, b + .10), (0, b + .15), (-.105, b + .05)], .056, "gun", h0=.02, low=False, wh=.006); k.plate(F, [(.105, b), (0, b + .10), (0, b + .15), (.105, b + .05)], .056, "gun", h0=.02, low=False, wh=.006)
    k.bolts(F, [(0, -.62), (-.13, .62), (.13, .62)], r=.020, h=.052)
    for s in (1, -1): ribs(k, L, -1.66, -3.36, [(0, .16), (.10, .46), (.35, .70), (.75, .70), (1, .34)], 8, s, .030, rim=.11, h=.042, low=False, glow=.50)
    c = V((-3.597, 0, -.78)); k.tube(c + V((0, -.15, 0)), c + V((0, .15, 0)), .185, "steel", n=8, wh=.012)


def shin(k):
    k.group("shin", mirror=True); L = Limb(SH); r = [L.ring(q[0]) for q in SH]; k.loft(r, "black", cap1=False, wh=.018, fold=1.4, hide=[i * 6 + q for i in (1, 2, 3) for q in (0, 1, 5)])      # under the scales the game's mesh has nothing
    k.mid = V((-1.2, 0, 0)); low = [L.ring(x) for x in (.36, .20, -.42, -1.70, -2.77)]; k.skin([[a[m], a[n], b[n], b[m]] for a, b in zip(low, low[1:]) for m, n in ((5, 0), (0, 1), (1, 2))], .040, "red", inset=0, high=False)
    for s in (1, -1):      # the fork round the thigh's knuckle
        o = [(.19 * math.cos(t), .19 * math.sin(t)) for t in (math.radians(v) for v in (-150, -90, -30, 30))] + [(.10, .30), (-.34, .30)]
        k.loft([[V((x, s * .160, z)) for x, z in o], [V((x, s * .262, z)) for x, z in o]], "gun", cap0=False, wh=.012); k.tube((0, s * .25, 0), (0, s * .295, 0), .10, "steel", n=6, cap0=False, low=False, wh=.008)
    # the outer face: the scales one below the other, folded over both edges, their joints pointing down; yellow chevrons in two of them
    J = [(.36, -.62), (-.72, -1.62), (-1.71, -2.70)]
    for i, (x0, x1) in enumerate(J):
        X = [x0] + [q[0] for q in SH if x0 - .05 > q[0] > x1 + .05] + [x1]; k.mid = V(((x0 + x1) / 2, 0, 0)); R_ = [L.ring(x) for x in X]; d = .17 * (L.v(x1)[2] / .2)
        f = []
        for s in (1, -1):      # halves, so that the lower edge can point down the leg
            for q, (a, b) in enumerate(zip(R_, R_[1:])):
                last, first = q == len(R_) - 2, q == 0; m0, m1 = (a[0] + a[1]) / 2, (b[0] + b[1]) / 2; u = lambda p, x: L.ring(x)[p]; ea, eb = (a[1], a[2]) if s > 0 else (a[0], a[5]), (b[1], b[2]) if s > 0 else (b[0], b[5])
                if last: xm = X[q + 1] - d; m1 = (L.ring(xm)[0] + L.ring(xm)[1]) / 2 if xm > SH[-1][0] else m1
                if first and i: xm = X[0] - d * 1.1; m0 = (L.ring(xm)[0] + L.ring(xm)[1]) / 2
                f += [[m0, ea[0], eb[0], m1], [ea[0], ea[1], eb[1], eb[0]]]
        k.skin(f, .042, "red", inset=.0, wh=.012, fold=1.2, low=False)
        F = L.top(x0 - .001, x1); h = abs(x0 - x1) / 2; w = L.v(x0)[2]; k.bolts(F, [(-w * .55, -h + .12), (w * .55, -h + .12)] if i == 0 else [(0, -h * .1)], r=.022, h=.056)
    for x in (-.655, -1.655):
        F = L.top(x + .1, x - .1); w = L.v(x)[2]; d = .17 * (w / .2) * 1.05
        for s in (1, -1): k.plate(F, [(0, d - .026), (s * w, -.026), (s * w, .030), (0, d + .030)], .030, "yellow", h0=-.01, low=False, wh=.005)
    for s in (1, -1): ribs(k, L, -.30, -2.35, [(0, .40), (.10, .62), (.45, .62), (1, .20)], 9, s, .024, rim=.13, h=.034, low=False)
    # the needle: a dark collar, the worn steel point
    k.loft([L.ring(-2.74), [V((-2.80, p.y * 1.22, p.z + (.02 if i in (0, 1) else -.02 if i in (3, 4) else 0))) for i, p in enumerate(L.ring(-2.80))], [V((-2.95, p.y * 1.16, p.z + (.02 if i in (0, 1) else -.02 if i in (3, 4) else 0))) for i, p in enumerate(L.ring(-2.95))]], "gun", cap0=False, wh=.010)
    k.loft([[V((x, y * w, zc + z * h)) for y, z in ((-.6, 1), (.6, 1), (1, .2), (.5, -1), (-.5, -1), (-1, .2))] for x, w, h, zc in ((-2.90, .082, .085, -.048), (-3.45, .046, .050, -.066), (-4.01, .006, .006, -.079))], "steel", cap0=False, cap1=False, wh=.008)


def build(k): thigh(k); shin(k)


main("aggressor-6-assassin-leg-hand", "hand-harvester/wbein", build, edge=.022, ao=.24)
