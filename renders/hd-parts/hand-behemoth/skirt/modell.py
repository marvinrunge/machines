"""Behemoth 5 by hand: the skirts of a track, both faces alike, in the Grunt 2's manner; drawn in, so that the belt shows all round. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-behemoth")
from beh_kit import *
G = [(5.72, 1.05), (5.87, .77), (5.38, -1.05), (-5.38, -1.05), (-5.87, .77), (-5.72, 1.05)]


def build(k):
    k.group("skirt"); R = lambda d, y: [V((x, y, z)) for x, z in shrink(G, d)]
    for s in (1, -1):
        k.loft([R(.16, s * 1.30), R(.16, s * 1.50), R(.30, s * 1.50)], "hole", cap0=False, cap1=False, wh=.012)      # the dark floor behind the belt's edge: nobody looks into the empty belt
        k.loft([R(.30, s * 1.46), R(.30, s * 1.74), R(.43, s * 1.87)], "gun", cap0=False, wh=.024); F = B.Frame((0, s * 1.87, 0), (.945, 0, 0), (0, 0, .71), (0, s, 0)); z0, z1 = -.72, .72
        # red ends, red middle strips over a yellow sill, the original's bars and its hook between them
        for q in ([(-5.42, .60), (-5.28, z1), (-2.02, z1), (-2.02, z0), (-5.02, z0)], [(5.42, .60), (5.28, z1), (2.42, z1), (2.42, z0), (5.02, z0)]): k.plate(F, q, .085, "red", taper=.03, wh=.022)
        k.rect(F, -1.96, 2.36, .47, z1, .085, "red", taper=.02, wh=.018); k.rect(F, -1.96, 2.36, z0, -.50, .085, "yellow", taper=.02, wh=.016); k.rect(F, -1.96, 2.36, -.47, .44, .02, "hole", low=False, wh=.005)
        for i in range(4): k.tube(F(-1.86, -.335 + i * .213, .065), F(.62, -.335 + i * .213, .065), .060, "steel", n=8, wh=.012)
        for a in (-1.92, .66): k.rect(F, a - .04, a + .06, -.46, .43, .150, "gun", wh=.014)
        k.loft([[F(a, b, h) for a, b in ((.98, -.32), (1.24, -.32), (1.24, .06), (1.72, .06), (1.92, -.20), (2.10, -.10), (1.96, .28), (1.80, .34), (.98, .34))] for h in (0., .150)], "steel", cap0=False, wh=.024)
        # yellow corners at the red ends
        for d in (1, -1): k.plate(F, [(d * 2.75, -.50), (d * 3.65, -.50), (d * 3.35, -.12), (d * 2.75, -.12)], .100, "yellow", h0=.05, low=False, wh=.012)
        k.bolts(F, [(-5.15, .52), (-4.90, -.50), (-2.24, .50), (-2.24, -.50), (5.15, .52), (4.90, -.50), (2.62, .50), (4.0, .52), (-3.8, .52), (4.1, -.52), (-4.1, -.52)], r=.045, h=.112)


main("constructor-5-behemoth-skirt-hand", "hand-behemoth/skirt", build, edge=.034, ao=.40)
