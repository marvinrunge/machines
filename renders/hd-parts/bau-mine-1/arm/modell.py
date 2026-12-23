"""Mine 1, what moves: the twin beam with its horse heads (node Arm, turns right round), the two pulling rods (Puller) and the pump (Piston, slides up and down the post)."""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/bau-teile"); from teile_bergbau import *
YI, YA = .86, 1.24; YM = (YI + YA) / 2      # the beam's web; nothing may stand out beyond .80 inside and 1.42 outside
XK = lambda z: 4.46 - 1.67 * (z + .10) / 4.63 if z > -.1 else 4.46 + 1.67 * (z + .10) / 4.39      # the head's front edge


def build(k):
    k.group("arm", mirror=True)
    for s in (1, -1):
        Q = lambda x, y, z: P3(x, s * y, z); A = Frame((0, s * YA, 0), (1, 0, 0), UP, (0, s, 0)); I = Frame((0, s * YI, 0), (1, 0, 0), UP, (0, -s, 0)); prof = [(-4.36, -1.05), (-4.0, -1.25), (1.6, -1.25), (1.6, 1.43), (-4.0, 1.43), (-4.36, 1.2)]
        k.loft([[Q(x, YI, z) for x, z in prof], [Q(x, YA, z) for x, z in prof]], "black", wh=.03)
        # flanges above and below, a heavy block at the rear end
        for x0, x1, z0, z1, m in ((-3.72, 1.45, -1.27, -1.03, "gun"), (-3.72, -1.60, 1.21, 1.45, "red"), (-1.56, -.52, 1.21, 1.45, "gun"), (-.48, 1.45, 1.21, 1.45, "red")): k.loft([[Q(x, y, z) for y, z in ((.80, z0), (1.36, z0), (1.36, z1), (.80, z1))] for x in (x0, x1)], m, wh=.04)
        k.loft([[Q(x, y, z) for x, z in ((-4.46, -1.0), (-4.2, -1.29), (-3.7, -1.29), (-3.7, 1.47), (-4.2, 1.47), (-4.46, 1.18))] for y in (.79, 1.37)], "gun", wh=.05)
        for F, h in ((A, .10), (I, .05)):
            armour(k, F, [(-3.7, -1.02), (-1.95, -1.02), (-1.35, .1), (-1.35, 1.2), (-3.7, 1.2)], h=h, gap=.045, bolts=.06, bolt_in=.22)
            armour(k, F, [(-.95, 1.2), (-.95, .85), (.0, .85), (.75, .3), (.75, -1.02), (1.5, -1.02), (1.5, 1.2)], h=h, gap=.045)
            k.rect(F, -1.29, -1.03, -.98, 1.16, h + .03, "steel", h0=-.02, wh=.03, low=False)
        k.rect(A, -3.28, -2.88, -.62, .74, .14, "gun", h0=.05, cut=.14, wh=.03, low=False); k.rect(A, -3.18, -2.98, -.50, .62, .16, "hole", h0=.05, cut=.09, wh=.01, low=False)
        nabe(k, Frame((0, s * YA, 0), (1, 0, 0), UP, (0, s, 0)), .72, .17); k.tube(Q(0, YI + .05, 0), Q(0, .80, 0), .60, "gun", n=16, cap0=False, wh=.03)
        # ---- the horse head: a dark core, brown armour in four blocks that thin out to the tips, a worn steel nose
        d = lambda z: .26 - .13 * max(0, abs(z) - 1.4) / 3.1
        k.loft([[Q(x, YM + e * (d(z) - .07), z) for x, e in ((1.44, -1), (XK(z) - .10, -1), (XK(z) - .10, 1), (1.44, 1))] for z in (-4.30, -1.6, -.1, 1.6, 4.34)], "black", wh=.02)
        for a, b in ((-4.49, -1.72), (-1.63, -.14), (-.05, 1.55), (1.64, 4.53)):
            k.loft([[Q(x, YM + e * d(z), z) for x, e in ((1.36, -1), (XK(z) - .26, -1), (XK(z) - .26, 1), (1.36, 1))] for z in (a, b)], "extra", wh=.05)
            for e in (1, -1):
                for z in (a + .35, b - .35):
                    for x in (1.68, XK(z) - .58): bolt(k, Frame(Q(0, YM + e * d(z), z), (1, 0, 0), UP, (0, s * e, 0)), x, 0, .06, 0)
        for a, b in ((-4.50, -.10), (-.10, 4.54)): k.loft([[Q(x, YM + e * (d(z) + .03), z) for x, e in ((XK(z) - .30, -1), (XK(z), -1), (XK(z), 1), (XK(z) - .30, 1))] for z in (a, b)], "gun", cap0=a < -1, cap1=b > 1, wh=.05)
        F = Frame(Q(0, YM + .26, 0), (1, 0, 0), UP, (0, s, 0)); k.rect(F, 2.05, 2.75, .28, 1.22, .06, "extra", h0=-.02, cut=.12, wh=.03, low=False); k.rect(F, 1.95, 3.3, -1.32, -.50, .06, "gun", h0=-.03, wh=.02, low=False)
        for i in range(4): k.rect(F, 2.05 + i * .31, 2.24 + i * .31, -1.22, -.60, .09, "hole", h0=.0, cut=.05, wh=.01, low=False)
    k.tube((-3.55, -.95, .12), (-3.55, .95, .12), .24, "steel", n=10, cap0=False, cap1=False, wh=.02)      # the pin the rods hang from
    k.loft([[P3(x, y, z) for x, z in ((-2.4, -.35), (-1.9, -.35), (-1.9, .85), (-2.4, .85))] for y in (-.9, .9)], "gun", cap0=False, cap1=False, wh=.04)      # a tie between the beams
    # ---- the two pulling rods; the node lies .59 beside the arm's middle
    k.group("zug")
    for y in (-.01, 1.19):
        for z, r in ((0, .40), (-8.10, .34)): k.tube((0, y - .10, z), (0, y + .10, z), r, "gun", n=12, wh=.03)
        k.loft([[P3(x, y + e, z) for x, e in ((-.18, -.09), (.18, -.09), (.18, .09), (-.18, .09))] for z in (-7.8, -.35)], "steel", cap0=False, cap1=False, wh=.03)
        for z in (-1.1, -7.0): k.loft([[P3(x, y + e, z + q) for x, e in ((-.25, -.105), (.25, -.105), (.25, .105), (-.25, .105))] for q in (-.22, .22)], "gun", wh=.03)
    # ---- the pump: a red barrel round the post, steel hoops, a crosshead with the rods' pin
    k.group("kolben"); C = lambda r, z: [P3(math.cos(math.tau * i / 16) * r, math.sin(math.tau * i / 16) * r, z) for i in range(16)]
    k.loft([C(.68, -3.53), C(.68, 3.35)], "red", cap1=False, wh=.03)
    for z0, z1, r in ((-3.53, -3.2, .75), (-1.45, -1.05, .74), (.75, 1.15, .74), (3.05, 3.55, .75)): k.loft([C(.66, z0), C(r, z0 + .04), C(r, z1 - .04), C(.66, z1)], "gun", cap0=False, cap1=False, wh=.03)
    k.loft([C(.62, 3.4), C(.55, 4.14), C(.37, 4.14), C(.37, 3.7)], "gun", cap0=False, cap1=False, wh=.03)
    for s in (1, -1): k.tube((0, s * .35, 3.98), (0, s * .80, 3.98), .19, "steel", n=10, cap0=False, wh=.03)


haupt("mine-1-arm-hand", "bau-mine-1/arm", build, dreh=DREH, ext=.09, dist=.25)
