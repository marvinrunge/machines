"""Military Factory 4, the hull (node faf3e): a faceted red shell of folded armour; its neck and the open machine room on its back are in ../deck."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-factory4"); from masse import *


def build(k):
    k.stripe = ((1, .001, 1), .62); k.group("rumpf", mirror=True)
    for s in (1, -1):
        m = lambda *q: mir(q, s)
        for q in ((C2, G, B2), (B2, D, A2), (B2, E, D), (B2, G, E)): tri(k, *m(*q))
        k.fine = .3; face(k, m(C0, P(-10.2, 0, 0), CB, C1), (-1, 0, 0)); k.fine = 1.
        # lower flank: three plates and a field of steel slats, a plinth below
        q = m(B0, A0, A1, B1); lo, hi = .115, .985; F, w, H = wall(q[0], q[1], q[2], q[3], (0, s, .3)); d = 1 if F.u.x > 0 else -1
        tile(k, q, .0, .30, lo, hi); base(k, q, .30, .62, 0, .62); tile(k, q, .30, .62, .62, hi); tile(k, q, .62, 1., lo, hi); X = lambda x: (x - F.o.x) * d; a0, a1 = sorted((X(4.15), X(7.45))); vents(k, F, a0, a1, .95, 3.45, n=6, h=.34)
        plinth(k, m(B0)[0], m(A0)[0], (0, s, 0), h=.62, t=.30, ends=(False, True)); q = m(C0, B0, B1, C1); tile(k, q, 0, .52, .13, .985); tile(k, q, .52, 1, .10, .985); plinth(k, m(C0)[0], m(B0)[0] + (m(B0)[0] - m(C0)[0]).normalized() * .12, (-.3, s, 0), h=.62, t=.30, ends=(True, False))
        # upper flank and shoulder
        q = m(B1, A1, A2, B2); tile(k, q, 0, .55, .015, .985); tile(k, q, .55, 1, .015, .985); q = m(C1, B1, B2, C2); tile(k, q, 0, .45, .015, .985); tile(k, q, .45, 1, .015, .985)
        F = on(q, 0, .45, .015, .985, False); vents(k, F, -1.10, .40, -.60, .55, n=4, h=.36); F = on(q, .45, 1, .015, .985, True); lamp_strip(k, F, -1.1, .5, -.16, .16, h=.32)
        q = m(C1, CB, CM, C2); tile(k, q, 0, .97, .02, .97); k.mid = MID
        k.skin([m(C2, G, B2)], .20, "red", inset=.05, wh=.045); k.skin([m(B2, D, A2), m(B2, E, D), m(B2, G, E)], .20, "red", inset=.05, wh=.045)
        # the slope to the tower: a dark field with slats left open in red
        q = m(C2, CM, TB, G); tile(k, q, 0, .60, .03, .97); tile(k, q, .60, 1., .03, .97, h=.10, mat="gun", bolts=0)
        # beams along the visor and the ridge between flank and shoulder
        for a, b, o in ((A0, A1, (1, s, 0)), (A1, A2, (1, s, .4)), (A2, NASE, (1, s * .6, -.2))): edge_beam(k, m(a)[0] + V((.05, 0, 0)), m(b)[0] + V((.05, 0, 0)), .20, "gun", out=o, cap0=False, cap1=False)


main("military-factory-4-hull-hand", "bau-military-factory4/rumpf", build)
