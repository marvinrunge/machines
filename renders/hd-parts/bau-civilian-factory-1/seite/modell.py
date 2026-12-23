"""Civilian Factory 1, the side wall (used on both sides) and the back with its three ventilators and hoses (node fac1e)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-factory-1/seite"; Z = 7.96; CX, CY = 1.52, .345


def build(k):
    k.group("seite", mirror=True); X0, X1, H0, H1 = 13.475, 11.015, 13.73, 11.425; F, h0, h1, H = wall_frame((X0, -H0, 0), (X0, H0, 0), (X1, H1, Z), (X1, -H1, Z), (1, 0, .3)); leib(k, [(X0, -H0, 0), (X0, H0, 0), (X1, H1, Z), (X1, -H1, Z)], (1, 0, .3))
    for s in (1, -1):
        halle(k, F, 0, h0, h1, H, s, [6.15], 2.15, (2.55, 3.30, 4.80), 4.0, sand_cuts=(3.4, 8.6), top_cuts=(2.9, ), low_cuts=(5.0,)); fuss(k, F, *sorted((0, s * h0))); G = Frame(F(0, 0, .22), F.u, F.v, F.n); vents(k, G, *sorted((s * 9.5, s * 12.1)), .85, 2.15, n=4, h=.17); edge_beam(k, F(s * h0, .1, -.02), F(s * h1, H, -.02), .24, "gun", out=(1, s, 0), cap0=False, cap1=False)
        lamp_strip(k, G, *sorted((s * 5.2, s * 7.1)), 1.28, 1.60, h=.10, low=False)
    k.group("hinten", mirror=True); X0, X1, H0, H1 = 12.21, 9.90, 13.48, 11.015; F, h0, h1, H = wall_frame((X0, -H0, 0), (X0, H0, 0), (X1, H1, Z), (X1, -H1, Z), (1, 0, .3)); leib(k, [(X0, -H0, 0), (X0, H0, 0), (X1, H1, Z), (X1, -H1, Z)], (1, 0, .3)); q = [(-h0, 0), (h0, 0), (h1, H), (-h1, H)]
    courses(k, F, cut(q, 1, .55, H - .06), [[-9.3, -3.2, 3.2, 9.3], [-7.4, 7.4], [-4.8, 4.8]], [.55, 2.75, 6.35, H - .06], h=.19, bolts=.085, bolt_in=.36); fuss(k, F, -h0, h0)
    for a in (-4.9, 0, 4.9): porthole(k, F, a, 4.55, 1.20, bars=5, h=.36, mat="gun", n=16, on=.19)
    for s in (1, -1):      # the hoses: out of a pot at the foot, between the ventilators, over the roof's edge
        schlauch(k, F, [(s * .55, 1.0, .1), (s * .75, 1.7, .42), (s * 1.7, 2.6, .46), (s * 2.55, 3.9, .46), (s * 2.35, 5.3, .46), (s * 1.75, 6.5, .46), (s * 1.95, 7.5, .44), (s * 2.0, H + .05, .30), (s * 2.0, H + .12, -.35)], .27, n=6, rings=(3, 8, 12))
        schlauch(k, F, [(s * .95, .9, .1), (s * 1.35, 1.6, .36), (s * 2.5, 2.55, .36), (s * 3.12, 3.6, .36), (s * 3.0, 5.3, .36), (s * 2.5, 6.5, .36), (s * 2.7, 7.5, .34), (s * 2.7, H + .02, .26), (s * 2.7, H + .1, -.35)], .15, mat="steel", n=5)
    k.loft([[F(a, b, z) for a, b in ((-1.5 + d, .55), (1.5 - d, .55), (1.25 - d, 1.25 - d * .6), (-1.25 + d, 1.25 - d * .6))] for z, d in ((-.02, 0), (.62, 0), (.78, .16))], "gun", cap0=False, wh=.05)


main("civilian-factory-1-side-hand", D, build)
stellen(D, "seite", "r", 90, (CX, CY, 0)); stellen(D, "seite", "l", -90, (CX, CY, 0)); stellen(D, "hinten", "h", 180, (0, CY, 0))
