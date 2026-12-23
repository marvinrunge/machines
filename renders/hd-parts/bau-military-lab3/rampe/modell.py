"""Military Lab 3 (node ml1e), a quarter of the sand-coloured bunker: half of a long slope, the folded corner, its inner wall, the roof with two red fins between which the neon strips lie (nodes neon1..4 stay the original's)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-lab3"); from masse import *


def build(k):
    k.stripe = ((.001, 1, .001), .62); k.group("rampe"); k.mid = P(4, 4, 0); S = "extra"
    F, q, H = wall(P(0, YF, 0), P(XB, YF, 0), P(XB, YB, ZB), P(0, YB, ZB), (0, .5, .9)); d = 1 if F.u.x > 0 else -1; X = lambda x: d * (x - XB / 2)
    face(k, [P(0, YF, 0), P(XB, YF, 0), P(XB, YB, ZB), P(0, YB, ZB)], (0, .5, .9)); o = lambda x0, x1, b0, b1: [(X(x0), b0), (X(x1), b0), (X(x1), b1), (X(x0), b1)]
    armour(k, F, o(0, 4.0, .05, 2.3), h=.18, mat=S, bolts=.08); armour(k, F, o(4.0, XB, .05, 3.6), h=.18, mat=S, bolts=.08); armour(k, F, o(4.9, XB, 3.6, 8.1), h=.18, mat=S, bolts=.08); armour(k, F, o(4.9, XB, 8.1, H - .1), h=.18, mat=S, bolts=.08); vents(k, F, *sorted((X(5.75), X(7.45))), 4.3, 6.9, n=7, h=.36)
    # the corner: two folded fields, on the outer one a round intake with a slot beside it
    T, A, B, C = P(XB, YB, ZB), P(XB, YF, 0), P(XC, YC, 0), P(XC, YB, 0); face(k, [T, A, B], (.3, .4, .8)); face(k, [T, B, C], (.7, 0, .7)); L = lambda a, b, t: a.lerp(b, t)
    k.skin([[A, L(A, B, .52), L(T, L(A, B, .52), .46), L(T, A, .46)]], .18, S, inset=.05, wh=.045, out=(.3, .4, .8)); k.skin([[L(A, B, .52), B, L(T, B, .46), L(T, L(A, B, .52), .46)]], .18, S, inset=.05, wh=.045, out=(.3, .4, .8)); k.skin([[T, L(T, A, .46), L(T, B, .46)]], .18, S, inset=.05, wh=.045, out=(.3, .4, .8))
    k.skin([[C, L(C, B, .5), L(T, L(C, B, .5), .48), L(T, C, .48)]], .18, S, inset=.05, wh=.045, out=(.7, 0, .7)); k.skin([[L(C, B, .5), B, L(T, B, .48), L(T, L(C, B, .5), .48)]], .18, S, inset=.05, wh=.045, out=(.7, 0, .7)); k.skin([[T, L(T, B, .48), L(T, C, .48)]], .18, S, inset=.05, wh=.045, out=(.7, 0, .7))
    u = (B - A).normalized(); n = (B - A).cross(T - A).normalized(); n = n if n.z > 0 else -n; G = Frame(L(A, B, .46) + (T - A) * .19, u, n.cross(u) if n.cross(u).z > 0 else -n.cross(u), n); porthole(k, G, -1.05, 1.35, .88, bars=5, h=.34, mat="gun", on=.18); vents(k, G, .55, 2.35, 1.0, 1.75, n=3, h=.36)
    n = (B - C).cross(T - C).normalized(); n = n if n.z > 0 else -n; u = P(0, 1, 0); G = Frame(L(C, T, .24) + P(0, 2.1, 0), u, n.cross(u) if n.cross(u).z > 0 else -n.cross(u), n); lamp_strip(k, G, -.9, .9, -.16, .16, h=.27); bolt(k, G, -1.5, -1.0, .08, .18); bolt(k, G, 1.9, -1.0, .08, .18)
    for a, b, o_ in ((A, T, (.2, .5, .8)), (B, T, (.6, .3, .8)), (C, T, (.6, -.5, .7))): edge_beam(k, L(a, b, .012), b, .15, "gun", out=o_, cap0=False, cap1=False)
    # the inner wall beside the way in
    W0 = Frame(P(XB, YB, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0)); w = [(0, 0), (XC - XB, 0), (0, ZB)]; face(k, [W0(*p) for p in w], (0, -1, 0)); armour(k, W0, [(.05, .62), (5.75, .62), (3.0, 3.45), (.05, 3.45)], h=.16, mat=S, bolts=.08); armour(k, W0, [(.05, 3.45), (3.0, 3.45), (.05, 6.5)], h=.16, mat=S); plinth(k, P(XB, YB, 0), P(XC - .9, YB, 0), (0, -1, 0), h=.60, t=.26, ends=(False, True))
    # ---- the roof beside the block, two fins with a sunken red bed for the strips
    R = Frame((0, 0, ZB), (1, 0, 0), (0, 1, 0), (0, 0, 1)); face(k, [P(BX, 0, ZB), P(XB, 0, ZB), P(XB, YB, ZB), P(BX, YB, ZB)], (0, 0, 1)); z = lambda x: 8.87 - 2.17 * (x - 5.235) / 3.01
    for y0, y1 in ((.02, .78), (2.52, 4.20)): armour(k, R, [(BX, y0), (XB - .1, y0), (XB - .1, y1), (BX, y1)], h=.10, mat="black", gap=.03)
    for y0, y1 in ((.77, 2.52), (4.21, 5.97)):
        k.loft([[P(x, y, h) for x, h in ((BX - .1, ZB), (XB, ZB), (XB, z(XB) - .42), (BX - .1, z(BX - .1) - .42))] for y in (y0 + .1, y1 - .1)], "hole", wh=.02, hide=(0, 3))
        for y in (y0 + .03, y1 - .03): k.loft([[P(x, y + e, h) for x, h in ((BX - .1, ZB), (XB + .12, ZB), (XB + .12, z(XB) + .16), (BX + .30, z(BX + .30) + .16), (BX - .1, BZ - .12))] for e in (-.12, .12)], "red", wh=.045, hide=(0, 4))
    edge_beam(k, P(XB + .02, 0, ZB - .02), P(XB + .02, YB, ZB - .02), .16, "gun", out=(1, 0, .6), cap0=False, cap1=False)


main("military-lab-3-ramp-hand", FO + "rampe", build)
viertel("rampe", "rampe")
