"""Civilian Factory 5, the back's middle with its great ventilator (node fac5e01), the great chimney's lower face that reaches the ground (node Chim1)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-factory-5/seite"; Z = 11.85


def build(k):
    # ---- the middle of the back, 14.7 wide between two wings: the great ventilator between two pipes
    k.group("rueck", mirror=True); k.fine = .85; a = 7.31; P0, P1 = 18.92, 15.84; q = [(P0, -a, 0), (P0, a, 0), (P1, a, Z), (P1, -a, Z)]; F, _, _, H = wall_frame(*q, (1, 0, .3)); leib(k, q, (1, 0, .3)); r1, r2, r3 = 3.6, 4.6, 6.7
    courses(k, F, [(-a, .55), (a, .55), (a, r1), (-a, r1)], [[-3.3, 3.3]], [.55, r1], h=.24, mat="extra", gap=.045, bolts=.085); courses(k, F, [(-a, r1), (a, r1), (a, H - .06), (-a, H - .06)], [[-3.7, 3.7], [-3.7, 3.7]], [r1, 8.1, H - .06], h=.19, bolts=.085, bolt_in=.36); fuss(k, F, -a, a)
    porthole(k, F, 0, 7.6, 2.05, bars=7, h=.46, mat="gun", n=18, on=.19); G = Frame(F(0, 0, .22), F.u, F.v, F.n); vents(k, G, -2.4, 2.4, 1.0, 3.0, n=5, h=.17)
    for s in (1, -1): pipe(k, [F(s * 4.55, .05, .62), F(s * 4.55, 10.6, .62), F(s * 4.55, 10.6, -.1)], .34, "gun", n=8, bend=.7, seg=2, cap=(False, False), rings=((0, .15), (0, .42), (0, .7)))
    edge_beam(k, (P1, -a, Z + .04), (P1, a, Z + .04), .26, "gun", cap0=False, cap1=False)
    # ---- the great chimney from the ground to the roof, on the side where it stands before the wall
    k.fine = 1.; k.group("unten", mirror=True); a, b = 12.82, 10.24; q = [(a, -a, 0), (a, a, 0), (b, b, Z), (b, -b, Z)]; F, h0, h1, H = wall_frame(*q, (1, 0, .1)); leib(k, q, (1, 0, .1)); L, R = lines((-h0, 0), (-h1, H), (h0, 0), (h1, H))
    reihe(k, F, L, R, 0, .7, (), "gun", h=.34, bolts=False); reihe(k, F, L, R, .7, 3.9, (-5.2, 5.2)); reihe(k, F, L, R, 3.9, 8.0, (-7.6, 7.6)); reihe(k, F, L, R, 8.0, H, (-3.9, 3.9))
    k.rect(F, -3.4, 3.4, 4.5, 7.4, .27, "red", h0=.1, wh=.05); vents(k, Frame(F(0, 0, .16), F.u, F.v, F.n), -2.2, 2.2, 1.25, 3.3, n=5, h=.17)
    for s in (1, -1): [bolt(k, F, s * x, y, .09, .27) for x in (3.05,) for y in (4.85, 7.05)]; face(k, [(a, s * a, 0), (b, s * b, Z), (b - 2.0, s * b, Z)], (0, s, .2), "red")


main("civilian-factory-5-side-hand", D, build)
stellen(D, "rueck", "h", 180, (0, 2.87, 0)); stellen(D, "unten", "r", 90, (-2.73, 7.585, 0))
