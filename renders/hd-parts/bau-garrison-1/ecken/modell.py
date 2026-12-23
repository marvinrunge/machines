"""Garrison 1, the armoured corner (node ga1e), built round the axis of the body (1.19, -.26), set four times."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-garrison-1/ecken"; Z = 10.54; X0, X1, Y0, Y1 = 15.58, 15.03, 14.30, 13.70; TOP = 9.75      # half lengths of the body at foot and roof, height of the panels


def tafel(k, F, L, R, eck, h=.85):
    """a red field in a heavy bolted frame of bare grey metal, sill sloping; eck: its left (-1) or right (1) end runs on round the building's corner, 0: closed"""
    m = (1. if eck < 0 else 0, 1. if eck > 0 else 0); w = 1.0; l = L if eck < 0 else lambda b: L(b) + w; r = R if eck > 0 else lambda b: R(b) - w
    lage(k, F, l, r, 0, 1.25, "extra", h=(h, .42), mitre=m, gap=.02); lage(k, F, l, r, 8.55, TOP, "extra", h=(h, h), mitre=m, gap=.02)
    for x0, x1, e in ((L(0), L(0) + w, -1), (R(0) - w, R(0), 1)):
        if e == eck: continue
        k.rect(F, x0, x1, .01, TOP - .01, h, "extra", wh=.06); [bolt(k, F, (x0 + x1) / 2, .7 + i * 1.17, .10, h) for i in range(8)]
    for b0, b1 in ((1.25, 6.30), (6.30, 8.55)): lage(k, F, l, r, b0, b1, "red", h=(.30, .30), mitre=m)
    a0, a1 = l(5) + .5, r(5) - .5; n = max(2, round((a1 - a0) / 1.15)); [bolt(k, F, a0 + (a1 - a0) * i / n, b, .10, q) for i in range(n + 1) for b, q in ((9.15, h), (.34, h * .87))]; [bolt(k, F, a, b, .085, .30) for a in (a0, a1) for b in (1.75, 5.85, 6.75, 8.1)]


def build(k):
    k.group("ecke"); F, h0, h1, H = wall_frame((X0, -Y0, 0), (X0, Y0, 0), (X1, Y1, Z), (X1, -Y1, Z), (1, 0, .1)); R = lines((0, 0), (0, 1), (h0, 0), (h1, H))[1]; L = lambda b: 9.4; tafel(k, F, L, R, 1); leib(k, [(X0, 9.4, 0), (X0, Y0, 0), (X1, Y1, Z), (X1, 9.4, Z)], (1, 0, .1))
    vents(k, Frame(F(0, 0, .30), F.u, F.v, F.n), 11.3, 13.3, 2.3, 4.9, n=6, h=.18)
    F, h0, h1, H = wall_frame((X0, Y0, 0), (-X0, Y0, 0), (-X1, Y1, Z), (X1, Y1, Z), (0, 1, .1)); L = lines((-h0, 0), (-h1, H), (0, 0), (0, 1))[0]; R = lambda b: -10.2; tafel(k, F, L, R, -1); leib(k, [(X0, Y0, 0), (10.2, Y0, 0), (10.2, Y1, Z), (X1, Y1, Z)], (0, 1, .1)); k.rect(F, -14.0, -11.9, 2.2, 5.3, .38, "red", h0=.2, cut=.25, wh=.05)


main("garrison-1-corner-hand", D, build)
for n, d, f in (("vr", 0, 0), ("vl", 0, 1), ("hl", 180, 0), ("hr", 180, 1)): stellen(D, "ecke", n, d, (1.19, -.26, 0), flip=bool(f))
