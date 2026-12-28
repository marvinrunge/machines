"""Civilian Lab 1, a door leaf (nodes l_d, r_d = its mirror image): slides sideways into the wall, so nothing stands further out than its face did."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from bau_teile import *


def build(k):
    k.group("tuer"); k.stripe = ((.001, 1, 1), .62); y0, y1, z0, z1 = -1.77, 1.715, -2.37, 2.37
    k.loft([[V((x, y, z)) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))] for x in (-.62, -.14)], "gun", wh=.04); F = Frame((-.14, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    armour(k, F, [(y0, -1.42), (y1, -1.42), (y1, .10), (y0, .10)], h=.12, gap=.05, h0=-.02, bolts=.065, bolt_in=.22); armour(k, F, [(y0, .10), (y1, .10), (y1, z1), (y0, z1)], h=.12, gap=.05, h0=-.02, bolts=.065, bolt_in=.22)
    k.rect(F, y0 + .06, y1 - .06, z0 + .05, -1.46, .10, "steel", h0=-.02, wh=.025); k.rect(F, y0 + .13, y1 - .13, z0 + .12, -1.54, .118, "stripe", h0=.08, wh=.01, low=False)
    k.rect(F, -.95, .85, .62, 1.78, .135, "gun", h0=.05, cut=.16, wh=.03, low=False); k.rect(F, -.78, .68, .79, 1.61, .128, "hole", h0=.05, cut=.10, wh=.01, low=False)
    for i in range(3): b = .86 + .25 * i; k.rect(F, -.68, .58, b, b + .14, .138, "lamp", h0=.05, wh=.02, low=False)
    k.rect(F, 1.38, 1.62, -.95, -.35, .138, "steel", h0=.05, wh=.03, low=False)      # the handle bar at the leaf's free edge


main("civilian-lab-1-door-hand", "bau-civilian-lab/tuer", build, ext=.08, dist=.2)
