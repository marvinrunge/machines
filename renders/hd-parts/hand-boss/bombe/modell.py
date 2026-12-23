"""The bee bomb's gear: a yoke under the body, at each end a cup that opens towards the electric ball (radius 2 round the node's origin), light in it. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-boss")
from gemein import *


def build(k):
    k.group("bombe", mirror=True); C = V((-.08, 0, .12)); D = V((-.707, 0, .707)); X = V((.707, 0, .707))      # D: up in the machine, X: forwards
    def r(s, q, y, n=8, o=0.): return [C + D * (q * math.sin(2 * math.pi * (i + .5) / n) + o) + X * q * math.cos(2 * math.pi * (i + .5) / n) + V((0, s * y, 0)) for i in range(n)]
    for s in (1, -1):
        R = [r(s, .62, 2.98), r(s, .98, 2.72), r(s, 1.06, 2.40), r(s, 1.06, 2.10), r(s, .98, 1.98)]; k.loft(R + [r(s, .80, 1.98), r(s, .74, 2.30)], "black", cap1=False, wh=.022); k.mid = C + V((0, s * 2.4, 0))
        wrap(k, at(R[0], R[1], .12), at(R[0], R[1], .92), range(8), .040, "gun", inset=.012, low=False, wh=.018); wrap(k, at(R[1], R[2], .06), at(R[1], R[2], .90), range(8), .045, "yellow", inset=0, low=False, wh=.016); wrap(k, at(R[2], R[3], .04), at(R[2], R[3], .96), range(8), .040, "gun", inset=.012, low=False, wh=.016)
        k.loft([r(s, 1.02, 2.07), r(s, 1.12, 2.05), r(s, 1.08, 1.93), r(s, .86, 1.93), r(s, .80, 2.03)], "steel", cap0=False, cap1=False, wh=.016)
        F = B.Frame(C + V((0, s * 2.98, 0)), X, D, (0, s, 0)); hoop(k, F, 0, 0, .30, .44, .07, "steel", n=16, low=False, wh=.014); disc(k, F, 0, 0, .24, .045, "gun", n=12, low=False, wh=.012); k.bolts(F, [(.52 * math.cos(a), .52 * math.sin(a)) for a in (math.pi * i / 4 for i in range(8))], r=.032, h=.035)
        # the light: a disc deep in the cup and a blunt cone on it
        k.loft([r(s, .77, 2.34, 16), r(s, .77, 2.26, 16), r(s, .46, 2.22, 16), r(s, .30, 2.04, 16), r(s, .12, 1.98, 16)], "lamp", cap0=False, hide=range(16), wh=.006)
        G = B.Frame(C + V((0, s * 2.26, 0)), X, D, (0, -s, 0))
        for i in range(8): a = 2 * math.pi * i / 8; c_, s_ = math.cos(a), math.sin(a); k.plate(G, [(c_ * .50 - s_ * .035, s_ * .50 + c_ * .035), (c_ * .50 + s_ * .035, s_ * .50 - c_ * .035), (c_ * .76 + s_ * .05, s_ * .76 - c_ * .05), (c_ * .76 - s_ * .05, s_ * .76 + c_ * .05)], .045, "gun", h0=-.01, low=False, wh=.008)
        # the arm: flat and broad at the hub under the body, slender at the cup
        q = lambda y, a0, a1, b0, b1: [D * a0 + X * b0 + V((0, s * y, 0)), D * a1 + X * b0 + V((0, s * y, 0)), D * a1 + X * b1 + V((0, s * y, 0)), D * a0 + X * b1 + V((0, s * y, 0))]
        S = [q(0, 1.62, 2.95, -.62, .62), q(.55, 1.60, 2.80, -.58, .58), q(2.10, .86, 1.36, -.34, .34), q(2.62, .70, 1.12, -.26, .26)]; k.loft(S, "black", cap0=False, wl=.0, wh=.03); k.mid = V((0, s * 1.2, 0)) + D * 1.8
        for f0, f1, mat in ((.06, .30, "gun"), (.36, .48, "yellow"), (.54, .66, "yellow"), (.72, .98, "gun")): wrap(k, at(S[1], S[2], f0), at(S[1], S[2], f1), range(4), .042, mat, inset=.0, low=False, wh=.018)
    k.mid = D * 2.2; k.loft([[D * (2.25 + b) + X * a + V((0, y, 0)) for a, b in ((-.70, -.75), (.70, -.75), (.70, .70), (-.70, .70))] for y in (-.42, .42)], "gun", wh=.04, wl=.0); F = B.Frame(D * 1.50, X, (0, 1, 0), -D); disc(k, F, 0, 0, .34, .07, "steel", n=16, low=False, wh=.016); disc(k, F, 0, 0, .20, .10, "lamp", n=14, low=False, wh=.010)
    F = B.Frame(D * 2.25 + X * .70, (0, 1, 0), D, X); [k.rect(F, -.28, .28, -.45 + i * .24, -.30 + i * .24, .05, "steel", h0=0, low=False, wh=.012) for i in range(4)]


main("administrator-2-boss-bomb-hand", "hand-boss/bombe", build, edge=.030, ao=.34)
