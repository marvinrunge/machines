"""Military Factory 4: the raised landing deck (node HPad03, a real platform on the neck; its top stays at the original's height) and the fin on the flank (node Fin). The deck is drawn about y = .305."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-factory4"); from masse import *
O = [(11.12, 4.56), (6.40, 8.41), (-7.25, 8.41), (-10.28, 5.34)]; Z = 1.22


def raum(k):
    # the machine room on the hull's back (node faf3e)
    k.group("raum", mirror=True)
    for s in (1, -1):
        m = lambda *q: mir(q, s)
        # the machine room on the back: a dark tray with two thick pipes, ribs across
        q = m(TB, G, E, TV); T_, w, H = wall(*[p for p in (m(G)[0], m(E)[0], TV, TB)], (0, 0, 1)); tile(k, q, .02, .97, .01, .98, h=.05, mat="black", bolts=0, gap=.02)
        for y, r in ((1.0, .34), (2.15, .34), (3.25, .22)): top = lambda x: 10.8 + (x + 2.1) * .036 - abs(y) * .10; k.fine = .65; hose(k, [P(-3.7, s * y, 9.0 if y < 3 else 9.4), P(-2.2, s * y, top(-2.2) + .22), P(.2, s * y, top(.2) + .30), P(4.4, s * y, top(4.4) + .28), P(7.0, s * y * .93, top(7) + .35), P(9.4, s * y * .85, 12.35)], r=r, sides=8, clamps=(.35, .66), n=2)
        k.fine = 1.
        for x in (.6, 6.1): edge_beam(k, P(x, 0, 11.35 + x * .036), P(x, s * 3.9, 10.95 + x * .036), .17, "steel", h=.10, cap0=False)
        edge_beam(k, m(G)[0] + V((0, 0, .10)), m(E)[0] + V((0, 0, .10)), .24, "red", cap0=True, cap1=False)


def build(k):
    k.stripe = ((1, 1, .001), 1.25); k.group("deck", mirror=True); Q = [*O, *[(x, -y) for x, y in reversed(O)]]; L = lambda d, z: [V((*p, z)) for p in shrink(Q, d)]; P = lambda d: shrink(Q, d)
    # the rim: striped outside, a metal lip on top, a chamfer below
    k.loft([L(.50, .0), L(.0, .22), L(0, 1.04), L(.10, Z), L(.62, Z), L(.62, Z - .08)], "gun", cap0=False, cap1=False, wh=.04); k.fine = .35; face(k, L(.5, .02), (0, 0, -1), "black"); k.fine = 1.; face(k, L(.6, Z - .06), (0, 0, 1), "black")
    n = len(Q)
    for i in range(n):
        a, b = V((*Q[i], 0)), V((*Q[(i + 1) % n], 0)); u = (b - a).normalized(); o = V((u.y, -u.x, 0)); o = o if o.dot((a + b) / 2) > 0 else -o; F = Frame((a + b) / 2 + V((0, 0, .63)), u, (0, 0, 1), o); h = (b - a).length / 2; k.rect(F, -h + .10, h - .10, -.31, .31, .05, "stripe", h0=-.03, wh=.02, low=False)
    # the deck: six slabs, on them the ring, four pointers and a lamp in every corner
    T = Frame((0, 0, Z - .12), (1, 0, 0), (0, 1, 0), (0, 0, 1)); q = P(.62); q_ = dict(low=False, wh=.02, h0=-.02)
    for x0, x1 in ((None, -3.35), (-3.35, 3.95), (3.95, None)):
        for y0, y1 in ((None, 0), (0, None)): p = cut(cut(q, 0, x0, x1), 1, y0, y1); k.plate(T, shrink(p, .05), .12, "black", **q_); [bolt(k, T, *c, .08, .10) for c in shrink(p, .5)]
    N = 48; C = lambda r, z: [T(.3 + math.cos(math.tau * j / N) * r, math.sin(math.tau * j / N) * r, z) for j in range(N)]; k.loft([C(5.3, .08), C(5.3, .145), C(4.7, .145), C(4.7, .08)], "yellow", cap0=False, cap1=False, low=False, wh=.012)
    for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)): G = Frame(T(.3 + c * 2.7, s * 2.7), (-s, c, 0), (c, s, 0), (0, 0, 1)); k.plate(G, [(-.95, .8), (0, -.55), (.95, .8), (.95, 1.55), (0, .2), (-.95, 1.55)], .145, "yellow", low=False, wh=.012, h0=.08)
    for x, y in shrink(q, 1.35): R_ = lambda r, z: [T(x + math.cos(math.tau * j / 14) * r, y + math.sin(math.tau * j / 14) * r, z) for j in range(14)]; k.loft([R_(.42, .08), R_(.42, .15), R_(.30, .15)], "gun", cap0=False, low=False, wh=.012); k.loft([R_(.28, .08), R_(.28, .17), R_(.2, .18)], "lamp", cap0=False, low=False, wh=.012)
    # below: girders and two braces a side from the neck
    k.fine = .6
    for x in (-6.2, 1.2, 7.2): e = 7.2 if x < 7 else 5.6; k.loft([[V((x + d, -e, z)) for d, z in ((-.16, .05), (.16, .05), (.16, -.42), (-.16, -.42))], [V((x + d, e, z)) for d, z in ((-.16, .05), (.16, .05), (.16, -.42), (-.16, -.42))]], "gun", wh=.04)
    for s in (1, -1):
        for a, b in (((-3.4, s * 1.6, -2.4), (-6.2, s * 6.2, -.2)), ((-.2, s * 2.9, -2.3), (1.2, s * 6.6, -.2)), ((1.0, s * 1.6, -1.9), (7.2, s * 4.6, -.2))): k.tube(a, b, .20, "steel", n=8, cap0=False, cap1=False, wh=.02)
    k.fine = 1.
    raum(k); k.mid = V((0, 0, 0))
    # the fin, in its node's own space: a thin blade, a dark seam and a tip of steel
    k.group("flosse"); A, B, S_ = V((9.58, 5.04, 29.24)), V((9.58, 14.62, 27.84)), V((9.58, 17.32, 30.53)); u = V((.13, 0, 0))
    k.loft([[p - u for p in (A, B, S_)], [p + u for p in (A, B, S_)]], "black", wh=.05); M = lambda a, b, t: a.lerp(b, t)
    for e in (1, -1): k.loft([[p + u * e * d for p in (M(A, B, .22), M(A, B, .80), M(A, S_, .82), M(A, S_, .24))] for d in (.8, 1.45)], "gun", cap0=False, wh=.03); k.loft([[p + u * e * d for p in (M(A, B, .86), M(B, S_, .06), M(S_, B, .10), M(A, S_, .90))] for d in (.8, 1.40)], "steel", cap0=False, wh=.03)
    k.tube(M(A, B, -.02) + V((0, -.4, .05)), M(A, B, .20), .42, "gun", n=8, r2=.26, wh=.05)


main("military-factory-4-deck-hand", "bau-military-factory4/deck", build)
turned("bau-military-factory4/deck", "deck", "deck0", 0, (0, .305, 0))
