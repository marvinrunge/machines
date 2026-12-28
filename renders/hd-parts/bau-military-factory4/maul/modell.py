"""Military Factory 4: the three cushions in the hull's mouth (node faf3e), the towers' foot with the cabinet between them (node Chimneys; drawn about its own middle, y = 3.98)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-factory4"); from masse import *


def cushion(k, st, z0, z1, h=.85, mat="extra", soft=.7):
    """a fat roll along the stations st = [(place on the ground, direction outwards, share of its thickness)]: round face, resting on a dark lip"""
    H = z1 - z0; prof = [(-.3, 0), (.30, 0), (.72, .10), (.97, .30), (1., .52), (.88, .76), (.55, .94), (.05, 1.), (-.3, 1.)]; k.loft([[V((p[0], p[1], 0)) + V((n[0], n[1], 0)) * (x * h * t) + V((0, 0, z0 + H * (.5 + (z - .5) * (soft + (1 - soft) * t)))) for x, z in prof] for p, n, t in st], mat, wh=.05, fold=2.5, hide=range(8, 9 * len(st) - 1, 9))


def hals(k):
    """the hull's neck under the deck"""
    for s in (1, -1): m = lambda *q: mir(q, s); q = m(A2, NASE, HV, H1); tile(k, q, .0, 1., .02, .97); q = m(D, A2, H1, H2); tile(k, q, 0, 1, .02, .97); q = m(E, D, H2, H3); tile(k, q, 0, 1, .02, .97); q = m(TV, E, H3, HB); tile(k, q, 0, 1, .02, .97, mat="gun", bolts=0)


