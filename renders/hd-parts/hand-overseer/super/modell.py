"""The advanced supercharge by hand (the right arm): an eight-sided drum with light bands, a dark cone, two jaws with green light between them. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-overseer")
from gemein import *


def build(k):
    k.group("gun", mirror=True); O = lambda f, x, c=.195: [V((x, y * f, z * f)) for y, z in ((-c, -.49), (c, -.49), (.49, -c), (.49, c), (c, .49), (-c, .49), (-.49, c), (-.49, -c))]
    k.loft([O(.30, -1.14), O(.88, -.93), O(.90, .80), O(.42, 1.03)], "black", wh=.022)
    for x0, x1 in ((-.92, -.80), (-.74, -.66), (.54, .62), (.68, .82)): k.loft([O(.85, x0), O(1.0, x0), O(1.0, x1), O(.85, x1)], "steel", cap0=False, cap1=False, wh=.010)
    A, C = O(.90, -.62), O(.90, .50)
    for i in (0, 4): wrap(k, A, C, (i,), .040, "steel", inset=.012, wh=.014)      # above and below a light plate with a round, slanting dark ones, outside louvres
    for i in (1, 3, 5, 7): wrap(k, A, C, (i,), .045, "gun", inset=.014, wh=.014)
    for s in (1, -1):
        F = B.Frame((-.06, 0, s * .441), (1, 0, 0), (0, 1, 0), (0, 0, s)); hoop(k, F, .14, 0, .13, .185, .085, "gun", n=16, low=s > 0, wh=.010); disc(k, F, .14, 0, .12, .050, "hole", n=16, low=False, wh=.003); disc(k, F, .14, 0, .065, .085, "steel", n=12, low=False, wh=.010)
        for i in range(3): k.rect(F, -.44, -.12, -.115 + i * .085, -.060 + i * .085, .060, "gun", low=False, wh=.008)
        k.bolts(F, [(x, y * .135) for x in (-.50, .48) for y in (1, -1)], r=.022, h=.060)
        F = B.Frame((-.06, s * .441, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); k.rect(F, -.54, .54, -.165, .165, .012, "hole", low=False, wh=.003)
        for i in range(9): k.rect(F, -.52 + i * .118, -.455 + i * .118, -.17, .17, .055, "gun" if i % 2 else "steel", h0=0, low=i % 2 == 0, wh=.010)
    # steps on the front cone, then the glowing lens
    for x, f in ((.845, .82), (.895, .70), (.945, .58)): k.loft([O(f, x), O(f - .015, x + .030), O(f - .1, x + .034)], "gun", cap0=False, cap1=False, wh=.008)
    ring = lambda q, x: ringx(q, x, n=10); k.loft([ring(.20, .98), ring(.20, 1.08), ring(.165, 1.11), ring(.135, 1.11), ring(.13, 1.05)], "steel", cap0=False, cap1=False, wh=.010); k.loft([ring(.135, 1.02), ring(.135, 1.065), ring(.05, 1.10)], "lamp", cap0=False, wh=.004)
    for x in (-1.0, -1.06): e = (x + 1.14) * 2.6; k.loft([O(.40 + e, x - .015), O(.44 + e, x), O(.44 + e, x + .03), O(.40 + e, x + .04)], "gun", cap0=False, cap1=False, low=False, wh=.008)
    # the jaws: seen from above wedges, their inner faces alight behind dark bars
    for s in (1, -1):
        P = lambda x, y0, y1, z0, z1: [V((x, s * y0, -z0)), V((x, s * y1, -z1)), V((x, s * y1, z1)), V((x, s * y0, z0))]
        k.loft([P(.60, .235, .40, .15, .10), P(1.10, .235, .42, .18, .10), P(1.36, .225, .40, .19, .09), P(1.62, .20, .25, .16, .10)], "black", wh=.014, cap0=False); k.loft([P(1.30, .210, .425, .205, .105), P(1.36, .205, .425, .21, .10), P(1.64, .180, .262, .175, .11), P(1.655, .19, .25, .16, .10)], "steel", wh=.012)
        F = B.Frame((1.10, s * .235, 0), (1, 0, 0), (0, 0, 1), (0, -s, 0)); k.plate(F, [(-.16, -.125), (.20, -.145), (.20, .145), (-.16, .125)], .030, "lamp", wh=.004)
        for i in range(4): k.rect(F, -.155 + i * .105, -.120 + i * .105, -.155, .155, .048, "black", low=False, wh=.006)
        G = B.Frame((1.485, s * .192, 0), V((.27, -s * .025, 0)).normalized(), (0, 0, 1), (0, -s, 0)); k.rect(G, -.10, .12, -.115, .115, .012, "lamp", cut=.03, wh=.003, low=False)
        U = B.Frame((1.08, s * .41, 0), (1, 0, 0), (0, 0, 1), (0, s, 0)); T.slats(k, U, -.12, .20, -.07, .07, 3, h=.035, mat="gun", low=False)


main("administrator-2-overseer-supercharge-hand", "hand-overseer/super", build, edge=.022, ao=.24)
