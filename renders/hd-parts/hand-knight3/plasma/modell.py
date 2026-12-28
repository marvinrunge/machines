"""The Knight 3's plasma cannon by hand, after the larger one of the Knights 4 and 5 but in its own shorter proportions and upright: x forward, y sideways, z up. lamp = the green plasma (gruen.py). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-knight3")
from kit3 import *


def build(k):
    k.group("kanone", mirror=True); O = lambda x, Z, d, c, Y: [V((x, y, z)) for z, y in ((Z, -d), (Z, d), (c, Y), (-c, Y), (-Z, d), (-Z, -d), (-c, -Y), (c, -Y))]      # sides: 0 above, 2 and 6 the flanks, 4 below
    R = [O(.39, .82, .22, .44, .44), O(.46, .91, .28, .50, .54), O(.90, .94, .34, .50, .74), O(1.30, .94, .34, .50, .74), O(1.38, .85, .30, .42, .66)]; k.loft(R, "black", wh=.028); k.mid = V((.9, 0, 0))
    wrap(k, at(R[1], R[2], .08), at(R[1], R[2], .92), range(8), .042, "gun", inset=0, wh=.018); wrap(k, at(R[2], R[3], .06), at(R[2], R[3], .34), range(8), .035, "yellow", inset=0, wh=.014); wrap(k, at(R[2], R[3], .46), at(R[2], R[3], .98), range(8), .052, "gun", inset=0, wh=.017)
    for s in (1, -1):
        i = 2 if s > 0 else 6; c = [(l[i] + l[i + 1]) / 2 for l in (R[1], R[2])]; G = B.Frame(c[0].lerp(c[1], .52), (c[1] - c[0]).normalized(), (0, 0, 1), (0, s, 0))
        for i in range(4): x = -.180 + i * .098; k.plate(G, [(x, -.37), (x + .060, -.37), (x + .060, .37), (x, .37)], .080, "steel", h0=.02, taper=.010, wh=.010, low=i % 2 == 0)
    F = B.Frame((.39, 0, 0), (0, 0, 1), (0, 1, 0), (-1, 0, 0)); k.rect(F, -.64, .64, -.27, .27, .05, "gun", cut=.08, wh=.018); T.slats(k, F, -.46, .46, -.18, .18, 4, h=.075, mat="steel"); k.bolts(F, [(a, b) for a in (-.56, .56) for b in (-.15, .15)], r=.026, h=.07)
    # the plasma: a wedge that fills the whole mouth and both open flanks
    k.loft([[V((x, y, z)) for z, y in ((Z, -Y), (Z, Y), (-Z, Y), (-Z, -Y))] for x, Z, Y in ((1.30, .52, .63), (2.42, .74, .345))], "lamp", wh=.02, cap0=False)
    for t in (1, -1):      # the jaws over and under it
        J = lambda x, z0, z1, z2, d, Y, e: [V((x, y, t * z)) for z, y in ((z0, -d), (z0, d), (z1, Y), (z2, Y - e), (z2, -Y + e), (z1, -Y))]; a, b = J(1.28, .94, .58, .42, .34, .74, .05), J(2.40, .94, .82, .68, .28, .46, .045); k.mid = V((1.8, 0, t * .76))
        k.loft([a, b, J(2.49, .90, .82, .71, .25, .41, .045)], "black", wh=.024); wrap(k, at(a, b, .14), at(a, b, .52), (5, 0, 1), .050, "gun", inset=.015, wh=.016); wrap(k, at(a, b, .57), at(a, b, .87), (5, 0, 1), .055, "gun", inset=.012, wh=.016); wrap(k, at(a, b, .91), at(a, b, .99), (5, 0, 1), .065, "steel", inset=0, wh=.013)
        E = B.Frame((0, 0, t * .94), (1, 0, 0), (0, 1, 0), (0, 0, t))
        for i in range(4): y = -.208 + i * .118; k.plate(E, [(1.46, y), (1.80, y), (1.80, y + .062), (1.46, y + .062)], .080, "steel", h0=.0, taper=.010, wh=.010, low=False)
        k.plate(E, [(1.98, -.17), (2.20, -.15), (2.20, .15), (1.98, .17)], .070, "yellow", h0=.0, wh=.012, low=False)
    k.loft([O(1.27, .90, .32, .44, .70), O(1.30, .90, .32, .44, .78), O(1.38, .88, .32, .44, .78), O(1.41, .84, .30, .42, .70)], "steel", cap0=False, cap1=False, wh=.013)      # a steel collar where the plasma leaves the housing


main("plasma-cannon1-hand", FAMILY + "plasma", build, edge=.028, ao=.28, ext=.08, dist=.17)
