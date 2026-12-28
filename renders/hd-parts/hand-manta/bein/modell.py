"""The Manta walker's leg: thigh with the double knuckle of the knee, shin, three-toed foot; both legs wear the same (it is even left and right). -- <size>"""
import sys; sys.path[:0] = ["C:/Projekte/machines/renders/hd-parts/rad", "C:/Projekte/machines/renders/hd-parts/hand-manta"]
from grunt_kit import *
from mteile import *
KN = V((-1.28, 0, -2.32)); AN = V((1.28, 0, -2.53))      # knee in the thigh's axes, ankle in the shin's, as in gestell.py
five = ((4, 5), (5, 0), (0, 1), (1, 2), (2, 3))      # front, both bevels, both sides


def shell(k, A, r0, r1, h, mat, sides=five, **kw): k.mid = (sum(r0 + r1, V())) / 12; k.skin([[r0[i], r0[j], r1[j], r1[i]] for i, j in sides], h, mat, **kw)
def rnd(c, r, y, n=10): return [V((c.x + r * math.cos(2 * math.pi * (i + .5) / n), y, c.z + r * math.sin(2 * math.pi * (i + .5) / n))) for i in range(n)]


def link(c0, r0, c1, r1, y, n=5):
    """the outline round two discs, a half round at each end"""
    d = (c1 - c0).normalized(); e = V((-d.z, 0, d.x)); P = []
    for c, r, a0 in ((c1, r1, -.5), (c0, r0, .5)):
        for i in range(n): a = math.pi * (a0 + i / (n - 1)); P.append(c + d * math.cos(a) * r + e * math.sin(a) * r + V((0, y, 0)))
    return P


