"""Military Factory 5 (node fam5e): the wall with ventilators (six times) and a sector of the roof (eight times). Drawn about the hall's middle."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-factory5"); from masse import *


def build(k): k.stripe = ((.001, 1, .001), .62); k.group("luft"); vent_bay(k, S, 1.22, lean=True); corner_beam(k, S, side=1); k.fine = .5; k.group("glatt"); plain_bay(k, S); corner_beam(k, S, side=1)


main("military-factory-5-bay-hand", FO + "bucht", build)
for a in (45, 90, 135): g = "glatt" if a == 90 else "luft"; turned(FO + "bucht", g, f"luft{a}", a, MITTE); turned(FO + "bucht", g, f"luft{a}l", -a, MITTE, True)
