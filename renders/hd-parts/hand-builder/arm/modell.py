"""Builder 3 by hand: the arms with their grippers, meant for the Behemoths too. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-bau")
from arm_kit import *


def build(k):
    k.group("upper"); upper(k, (1.875, .0, .08), (.43, -.22, .40), (.30, .34), (.225, .24), .285, .285, cy=(.08, 0), start=.15)
    k.group("lower"); lower(k, (1.605, .13, -.085), (.245, .25), (.185, .19), .285, .170, .200, .165)
    for g, up in (("clawT", 1), ("clawB", -1)):
        k.group(g); finger(k, [(0, .03, .150, .095, 35), (.25, .185, .185, .105, 32), (.56, .300, .170, .098, 4), (.90, .245, .135, .075, -20), (1.22, .085, .055, .022, -32)], up, teeth=[(.66, .225, .105, .09), (.84, .200, .095, .085)])


main("constructor-arm-hand", "hand-builder/arm", build, edge=.020, ao=.30)