def thigh(k):
    k.group("thigh", mirror=True); o = V((0, 0, 0)); T_ = Along(o, (.20, 0, -1.55)); K0 = T_(1.88, -.02)
    # the hub round the axle
    k.loft([rnd(o, r, y, 12) for r, y in ((.52, -.50), (.73, -.50), (.73, .50), (.52, .50))], "gun", cap0=False, cap1=False, wh=.018, fold=1.2)
    for s in (1, -1): F = B.Frame((0, s * .50, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); hoop(k, F, 0, 0, .56, .64, .025, "yellow", low=False, wh=.007)
    # the armoured block below it, one red shell from side to side; its slot; the knuckle's red cap
    R = [T_.ring(.28, .60, -.50, .34, .12, .38), T_.ring(.58, .76, -.52, .38, .15, .42), T_.ring(1.58, .66, -.42, .33, .13, .34), T_.ring(1.68, .50, -.36, .30, .08, .30)]; k.loft(R, "black", wh=.022, fold=1.6)
    a, b = at(R[1], R[2], -.22), at(R[1], R[2], .94); a = [p + T_.d * 0 for p in a]; shell(k, T_, at(R[0], R[1], .30), at(R[0], R[1], 1.), .055, "red", inset=.012, wh=.016); shell(k, T_, at(R[1], R[2], .02), at(R[1], R[2], .96), .055, "red", inset=.012, wh=.018)
    q0, q1 = at(R[1], R[2], .10), at(R[1], R[2], .88); F = lie((q0[0] + q0[1] + q1[0] + q1[1]) / 4, (q0[0] - q1[0])); F = B.Frame(F.o, F.u, F.v, (1, 0, 0)); L = (q0[0] - q1[0]).length / 2
    k.bolts(F, [(s * .27, t) for s in (1, -1) for t in (-L + .06, L - .03)], r=.028, h=.072); k.plate(F, [(-.17, -.17), (.17, -.17), (.20, .20), (-.20, .20)], .085, "red", h0=.03, wh=.012, taper=.010, low=False)
    for s in (1, -1):
        l0, l1 = at(R[1], R[2], .25), at(R[1], R[2], .80); i, j = (2, 3) if s > 0 else (5, 4); g = lambda l: (l[i] + l[j]) / 2; u = (g(l1) - g(l0)).normalized(); m = u.cross(l0[j] - l0[i]).normalized(); m = m if m.y * s > 0 else -m; F2 = B.Frame((g(l0) + g(l1)) / 2, u, m.cross(u), m); w = .055 if s else 0
        k.plate(F2, [(-.20, -.10), (.20, -.10), (.20, .10), (-.20, .10)], .075, "gun", h0=-.03, wh=.010, low=False); k.plate(F2, [(-.17, -.07), (.17, -.07), (.17, .07), (-.17, .07)], .080, "yellow", h0=.0, wh=.004, low=False)
    G = [T_.ring(1.62, .36, -.30, .28, .06, .28), T_.ring(1.78, .60, -.30, .30, .11, .30), T_.ring(2.12, .56, -.26, .30, .11, .28), T_.ring(2.32, .30, -.16, .28, .08, .26)]; k.loft(G, "black", cap0=False, wh=.02, fold=1.6)
    k.mid = T_(2.0, .1); k.skin([[g0[i], g0[j], g1[j], g1[i]] for g0, g1 in ((at(G[1], G[2], .0), G[2]), (G[2], at(G[2], G[3], .92))) for i, j in ((5, 0), (0, 1), (1, 2))], .055, "red", inset=.012, wh=.016, fold=1.)
    # the two discs and the arms that carry the knee behind the leg
    for s in (1, -1):
        k.loft([link(K0, .33, KN, .39, s * .40), link(K0, .33, KN, .39, s * .55)], "gun", wh=.016)
        for c, r in ((K0, .27), (KN, .32)): k.loft([rnd(c, r, s * .54), rnd(c, r, s * .63)], "steel", cap0=False, wh=.010); k.loft([rnd(c, r * .52, s * .62), rnd(c, r * .48, s * .655)], "gun", cap0=False, wh=.010, low=False)
        F3 = B.Frame((K0 + KN) / 2 + V((0, s * .55, 0)), (K0 - KN).normalized(), V((0, 0, 1)), (0, s, 0)); d = (K0 - KN).normalized(); F3 = B.Frame(F3.o, d, V((-d.z, 0, d.x)), (0, s, 0)); k.rect(F3, -.26, .26, -.11, .11, .030, "yellow", cut=.05, wh=.010, low=False)
    # the red cowl over the rear disc, open behind
    c = [(-.10, .44), (.16, .50), (.02, .86), (-.46, .86), (-.66, .52), (-.44, .10)]; Y = lambda y, g=1.: [KN + V((x, y, z)) for x, z in c]; k.loft([Y(-.38), Y(.38)], "black", wh=.018); k.mid = KN + V((-.22, 0, .6)); q = lambda i, y: KN + V((c[i][0], y, c[i][1]))
    k.skin([[q(i, -.38), q(i, .38), q(i + 1, .38), q(i + 1, -.38)] for i in (1, 2, 3)], .045, "red", inset=.012, wh=.014, fold=1.)
    F = B.Frame((q(4, 0) + q(5, 0)) / 2, (0, 1, 0), (q(4, 0) - q(5, 0)).normalized(), (-1, 0, -.6)); k.rect(F, -.27, .27, -.17, .17, .03, "gun", wh=.008, low=False); k.rect(F, -.22, .22, -.12, .12, .036, "hole", h0=0, wh=.003, low=False); [k.rect(F, -.21, .21, t - .018, t + .018, .055, "steel", h0=.0, wh=.006, low=False) for t in (-.06, .0, .06)]


def shin(k):
    k.group("shin", mirror=True); o = V((0, 0, 0)); T_ = Along(o, AN); L = T_.L
    k.loft([rnd(o, .35, y) for y in (-.37, .37)], "gun", wh=.012, fold=1.)      # the eye in the rear disc
    k.loft([T_.ring(.10, .24, -.24, .18, .06, .22), T_.ring(.72, .24, -.24, .20, .06, .24)], "gun", wh=.016)
    R = [T_.ring(.62, .28, -.26, .16, .09, .22), T_.ring(.80, .42, -.36, .18, .11, .27), T_.ring(2.34, .40, -.36, .40, .15, .44), T_.ring(2.42, .40, -.36, .40, .15, .44)]; k.loft(R, "black", cap1=False, wh=.022, fold=1.6)
    shell(k, T_, at(R[1], R[2], .01), at(R[1], R[2], .955), .055, "red", inset=.012, wh=.018); shell(k, T_, at(R[0], R[1], .15), at(R[0], R[1], .98), .04, "red", inset=.010, wh=.014)
    k.mid = T_(1.5, 0); a, b = at(R[1], R[2], .06), at(R[1], R[2], .90); k.skin([[a[3], a[4], b[4], b[3]]], .04, "gun", inset=.03, wh=.014)
    # the flared cuff: a yellow band folded round it, dark inside
    C = [T_.ring(2.34, .42, -.38, .41, .15, .45), T_.ring(2.40, .50, -.44, .43, .16, .49), T_.ring(2.55, .56, -.46, .45, .17, .52), T_.ring(2.55, .47, -.38, .39, .15, .45), T_.ring(2.42, .38, -.32, .34, .12, .38)]; k.loft(C, "yellow", cap0=False, cap1=False, wh=.012, fold=1.); k.loft([T_.ring(2.38, .39, -.33, .35, .12, .39), T_.ring(2.45, .39, -.33, .35, .12, .39)], "hole", cap0=False, wh=.004)
    q0, q1 = a, b; m = (q0[0] + q0[1] + q1[0] + q1[1]) / 4; F = B.Frame(m, (0, 1, 0), (q0[0] - q1[0]).normalized(), (1, 0, 0)); H = (q0[0] - q1[0]).length / 2; k.bolts(F, [(s * (.13 if t > 0 else .32), t * (H - .02)) for s in (1, -1) for t in (1, -1)], r=.028, h=.072)
    k.plate(F, [(-.17, -.42), (.17, -.42), (.13, .44), (-.13, .44)], .090, "red", h0=.03, wh=.012, taper=.010)
    for s in (1, -1):
        c = sum((x[i] for x in (at(R[1], R[2], .80),) for i in ((2, 3) if s > 0 else (4, 5))), V()) / 2; F2 = B.Frame(c, T_.d, T_.n, (0, s, 0)); k.plate(F2, [(-.15, -.13), (.12, -.13), (.12, .13), (-.15, .13)], .075, "gun", h0=-.03, wh=.010, low=False); k.plate(F2, [(-.12, -.10), (.09, -.10), (.09, .10), (-.12, .10)], .080, "yellow", h0=0, wh=.004, low=False)
        k.loft([link(T_(2.36, 0), .20, T_(L, 0), .25, s * .36), link(T_(2.36, 0), .20, T_(L, 0), .25, s * .47)], "gun", wh=.014); k.loft([rnd(T_(L, 0), .16, s * .465, 8), rnd(T_(L, 0), .15, s * .505, 8)], "steel", cap0=False, wh=.008)      # the ankle's cheeks


def foot(k):
    k.group("toe", mirror=True); Z = lambda r, z, n=12: [V((r * math.cos(2 * math.pi * (i + .5) / n), r * math.sin(2 * math.pi * (i + .5) / n), z)) for i in range(n)]; o = V((0, 0, 0))
    k.loft([Z(.56, -.75), Z(.62, -.69), Z(.62, -.42), Z(.50, -.30), Z(.24, 0)], "gun", cap0=False, wh=.016, fold=1.)      # the drum and the closed sleeve up to the ankle
    k.loft([Z(.63, -.62), Z(.64, -.60), Z(.64, -.54), Z(.63, -.52)], "steel", cap0=False, cap1=False, low=False, wh=.006); [k.loft([Z(r + .012, z), Z(r + .02, z + .012), Z(r + .012, z + .03)], "steel", cap0=False, cap1=False, low=False, wh=.004) for r, z in ((.46, -.255), (.40, -.185), (.345, -.12))]
    k.loft([rnd(o, .24, y) for y in (-.35, .35)], "steel", wh=.010, fold=1.)
    for a in (math.radians(38), math.radians(-38), math.pi):
        c, s = math.cos(a), math.sin(a); P = lambda r, y, z: V((r * c - y * s, r * s + y * c, z)); sec = lambda r, w, z0, z1, b=.05: [P(r, -w, z0), P(r, w, z0), P(r, w, z1 - b), P(r, w - b * 1.4, z1), P(r, -w + b * 1.4, z1), P(r, -w, z1 - b)]
        base = [(.56, .27), (.84, .40), (1.36, .34), (1.50, .26)]; k.loft([[P(r, sg * w, z) for r, w in base for sg in (1,)] + [P(r, -w, z) for r, w in reversed(base)] for z in (-.75, -.63)], "gun", cap0=False, wh=.014)
        k.loft([sec(.60, .23, -.66, -.36), sec(.86, .355, -.66, -.30), sec(1.32, .29, -.66, -.50), sec(1.44, .23, -.66, -.55, .03)], "red", cap0=False, wh=.018, fold=1.2)
        k.loft([[P(r, y, z) for y, z in ((-.17, z0), (.17, z0), (.17, z1), (-.17, z1))] for r, z0, z1 in ((.42, -.50, -.20), (.70, -.50, -.20), (.98, -.50, -.30))], "gun", cap0=False, wh=.014, fold=1.2)
        F = B.Frame(P(.62, 0, -.20), P(1, 0, 0), P(0, 1, 0), (0, 0, 1)); k.rect(F, -.05, .07, -.115, .115, .016, "yellow", low=False, wh=.005)


def build(k): thigh(k); shin(k); foot(k)


if __name__ == "__main__": main("aggressor-7-manta-leg-hand", "hand-manta/bein", build, edge=.030, ao=.30)
