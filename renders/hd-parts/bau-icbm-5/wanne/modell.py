"""ICBM silo 5, what stands still (node Hip): the sloped skirt, sand plates like teeth into red ones, the rim, the pit inside. Drawn for x >= 0 and mirrored at y = 0; the other half is the same turned by 180 degrees."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_rest import *
Z = 5.59


def teeth(k, F, q, H, cells, foot=.46):
    """a wall in upright cells [(from, to, share of the height where sand ends and red begins)] over a metal foot"""
    armour(k, F, cut(q, 1, .05, foot), h=.24, mat="gun", gap=.02, wh=.05)
    for a0, a1, t in cells:
        c = cut(q, 0, a0, a1); armour(k, F, cut(c, 1, foot, t * H), h=.21, mat="extra", bolts=.085, bolt_in=.34, wh=.045); armour(k, F, cut(c, 1, t * H, H - .22), h=.15, mat="red", bolts=.075, bolt_in=.30)


def build(k):
    k.group("viertel", mirror=True)
    walls = [((17.71, -6.73, 0), (17.71, 6.73, 0), (12.9, 4.9, Z), (12.9, -4.9, Z), (1, 0, .6)), ((6.8, 6.73, 0), (17.71, 6.73, 0), (12.9, 4.9, Z), (4.9, 4.9, Z), (0, 1, .3)), ((0, 12.08, 0), (6.8, 6.73, 0), (4.9, 4.9, Z), (0, 8.8, Z), (.6, .7, .4))]
    W3 = []
    for *P, o in walls: face(k, P, o, "black"); W3.append(wall(*P, o))
    (F0, q0, H0), (F1, q1, H1), (F2, q2, H2) = W3
    teeth(k, F0, q0, H0, [(None, -2.5, .40), (-2.5, 2.5, .60), (2.5, None, .40)]); s1, s2 = (1 if F1.u.x > 0 else -1), (1 if F2.u.x > 0 else -1)
    teeth(k, F1, q1, H1, [(None, -2.1, .40), (-2.1, 1.9, .62), (1.9, None, .40)] if s1 > 0 else [(None, -1.9, .40), (-1.9, 2.1, .62), (2.1, None, .40)]); teeth(k, F2, q2, H2, [(None, -.4, .42), (-.4, None, .62)] if s2 > 0 else [(None, .4, .62), (.4, None, .42)])
    G = Frame(F0(0, 0, .15), F0.u, F0.v, F0.n); lamp_strip(k, G, -.75, .75, H0 * .80 - .13, H0 * .80 + .13, h=.08, low=False)
    G = Frame(F1(0, 0, .15), F1.u, F1.v, F1.n); vents(k, G, -4.05 * s1 - .8, -4.05 * s1 + .8, H1 * .56, H1 * .80, n=4, h=.24); k.rect(G, -.6 * s1 - .5, -.6 * s1 + .5, H1 * .56, H1 * .78, .22, "gun", h0=-.03, cut=.14, wh=.04)
    edge_beam(k, (17.62, 6.70, .06), (12.86, 4.88, Z - .10), .17, "gun", out=(1, .8, .6), cap0=False, cap1=False); edge_beam(k, (6.80, 6.80, .1), (4.92, 4.95, Z - .10), .12, "gun", out=(.3, 1, .4), cap0=False, cap1=False)
    # the rim: one band round the top
    N = [((12.97, -.02), (12.50, -.02)), ((12.97, 4.98), (12.50, 4.50)), ((4.94, 4.98), (4.58, 4.50)), ((0, 8.90), (0, 8.18))]; k.loft([[V((*i, 5.12)), V((*o, 5.12)), V((*o, Z)), V((*i, Z))] for o, i in N], "gun", cap0=False, cap1=False, wh=.06)
    for x in (6.6, 9.0, 11.4): bolt(k, Frame((x, 4.74, Z), (1, 0, 0), (0, 1, 0), (0, 0, 1)), 0, 0, .08, 0)
    # the pit: dark walls with panels, lamps, a floor with a striped edge round the platform
    I = [(12.55, -4.5), (12.55, 4.5), (4.6, 4.5), (0, 8.2)]; k.fine = .5
    for (a, b), o in zip(zip(I, I[1:]), ((-1, 0, 0), (0, -1, 0), (-.6, -.8, 0))):
        P = ((*a, .5), (*b, .5), (*b, 5.14), (*a, 5.14)); face(k, P, o, "black"); F, q, H = wall(*P, o); L = max(p[0] for p in q); cs = [[-1.6, 1.6]] if L < 4 else [[-1.6, 1.6]] if o[0] == -1 else [[-L / 3, L / 3]]
        courses(k, F, q, cs * 2, [.05, 2.5, H], h=.10, mat="gun", bolts=.07, low=False)
        if o[1] == -1: [(k.rect(F, a_ - .75, a_ + .75, 3.2, 3.65, .20, "steel", h0=.0, cut=.12, wh=.03), k.rect(F, a_ - .6, a_ + .6, 3.33, 3.52, .22, "lamp", h0=.15, wh=.02, low=False)) for a_ in (-1.9, 1.9)]
    for P in ([(4.6, -4.5), (12.55, -4.5), (12.55, 4.5), (4.6, 4.5)], [(0, -8.2), (4.6, -4.5), (4.6, 4.5), (0, 8.2)]): face(k, [(*p, .5) for p in P], (0, 0, 1), "black")
    F = Frame((0, 0, .5), (1, 0, 0), (0, 1, 0), (0, 0, 1)); q = dict(low=False, wh=.03); k.rect(F, 5.0, 5.55, -4.4, 4.4, .06, "stripe", **q)
    for x0, x1 in ((5.65, 9.0), (9.1, 12.45)): k.rect(F, x0, x1, -4.4, 4.4, .06, "gun", **q); [bolt(k, F, x, 3.9, .08, .05) for x in (x0 + .4, x1 - .4)]
    for x in (6.6, 7.4, 8.2): k.rect(F, x - .22, x + .22, -2.4, 2.4, .10, "black", **q)
    k.fine = 1.; k.group("spitze", mirror=True); edge_beam(k, (0, 12.08, .05), (0, 8.84, Z - .10), .17, "gun", out=(0, 1, .6), cap0=False, cap1=False)


main("icbm-5-skirt-hand", "bau-icbm-5/wanne", build); twin("bau-icbm-5/wanne", "viertel", "180", rot(180))
