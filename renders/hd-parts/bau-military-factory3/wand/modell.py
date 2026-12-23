"""Military Factory 3 (node fam3e): the front with the gate, the wall with ventilators (twice), a sector of the roof (five times). Drawn about the hall's middle."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-factory3"); from masse import *


def build(k):
    k.stripe = ((.001, 1, 1), .62); k.group("tor", mirror=True); F, H = S.F, S.H; gate(k, S, 18.02, 2.55, 4.15, 6.0, 17.8, 15.9)
    for s in (1, -1):
        q = [(s * a, b) for a, b in ((3.13, 0), (S.h0, 0), (S.h1, H), (3.13, H))]; courses(k, F, q, [[], []], [.70, 3.55, H - .05], h=.17, bolts=.08); plinth(k, (S.x0, s * 3.13, 0), (S.x0, s * S.hp, 0), (1, 0, 0), h=.72, t=.26)
        a0, a1 = sorted((s * 3.62, s * 4.72)); lamp_strip(k, F, a0, a1, 5.75, 6.08, h=.27); a0, a1 = sorted((s * 3.75, s * 4.85)); vents(k, F, a0, a1, 1.35, 2.85, n=4, h=.28); corner_beam(k, S, side=s)
    armour(k, F, [(-3.13, 5.35), (3.13, 5.35), (3.13, H - .05), (-3.13, H - .05)], h=.17, bolts=.085); k.rect(F, -2.2, 2.2, 5.66, 6.02, .20, "stripe", h0=.1, wh=.02, low=False)
    k.group("luft"); vent_bay(k, S, .92); corner_beam(k, S, side=1)
    k.group("dach", mirror=True); terrace(k, S); wedge(k, S, "red", share=.80)


main("military-factory-3-wall-hand", FO + "wand", build)
for g, l in (("tor", [("tor0", 0, 0)]), ("luft", [("luft1", 36, 0), ("luft2", -36, 1)]), ("dach", [(f"dach{i}", 36 * i - 72, 0) for i in range(5)])):
    for n, d, f in l: turned(FO + "wand", g, n, d, MITTE, f)
