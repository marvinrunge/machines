"""Military Factory 5 (node fam5e): the front with the gate and the wall behind with its open machine room. Drawn about the hall's middle."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-military-factory5"); from masse import *


def build(k):
    k.stripe = ((.001, 1, 1), .62); k.group("tor", mirror=True); F, H = S.F, S.H; gate(k, S, 20.10, 2.55, 4.6, 6.5, 19.85, 17.8)
    for s in (1, -1):
        o = lambda q: [(s * a, b) for a, b in q]; q = o(((3.13, 0), (S.h0, 0), (S.h1, H), (3.13, H))); courses(k, F, q, [[s * 5.9], []], [.70, 3.95, H - .05], h=.17, bolts=.085); plinth(k, (S.x0, s * 3.13, 0), (S.x0, s * S.hp, 0), (1, 0, 0), h=.72, t=.26)
        a0, a1 = sorted((s * 3.75, s * 5.35)); lamp_strip(k, F, a0, a1, 6.75, 7.10, h=.27); vents(k, F, a0, a1, 1.4, 3.2, n=5, h=.28); corner_beam(k, S, side=s)
    armour(k, F, [(-3.13, 5.75), (3.13, 5.75), (3.13, H - .05), (-3.13, H - .05)], h=.17, bolts=.085); k.rect(F, -2.3, 2.3, 6.35, 6.80, .20, "stripe", h0=.1, wh=.02, low=False)
    k.group("heck", mirror=True); S.body(k); plinth(k, (S.x0, -S.hp, 0), (S.x0, S.hp, 0), (1, 0, 0), h=.72, t=.26, ends=(False, False)); Q = [(3.9, .72), (3.9, 2.9), (2.0, 5.6), (-2.0, 5.6), (-3.9, 2.9), (-3.9, .72)]; i = shrink(Q, .34)
    for s in (1, -1):
        o = lambda q: [(s * a, b) for a, b in q]; w = lambda b: S.h0 + (S.h1 - S.h0) * b / H
        armour(k, F, o([(3.9, .70), (w(.7), .70), (w(3.6), 3.6), (3.9, 3.6)]), h=.17, bolts=.085); armour(k, F, o([(3.9, 3.6), (w(3.6), 3.6), (w(H - .05), H - .05), (4.4, H - .05), (4.4, 5.65), (2.0, 5.65), (3.9, 2.95)]), h=.17); [bolt(k, F, s * a, b, .085, .17) for a, b in ((6.9, 4.0), (6.6, H - .45), (4.75, H - .45), (4.2, 4.0))]
        a0, a1 = sorted((s * 5.2, s * 6.6)); lamp_strip(k, F, a0, a1, 2.55, 2.90, h=.27); a0, a1 = sorted((s * 5.1, s * 6.7)); vents(k, F, a0, a1, 5.2, 6.7, n=4, h=.28)
        # the machine room's risers: they bend forward out of the dark and go down into the plinth
        for a, b, r in ((2.75, 2.75, .30), (1.95, 3.6, .30), (1.2, 4.3, .24)): pipe(k, [F(s * a, .60, .52), F(s * a, b, .52), F(s * a * .82, b + .75, .05)], r, "gun", n=7, bend=.5, seg=1, rings=((0, .35), (0, .75)), cap=(False, False))
    armour(k, F, [(-4.4, 5.65), (4.4, 5.65), (4.4, H - .05), (-4.4, H - .05)], h=.17, bolts=.085); k.plate(F, shrink(Q, .02), .05, "black", h0=-.03, wh=.02)
    for a in range(1, 6):
        if a != 5: k.loft([[F(*c, h) for c in (Q[a - 1], Q[a], i[a], i[a - 1])] for h in (-.03, .36)], "gun", cap0=False, wh=.05)
    k.loft([[F(*c, h) for c in (Q[4], Q[5], i[5], i[4])] for h in (-.03, .36)], "gun", cap0=False, wh=.05); vents(k, F, -.75, .75, 1.2, 4.7, n=9, h=.34)
    # ---- a sector of the roof, eight times
    k.group("dach", mirror=True); terrace(k, S); wedge(k, S, "black", under="gun", rib="red", share=.93, stripe=True, r=.19)
    # ---- the cap where the eight ribs meet
    k.group("nabe"); o = lambda r, z: [V((r * math.cos(math.radians(45 * i)), r * math.sin(math.radians(45 * i)), z)) for i in range(8)]
    k.loft([o(1.25, 12.30), o(1.25, 12.86), o(.98, 13.10)], "gun", cap0=False, wh=.05); k.loft([o(.62, 13.08), o(.55, 13.20)], "steel", cap0=False, wh=.03)


main("military-factory-5-front-hand", FO + "vorn", build)
turned(FO + "vorn", "nabe", "nabe0", 0, MITTE); turned(FO + "vorn", "tor", "tor0", 0, MITTE); turned(FO + "vorn", "heck", "heck0", 180, MITTE)
for i in range(8): turned(FO + "vorn", "dach", f"dach{i}", 45 * i, MITTE)
