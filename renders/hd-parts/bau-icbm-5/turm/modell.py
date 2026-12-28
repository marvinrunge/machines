"""ICBM silo 5, what rises out of the pit (node body): column, striped platform, the two stands the barrel hangs in; and its lift (nodes piston_out, piston_inn, their own space)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_rest import *


def build(k):
    k.stripe = ((1, .001, .8), .85); k.group("turm"); k.g["boden"] = -99; C = [(0, 4.0), (-3.8, 1.2), (-2.3, -3.2), (2.3, -3.2), (3.8, 1.2)]
    # the column, underground until it rises
    k.fine = .2
    for a, b in zip(C, C[1:] + C[:1]):
        o = (a[0] + b[0], a[1] + b[1], 0); P = ((*a, -10.2), (*b, -10.2), (*b, .05), (*a, .05)); face(k, P, o, "black"); F, q, H = wall(*P, o); courses(k, F, q, [[], [], []], [.02, 3.4, 6.8, H], h=.10, mat="gun", bolts=.08, low=False)
    for z in (-6.8, -3.4): k.loft([[V((x * s, y * s, z_)) for x, y in C] for z_, s in ((z - .22, 1.0), (z - .22, 1.07), (z + .22, 1.07), (z + .22, 1.0))], "steel", cap0=False, cap1=False, wh=.05)
    k.fine = 1.
    # the platform: six striped sides, plates on top, machinery between the stands
    O = [(4.55, -3.8), (4.55, 4.0), (0, 7.55), (-4.55, 4.0), (-4.55, -3.8), (0, -7.35)]; k.loft([[V((*p, z)) for p in O] for z in (0, 1.28)], "black", cap0=False, wh=.03)
    for a, b in zip(O, O[1:] + O[:1]): F, q, H = wall((*a, .0), (*b, .0), (*b, 1.28), (*a, 1.28), (a[0] + b[0], a[1] + b[1], 0)); armour(k, F, q, h=.06, mat="stripe", gap=.10, wh=.03); armour(k, F, cut(q, 1, 1.08, 1.28), h=.09, mat="gun", gap=0., wh=.03)
    T = Frame((0, 0, 1.28), (1, 0, 0), (0, 1, 0), (0, 0, 1))
    for q in (cut(cut(O, 1, 3.95), 0, None, 0), cut(cut(O, 1, 3.95), 0, 0), cut(O, 1, None, -3.85), cut(cut(O, 1, -2.5, 2.6), 0, None, -1.7)): armour(k, T, q, h=.12, mat="red", bolts=.08, bolt_in=.42)
    armour(k, T, cut(cut(O, 1, -2.5, 2.6), 0, -1.7, 1.9), h=.08, mat="gun"); vents(k, Frame(T(0, 0, .08), T.u, T.v, T.n), -1.1, 1.2, -1.8, 1.8, n=7, h=.20)
    lamp_strip(k, Frame(T(0, 0, .12), T.u, T.v, T.n), -3.7, -2.3, -.14, .14, h=.08, low=False)
    # the lift's two lugs
    for y0, y1 in ((-1.70, -1.12), (.92, 1.50)): k.loft([[V((x, y, z)) for x, z in ((2.1, 1.3), (4.35, 1.3), (3.62, 2.75), (2.85, 2.75))] for y in (y0, y1)], "steel", hide=(0,), wh=.05)
    k.tube((3.23, -1.8, 2.25), (3.23, 1.6, 2.25), .24, "gun", n=8, wh=.03)
    # a stand, at +y; its twin at -y
    k.group("bock"); k.g["boden"] = -99; tri = [(-4.1, 1.3), (4.15, 1.3), (.95, 6.75), (-.90, 6.75)]; k.loft([[V((x, y, z)) for x, z in tri] for y in (2.86, 3.74)], "black", hide=(0,), wh=.03)
    for y, s in ((2.86, -1), (3.74, 1)):
        F = Frame((0, y, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); [armour(k, F, cut(tri, 1, *r), h=.13, mat=c, bolts=.08, bolt_in=.36) for r, c in (((None, 2.35), "gun"), ((2.35, 5.0), "red"), ((5.0, None), "red"))]
        if s > 0: vents(k, Frame(F(0, 0, .13), F.u, F.v, F.n), -1.0, 1.05, 2.95, 4.3, n=4, h=.12, low=False)
    for a, b, o in (((-4.1, 1.3), (-.90, 6.75), (-1, 0, .6)), ((4.15, 1.3), (.95, 6.75), (1, 0, .6))): F, q, H = wall((a[0], 2.86, a[1]), (a[0], 3.74, a[1]), (b[0], 3.74, b[1]), (b[0], 2.86, b[1]), o); armour(k, F, [(p[0] * 1.28, p[1]) for p in q], h=.10, mat="gun", gap=.02)
    k.tube((0, 2.68, 7.55), (0, 3.92, 7.55), 1.12, "gun", n=14, wh=.06); k.tube((0, 3.88, 7.55), (0, 4.06, 7.55), .72, "steel", n=12, wh=.05); k.rect(Frame((0, 3.30, 6.9), (1, 0, 0), (0, 1, 0), (0, 0, 1)), -.9, .9, -.50, .50, .3, "gun", h0=-.3, wh=.03)
    # the lift: z along it
    k.group("zylinder"); k.g["boden"] = -99; R = lambda r, z, n=10: ring(n, r, z); k.loft([R(.74, 0), R(.74, 2.9)], "gun", cap0=True, cap1=False, wh=.03)
    for z in (.12, 1.45, 2.72): k.loft([R(.74, z - .16), R(.86, z - .16), R(.86, z + .16), R(.74, z + .16)], "steel", cap0=False, cap1=False, wh=.03)
    k.loft([R(.86, 2.80), R(.86, 2.98), R(.52, 3.02)], "steel", cap0=False, cap1=False, wh=.03)
    k.group("stange"); k.g["boden"] = -99; k.loft([R(.48, 0), R(.48, 5.3)], "steel", wh=.02); k.loft([R(.62, 5.02), R(.62, 5.5), R(.4, 5.6)], "gun", wh=.03)


main("icbm-5-lift-hand", "bau-icbm-5/turm", build); twin("bau-icbm-5/turm", "bock", "2", ((1, 0, 0), (0, -1, 0), (0, 0, 1)), at=(0, .10, 0))
