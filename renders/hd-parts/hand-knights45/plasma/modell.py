"""Plasma cannon of the Knights 4 and 5 by hand, in the recoil node's space: x forward, y up (the node lies on its side), z sideways. lamp = the green plasma (gruen.py). -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-knights45")
from kit45 import *


def build(k):
    k.group("kanone", mirror=True); O = lambda x, Y, d, c, Z: [V((x, y, z)) for y, z in ((Y, -d), (Y, d), (c, Z), (-c, Z), (-Y, d), (-Y, -d), (-c, -Z), (c, -Z))]      # sides: 0 above, 2 and 6 the flanks, 4 below
    R = [O(-1.68, .78, .26, .46, .42), O(-1.60, .90, .34, .52, .54), O(-1.10, .93, .42, .52, .90), O(-.62, .93, .42, .52, .90), O(-.52, .84, .36, .44, .80)]; k.loft(R, "black", wh=.030); k.mid = V((-1.1, 0, 0))
    wrap(k, at(R[1], R[2], .10), at(R[1], R[2], .92), range(8), .045, "gun", inset=0, wh=.020); wrap(k, at(R[2], R[3], .06), at(R[2], R[3], .40), range(8), .035, "yellow", inset=0, wh=.014); wrap(k, at(R[2], R[3], .50), at(R[2], R[3], .98), range(8), .055, "gun", inset=0, wh=.018)
    # ribbed flanks, the back's grille
    for s in (1, -1):
        i = 2 if s > 0 else 6; c = [(l[i] + l[i + 1]) / 2 for l in (R[1], R[2])]; G = B.Frame(c[0].lerp(c[1], .52), (c[1] - c[0]).normalized(), (0, 1, 0), (0, 0, s))
        for i in range(5): x = -.235 + i * .10; k.plate(G, [(x, -.40), (x + .062, -.40), (x + .062, .40), (x, .40)], .085, "steel", h0=.02, taper=.010, wh=.010, low=i % 2 == 0)
        for t in (1, -1): E = B.Frame((0, t * .93, 0), (1, 0, 0), (0, 0, 1), (0, t, 0)); [k.plate(E, [(x, s * .06), (x + .062, s * .06), (x + .062, s * .30), (x, s * .30)], .075, "steel", h0=.0, taper=.010, wh=.010, low=False) for x in (-1.46, -1.36, -1.26, -1.16)]
    F = B.Frame((-1.68, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); k.rect(F, -.60, .60, -.30, .30, .05, "gun", cut=.08, wh=.018); T.slats(k, F, -.46, .46, -.20, .20, 4, h=.075, mat="steel", low=False); k.bolts(F, [(a, b) for a in (-.54, .54) for b in (-.18, .18)], r=.026, h=.07)
    # the plasma: a wedge that fills the whole mouth and both open flanks
    k.loft([[V((x, y, z)) for y, z in ((Y, -Z), (Y, Z), (-Y, Z), (-Y, -Z))] for x, Y, Z in ((-.60, .46, .74), (1.58, .72, .40))], "lamp", wh=.02, cap0=False)
    # the jaws over and under it, with ribs and a steel lip
    for t in (1, -1):
        J = lambda x, y0, y1, y2, d, Z, e: [V((x, t * y, z)) for y, z in ((y0, -d), (y0, d), (y1, Z), (y2, Z - e), (y2, -Z + e), (y1, -Z))]; a, b = J(-.66, .93, .56, .40, .42, .90, .06), J(1.56, .93, .80, .66, .34, .53, .05); k.mid = V((.5, t * .75, 0))
        k.loft([a, b, J(1.68, .89, .80, .69, .30, .47, .05)], "black", wh=.026); wrap(k, at(a, b, .10), at(a, b, .50), (5, 0, 1), .05, "gun", inset=.02, wh=.018)
        wrap(k, at(a, b, .55), at(a, b, .88), (5, 0, 1), .055, "gun", inset=.015, wh=.018); wrap(k, at(a, b, .91), at(a, b, .99), (5, 0, 1), .07, "steel", inset=0, wh=.014)
        E = B.Frame((0, t * .93, 0), (1, 0, 0), (0, 0, 1), (0, t, 0))
        for i in range(5): z = -.27 + i * .118; k.plate(E, [(-.34, z), (.40, z), (.40, z + .062), (-.34, z + .062)], .085, "steel", h0=.0, taper=.010, wh=.010, low=i % 2 == 0)
        k.plate(E, [(.74, -.20), (1.12, -.16), (1.12, .16), (.74, .20)], .070, "yellow", h0=.0, wh=.012, low=False); k.bolts(E, [(x, z) for x in (.66, 1.20) for z in (-.26, .26)], r=.026, h=.080)
    # a steel collar where the plasma leaves the housing
    k.loft([O(-.64, .90, .40, .50, .86), O(-.60, .90, .40, .50, .94), O(-.50, .88, .40, .50, .94), O(-.46, .84, .36, .48, .84)], "steel", cap0=False, cap1=False, wh=.014)


main("plasma-cannon-hand", FAMILY + "plasma", build, edge=.030, ao=.30)
