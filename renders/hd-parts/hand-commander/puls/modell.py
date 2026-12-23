"""The Commander 5's pulse cannon by hand: a broad flat housing with a groove of light all round, a ribbed dome above and below, the sliding six-sided
barrel whose blue core shines between its ribs and fills the mouth. -- <size>"""
import sys; sys.path.insert(0, "C:/Projekte/machines/renders/hd-parts/hand-commander")
from kitc import *


def build(k):
    k.group("gun", mirror=True); k.mid = V((0, 0, 0)); L = lambda e, z: [V((x, y, z)) for x, y in ((1.33 - e, -.52 + e), (1.33 - e, .52 - e), (1.15 - e, .71 - e), (-1.00 + e, .71 - e), (-1.20 + e, .50 - e), (-1.20 + e, -.50 + e), (-1.00 + e, -.71 + e), (1.15 - e, -.71 + e))]
    k.loft([L(.075, -.085), L(.075, .085)], "lamp", cap0=False, cap1=False, wh=.002)      # the light in the groove
    for s in (1, -1):
        k.loft([L(.14, 0), L(.06, s * .062), L(.0, s * .110), L(.0, s * .235), L(.060, s * .330)], "black", cap0=False, wh=.016)
        F = B.Frame((0, 0, s * .330), (1, 0, 0), (0, 1, 0), (0, 0, s))
        for y in (1, -1):
            k.plate(F, [(-.18, y * .30), (1.20, y * .30), (1.20, y * .44), (1.06, y * .60), (-.18, y * .60)], .050, "red", taper=.014, wh=.014); k.plate(F, [(-1.08, y * .40), (-.76, y * .40), (-.76, y * .60), (-.92, y * .60), (-1.08, y * .44)], .042, "gun", wh=.010)
            k.bolts(F, [(-.08, y * .54), (1.08, y * .40), (.48, y * .54), (-.86, y * .50)], r=.024, h=.070); k.rect(F, .62, .98, *sorted((y * .37, y * .53)), .062, "gun", cut=.03, h0=.03, wh=.010, low=False)
            for i in range(4): k.rect(F, .655 + i * .080, .705 + i * .080, *sorted((y * .395, y * .505)), .080, "steel", h0=.03, low=False, wh=.008)
            T.lamp(k, F, .10, .38, *sorted((y * .43, y * .49)), h=.072, frame="gun", w=.028)
        k.plate(F, [(.05, -.24), (1.22, -.24), (1.22, .24), (.05, .24)], .022, "gun", wh=.010)
        # dark plates along the flanks, above and below the light
        for y in (1, -1):
            G = B.Frame((0, y * .71, s * .172), (1, 0, 0), (0, 0, 1), (0, y, 0)); [k.rect(G, a, b, -.045, .045, .030, "gun", low=False, wh=.008) for a, b in ((-.94, -.50), (-.44, .30), (.36, 1.08))]; [k.rect(G, -.36 + i * .075, -.32 + i * .075, -.030, .030, .042, "steel", low=False, wh=.005) for i in range(8)]
        G = B.Frame((1.33, 0, s * .172), (0, 1, 0), (0, 0, 1), (1, 0, 0)); [k.rect(G, *sorted((y * .30, y * .48)), -.040, .040, .030, "steel", low=False, wh=.008) for y in (1, -1)]
        G = B.Frame((-1.20, 0, s * .172), (0, 1, 0), (0, 0, 1), (-1, 0, 0)); [k.rect(G, -.40 + i * .165, -.28 + i * .165, -.045, .045, .030, "steel" if i % 2 else "gun", low=False, wh=.007) for i in range(5)]
        # the dome: five broad ribs over a dark core
        k.loft([[V((x, y, s * z)) for x, z in ((-1.02, .28), (-.62, .84), (-.17, .84), (-.10, .28))] for y in (.27, -.27)], "black", wh=.018)
        for i in range(5):
            x = -.98 + i * .182; z = min(.94, .46 + (x + 1.0) * 1.28); w = .108; q = lambda e, x_: [V((x_, y, s * zz)) for y, zz in ((-.42 + e, .30), (-.40 + e, .30 + (z - .30) * .50), (-.22 + e, z - e), (.22 - e, z - e), (.40 - e, .30 + (z - .30) * .50), (.42 - e, .30))]
            k.loft([q(0, x), q(0, x + w)], "gun" if i % 2 == 0 else "black", wh=.014)
        F = B.Frame((-.06, 0, s * .60), (0, 1, 0), (0, 0, 1), (1, 0, 0)); k.rect(F, -.17, .17, -.10, .18, .012, "gun", low=False, wh=.006)

    # the barrel: six-sided and tall like the original's; three quarters of what one sees between the ribs is light
    k.group("recoil", mirror=True); Q = lambda f, x: [V((x, y * f, z * f)) for y, z in ((-.44, 0), (-.245, -.745), (.245, -.745), (.44, 0), (.245, .745), (-.245, .745))]
    k.loft([Q(.90, .28), Q(.90, 1.66)], "lamp", cap0=False, cap1=False, wh=.004); k.loft([Q(.98, .02), Q(.98, .40)], "black", wh=.018)
    for i in range(7): x = .47 + i * .158; k.loft([Q(.85, x), Q(1.0, x), Q(1.0, x + .072), Q(.85, x + .072)], "black" if i % 2 else "gun", cap0=False, cap1=False, wh=.010)
    for s in (1, -1):
        k.loft([[V((x, s * y, z)) for y, z in ((.36, -.075), (.462, -.055), (.462, .055), (.36, .075))] for x in (.36, 1.56)], "gun", wh=.010)
        G = B.Frame((.21, 0, s * .73), (1, 0, 0), (0, 1, 0), (0, 0, s)); k.rect(G, -.13, .13, -.16, .16, .040, "steel", low=False, wh=.008)
    k.loft([Q(.86, 1.56), Q(1.02, 1.56), Q(1.035, 1.60), Q(1.035, 1.70), Q(1.0, 1.765), Q(.86, 1.765), Q(.80, 1.69)], "steel", cap0=False, cap1=False, wh=.012)      # the mouth, its light a little inside
    k.loft([Q(.86, 1.62), Q(.86, 1.70), Q(.30, 1.735)], "lamp", cap0=False, wh=.004)


main("administrator-5-commander-pulse-hand", FAMILY + "puls", build, edge=.028, ao=.28, ext=.05, dist=.11)
