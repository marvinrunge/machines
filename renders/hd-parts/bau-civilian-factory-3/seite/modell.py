"""Civilian Factory 3, the side wall (both sides, and drawn out by an eighth the back) (node fac3e)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-factory-3/seite"; Z = 9.44


def build(k):
    k.group("seite", mirror=True); X0, X1, H0, H1 = 17.66, 14.72, 15.53, 12.92; q = [(X0, -H0, 0), (X0, H0, 0), (X1, H1, Z), (X1, -H1, Z)]; F, h0, h1, H = wall_frame(*q, (1, 0, .3)); leib(k, q, (1, 0, .3))
    for s in (1, -1):
        halle(k, F, 0, h0, h1, H, s, [6.6], 2.4, (3.0, 3.9, 5.65), 4.4, sand_cuts=(3.6, 9.4), top_cuts=(3.0,), low_cuts=(5.2,)); fuss(k, F, *sorted((0, s * h0))); G = Frame(F(0, 0, .22), F.u, F.v, F.n); vents(k, G, *sorted((s * 10.0, s * 13.2)), .95, 2.55, n=5, h=.17); edge_beam(k, F(s * h0, .1, -.02), F(s * h1, H, -.02), .26, "gun", out=(1, s, 0), cap0=False, cap1=False); vents(k, G, *sorted((s * .35, s * 2.6)), .95, 2.55, n=5, h=.17)
    edge_beam(k, (X1, -H1 - .1, Z + .04), (X1, H1 + .1, Z + .04), .24, "gun")


main("civilian-factory-3-side-hand", D, build)
halb(D, "seite", "r", 90, (.78, 1.63, 0)); halb(D, "seite", "l", -90, (.78, 1.63, 0)); halb(D, "seite", "h", 180, (.93, 1.63, 0), scale=(.888, 1.137, 1))
