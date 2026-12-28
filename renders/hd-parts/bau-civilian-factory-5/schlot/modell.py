"""Civilian Factory 5, chimneys: one side of the great one above the roof (node Chim1, set four times), one of the three chimneys in the row (node Chim2, set twelve times)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-factory-5/schlot"


def build(k):
    k.group("gross", mirror=True); gross_seite(k, 10.24, 7.565, 11.85, 24.15, 30.66, cap=(4.79, 34.50), clasp=2.9)
    k.group("turm", mirror=True); turm(k, 4.48, 3.45, 0, 23.34, [0, 3.0, 6.2, 9.7, 13.2, 16.6, 20.0, 23.25], (1,))      # below, the head drawn in and red
    P = lambda x, y, z: V((x, y, z)); q = [P(3.45, -3.45, 23.34), P(3.45, 3.45, 23.34), P(2.62, 2.62, 28.11), P(2.62, -2.62, 28.11)]; F, a, b, H = wall_frame(*q, (1, 0, .2)); leib(k, q, (1, 0, .2)); reihe(k, F, *lines((-a, 0), (-b, H), (a, 0), (b, H)), .02, H - .35, (-1.15, 1.15), "red", h=.17, oben=False); k.rect(F, -.55, .55, 1.6, 3.4, .20, "gun", h0=.1, cut=.1, wh=.03, low=False); k.rect(F, -.36, .36, 1.8, 3.2, .16, "hole", h0=.1, wh=.01, low=False)
    for i in range(4): k.rect(F, -.36, .36, 1.86 + .34 * i, 2.02 + .34 * i, .22, "steel", h0=.1, wh=.02, low=False)


main("civilian-factory-5-chimney-hand", D, build)
for a in (0, 90, 180, -90): stellen(D, "gross", str(a), a, (-2.73, 7.585, 0))
for i, x in enumerate((-4.57, 4.35, 13.355)):
    for a in (0, 90, 180, -90): stellen(D, "turm", f"{i}{a}", a, (x, -14.53, 0), ab=9.8 if a == 90 or (a, i) in ((0, 0), (0, 1), (180, 1), (180, 2)) else None)      # what faces the hall or the neighbour begins where one can see it
