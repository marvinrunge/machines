"""Civilian Factory 3, chimneys: one side of the great square one (node Chim01, set four times) and one of the corner chimneys (Chim02, Chim03, set eight times), with their mouths."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_zivil import *
D = "bau-civilian-factory-3/schlot"


def build(k):
    k.group("gross", mirror=True); gross_seite(k, 8.83, 4.79, 9.44, 22.62, 29.04); k.group("mund1", mirror=True); mund(k, 4.78, 4.78, 29.04, inside=.82)
    k.group("turm", mirror=True); turm(k, 4.51, 2.565, 0, 30.35, [0, 2.9, 5.7, 8.9, 12.0, 15.1, 18.2, 21.2, 24.1, 26.9, 30.05], (1, 9)); k.group("mund2", mirror=True); mund(k, 2.565, 2.565, 30.35, inside=.42)


main("civilian-factory-3-chimney-hand", D, build)
for a in (0, 90, 180, -90): stellen(D, "gross", str(a), a, (-6.56, 9.38, 0))
stellen(D, "mund1", "g", 0, (-6.56, 9.38, 0))
for n, x, y, innen in (("2", -14.475, -15.365, (0, 90)), ("3", 18.025, 17.555, (180, -90))):
    for a in (0, 90, 180, -90): stellen(D, "turm", n + str(a), a, (x, y, 0), ab=8.8 if a in innen else None)      # the sides that stand in the hall begin at its roof
    stellen(D, "mund2", n, 0, (x, y, 0))