def build(k):
    k.stripe = ((.001, 1, 1), .62); k.group("maul", mirror=True)
    # the mouth's inside: dark walls behind the cushions
    k.fine = .3
    for s in (1, -1):
        for q in ([(7.63, 0, 0), (11.03, s * 10.9, 0), (8.95, 0, 5.32)], [(11.03, s * 10.9, 0), (13.55, s * 9.6, 5.19), (8.95, 0, 5.32)], [(17.94, s * 6.1, 9.12), (8.95, 0, 5.32), (13.55, s * 9.6, 5.19)], [(12.63, 0, 9.2), (8.95, 0, 5.32), (17.94, s * 6.1, 9.12)], [(12.63, 0, 9.2), (17.94, s * 6.1, 9.12), (21.58, 0, 9.11)]): face(k, q, (1, 0, -.3), "black")
        k.fine = .3
        # three levels: a dark core, the cushion, a steel lip under it
        for z0, z1, T_, K_, E_ in ((0., 3.10, 20.75, (15.95, 6.55), (9.9, 9.25)), (3.16, 6.0, 20.55, (15.95, 5.85), (11.0, 7.8)), (6.06, 9.0, 20.35, (16.3, 5.2), (13.3, 7.0))):
            t, a, e = V((T_, 0, 0)), V((K_[0], s * K_[1], 0)), V((E_[0], s * E_[1], 0)); n0, n1 = [(V((d.y, -d.x, 0)) * (1 if V((d.y, -d.x, 0)).dot(V((1, s * .3, 0))) > 0 else -1)).normalized() for d in ((a - t), (e - a))]; na = (n0 + n1).normalized() * 1.04; nt = V((1, 0, 0)) * 1.12; up = V((0, 0, 1))
            for p, q, n in ((t, a, n0), (a, e, n1)): k.fine = .2; face(k, [p + up * z0, q + up * z0, q + up * z1, p + up * z1], n, "black")
            k.fine = .75; l0, l1 = [p.lerp(q, u) for p, q, u in ((t, a, .5), (a, e, .8))]; cushion(k, [(t, nt, 1.), (l0, n0, 1.), (a, na, .97), (a.lerp(e, .45), n1, .85), (l1, n1, .45)], z0 + .42, z1 - .06)
            k.fine = 1.; lip = lambda d, z: [t + nt * d + up * z, a + na * d + up * z, e + n1 * d + up * z]; k.loft([[p, q, r, w] for p, q, r, w in zip(lip(-.1, z0 + .0), lip(1.02, z0), lip(.95, z0 + .40), lip(-.1, z0 + .46))], "gun", wh=.05, cap0=False)
            for u in (.25, .75): p = t.lerp(a, u) + n0 * .96 + up * (z0 + .21); bolt(k, Frame(p, V((-n0.y, n0.x, 0)), up, n0), 0, 0, .08, 0)
        k.fine = .6
        # upright ribs where the cushions end at the hull
        for x, y, z in ((10.6, 9.75, 4.6), (12.2, 9.1, 5.4)): k.loft([[P(x + dx, s * (y + dy), h) for dx, dy in ((-.2, -.5), (.35, -.5), (.35, .1), (-.2, .1))] for h in (0, z)], "gun", cap0=False, wh=.05)
    k.fine = 1.; hals(k); k.mid = V((0, 0, 0))
    # ---------------- the towers' foot, its middle at y = 0
    k.group("sockel", mirror=True); k.fine = 1.; Q = [(1.88, 8.20), (-1.62, 9.59), (-4.94, 4.05), (-3.06, 0)]; Z = 3.39; R = Frame((0, 0, Z), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for s in (1, -1):
        o = [(x, y * s) for x, y in Q]; face(k, [(*p, Z) for p in ((.43, 0), *o)], (0, 0, 1))
        for a, b in zip(o, o[1:]):
            n = V((-(b[1] - a[1]), b[0] - a[0], 0)); n = n if n.dot(V((a[0] + b[0], a[1] + b[1] - s * 8, 0))) > 0 else -n; face(k, [(*a, 0), (*b, 0), (*b, Z), (*a, Z)], n); F, q, H = wall((*a, 0), (*b, 0), (*b, Z), (*a, Z), n); l = (V(a) - V(b)).length
            courses(k, F, q, [[0] if l > 5.5 else []], [.62, Z - .02], h=.17, bolts=.08); d = (V((*b, 0)) - V((*a, 0))).normalized() * .15; plinth(k, V((*a, 0)) - d, V((*b, 0)) + d, n, h=.64, t=.28); edge_beam(k, (*a, Z), (*b, Z), .17, "gun")
            if l > 5.5: lamp_strip(k, F, .9, 2.1, 2.35, 2.65, h=.27); vents(k, F, -2.3, -.9, 1.0, 2.6, n=4, h=.28)
        armour(k, R, shrink([(.3, 0), *o], .16), h=.10, mat="gun", gap=.04)
        # the cabinet between the towers: tapered, a door with hinges, slats below
    X, B = -3.55, 1.12; box = lambda d, z: [P(-1.2, -B - d, z), P(X - d, -B - d, z), P(X - d, B + d, z), P(-1.2, B + d, z)]
    k.loft([box(0, Z), box(0, 12.4), box(-.32, 13.5)], "red", cap0=False, wh=.07, hide=(3, 7)); F = Frame((X, 0, Z), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); vents(k, F, -.55, .55, .55, 2.35, n=6, h=.24); armour(k, F, [(-.78, 3.3), (.78, 3.3), (.78, 7.6), (-.78, 7.6)], h=.14, bolts=.07, bolt_in=.22, h0=.0); lamp_strip(k, F, -.42, .42, 8.25, 8.55, h=.12)
    for z in (4.0, 6.7): k.rect(F, -.95, -.62, z - .2, z + .2, .22, "steel", h0=.05, wh=.03, low=False)
    k.rect(F, .42, .56, 4.9, 5.9, .24, "steel", h0=.1, wh=.03, low=False); k.loft([box(.10, 9.15), box(.10, 9.5)], "gun", wh=.05, hide=(3,))


main("military-factory-4-front-hand", "bau-military-factory4/maul", build)
turned("bau-military-factory4/maul", "sockel", "sockel0", 0, (0, 3.98, 0))
