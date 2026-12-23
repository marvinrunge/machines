"""Military Factory 5, a tower's lower part (nodes Chim01, Chim02)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-factory5"); from masse import *


def build(k):
    k.stripe = ((1, .001, 1), .62); k.group("unten", mirror=True); k.fine = .6; T.faces(k, 0, 7.6, lo=0, hi=KH * 2); k.fine = 1.; T.faces(k, 0, 7.6, lo=KH * 2, hi=TEIL)
    for i in range(UNTEN): T.course(k, i * KH + (.10 if i else 0), (i + 1) * KH - .10, *ENDEN[i], dents=BEULEN.get(i, ()), mark="stripe" if i == 1 else None)
    T.side(k, 0, (-8.1, -7.75), lo=KH * 2 - .1, hi=TEIL, rows=(KH * 4,)); T.front(k, 0, lo=7.7, hi=TEIL, rows=(KH * 4.4,))


main("military-factory-5-tower-low-hand", FO + "unten", build)
